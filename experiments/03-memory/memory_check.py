"""Run next to gate.py, experiment.py and gate_runs.csv from the IRIS budget pilot.
python -B memory_check.py
CPU, no network or saved checkpoints. Each output is a 4-bit exact-match rate.
"""
from gate import Gated, registers
from experiment import step, t, nn, BATCH, STEPS, np
import csv
import sys
t.set_num_threads(1)
class Slots(nn.Module):
    """Two 4-bit slots with learned independent write gates and learned binary read gate.
    Fixed payload layout. Last-write order uses the same gates. No step labels.
    """
    def __init__(self):
        super().__init__()
        self.write=nn.Linear(11,2)
        self.read=nn.Linear(11,1)
    def forward(self,x):
        w=self.write(x).sigmoid()
        a=x.new_zeros((len(x),2,4))
        order=x.new_zeros((len(x),1))
        for u,r in zip(w.unbind(1),x.unbind(1)):
            a=t.lerp(a,r[:,None,:4],u[:,:,None])
            order=(1-u.sum(1,keepdim=True))*order+u[:,1:2]-u[:,0:1]
        sel=t.lerp(a[:,0],a[:,1],self.read(x[:,-1]).sigmoid())
        return 6*t.cat([a.flatten(1),order,sel],1)
class Reader(nn.Module):
    """Fits a read gate on the training split only. Original model outputs frozen."""
    def __init__(self,model):
        super().__init__()
        self.base=model
        self.read=nn.Linear(11,1)
    def forward(self,x):
        with t.no_grad():old=self.base(x)
        r=self.read(x[:,-1]).sigmoid()
        return t.cat([old[:,:9],t.lerp(old[:,:4],old[:,4:8],r)],1)
def train_read(model,x,y):
    reader=Reader(model)
    opt=t.optim.Adam(reader.read.parameters(),lr=.009)
    for xx,yy in zip(x.split(BATCH),y.split(BATCH)):
        opt.zero_grad(set_to_none=True)
        loss=nn.functional.binary_cross_entropy_with_logits(reader(xx)[:,9:],yy[:,9:])
        loss.backward()
        opt.step()
    return reader
def exact(a,b):
    return (a==b).all(1)
def avg(x):return x.float().mean().item()
@t.no_grad()
def probe(net,x,y):
    def predict(x):return t.cat([net(q) for q in x.split(128)],0)>0
    p=predict(x)
    flip=x.clone()
    flip[:,-1,9:11]=flip[:,-1,9:11].flip(1)
    opp=predict(flip)
    y=y.bool()
    A,B=y[:,:4],y[:,4:8]
    q=x[:,-1,10:11].bool()
    target=y[:,9:]
    assert t.equal(target,t.where(q,B,A))
    other=t.where(q,A,B)
    diff=~exact(A,B)
    newest=(q.flatten()==y[:,8])
    ok=exact(p[:,9:],target)
    both=exact(p[:,:8],y[:,:8])
    switched=exact(opp[:,9:],other)
    route=exact(t.where(q,p[:,4:8],p[:,:4]),target)
    return dict(exact=avg(ok),newest=avg(ok[newest]),older=avg(ok[~newest]),
         A=avg(exact(p[:,:4],A)),B=avg(exact(p[:,4:8],B)),both=avg(both),
         external_route=avg(route), read_when_both=avg(ok[both]),
         flip_pair_diff=avg((ok&switched)[diff]),unchanged_diff=avg(exact(p[:,9:],opp[:,9:])[diff]))
if __name__=='__main__':
    with open('gate_runs.csv') as f:
        old={int(row['seed']):row for row in csv.DictReader(f) if row['name']=='D16_M16_K4_B1'}
    results=[]
    for seed in range(501,509):
        for typ in ['gated','slots']:
            t.manual_seed(seed)
            net=Gated(16,16,4,1,seed) if typ=='gated' else Slots()
            opt=t.optim.Adam(net.parameters(),lr=.009)
            x,y=registers(STEPS*BATCH,10,seed+20000)
            for xx,yy in zip(x.split(BATCH),y.split(BATCH)):step(net,opt,xx,yy)
            for length,s,field in [(10,40000,'test_command_exact'),(18,50000,'long_command_exact')]:
                r=probe(net,*registers(4096,length,seed+s))
                if typ=='gated':assert abs(float(old[seed][field])-r['exact'])<1e-7
                results.append(dict(kind=typ,seed=seed,length=length,**r))
            if typ=='gated':
                reader=train_read(net,x,y)
                for length,s in [(10,40000),(18,50000)]:
                    r=probe(reader,*registers(4096,length,seed+s))
                    results.append(dict(kind='read_only',seed=seed,length=length,**r))
    with open('memory_check.csv','w',newline='') as out:
        w=csv.DictWriter(out,fieldnames=list(results[0]))
        w.writeheader();w.writerows(results)
    print('reproduced original exact scores for both lengths on all 8 seeds')
    for typ in ['gated','read_only','slots']:
        for ln in [10,18]:
            z=[row for row in results if row['length']==ln and row['kind']==typ]
            print(typ,ln,{k:round(np.mean([row[k] for row in z])*100,3) for k in r})
            print('range', [round(row['exact']*100,2) for row in z])

