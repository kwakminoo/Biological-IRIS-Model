"""Profile selected designs in one process using 1 CPU thread. Data generation excluded."""
from experiment import *
import statistics as st,csv
def timed(fn,loops):
    start=time.perf_counter()
    for _ in range(loops):fn()
    return (time.perf_counter()-start)*1000/loops
def profile(cfg,seed):
    d,m,k,b=cfg
    t.manual_seed(seed)
    net=Model(*cfg,seed)
    opt=t.optim.Adam(net.parameters(),lr=.009)
    x,y=dataset(BATCH,10,seed+20)
    fn=lambda:step(net,opt,x,y)
    for _ in range(6):fn()
    learn=timed(fn,24)
    with t.inference_mode():
        xx=x[:1].contiguous()
        call=lambda:net(xx)
        for _ in range(6):call()
        infer=timed(call,80)
    # Count unique storage retained by autograd before backward, excluding input and params.
    ignored={p.untyped_storage().data_ptr() for p in [x,y,*net.parameters()]}
    saved={}
    def pack(a):
        buf=a.untyped_storage()
        if buf.data_ptr() not in ignored:saved[buf.data_ptr()]=buf.nbytes()
        return a
    with t.autograd.graph.saved_tensors_hooks(pack,lambda u:u):
        pred=net(x)
        loss=nn.functional.binary_cross_entropy_with_logits(pred,y,reduction='none')
        loss=(loss.sum()+3*loss[:,8].sum())/(16*len(x))
    loss.backward()
    return [f'D{d}_M{m}_K{k}_B{b}',seed,learn,infer,sum(saved.values())/1024]
if __name__=='__main__':
    configs=json.loads(Path('selected.json').read_text())
    tests=list(itertools.product(configs,range(700,705)))
    np.random.default_rng(67).shuffle(tests)
    with open('cpu.csv','w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['name','repeat','train_ms','infer_ms','saved_KiB'])
        for c,s in tests:w.writerow(profile(c,s))

