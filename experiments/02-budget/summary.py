from select_cases import *
import numpy as np
from scipy.stats import t as student
def load(stage):
    path='runs' if stage=='confirm' else stage
    return pd.DataFrame([json.loads(p.read_text()) for p in sorted(Path(path).glob('confirm*.json'))])
if __name__=='__main__':
    r=rows('screen')
    a=load('confirm')
    z=load('commands')
    print(len(r),len(a),len(z))
    for raw,fn in [(r,'screen_runs'),(a,'confirm_runs'),(z,'commands_runs')]:
        if not raw.empty:raw.to_csv(fn+'.csv',index=False)
    get_stats().to_csv('screen_means.csv')
    q=a.groupby('name').mean(numeric_only=True).drop(columns=['seed','parallel_ms'])
    out=a.groupby('name').test_macro
    q['test_sd']=out.std()
    q['test_ci95']=out.std()*student.ppf(.975,out.count()-1)/np.sqrt(out.count())
    cols=['v100_macro','v250_macro','test_macro','test_sd','test_xor','test_order','test_recall','test_select','test_command_exact','long_macro','long_command_exact']
    if not z.empty:
        w=z.groupby('name').mean(numeric_only=True).filter(regex='^(test|long|v100|v250)_').add_prefix('reg_')
        q=q.join(w)
        cols+=['reg_test_command_exact','reg_long_command_exact']
    if Path('cpu.csv').exists():
        q=q.join(pd.read_csv('cpu.csv').groupby('name')[['train_ms','infer_ms','saved_KiB']].median())
        cols+=['train_ms','infer_ms','saved_KiB']
    q=q.sort_values('test_macro',ascending=False)
    q.to_csv('results.csv')
    print(q[cols].round(4).to_string())
    pairs=[
        ('D16_M16_K2_B1','D1_M1_K16_B1'),('D16_M16_K2_B1','D16_M16_K2_B2'),('D8_M8_K8_B1','D1_M1_K16_B1'),('D16_M16_K4_B1','D1_M1_K16_B1'),
        ('D4_M4_K4_B2','D4_M4_K4_B1'),('D4_M4_K4_B4','D4_M4_K4_B1'),
        ('D8_M8_K8_B1','D8_M4_K8_B1'),('D8_M8_K8_B1','D8_M8_K2_B1'),
        ('D16_M16_K4_B1','D8_M8_K8_B1'),('D4_M4_K16_B1','D4_M4_K4_B1'),
        ('D2_M2_K16_B1','D1_M1_K16_B1'),('D4_M4_K16_B1','D1_M1_K16_B1'),
        ('D8_M8_K8_B1','D4_M4_K16_B1'),('D16_M16_K2_B1','D16_M16_K4_B1')]
    ci=[]
    for task,raw in [('mix',a),('register',z)]:
        if raw.empty:continue
        for key in ['test_macro','test_command_exact','long_macro','long_command_exact','test_xor' if task=='mix' else 'test_select']:
            pivot=raw.pivot(index='seed',columns='name',values=key)
            for hi,lo in pairs:
                if not {hi,lo}<=set(pivot.columns):continue
                s=(pivot[hi]-pivot[lo]).dropna()*100
                if len(s)<2:continue
                hw=student.ppf(.975,len(s)-1)*s.sem()
                ci.append([task,key,hi,lo,len(s),s.mean(),s.mean()-hw,s.mean()+hw,int((s>0).sum())])
    pd.DataFrame(ci,columns=['task','metric','left','right','seeds','pp','lo95','hi95','wins']).to_csv('paired.csv',index=False)

