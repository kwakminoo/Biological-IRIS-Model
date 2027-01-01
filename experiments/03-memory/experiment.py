"""IRIS budget study. CPU PyTorch + numpy. Run python experiment.py
A synthetic design test. No FlyWire files, pretrained weights or outside data.
"""
import os
os.environ['OMP_NUM_THREADS']='1'
os.environ['MKL_NUM_THREADS']='1'
import time, json, itertools, sys, math
from pathlib import Path
import numpy as np
import torch as t
from torch import nn
from concurrent.futures import ProcessPoolExecutor
t.set_num_threads(1)
H,P=64,16
BATCH,STEPS=48,450
KEYS=['recall','xor','order','select']
OUT=Path('runs')
def grid():
    # (state channels D, transmitted channels M, upstream neighbours K)
    for d in [1,2,4,8,16]:
        for m in [1,2,4,8,16]:
            for k in [2,4,8,16]:
                if m<=d and k<=H//d and k*m>=P:
                    for b in [1,2,4]:
                        yield d,m,k,b
def dataset(size,T,seed):
    # First two 4-bit vectors are marked. Payload on distractors and queries is noise.
    # Subsequent SET_A and SET_B events occur once or twice each, in random order.
    rng=np.random.default_rng(seed)
    val=rng.integers(0,2,(size,T,4),dtype='int32')
    kind=np.full((size,T),4,dtype='int64')
    kind[:,0:2]=[0,1]
    idx=np.arange(size)
    pos=np.argsort(rng.random((size,T-3)),axis=1)[:,:4]+2
    a,c=pos[:,0],pos[:,1]
    a2=np.where(rng.integers(2,size=size)==1,pos[:,2],a)
    c2=np.where(rng.integers(2,size=size)==1,pos[:,3],c)
    kind[idx,a]=kind[idx,a2]=2
    kind[idx,c]=kind[idx,c2]=3
    query=rng.integers(2,size=size)
    kind[:,-1]=5+query
    take=np.where(query==0,np.maximum(a,a2),np.maximum(c,c2))
    y=np.column_stack([val[:,0],val[:,0]^val[:,1],np.minimum(a,a2)<np.minimum(c,c2),val[idx,take]])
    x=np.concatenate([val*2-1,np.eye(7,dtype='float32')[kind]],axis=-1)
    return t.tensor(x,dtype=t.float32),t.tensor(y,dtype=t.float32)
def routes(n,m,k,seed):
    # A balanced directed circulant graph under random node permutation.
    # K distinct neighbours per target. Self links possible. Send 16/K features per pair.
    # Every transmitted channel participates equally often.
    rng=np.random.default_rng(seed+8765)
    perm=rng.permutation(n)
    off=rng.permutation(n)[:k]
    fan=P//k
    ids=np.empty((n,P),dtype='int64')
    order=rng.permutation(m)
    for i in range(n):
        sources=perm[(i+off)%n]
        v=(np.repeat(sources,fan)*m+order[np.arange(P)%m])
        ids[perm[i]]=rng.permutation(v)
    assert all(len(set(row//m))==k and len(set(row))==P for row in ids)
    assert np.ptp(np.bincount(ids.ravel()))==0
    return t.from_numpy(ids.ravel())
class Model(nn.Module):
    def __init__(self,d,m,k,b,seed):
        super().__init__()
        self.n,self.d,self.m,self.b=H//d,d,m,b
        self.register_buffer('route',routes(self.n,m,k,seed))
        self.inp=nn.Linear(11,H)
        self.head=nn.Linear(H,13)
        self.rate=nn.Parameter(t.linspace(-1.6,0.5,H)[t.randperm(H)])
        # Each of the M groups combines D/M channels with one scalar per state.
        self.proj=nn.Parameter(t.ones(H)/math.sqrt(d//m))
        # Same underlying edge initialization across branch counts.
        raw=t.randn(self.n,P,d)
        self.W=nn.Parameter(raw.view(self.n*b,P//b,d)/math.sqrt(P/b))
    def forward(self,x):
        q=len(x); n,d,m,b=self.n,self.d,self.m,self.b
        h=x.new_zeros(q,H)
        rate=self.rate.sigmoid()
        for u in self.inp(x).unbind(1):
            msg=(h*self.proj).view(q,n*m,d//m).sum(-1) if d!=m else h*self.proj
            f=msg.index_select(1,self.route).view(q,n*b,P//b)
            z=t.bmm(f.transpose(0,1),self.W).tanh().transpose(0,1)
            if b!=1:
                z=z.view(q,n,b,d).sum(2)/math.sqrt(b)
            h=t.lerp(h,(u+z.reshape(q,H)).tanh(),rate)
        return self.head(h)
def measures(logits,y):
    a=((logits>0)==y.bool()).float()
    scores=[float(s.mean()) for s in a.split([4,4,1,4],dim=1)]
    return dict(zip(KEYS+['macro','command_exact','all_exact'],scores+[sum(scores)/4,float(a[:,9:].prod(1).mean()),float(a.prod(1).mean())]))
@t.no_grad()
def evaluate(net,data):
    x,y=data
    return measures(t.cat([net(q) for q in x.split(128)]),y)
def step(net,opt,x,y):
    opt.zero_grad(set_to_none=True)
    logits=net(x)
    loss=nn.functional.binary_cross_entropy_with_logits(logits,y,reduction='none')
    loss=(loss.sum()+3*loss[:,8].sum())/(16*len(x))
    loss.backward()
    nn.utils.clip_grad_norm_(net.parameters(),1.0)
    opt.step()
def train(job):
    cfg,seed,stage=job
    d,m,k,b=cfg
    name=f'D{d}_M{m}_K{k}_B{b}'
    p=OUT/f'{stage}_{name}_{seed}.json'
    if p.exists():return
    t.manual_seed(seed)
    net=Model(*cfg,seed)
    opt=t.optim.Adam(net.parameters(),lr=.009)
    x,y=dataset(STEPS*BATCH,10,seed+20000)
    val=dataset(2048,10,seed+30000)
    test=dataset(4096,10,seed+40000)
    long=dataset(4096,18,seed+50000)
    npar=sum(a.numel() for a in net.parameters())
    assert npar==2765
    row=dict(stage=stage,name=name,seed=seed,N=H//d,D=d,M=m,K=k,B=b,density=k/(H//d),parameters=npar,mac10=18752)
    elapsed=0
    for i,(xx,yy) in enumerate(zip(x.split(BATCH),y.split(BATCH)),1):
        start=time.perf_counter()
        step(net,opt,xx,yy)
        if i>10:elapsed+=time.perf_counter()-start
        if i in [100,250,450]:
            row.update({'v'+str(i)+'_'+key:v for key,v in evaluate(net,val).items()})
    row['parallel_ms']=elapsed*1000/(STEPS-10)
    if stage=='confirm':
        row.update({'test_'+key:v for key,v in evaluate(net,test).items()})
        row.update({'long_'+key:v for key,v in evaluate(net,long).items()})
    p.write_text(json.dumps(row))
    return name
def launch(cases,seeds,stage):
    OUT.mkdir(exist_ok=True)
    jobs=[(c,s,stage) for s in seeds for c in cases]
    np.random.default_rng(92).shuffle(jobs)
    jobs=[j for j in jobs if not (OUT/f'{stage}_D{j[0][0]}_M{j[0][1]}_K{j[0][2]}_B{j[0][3]}_{j[1]}.json').exists()]
    print('pending',len(jobs),flush=True)
    if not jobs:return
    with ProcessPoolExecutor(max_workers=6) as pool:
        for i,r in enumerate(pool.map(train,jobs),1):
            if i%10==0: print(i,round(time.perf_counter()-starttime,1),flush=True)
if __name__=='__main__':
    starttime=time.perf_counter()
    print(t.__version__,len(list(grid())),list(grid())[::3])
    if 'confirm' in sys.argv:
        launch([tuple(c) for c in json.loads(Path('selected.json').read_text())],range(501,509),'confirm')
    else:
        launch(list(grid()),range(101,104),'screen')

