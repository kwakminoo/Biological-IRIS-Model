import pandas as pd
from pathlib import Path
from html import escape
a=pd.read_csv('results.csv').set_index('name')
s=pd.read_csv('scale_means.csv').set_index('name')
g=pd.read_csv('gate_diff.csv').set_index('name')
r=pd.read_csv('screen_means.csv').set_index('name')
def table(frame,fields,unit='%',mark=True):
    labels=['뉴런 N','내부 D','전달 M','이웃 K','밀도 %','분기 B']+[t[0] for t in fields]
    t='<div class="wrap"><table><thead><tr>'+''.join('<th><button>'+escape(x)+'</button></th>' for x in labels)+'</tr></thead><tbody>'
    for name,v in frame.iterrows():
        cls=' class="ref"' if name=='D16_M16_K2_B1' and mark else ''
        t+='<tr'+cls+'>'
        data=[str(int(v[k])) for k in ['N','D','M','K']]+[f'{v.density*100:g}',str(int(v.B))]
        for _,key,factor,digits in fields:
            data.append(f'{v[key]*factor:.{digits}f}')
        t+=''.join('<td>'+x+'</td>' for x in data)+'</tr>'
    return t+'</tbody></table></div>'
def pct(*xs):
    return [(label,key,100,2) for label,key in xs]
def paired(v1,v2):
    return f'{v1:.2f} / {v2:.2f}'
p=Path('IRIS_budget_results.html')
p.write_text("""<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>IRIS · 뉴런 설계 비교 실험</title>
<style>
*{box-sizing:border-box}body{margin:0;color:#142b38;background:#f5f7f9;font:16px/1.75 'Malgun Gothic',sans-serif;word-break:keep-all}main{margin:auto;max-width:1160px;padding:38px 24px 70px}
header{padding:32px 34px;background:#102c3c;color:white;border-radius:15px}header p{max-width:850px;color:#e0ecf1;margin-bottom:0}small{color:#8ee6d1;letter-spacing:2px;font-weight:700}h1{font-size:clamp(24px,4vw,38px);margin:10px 0;line-height:1.4}h2{margin:38px 0 8px;font-size:23px;line-height:1.45}p{margin:9px 0 15px}
.wrap{overflow:auto;max-height:580px;border:1px solid #d9e3eb;border-radius:10px}table{border-collapse:separate;border-spacing:0;background:white;font-size:14px;width:100%;white-space:nowrap;font-variant-numeric:tabular-nums}td,th{text-align:right;border-bottom:1px solid #e9edf1;padding:7px 10px}th{background:#dfebf1;position:sticky;top:0;color:#264657}button{font:inherit;color:inherit;border:0;padding:4px 0;background:transparent;cursor:pointer;font-weight:700}button:hover{text-decoration:underline}tr.ref{background:#d6f3eb;color:#075748;font-weight:700}tr:hover{background:#fff3ce}.note{font-size:14px;color:#465f70}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin-top:16px}section div{background:#fff;padding:18px;border-radius:10px;border:1px solid #dbe5e9}b{color:#086d62}section b{display:block;font-size:27px}details{margin-top:25px}summary{font-weight:bold;cursor:pointer}footer{border-top:1px solid #ccd9e0;padding-top:12px;margin-top:34px;color:#496275;font-size:14px}@media print{.wrap{max-height:none;overflow:visible}td,th{font-size:10px;padding:3px}tr{break-inside:avoid}}
</style><main>
<header><small>IRIS RESEARCH　/　2027.01.02</small><h1>같은 연산 예산에서 뉴런은 몇 개가 좋을까?</h1><p>작은 모델에서는 4개 뉴런에 16차원씩 배분한 구성이 빠르고 정확했다. 상태 용량을 두 배로 올리자 단순 뉴런과의 점수 차이는 0.06%p로 줄었다. 다음 실험에서는 16차원과 8차원을 함께 유지한다.</p></header>
<section><div>완료한 학습<b>629회</b>63개 구성 선별과 후속 실험</div><div>상태 64개 · 16차원 대 1차원<b>+2.04%p</b>혼합 과제 10단계</div><div>상태 128개 · 같은 비교<b>+0.06%p</b>시드에 따른 변동보다 작은 차이</div></section>
<h2>01　기억·조합·순서·선택을 함께 학습한 결과</h2>
<p>각 구성의 8회 평균이다. 10단계 입력으로 학습했고 18단계는 방해 정보를 더 넣은 별도 시험이다. 종합은 네 과제별 정확도의 산술평균이다. 완전 일치는 13비트를 한 번에 모두 맞힌 비율이다.</p>
<p class="note">열 제목을 누르면 정렬된다. 초록색은 16차원·이웃 2개·분기 1개인 기준 후보이다. 밀도는 이웃 수를 뉴런 수로 나눈 값이며 자기 연결도 허용했다. 정확도 단위는 %다.</p>
"""+table(a,pct(('기억','test_recall'),('조합','test_xor'),('순서','test_order'),('선택','test_select'),('종합 10','test_macro'),('종합 18','long_macro'),('완전 일치','test_all_exact')))+"""
<h2>02　학습 속도와 저장 메모리</h2>
<p>100·250은 해당 학습 단계에서의 검증 점수다. 시간은 CPU 단일 스레드에서 5번 프로파일링한 중앙값이다. 학습은 배치 48, 추론은 한 시퀀스 전체를 기준으로 측정했다. 저장량에는 역전파용 텐서만 포함한다.</p>
"""+table(a,pct(('100단계','v100_macro'),('250단계','v250_macro'))+[('학습 ms','train_ms',1,3),('추론 ms','infer_ms',1,3),('저장 KiB','saved_KiB',1,1)])+"""
<h2>03　상태를 128개로 늘린 실험</h2>
<p>뉴런 수를 두 배로 늘리고 10개 구성을 각각 8회 다시 학습했다. 각 뉴런이 받는 이웃 수 K를 유지했으므로 연결 밀도는 절반으로 낮아졌다. 두 예산 사이의 차이를 순수한 용량 효과로 해석할 수 없다.</p>
"""+table(s.sort_values('test_macro',ascending=False),pct(('종합 10','test_macro'),('종합 18','long_macro'),('조합','test_xor'),('완전 일치','test_all_exact')))+"""
<h2>04　요청한 저장소의 마지막 값 찾기</h2>
<p>두 저장소를 각각 한두 번 갱신한 뒤 지정된 쪽의 4비트를 모두 맞혀야 한다. 동일한 시드로 고정 갱신률과 입력에 따라 달라지는 갱신률을 비교했다. 입력형은 덧셈과 시그모이드 계산을 더 쓴다. 질문을 무시하고 가장 최근에 쓴 값을 반환하는 비교 기준은 10단계 52.85%, 18단계 53.03%였다.</p>
"""+table(a.join(g).sort_values('short_gate_pct',ascending=False),[(lab,k,1,2) for lab,k in [('고정 10','short_fixed_pct'),('입력형 10','short_gate_pct'),('차이 %p','short_gain_pp'),('고정 18','long_fixed_pct'),('입력형 18','long_gate_pct')]],mark=False)+"""
<details><summary>05　처음 선별한 63개 구성의 검증 점수 보기</summary>
<p>구성당 3개 시드로 측정했다. 후보를 고르는 데 사용한 점수이므로 최종 시험과 분리해 읽는다.</p>
"""+table(r,pct(('100단계','v100_macro'),('250단계','v250_macro'),('450단계','v450_macro')))+"""</details>
<h2>실험을 해석할 때</h2>
<p>각 그룹에서 N × D를 64 또는 128로 고정했다. 뉴런마다 이웃 K개에서 총 16개 값을 받는다. M은 각 뉴런이 송신 가능한 전체 채널 수다. 한 이웃에서 받는 채널은 16/K개다. B는 입력을 나누는 비선형 분기 수다. D와 N이 함께 변하므로 두 효과는 독립적으로 분리되지 않는다.</p>
<p>기본 그룹은 2,765개 파라미터와 18,752 주요 MAC, 확장 그룹은 5,517개 파라미터와 37,504 주요 MAC을 사용했다. 10단계 입력 기준이며 분기 활성화, 메모리 접근, 원소별 갱신 비용은 별도다. 선별 189회, 본시험 120회, 저장소 과제 120회, 확장 80회, 갱신 방식 비교 120회다. 8개 시드로 추정한 개별 비교의 신뢰구간은 다중비교를 보정하지 않았다.</p>
<footer>합성 순환신경망 실험 · Ryzen 7 9700X · PyTorch 2.14.0 CPU · 실제 FlyWire 연결, 한국어 및 앱 조작 성능은 미측정</footer>
</main><script>
document.querySelectorAll('table').forEach(table=>table.querySelectorAll('button').forEach((b,i)=>b.onclick=()=>{
 const body=table.tBodies[0],dir=b.dataset.dir==='down'?1:-1;
 table.querySelectorAll('button').forEach(v=>{v.dataset.dir='';v.textContent=v.textContent.replace(/[ ↑↓]+$/,'')});
 b.dataset.dir=dir===1?'up':'down';b.textContent+=dir===1?' ↑':' ↓';
 Array.from(body.rows).sort((x,y)=>dir*(Number(x.cells[i].textContent)-Number(y.cells[i].textContent))).forEach(row=>body.appendChild(row));
}));
</script></html>""",encoding="utf-8")

