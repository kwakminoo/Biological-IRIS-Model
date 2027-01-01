"""Transfer check on a different simulated two-register command stream.
All weights are initialized again. Same sizes, step count and optimizer.
"""
from experiment import *
import experiment as core
def registers(size,T,seed):
    rng=np.random.default_rng(seed+900000)
    val=rng.integers(0,2,(size,T,4),dtype='int32')
    # Random distractions of three types and 1-2 writes per register.
    kind=rng.integers(0,3,(size,T),dtype='int64')
    idx=np.arange(size)
    pos=np.argsort(rng.random((size,T-1)),axis=1)[:,:4]
    a,b=pos[:,0],pos[:,1]
    a2=np.where(rng.integers(2,size=size)==1,pos[:,2],a)
    b2=np.where(rng.integers(2,size=size)==1,pos[:,3],b)
    kind[idx,a]=kind[idx,a2]=3
    kind[idx,b]=kind[idx,b2]=4
    query=rng.integers(2,size=size)
    kind[:,-1]=5+query
    left,right=np.maximum(a,a2),np.maximum(b,b2)
    take=np.where(query==0,left,right)
    y=np.column_stack([val[idx,left],val[idx,right],left<right,val[idx,take]])
    x=np.concatenate([val*2-1,np.eye(7,dtype='float32')[kind]],axis=-1)
    return t.tensor(x,dtype=t.float32),t.tensor(y,dtype=t.float32)
core.dataset=registers
core.OUT=Path('commands')
core.KEYS=['last_A','last_B','order','select']

class Gated(core.Model):
    def forward(self,x):
        q=len(x); n,d,m,b=self.n,self.d,self.m,self.b
        h=x.new_zeros(q,H)

        for u in self.inp(x).unbind(1):
            msg=(h*self.proj).view(q,n*m,d//m).sum(-1) if d!=m else h*self.proj
            f=msg.index_select(1,self.route).view(q,n*b,P//b)
            z=t.bmm(f.transpose(0,1),self.W).tanh().transpose(0,1)
            if b!=1:
                z=z.view(q,n,b,d).sum(2)/math.sqrt(b)
            h=t.lerp(h,(u+z.reshape(q,H)).tanh(),(self.rate+u).sigmoid())

        return self.head(h)
core.Model=Gated
core.OUT=Path('gate')
if __name__=='__main__':
    core.starttime=time.perf_counter()
    core.launch([tuple(c) for c in json.loads(Path('selected.json').read_text())],range(501,509),'confirm')

