"""Run after screen. Choose by validation only, plus pre-specified matching controls."""
import pandas as pd, json
from pathlib import Path
def rows(stage):
    return pd.DataFrame([json.loads(p.read_text()) for p in sorted(Path('runs').glob(stage+'_*.json'))])
def get_stats():
    r=rows('screen')
    return r.groupby('name').mean(numeric_only=True).sort_values('v450_macro',ascending=False)
if __name__=='__main__':
    s=get_stats()
    print(s[['D','M','K','B','v100_macro','v450_recall','v450_xor','v450_order','v450_select','v450_macro','v450_command_exact','parallel_ms']].round(4).to_string())
    if len(rows('screen'))==189:
        selected=[(d,d,16//d,1) for d in [1,2,4,8]]+[(16,16,2,1)]
        # Same number of parameters, tokens, branch nonlinearities, edge MACs and
        # raw state slots on the full transmission curve. Constant K alternatives.
        selected.extend([(2,2,16,1),(4,4,16,1),(8,4,8,1),(8,4,8,4),(8,8,8,1),(16,16,4,1)])
        features=['D','M','K','B']
        selected.extend(map(tuple,s.groupby('D',sort=False).head(1)[features].astype(int).values.tolist()))
        selected.extend(map(tuple,s.head(3)[features].astype(int).values.tolist()))
        d,m,k,b=s.iloc[0][features].astype(int).tolist()
        selected.extend([(d,m,k,bb) for bb in [1,2,4]])
        selected=list(dict.fromkeys(selected))
        print(selected)
        Path('selected.json').write_text(json.dumps(selected))

