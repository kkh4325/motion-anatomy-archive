# -*- coding: utf-8 -*-
"""Card 09: lifting an object from the floor, stoop and squat side by side. Writes card_lift/index.html from card_data_stoop.json, card_data_squat.json and lift/survey_ten.json.
Style and line chart come from card_sit/index.html.   usage: python3 lift/build_card_lift.py"""
import json,re,pathlib,numpy as np
HOME=pathlib.Path(__file__).resolve().parent.parent; SITE='https://kkh4325.github.io/motion-anatomy-archive/'; VIEWER=SITE+'lift/viewer/index.html'
A,B=[json.load(open(HOME/f'card_data_{k}.json')) for k in ('stoop','squat')]; SV=json.load(open(HOME/'lift/survey_ten.json')); Q=SV['summary']; KM={k:json.load(open(HOME/f'viewer_lift/{f}'))['meta']['km'] for k,f in (('stoop','motion.json'),('squat','motion_squat.json'))}
base=(HOME/'card_sit/index.html').read_text(encoding='utf-8'); css=re.search(r'<style>.*?</style>',base,re.S).group(0); js0=base[base.index('<script>\nconst D='):]; LC=js0[js0.index('function lineChart('):js0.index('function phaseAt(')]
old="${STS?'엉덩이 뗌 '+SO.toFixed(0):SIT?'의자 닿음 '+SO.toFixed(0):'TO '+st}%"; assert LC.count(old)==1; LC=LC.replace(old,"물건 뗌 ${SO.toFixed(0)}%")
css=css.replace('</style>','''td.num{white-space:nowrap}td:last-child>a{white-space:nowrap}
.duo{display:grid;grid-template-columns:1fr 1fr;gap:12px}.duo .chart{padding:10px}.duo svg{overflow:hidden}
.duo h3{margin:0 0 4px;font-size:15px}.duo .rd{display:grid;grid-template-columns:auto 1fr auto;gap:2px 8px;align-items:center;font-size:12.5px;margin-top:6px}
.duo .rd .bar{height:9px;border-radius:5px;background:var(--surface-2);overflow:hidden}.duo .rd .bar i{display:block;height:100%}
.duo .rd .q{display:contents}.duo svg{max-width:360px;margin:0 auto}.duo .rd b{font-variant-numeric:tabular-nums;text-align:right;min-width:58px}
.play{display:flex;gap:10px;align-items:center;margin:10px 0 4px;flex-wrap:wrap}.play input[type=range]{flex:1 1 200px;min-width:0}
.moments{display:flex;gap:6px;flex-wrap:wrap}
.lb{display:grid;gap:12px;font-size:13px}.lb .q{display:grid;grid-template-columns:150px 1fr 56px;gap:2px 12px;align-items:center}.lb .bar{height:12px}.lb .bar i{display:block;height:100%;border-radius:0 4px 4px 0;min-width:2px}.lb b{text-align:right;font-variant-numeric:tabular-nums}.lb .nt{grid-column:2/-1;font-size:12px}@media (max-width:640px){.lb .q{grid-template-columns:112px 1fr 46px;gap:2px 8px}}
.vs td:nth-child(2),.vs td:nth-child(3),.vs th:nth-child(2),.vs th:nth-child(3){text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
@media (max-width:640px){.duo{gap:8px}.duo .chart{padding:8px 7px}.duo .rd{display:block}.duo .rd .q{display:grid;grid-template-columns:1fr auto;margin-bottom:5px}.duo .rd .bar{grid-column:1/-1;order:3}
.vs th:nth-child(4){display:none}.vs tr{display:grid;grid-template-columns:1.25fr 1fr 1fr;border-bottom:1px solid var(--line)}.vs th,.vs td{border-bottom:0;padding:7px 8px}.vs td:nth-child(4){grid-column:1/-1;padding-top:0;color:var(--text-2)}}
</style>''')
a,b=A['peaks'],B['peaks']; la,lb=A['at_lumbar_peak'],B['at_lumbar_peak']; pct=lambda x,y: f'{(y/x-1)*100:+.0f}%'.replace('-','−'); fm=lambda v: f'{v:.0f}'.replace('-','−')
em=lambda D,n: (D['emg']['channels'][n]['peak']+D['emg']['left'][n]['peak'])/2*100; HA,HB=A['heavier_estimate'],B['heavier_estimate']; UW=A['upper_body_kg']; per10=lambda kg: kg*9.81*0.1
sq=lambda k: f'{k["squat_mean"]*100:.0f}%'; st=lambda k: f'{k["stoop_mean"]*100:.0f}%'; N=Q['lumbar_Nm_per_kg']; SA,SB=A['simulation'],B['simulation']; er=lambda D: max(D['trunk_so']['groups']['erector_lt'][s]['peak'] for s in 'rl')
row=lambda n,x,y,t: f'<tr><td><b>{n}</b></td><td>{x}</td><td>{y}</td><td>{t}</td></tr>\n'
vs=(row('허리 (펴는 모멘트)',f'{a["lumbar"]["peak"]:.0f} N·m',f'{b["lumbar"]["peak"]:.0f} N·m',f'쪼그려 앉으면 {abs(b["lumbar"]["peak"]/a["lumbar"]["peak"]-1)*100:.0f}% 작다. 없어지지는 않는다.')
 +row('엉덩이 (두 쪽 합)',f'{a["hip_both"]["peak"]:.0f} N·m',f'{b["hip_both"]["peak"]:.0f} N·m','두 방법 모두 엉덩이가 가장 많이 일하는 관절이다.')
 +row('무릎 (두 쪽 합)',f'뒤쪽 {abs(a["knee_flexor_side"]["peak"]):.0f} N·m',f'앞쪽 {b["knee_both"]["peak"]:.0f} N·m','크기는 비슷하지만 방향이 반대다. 숙이면 무릎 뒤쪽(햄스트링·종아리·인대)이, 앉으면 앞쪽(대퇴사두근)이 버틴다.')
 +row('발목 (두 쪽 합)',f'{a["ankle_both"]["peak"]:.0f} N·m',f'{b["ankle_both"]["peak"]:.0f} N·m','거의 같다.')
 +row('몸통 기울기',f'{a["trunk_inclination"]["peak"]:.0f}°',f'{b["trunk_inclination"]["peak"]:.0f}°','수직에서 앞으로 기운 각도. 90°면 바닥과 나란하다.')
 +row('허리 굽힘',f'{a["lumbar_flexion"]["peak"]:.0f}°',f'{b["lumbar_flexion"]["peak"]:.0f}°','골반과 몸통 사이 각도(모델의 허리 관절 하나).')
 +row('무릎 굽힘',f'{a["knee_flexion"]["peak"]:.0f}°',f'{b["knee_flexion"]["peak"]:.0f}°','두 쪽 평균.')
 +row('발목 배측굴곡',f'{a["ankle_dorsiflexion"]["peak"]:.0f}°',f'{b["ankle_dorsiflexion"]["peak"]:.0f}°','쪼그려 앉기는 발목이 많이 굽혀져야 가능하다.')
 +row('몸 전체 무게중심의 오르내림',f'{A["com_travel_m"]["body"]*100:.0f} cm',f'{B["com_travel_m"]["body"]*100:.0f} cm','앉아 들면 자기 몸을 두 배 가까이 더 들어 올린다. 반복 작업에서 먼저 지치기 쉽다.'))
eq=Q; NM={'VL':('외측광근 (허벅지 앞)','VL'),'RF':('대퇴직근 (허벅지 앞)','RF'),'TA':('전경골근 (정강이 앞)','TA'),'MH':('반건양근 (허벅지 뒤)','ST'),'GC-M':('안쪽 비복근 (종아리)','GASMED'),'GC-L':('바깥쪽 비복근 (종아리)','GASLAT')}
def erow(k):
    n,c=NM[k]; s=eq[f'emg_{k}']; big='앉아 들기' if s['squat_mean']>s['stoop_mean'] else '굽혀 들기'; cnt=s['n']-s['n_stoop_larger'] if big=='앉아 들기' else s['n_stoop_larger']
    return f'<tr><td><b>{n}</b></td><td class="num">{em(A,c):.0f}%</td><td class="num">{em(B,c):.0f}%</td><td class="num">{st(s)}</td><td class="num">{sq(s)}</td><td>{big}가 큼 · {s["n"]}명 중 {cnt}명{("" if (em(B,c)>em(A,c))==(big=="앉아 들기") else ". 이 사람은 반대")}</td></tr>\n'
erows=''.join(erow(k) for k in NM)
hrows=''.join(f'<tr><td class="num">{k} kg</td><td class="num">{HA[k]["lumbar_peak_Nm"]:.0f}</td><td class="num">{HB[k]["lumbar_peak_Nm"]:.0f}</td><td class="num">{HA[k]["lumbar_peak_Nm"]-HB[k]["lumbar_peak_Nm"]:.0f}</td><td class="num">{per10(int(k)):.0f}</td></tr>\n' for k in ('2','5','10','15','20'))
val=lambda D,n: ' / '.join(f'{"–" if v["r"] is None else format(v["r"],".2f").replace("-","−")}' for v in D['validation'] if v['channel']==n)
vrows=''.join(f'<tr><td>{t}</td>'+''.join(f'<td class="num">{val(D,c)}</td><td class="num">{max(v["so_peak"] for v in D["validation"] if v["channel"]==c)*100:.0f} · {em(D,c):.0f}</td>' for D in (A,B))+'</tr>\n' for t,c in NM.values())
GK={'trunk':'허리 근육 (모델 추정)','hipext':'대둔근 · 햄스트링','kneeext':'대퇴사두근','kneeflex':'햄스트링','pf':'종아리'}
kms=''.join(f'<tr><td><b>{x["ko"] if x["ko"]==y["ko"] else x["ko"]+" · "+y["ko"]}</b></td><td><a href="{VIEWER}#simple-km{x["id"]}">굽혀 들기 {x["pct"]:.0f}%</a><br><span class="muted">{GK[x["group"]]}</span></td><td><a href="{VIEWER}#liftsquat-simple-km{x["id"]}">앉아 들기 {y["pct"]:.0f}%</a><br><span class="muted">{GK[y["group"]]}</span></td></tr>\n' for x,y in zip(KM['stoop'],KM['squat']))
FIG={k:{'f':D['figure'],'d':D['source']['cycle']['duration_s'],'lo':D['liftoff_pct'],'L':D['moments_Nm']['lumbar_extension'],'H':D['moments_Nm']['hip_extension_both'],'K':D['moments_Nm']['knee_extension_both']} for k,D in (('stoop',A),('squat',B))}
CH={'mom':[('허리를 펴는 모멘트','lumbar_extension','물건을 떼고 바로 뒤에 두 방법 모두 가장 크다'),('엉덩이를 펴는 모멘트 (두 쪽 합)','hip_extension_both','굽혀 들 때 더 크다'),('무릎을 펴는 모멘트 (두 쪽 합)','knee_extension_both','0보다 아래면 무릎 뒤쪽이 버틴다는 뜻')]}
card={'phases':[{'abbr':'내려가기','start':0,'end':49.5},{'abbr':'들어 올리기','start':49.5,'end':100}],'mom':{k:[A['moments_Nm'][k],B['moments_Nm'][k]] for k in ('lumbar_extension','hip_extension_both','knee_extension_both')},'emg':{c:[[round((x+y)/2,3) for x,y in zip(D['emg']['channels'][c]['cycle'],D['emg']['left'][c]['cycle'])] for D in (A,B)] for c in ('VL','ST')},'split':{'stoop':[A['moments_Nm'][k] for k in ('lumbar_from_upper_body_weight','lumbar_from_object','lumbar_from_movement')],'squat':[B['moments_Nm'][k] for k in ('lumbar_from_upper_body_weight','lumbar_from_object','lumbar_from_movement')]}}
LI=json.load(open(HOME/'lift/trunk_emg_literature.json')); LMAX=20
lbars=''.join(f'<div class="q"><span>{x["how"]} · {x["kg"]} kg<br><span class="muted">{x["who"]} · {x["n"]}</span></span><span class="bar"><i style="width:{x["pct"]/LMAX*100:.1f}%;background:var(--s1)"></i></span><b>{x["pct"]:.1f}%</b><span class="muted nt">{x["note"]}</span></div>' for x in LI['lat_dorsi_studies'])
VQ=LI['vakos_quarters_pct_mvic']; v1=lambda x: f'{x:.0f}' if x>=9.95 else f'{x:.1f}'
vqrows=''.join(f'<tr><td><b>{v["ko"]}</b></td>'+''.join(f'<td class="num">{v1((p+q)/2)}%</td>' for p,q in zip(v['lordosis'],v['kyphosis']))+f'<td class="num">{v1(v["quiet"])}%</td></tr>\n' for v in VQ.values())
FR=LI['frost_iemg_no_device']; frrows=''.join(f'<tr><td><b>{n}</b></td><td class="num">{v1(x/100)}%</td><td class="num">{v1(y/100)}%</td><td>{t}</td></tr>\n' for (n,x,y),t in ((FR['lat_dorsi'],'굽혀 들 때 큰 편. 이 조건만으로는 뚜렷하지 않음'),(FR['erector_t9'],'뚜렷한 차이 없음'),(FR['erector_l4'],'뚜렷한 차이 없음'),(FR['rect_abd'],'둘 다 매우 작음'),(FR['ext_obl'],'둘 다 매우 작음'),(FR['glut_max'],'뚜렷한 차이 없음'),(FR['bifem'],'굽혀 들 때 뚜렷이 큼'),(FR['rect_fem'],'앉아 들 때 뚜렷이 큼')))
doi=lambda d: f'<a href="https://doi.org/{d}">{d}</a>'
html=f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>바닥의 물건 들어올리기 카드 · Motion EMG Archive</title>
<meta name="claude:search" content="바닥의 물건 들어올리기(lifting)를 허리 굽혀 들기(stoop)와 쪼그려 앉아 들기(squat)로 나란히 비교한 동작 해부학 카드 09. 한 사람의 측정 움직임·지면반력으로 계산한 허리·엉덩이·무릎 모멘트, 10명의 근전도 비교, 물건 무게와 거리의 영향, 3D 뷰어 링크.">
{css}
</head>
<body>
<div class="wrap">
<header>
 <div>
  <div class="kicker">Motion EMG Archive · Card 09</div>
  <h1>바닥의 물건 들어올리기 (Lifting)</h1>
  <p class="sub">같은 사람이 같은 물건을 <b>허리 굽혀 들기</b>와 <b>쪼그려 앉아 들기</b>로 든 두 동작을 나란히 놓고, 부담이 어느 관절로 가는지 봅니다. 어느 쪽이 옳은지 가리는 카드가 아닙니다.</p>
 </div>
 <div style="display:flex;gap:8px;flex-wrap:wrap"><a class="btn" href="{VIEWER}" style="text-decoration:none">3D 뷰어 열기</a><a class="btn" href="{SITE}sts/index.html" style="text-decoration:none">일어서기 카드</a><a class="btn" href="{SITE}sit/index.html" style="text-decoration:none">앉기 카드</a><button class="btn" id="themeBtn">다크/라이트</button></div>
</header>

<h2 style="margin-top:0">한눈에 보기</h2>
<div class="duo">
 <div class="chart"><h3>허리 굽혀 들기</h3><svg id="fig_stoop" viewBox="0 0 300 330" role="img" aria-label="허리 굽혀 들기 옆모습"></svg><div class="rd" id="rd_stoop"></div></div>
 <div class="chart"><h3>쪼그려 앉아 들기</h3><svg id="fig_squat" viewBox="0 0 300 330" role="img" aria-label="쪼그려 앉아 들기 옆모습"></svg><div class="rd" id="rd_squat"></div></div>
</div>
<div class="play"><button class="btn" id="pl" aria-label="재생 또는 정지">재생</button><input type="range" id="sl" min="0" max="100" step="0.5" value="54" aria-label="동작 진행"><span id="pv" class="muted" style="min-width:92px;font-size:13px"></span></div>
<div class="moments"><button class="chip" data-p="0">서 있기</button><button class="chip" data-p="25">내려가기</button><button class="chip" data-p="50">물건 떼기</button><button class="chip" data-p="54">허리 부담 최대 무렵</button><button class="chip" data-p="75">올라가기</button><button class="chip" data-p="96">가슴 높이</button></div>
<p class="muted" style="font-size:12.5px">선 그림은 측정한 움직임의 옆모습이다(오른쪽 팔다리). 주황 점은 허리 관절, 주황 가로선은 허리에서 상체 무게중심까지, 보라 가로선은 허리에서 물건까지의 앞뒤 거리다. 이 두 거리가 길수록 허리 부담이 커진다. 상자 모양은 그림이다.</p>

<h2>부담이 어디로 가나</h2>
<div class="tablewrap"><table class="vs">
<tr><th>가장 클 때의 값</th><th>굽혀 들기</th><th>앉아 들기</th><th>읽는 법</th></tr>
{vs}</table></div>
<div class="note"><b>핵심</b> · 앉아 들면 허리 부담은 {abs(b["lumbar"]["peak"]/a["lumbar"]["peak"]-1)*100:.0f}% 줄고, 그 대신 굽혀 들 때는 거의 쉬던 허벅지 앞 근육이 크게 일한다. 부담이 사라지는 것이 아니라 <b>허리·다리 뒤쪽에서 무릎 앞쪽으로 옮겨 간다</b>.</div>
<div class="grid3" id="mom"></div>

<h2>허리 부담은 무엇으로 이루어지나</h2>
<p style="font-size:14px">허리 부담이 가장 큰 순간을 셋으로 나누면 이렇다. 가벼운 물건을 들 때는 물건보다 <b>자기 상체의 무게</b>가 훨씬 크다. 이 사람의 상체(머리·팔 포함)는 {UW:.0f} kg으로 계산했다.</p>
<div class="tablewrap"><table class="vs">
<tr><th>허리 모멘트의 구성</th><th>굽혀 들기</th><th>앉아 들기</th><th>거리</th></tr>
{row('상체 무게',f'{la["upper_body_Nm"]:.0f} N·m',f'{lb["upper_body_Nm"]:.0f} N·m',f'허리에서 상체 무게중심까지 앞뒤로 {la["upper_body_arm_cm"]:.0f} cm · {lb["upper_body_arm_cm"]:.0f} cm')}{row('물건 (2 kg)',f'{la["object_Nm"]:.0f} N·m',f'{lb["object_Nm"]:.0f} N·m',f'허리에서 물건까지 {la["object_arm_cm"]:.0f} cm · {lb["object_arm_cm"]:.0f} cm. 앉아도 물건은 가까워지지 않았다.')}{row('움직임',f'{la["movement_Nm"]:.0f} N·m',f'{lb["movement_Nm"]:.0f} N·m','몸을 들어 올리기 시작할 때 드는 힘. 천천히 들면 줄어든다.')}</table></div>
<div class="grid2" id="split" style="margin-top:14px"></div>

<h2>물건이 무거워지면 <span class="tag">추정</span></h2>
<p style="font-size:14px">같은 움직임 그대로 물건만 무거워졌다고 가정하고 물건의 몫만 키운 계산이다. 실제로는 무거울수록 자세와 속도가 바뀌므로 참고용이다.</p>
<div class="tablewrap"><table>
<tr><th class="num">물건</th><th class="num">굽혀 들기 (N·m)</th><th class="num">앉아 들기 (N·m)</th><th class="num">두 방법의 차이</th><th class="num">물건을 10 cm 당겼을 때 줄어드는 양</th></tr>
{hrows}</table></div>
<div class="note"><b>거리가 중요한 이유</b> · 15 kg이면 물건을 몸 쪽으로 10 cm 당기는 것만으로 허리 모멘트가 약 {per10(15):.0f} N·m 줄어든다. 두 자세의 차이({HA["15"]["lumbar_peak_Nm"]-HB["15"]["lumbar_peak_Nm"]:.0f} N·m)와 비슷한 크기다. 두 다리 사이에 들어오지 않는 큰 상자에서는 넓게 서서 물건을 가까이 두는 방법이 허리 압박을 20% 넘게 줄였다는 실험도 있다(손잡이가 높을 때, Kingma 2010).</div>

<h2>근육: 직접 잰 신호 <span class="tag">표면 근전도</span></h2>
<p style="font-size:14px">양쪽 다리 6개 근육의 신호를 비교했다. 최대 수축 측정이 없는 자료라서 <b>각자가 72번 들고 내리는 동안 나온 최대</b>를 100%로 놓았다. 그래서 같은 근육을 두 방법끼리 비교할 수는 있지만, 다른 근육끼리 크기를 비교하면 안 된다.</p>
<div class="tablewrap"><table>
<tr><th>근육</th><th class="num">이 사람<br>굽혀</th><th class="num">이 사람<br>앉아</th><th class="num">평균<br>굽혀</th><th class="num">평균<br>앉아</th><th>여러 사람에서도 같은가</th></tr>
{erows}</table></div>
<p class="muted" style="font-size:12.5px">평균은 같은 자료의 9명이다. 나머지 1명(S03)은 모든 채널이 잡음이라 뺐다. 엉덩이와 허리 근육의 근전도는 이 자료에 없어, 아래에서 다른 연구의 값을 본다.</p>
<div class="grid2" id="emg"></div>

<h2>광배근·허리·배 근육 <span class="tag">다른 연구의 측정값</span></h2>
<p style="font-size:14px">이 카드의 자료는 몸통 근육을 재지 않았다. 그래서 몸통 근육까지 잰 다른 연구를 모았다. 모두 13~16 kg을 든 <b>다른 사람들의 평균</b>이고, 100%는 각자의 최대 수축이다.</p>
<div class="chart"><p class="t">들어올릴 때 광배근이 쓰는 힘</p><p class="d">최대 수축의 몇 %인가 · 동작 동안의 평균 · 막대 끝까지가 20%</p><div class="lb">{lbars}</div></div>
<p style="font-size:14px">광배근은 두 방법 모두에서 일한다. 다만 크기는 연구에 따라 약 2%에서 19%까지 크게 다르다. 6 kg 상자에 7~11 kg을 넣어 든 또 다른 실험에서는 7% 미만이었다(Meyers 2003). 최대 수축을 재는 법, 계산법, 참가자가 서로 달라서 어느 값이 맞는지 가릴 수 없다.</p>
<div class="tablewrap"><table>
<tr><th>앉아 들기 · 약 16 kg (Vakos 1994)</th><th class="num">처음 ¼</th><th class="num">둘째 ¼</th><th class="num">셋째 ¼</th><th class="num">끝 ¼</th><th class="num">가만히 설 때</th></tr>
{vqrows}</table></div>
<p style="font-size:14px">몸통 근육은 모두 <b>물건이 바닥에서 떨어진 직후에 가장 크고</b> 올라오면서 줄어든다. 광배근과 복사근은 절반쯤 올라오면 서 있을 때와 비슷해진다.</p>
<div class="tablewrap"><table>
<tr><th>같은 사람이 두 방법으로 · 15 kg (Frost 2009)</th><th class="num">굽혀 들기</th><th class="num">앉아 들기</th><th>차이</th></tr>
{frrows}</table></div>
<div class="note"><b>이 카드와 비교하면</b> · 허벅지 앞은 앉아 들 때, 허벅지 뒤는 굽혀 들 때 크다는 결과가 이 카드의 측정과 같다. 허리 근육은 다르다. 이 카드의 모델은 굽혀 들 때 최장근이 더 일한다고 계산했지만({er(A):.2f} 대 {er(B):.2f}), 실제로 잰 연구에서는 두 방법이 비슷했다.</div>
<p class="muted" style="font-size:12.5px">Vakos와 Frost의 값은 논문 그래프에서 읽었다. Vakos는 허리를 편 자세와 둥글린 자세의 평균이다(광배근은 두 자세가 같았고, 척추기립근은 처음에 편 자세가 더 컸다: 27% 대 21%). Frost는 빈손으로 내려가는 동안까지 합친 평균이라 드는 동안만 잰 값보다 작다.</p>

<h2>다른 사람도 그런가 <span class="tag">10명 확인</span></h2>
<p style="font-size:14px">3D로 만든 것은 한 사람이다. 우연이 아닌지 보려고 같은 자료의 10명 모두를 더 단순한 방법(두 발의 힘에서 거꾸로 계산)으로 확인했다.</p>
<ul style="font-size:14px">
 <li><b>허리 모멘트</b>(체중으로 나눈 값): 굽혀 들기 평균 {N["stoop_mean"]:.2f}, 앉아 들기 {N["squat_mean"]:.2f} N·m/kg. {N["n"]}명 중 {N["n_stoop_larger"]}명은 굽혀 들 때 더 컸고, {N["n"]-N["n_stoop_larger"]}명은 반대였다. 평균 차이는 {abs(N["squat_mean"]/N["stoop_mean"]-1)*100:.0f}%로, 이 카드의 사람({abs(b["lumbar"]["peak"]/a["lumbar"]["peak"]-1)*100:.0f}%)보다 작다.</li>
 <li><b>허벅지 앞</b>: {Q["emg_VL"]["n"]}명 모두 앉아 들 때 신호가 훨씬 컸다. <b>허벅지 뒤</b>는 {Q["emg_MH"]["n"]}명 모두 굽혀 들 때 더 컸다.</li>
 <li><b>정리하면</b> 무릎 앞쪽으로 일이 옮겨 가는 것은 누구에게나 뚜렷하고, 허리 부담이 줄어드는 폭은 작고 사람마다 다르다.</li>
</ul>
<p class="muted" style="font-size:12.5px">이 단순한 방법은 3D로 만든 사람에게서 굽혀 들기 {Q["check_S04"]["stoop"]["simple"]:.0f}, 앉아 들기 {Q["check_S04"]["squat"]["simple"]:.0f} N·m를 내어 전신 모델({Q["check_S04"]["stoop"]["model"]:.0f}, {Q["check_S04"]["squat"]["model"]:.0f})보다 7~10% 컸다. 방향은 같다.</p>

<h2>논문은 뭐라고 하나</h2>
<ul style="font-size:14px">
 <li><b>몸 안에 심은 센서로 잰 연구</b>(Bender 2024): 인공관절·척추 고정물에 센서를 넣은 환자들이 10 kg을 들었을 때, 굽혀 들기와 앉아 들기의 부하 <b>크기는 다르지 않았고</b> 엉덩이와 무릎에서 힘의 방향만 달랐다.</li>
 <li><b>여러 연구를 모은 논문</b>(van Dieën 1999): 디스크 압박은 두 방법이 비슷했다. 물건을 두 발 사이에서 들 수 있을 때만 앉아 들기의 허리 모멘트가 작았다. 앞뒤로 미는 힘과 허리가 꺾이는 힘은 앉아 들 때 작았다. 요통 예방을 위해 앉아 들기를 권할 근거는 부족하다고 결론지었다.</li>
 <li><b>허리를 둥글게 굽혀 드는 것이 요통의 위험 요인인가</b>(Saraceni 2020): 그렇다는 근거를 찾지 못했다. 다만 근거의 질은 낮았다.</li>
 <li><b>깊이 숙이면 허리 근육이 쉰다</b>(Shu 2007): 몸통을 깊이 굽힐수록 다열근의 신호가 줄었다. 인대와 근막이 대신 받치는 현상(굴곡-이완)으로 본다.</li>
</ul>

<h2>환자에게 설명할 때</h2>
<ul style="font-size:14px">
 <li><b>허리가 예민한 사람</b>: 앉아 들기가 조금 유리할 수 있지만, 물건을 몸 가까이 두는 것이 함께 가야 한다.</li>
 <li><b>무릎 앞이 아프거나 허벅지 힘이 약한 사람</b>: 앉아 들기는 무릎을 약 {b["knee_flexion"]["peak"]:.0f}° 굽힌 채 두 무릎 합쳐 {b["knee_both"]["peak"]:.0f} N·m를 내야 한다. 가벼운 물건을 굽혀 들면 이 부담은 거의 없다.</li>
 <li><b>발목이 뻣뻣한 사람</b>: 이 사람은 발목이 약 {b["ankle_dorsiflexion"]["peak"]:.0f}° 굽혀졌다. 그만큼 나오지 않으면 발뒤꿈치가 뜨거나 상체가 더 숙여진다.</li>
 <li><b>반복 작업</b>: 앉아 들면 몸 전체를 약 {B["com_travel_m"]["body"]*100:.0f} cm씩 오르내린다. 물건을 처음부터 허리 높이 가까이에 두면 오르내림 자체가 줄어든다.</li>
</ul>
<p class="muted" style="font-size:12.5px">위 네 줄은 이 카드의 숫자에서 끌어낸 설명이며, 치료 효과를 검증한 권고가 아니다.</p>

<h2>핵심 순간 <span class="tag">3D 뷰어 연동</span></h2>
<p class="sub">누르면 뷰어가 환자 설명 모드로 그 순간에서 멈춥니다. 뷰어 안에서도 조작판의 파란 버튼으로 두 방법을 바꿀 수 있습니다.</p>
<div class="tablewrap"><table><tr><th>순간</th><th>허리 굽혀 들기</th><th>쪼그려 앉아 들기</th></tr>
{kms}</table></div>

<h2>읽기 전에 알아 둘 점</h2>
<ul style="font-size:14px">
 <li><b>한 사람, 가벼운 물건, 한 번씩</b>: 25세 건강한 남성(키 173 cm, 체중 65 kg)이 2 kg을 든 기록이다. 규준치가 아니다.</li>
 <li><b>허리는 관절 하나로 단순화했다</b>: 둥글게 말린 허리와 척추 마디마다의 부담은 이 모델로 알 수 없다. 여기 나온 것은 허리 전체를 펴는 데 필요한 모멘트이며 디스크 압박력이 아니다.</li>
 <li><b>인대와 근막은 계산에 없다</b>: 깊이 숙인 자세에서 실제 허리 근육은 계산보다 덜 일할 수 있다.</li>
 <li><b>손에 걸린 힘은 재지 않았다</b>: 물건 무게(2 kg)와 손의 움직임으로 추정했다. 물건 모양과 크기는 자료에 없어 상자는 그림이다.</li>
 <li><b>허리 근육 색(뷰어)</b>: 모델의 허리 근육은 깊이 굽히면 지렛대가 실제보다 훨씬 짧아진다(평균 {A["back_arm"]["mean_arm_upright_cm"]:.1f} → {A["back_arm"]["mean_arm_model_min_cm"]:.1f} cm). MRI로 잰 변화(45°에서 약 10% 감소, Jorgensen 2003)로 바꿔 보정했다. 보정 뒤 최장근의 최대는 굽혀 들기 {er(A):.2f}, 앉아 들기 {er(B):.2f}다. 복횡근은 깊이 굽힐 때 힘의 방향이 뒤집혀 계산에서 뺐다.</li>
 <li><b>광배근 색(뷰어)</b>: 이 사람의 값이 아니라 문헌 평균이다. 앉아 들기는 Vakos 1994의 네 구간 값을 그대로 썼다. 굽혀 들기를 구간별로 잰 연구는 찾지 못해, 같은 값에 Frost 2009의 자세별 비율(약 1.6배)을 곱한 환산값이다. 최대의 2~7%라서 색이 어둡다. 2 kg이면 더 작을 수 있다. 빈손으로 내려가는 동안은 자료가 없어 회갈색이다.</li>
 <li><b>계산값과 근전도가 어긋나는 근육</b>: 대퇴직근과 전경골근은 계산을 믿지 말 것. 앉아 들 때 실제로는 켜졌는데 계산은 거의 0이고, 굽혀 들 때 전경골근은 반대로 계산만 컸다. 아래 표를 참고.</li>
</ul>
<details><summary style="cursor:pointer;color:var(--accent)">계산값과 근전도 비교 · 계산 방법</summary>
<div class="tablewrap" style="margin-top:8px"><table>
<tr><th>근육</th><th class="num">굽혀 들기 r (오/왼)</th><th class="num">최대 계산 · 측정 (%)</th><th class="num">앉아 들기 r (오/왼)</th><th class="num">최대 계산 · 측정 (%)</th></tr>
{vrows}</table></div>
<p class="muted" style="font-size:12.5px">r은 시간에 따른 모양의 일치도(1이면 같음), –는 신호가 너무 작아 계산하지 않음. 계산의 100%는 모델 근육의 최대이고 측정의 100%는 이 사람의 72번 동작 중 최대라서, 크기는 서로 직접 비교할 수 없다.</p>
<ul style="font-size:13px">
 <li>자료: MMH 데이터셋 참가자 S04의 L1 파일(마커 39개 120 Hz, 발마다 반력판 하나 1200 Hz, 근전도 12채널). 정지 자세 기록이 없어 동작 사이에 가만히 선 0.8초를 썼다.</li>
 <li>모델: Rajagopal 2016 + Lai 2017 근육 값, 이 사람의 크기로 조절. 두 동작에 똑같은 모델을 썼다. 무릎 중심은 움직임에서 직접 구했다. 마커 오차(RMS) 굽혀 {SA["ik_rms_cm"][0]:.1f} · 앉아 {SB["ik_rms_cm"][0]:.1f} cm.</li>
 <li>역동역학: 5 Hz로 거른 움직임과 측정한 발의 힘. 설명되지 않고 남은 힘은 RMS {max(D["residuals"][f"pelvis_t{k}_force"]["rms"] for k in "xyz" for D in (SA,SB)):.0f} N, 모멘트 {max(D["residuals"][f"pelvis_{k}_moment"]["rms"] for k in ("tilt","list","rotation") for D in (SA,SB)):.0f} N·m 이하다.</li>
 <li>근육: 정적 최적화(OpenSim 4.6)와 이식한 허리·배 근육 다발. 허리에서 근육이 만들지 못해 보탠 힘은 굽혀 들기 최대 {A["trunk_so"]["lumbar_reserve_Nm"]["lumbar_ext"]["max"]:.0f}, 앉아 들기 {B["trunk_so"]["lumbar_reserve_Nm"]["lumbar_ext"]["max"]:.0f} N·m로, 위의 지렛대 문제에서 온 것이라 보정에 포함했다.</li>
 <li>허리 모멘트는 두 발의 힘에서 계산한 전체 값이고, 구성은 상체 무게 × 거리, 물건 힘 × 거리, 나머지(움직임)로 나눴다.</li>
</ul></details>

<h2>출처</h2>
<ol class="ref">
 <li>Mohseni M, Hulleck AA, El Rich M, Arjmand N. MMH: a multimodal dataset … during load lifting and lowering. bioRxiv 2026. {doi('10.64898/2026.04.22.718747')} · CC BY 4.0 — 움직임·발의 힘·근전도(심사 전 논문)</li>
 <li>Bender A, et al. J Biomech 2024;163:111963. {doi('10.1016/j.jbiomech.2024.111963')}</li>
 <li>van Dieën JH, Hoozemans MJM, Toussaint HM. Stoop or squat: a review of biomechanical studies on lifting technique. Clin Biomech 1999;14:685–696. {doi('10.1016/s0268-0033(99)00031-5')}</li>
 <li>Saraceni N, et al. J Orthop Sports Phys Ther 2020. {doi('10.2519/jospt.2020.9218')}</li>
 <li>Kingma I, Faber GS, van Dieën JH. How to lift a box that is too large to fit between the knees. Ergonomics 2010;53:1228–1238. {doi('10.1080/00140139.2010.512983')}</li>
 <li>Shu Y, et al. J Appl Biomech 2007;23:275. {doi('10.1123/jab.23.4.275')}</li>
 <li>Jorgensen MJ, Marras WS, Gupta P, Waters TR. Spine J 2003;3:363–369. {doi('10.1016/s1529-9430(03)00140-2')}</li>
 <li>Meyers BM, Keir PJ. Trunk muscle response to lifting unbalanced loads with and without knowledge of centre of mass. Clin Biomech 2003;18:712–720. {doi('10.1016/s0268-0033(03)00121-9')}</li>
 <li>Vakos JP, Nitz AJ, Threlkeld AJ, Shapiro R, Horn T. Electromyographic activity of selected trunk and hip muscles during a squat lift. Spine 1994;19:687–695. {doi('10.1097/00007632-199403001-00008')}</li>
 <li>Frost DM, Abdoli-E M, Stevenson JM. PLAD (personal lift assistive device) stiffness affects the lumbar flexion/extension moment and the posterior chain EMG during symmetrical lifting tasks. J Electromyogr Kinesiol 2009;19:e403–e412. {doi('10.1016/j.jelekin.2008.12.002')} — 보조 장치를 쓰지 않은 조건만 씀</li>
 <li>Reimeir B, et al. Effects of back-support exoskeletons with different functional mechanisms on trunk muscle activity and kinematics. Wearable Technol 2023;4:e12. {doi('10.1017/wtc.2023.5')} — 장치를 쓰지 않은 조건만 씀</li>
 <li>Schwartz M, Desbrosses K, Theurel J, Mornieux G. Int J Environ Res Public Health 2023;20:6468. {doi('10.3390/ijerph20156468')} — 장치를 쓰지 않은 조건만 씀</li>
 <li>Rajagopal A, et al. IEEE Trans Biomed Eng 2016;63:2068–2079. {doi('10.1109/TBME.2016.2586891')} — 근골격 모델</li>
 <li>Lai AKM, Arnold AS, Wakeling JM. Ann Biomed Eng 2017;45:2762–2774. {doi('10.1007/s10439-017-1923-7')} — 근육 값</li>
 {re.sub(r"— .*?(?=</li>)","— 허리·배 근육 다발.",re.search(r"<li>Bruno AG.*?</li>",base,re.S).group(0)) if re.search(r"<li>Bruno AG",base) else ""}
 <li>BodyParts3D, The Database Center for Life Science (DBCLS). <a href="https://lifesciencedb.jp/bp3d/">lifesciencedb.jp/bp3d</a> · CC BY-SA 2.1 JP — 뷰어의 근육·뼈 모양</li>
</ol>
<p class="muted" style="font-size:12.5px">2~8번은 초록만 확인했다.</p>
<footer>교육용 자료다. 진단이나 작업 허용 무게를 정하는 데 쓰지 말 것.</footer>
</div>
<div class="tip" id="tip"></div>
<script>
const D={json.dumps(card,ensure_ascii=False,separators=(',',':'))};
const FIG={json.dumps(FIG,separators=(',',':'))};
const ONE=true,SO=49.7,st=50,STS=false,SIT=false,S=['var(--s2)','var(--s1)','var(--s3)','var(--s4)'],tip=document.getElementById('tip'),f2=v=>v==null?'–':(+v).toFixed(Math.abs(v)<3?2:0);
{LC}
function phaseAt(p){{return p<SO?'내려가기':'들어 올리기'}}
function card(id){{const d=document.createElement('div');d.className='chart';document.getElementById(id).appendChild(d);return d}}
for(const [t,k,d] of {json.dumps(CH['mom'],ensure_ascii=False)})lineChart(card('mom'),{{title:t,desc:d,unit:'N·m',series:[{{name:'굽혀',v:D.mom[k][0]}},{{name:'앉아',v:D.mom[k][1]}}]}});
for(const [k,t] of [['stoop','허리 굽혀 들기'],['squat','쪼그려 앉아 들기']])lineChart(card('split'),{{title:t+': 허리 모멘트의 구성',desc:'물건 무게는 2 kg',unit:'N·m',ymin:-50,ymax:150,series:[{{name:'상체',v:D.split[k][0]}},{{name:'물건',v:D.split[k][1]}},{{name:'움직임',v:D.split[k][2]}}]}});
for(const [k,t] of [['VL','외측광근 (허벅지 앞)'],['ST','반건양근 (허벅지 뒤)']])lineChart(card('emg'),{{title:t,desc:'근전도, 양쪽 평균 · 1 = 이 사람의 72번 동작 중 최대',unit:'',ymin:0,ymax:1,series:[{{name:'굽혀',v:D.emg[k][0]}},{{name:'앉아',v:D.emg[k][1]}}]}});
// side-by-side figures
const X=v=>95+v*150,Y=v=>312-v*158;const at=(a,p)=>{{const i=Math.min(99,Math.floor(p)),u=p-i,c=a[i],e=a[i+1];return Array.isArray(c)?c.map((v,k)=>v+(e[k]-v)*u):c+(e-c)*u}};
function draw(k,p){{const F=FIG[k],g=n=>at(F.f[n],p),P=n=>{{const v=g(n);return [X(v[0]),Y(v[1])]}},ln=(a,b,c,w)=>`<line x1="${{a[0]}}" y1="${{a[1]}}" x2="${{b[0]}}" y2="${{b[1]}}" stroke="${{c}}" stroke-width="${{w}}" stroke-linecap="round"/>`;
 const h=P('hip'),kn=P('knee_r'),an=P('ankle_r'),to=P('toe_r'),he=P('heel_r'),lu=P('lumbar'),nk=P('neck'),sh=P('shoulder'),el=P('elbow_r'),wr=P('wrist_r'),up=P('upcom'),ha=P('hand'),C='var(--text-2)';const dx=nk[0]-lu[0],dy=nk[1]-lu[1],L=Math.hypot(dx,dy)||1,hd=[nk[0]+dx/L*17,nk[1]+dy/L*17];
 const lifted=p>=F.lo,lo=at(F.f.hand,F.lo),hn=g('hand'),bx=lifted?[X(hn[0]+.02),Math.min(Y(.12),Y(.12+hn[1]-lo[1]))]:[X(lo[0]+.02),Y(.12)];
 let s=`<line x1="0" x2="300" y1="312" y2="312" stroke="var(--line)" stroke-width="2"/>`;
 s+=`<rect x="${{bx[0]-20}}" y="${{bx[1]-19}}" width="40" height="38" rx="3" fill="#c79a63" fill-opacity=".45" stroke="#a27a48"/>`;
 s+=ln(he,to,C,6)+ln(an,kn,C,8)+ln(kn,h,C,10)+ln(h,lu,C,12)+ln(lu,nk,C,13)+ln(sh,el,C,6)+ln(el,wr,C,5)+ln(wr,ha,C,4)+`<circle cx="${{hd[0]}}" cy="${{hd[1]}}" r="13" fill="${{C}}"/>`;
 s+=`<line x1="${{lu[0]}}" x2="${{up[0]}}" y1="${{up[1]}}" y2="${{up[1]}}" stroke="var(--s2)" stroke-width="3"/><line x1="${{lu[0]}}" x2="${{lu[0]}}" y1="${{Math.min(lu[1],up[1],ha[1])}}" y2="${{Math.max(lu[1],up[1],ha[1])}}" stroke="var(--s2)" stroke-dasharray="3 3"/><circle cx="${{up[0]}}" cy="${{up[1]}}" r="4" fill="var(--s2)"/><circle cx="${{lu[0]}}" cy="${{lu[1]}}" r="6" fill="var(--s2)" stroke="var(--surface)" stroke-width="2"/>`;
 if(lifted)s+=`<line x1="${{lu[0]}}" x2="${{ha[0]}}" y1="${{ha[1]}}" y2="${{ha[1]}}" stroke="#8a63d2" stroke-width="3"/>`;
 document.getElementById('fig_'+k).innerHTML=s;
 const R=[['허리',at(F.L,p),'var(--s2)'],['엉덩이',at(F.H,p),'var(--s1)'],['무릎 앞쪽',Math.max(0,at(F.K,p)),'var(--s3)'],['무릎 뒤쪽',Math.max(0,-at(F.K,p)),'var(--s4)']];
 document.getElementById('rd_'+k).innerHTML=R.map(([n,v,c])=>`<div class="q"><span>${{n}}</span><span class="bar"><i style="width:${{Math.max(0,Math.min(100,v/160*100))}}%;background:${{c}}"></i></span><b>${{Math.max(0,v).toFixed(0)}} N·m</b></div>`).join('');}}
let cur=54,run=false,last=null;const sl=document.getElementById('sl'),pl=document.getElementById('pl');
function show(p){{cur=p;sl.value=p;document.getElementById('pv').textContent=p.toFixed(0)+'% · '+phaseAt(p);draw('stoop',p);draw('squat',p);document.querySelectorAll('[data-p]').forEach(b=>b.classList.toggle('on',Math.abs(+b.dataset.p-p)<.3))}}
function setRun(v){{run=v;last=null;pl.textContent=v?'정지':'재생';if(v)requestAnimationFrame(tick)}}
function tick(t){{if(!run)return;if(last!=null){{let p=cur+(t-last)/1000/4.5*100*.6;if(p>100)p=0;show(p)}}last=t;requestAnimationFrame(tick)}}
sl.oninput=()=>{{setRun(false);show(+sl.value)}};pl.onclick=()=>setRun(!run);document.querySelectorAll('[data-p]').forEach(b=>b.onclick=()=>{{setRun(false);show(+b.dataset.p)}});show(54);
document.getElementById('themeBtn').onclick=()=>{{const r=document.documentElement,d=r.dataset.theme?r.dataset.theme==='dark':matchMedia('(prefers-color-scheme: dark)').matches;r.dataset.theme=d?'light':'dark'}};
</script>
</body>
</html>
'''
(HOME/'card_lift').mkdir(exist_ok=True); (HOME/'card_lift/index.html').write_text(html,encoding='utf-8'); print('card_lift/index.html',len(html))
