"""Check all run records and aggregate the scale and gating checks."""
from summary import *
from commands import registers
import torch as t
def interval(x):
    hw=x.sem()*student.ppf(.975,len(x)-1)
    return [x.mean(),x.mean()-hw,x.mean()+hw]
if __name__=='__main__':
    raw=[rows('screen'),load('confirm'),load('commands'),load('scale'),load('gate')]
    for df,count,s,h in zip(raw,[189,120,120,80,120],[3,8,8,8,8],[64,64,64,128,64]):
        assert len(df)==count and len(df.drop_duplicates(['name','seed']))==count
        assert (df.groupby('name').size()==s).all() and not df.isnull().any().any()
        assert (df.N*df.D==h).all() and (df.parameters==h*43+13).all() and (df.mac10==293*h).all()
        assert df.filter(regex='^(test|long|v100|v250|v450)_').apply(lambda c:c.between(0,1).all()).all()
    print('OK',sum(map(len,raw)))
    for df,title in zip(raw[3:],['scale','gate']):
        df.to_csv(title+'_runs.csv',index=False)
        dfs=df.groupby('name').mean(numeric_only=True)
        dfs.to_csv(title+'_means.csv')
    a,b,c,s,g=raw
    def baseline(seed,length):
        x,y=registers(4096,length,seed+(40000 if length==10 else 50000))
        idx=t.arange(len(y))
        op=x[:,:,4:].argmax(-1)
        use=t.where((op==3)|(op==4),t.arange(length),-1).max(1).values
        return float(((x[idx,use,:4]>0)==y[:,9:].bool()).all(1).float().mean())
    base=pd.DataFrame([dict(seed=i,short=baseline(i,10),long=baseline(i,18)) for i in range(501,509)])
    base.to_csv('baseline.csv',index=False)
    print(base.mean())
    contrasts=[]
    for name in sorted(c.name.unique()):
        z=[]
        for pref in ['test','long']:
            key=pref+'_command_exact'
            x,y=[v[v.name==name].set_index('seed')[key] for v in (c,g)]
            z += [100*x.mean(),100*y.mean()]+interval(100*(y-x))
        contrasts.append([name]+z)
    tab=pd.DataFrame(contrasts,columns=['name']+[p+v for p in ['short_','long_'] for v in ['fixed_pct','gate_pct','gain_pp','lo','hi']])
    tab.to_csv('gate_diff.csv',index=False)
    print(tab.round(2).to_string(index=False))
    for df in [b,s]:
        for metric in ['test_macro','long_macro']:
            piv=df.pivot(index='seed',columns='name',values=metric)
            for cand in ['D16_M16_K2_B1','D16_M16_K4_B1','D8_M8_K8_B1','D2_M2_K8_B1']:
                print(df.parameters.iloc[0],metric,cand,np.round(interval(100*(piv[cand]-piv.D1_M1_K16_B1)),2))
    print(pd.read_csv('cpu.csv').groupby('name').size().sum())

