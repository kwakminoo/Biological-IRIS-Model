"""Run with python -B review.py in experiments/03-memory. Stdout CSV only.
Exploratory follow-up. Train length 10, two passes of the same 450 batches.
Labels: read is a 450-step frozen-base reader after 450 joint steps.
route is a fixed selector applied to the same predicted A/B as the base.
"""
from memory_check import Gated,registers,step,t,nn,BATCH,STEPS,train_read,probe
import csv,sys
t.set_num_threads(1)
class GRU(nn.Module):
    def __init__(self):
        super().__init__()
        self.g=nn.GRU(11,23,batch_first=True)
        self.h=nn.Linear(23,13)
    def forward(self,x):
        return self.h(self.g(x)[1][0])
def run():
    wr=csv.writer(sys.stdout,lineterminator='\n')
    wr.writerow(['seed','model','T','params','exact','external_route','both','flip_pair_diff','older'])
    for seed in range(901,909):
        x,y=registers(STEPS*BATCH,10,seed+20000)
        tests={T:registers(4096,T,seed+offset) for T,offset in [(10,40000),(18,50000),(64,60000)]}
        def score(name,net):
            for T,data in tests.items():
                m=probe(net,*data)
                wr.writerow([seed,name,T,sum(p.numel() for p in net.parameters())]+[m[k] for k in ['exact','external_route','both','flip_pair_diff','older']])
        for name in ['iris','gru']:
            t.manual_seed(seed)
            net=Gated(16,16,4,1,seed) if name=='iris' else GRU()
            opt=t.optim.Adam(net.parameters(),lr=.009)
            for epoch in [1,2]:
                for xx,yy in zip(x.split(BATCH),y.split(BATCH)):
                    step(net,opt,xx,yy)
                score(name+str(epoch*STEPS),net)
                if epoch==1:score(name+'Read',train_read(net,x,y))
        sys.stdout.flush()
if __name__=='__main__':run()
