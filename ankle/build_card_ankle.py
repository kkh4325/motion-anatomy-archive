# -*- coding: utf-8 -*-
"""Card 12: lateral ankle sprain, the moment the ankle turns in (one accidental sprain in a laboratory against two uninjured trials of the same person, plus literature).
Writes card_ankle/index.html from ankle/kristianslund_curves.json and ankle/cases.json. Style comes from card_sit/index.html.   usage: python3 ankle/build_card_ankle.py"""
import json,re,pathlib
HOME=pathlib.Path(__file__).resolve().parent.parent; SITE='https://kkh4325.github.io/motion-anatomy-archive/'
K=json.load(open(HOME/'ankle/kristianslund_curves.json')); CASES=json.load(open(HOME/'ankle/cases.json'))['cases']; PL=json.load(open(HOME/'card_data_stairs2.json'))['emg']['channels']['PL']['cycle_emg']
n=K['t_ms'].index(240)+1; T=K['t_ms'][:n]; C={k:{s:K[k][s][:n] for s in('sprain','control')} for k in('inversion','internal_rotation','inversion_moment','vertical_force')}
base=(HOME/'card_sit/index.html').read_text(encoding='utf-8'); css=re.search(r'<style>.*?</style>',base,re.S).group(0)
css=css.replace('</style>','''.duo{display:grid;grid-template-columns:1fr 1fr;gap:12px}.duo .chart{padding:10px;min-width:0}.duo svg{max-width:340px;margin:0 auto;display:block;width:100%}.duo h3{margin:0 0 4px;font-size:15px}
.rd{display:grid;grid-template-columns:auto 1fr auto;gap:5px 10px;align-items:center;font-size:13px;margin:10px 0 0}.rd .bar{height:9px;border-radius:0 4px 4px 0;background:var(--surface-2);overflow:hidden}.rd .bar i{display:block;height:100%;border-radius:0 4px 4px 0}.rd b{font-variant-numeric:tabular-nums;text-align:right;min-width:72px;white-space:nowrap}
.play{display:flex;gap:10px;align-items:center;margin:10px 0 4px;flex-wrap:wrap}.play input[type=range]{flex:1 1 200px;min-width:0}.moments{display:flex;gap:6px;flex-wrap:wrap}
.chart svg text{font-variant-numeric:tabular-nums}td.num{white-space:nowrap}.g2{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:12px}.g2 .chart{min-width:0}@media (min-width:700px){.g2{grid-template-columns:1fr 1fr}}
.hr{display:grid;grid-template-columns:270px 1fr 96px;gap:8px 10px;align-items:center;font-size:13px;margin:9px 0}.hr .bar{order:1}.hr b{order:2;text-align:right}.hb .bar{height:14px;background:none}.hb .bar i{display:block;height:100%;border-radius:0 4px 4px 0}.hb b{font-variant-numeric:tabular-nums;white-space:nowrap}
body{word-break:keep-all;overflow-wrap:break-word}.tablewrap td:first-child{min-width:104px}
@media (max-width:640px){.duo{grid-template-columns:1fr;gap:8px}.duo svg{max-width:250px}.hr{grid-template-columns:1fr auto;gap:3px 10px}.hr .bar{grid-column:1/-1;order:3}}
</style>''')
doi=lambda d:f'<a href="https://doi.org/{d}">{d}</a>'
RUN=SITE+'run/index.html'; ST2=SITE+'stairs2/index.html'; ST2V=SITE+'stairs2/viewer/index.html'; HAM=SITE+'hamstring/index.html'; ELB=SITE+'elbow/index.html'
def bars(rows,mx): return ''.join(f'<div class="hr"><span>{a}<br><span class="muted">{s}</span></span><b>{t}</b><span class="bar"><i style="width:{v/mx*100:.1f}%;background:var(--{c})"></i></span></div>' for a,s,v,t,c in rows)
clock=bars([('바깥쪽 종아리 근육의 근전도가 켜짐','서 있거나 걷다가 발판이 기울 때, Konradsen 1997',54,'54 ms','s1'),('발판이 30° 기울어짐','같은 실험',80,'약 80 ms','s2'),('실제 부상에서 꺾는 힘이 가장 큼','이 카드의 시행',138,'138 ms','s2'),('발목이 바깥으로 되돌아가기 시작','같은 발판 실험',176,'176 ms','s1'),('실제 부상에서 꺾임이 가장 큼','이 카드의 시행, 그림에서 읽음',190,'약 190 ms','s2')],210)
force=bars([('삐끗한 시행에서 발목에 걸린 꺾는 힘','한 사람, Kristianslund 2011',79,'79 N·m','s2'),('젊은 남자가 근육으로 버틴 최대','20명, 발목 15° 꺾인 자세, Ashton-Miller 1996',50,'50 ± 8 N·m','s1'),('젊은 여자가 근육으로 버틴 최대','20명, 중립 자세, Ottaviani 2001',24.1,'24 ± 8 N·m','s1'),('시신의 발목이 손상된 값','8개, 천천히 꺾음, Parenteau 1998',34.1,'34 ± 15 N·m','s1')],90)
m=lambda v:str(v).replace('-','−'); ap=lambda c,k:('약 ' if k in c.get('approx',[]) else '')
ctab=''.join(f'<tr><td><b>{c["n"]}</b></td><td class="num">{ap(c,"inv")}{c["inv"]}°</td><td class="num">{ap(c,"t")}{c["t"]} ms</td><td class="num">{ap(c,"pf")}{m(c["pf"])}°</td><td class="num">{ap(c,"ir")}{c["ir"]}°</td><td class="num">{c["vel"]:,}</td></tr>' for c in CASES)
fast=sum(c['t']<=200 for c in CASES)
body=f'''</head>
<body>
<div class="wrap">
<header>
 <div>
  <div class="kicker">Motion EMG Archive · Card 12 · 위험이 커지는 순간</div>
  <h1>발목을 삐끗하는 0.2초</h1>
  <p class="sub">방향을 바꾸다 발목을 접질린 한 번과, 같은 사람이 문제없이 디딘 두 번을 겹쳐 보고 <b>어디서부터 갈라지는지</b> 봅니다. 다치는 장면을 재현한 카드가 아닙니다.</p>
 </div>
 <div style="display:flex;gap:8px;flex-wrap:wrap"><a class="btn" href="{ST2V}#simple-kmland" style="text-decoration:none">3D로 보기 (계단에서 발 닿기)</a><a class="btn" href="{ST2}" style="text-decoration:none">계단 내려가기 카드</a><a class="btn" href="{RUN}" style="text-decoration:none">달리기 카드</a><button class="btn" id="themeBtn">다크/라이트</button></div>
</header>

<h2 style="margin-top:0">한눈에 보기</h2>
<div class="duo">
 <div class="chart"><h3>뒤에서 <span class="muted" style="font-weight:400;font-size:12px">오른발, 안쪽 꺾임</span></h3><svg id="figB" viewBox="0 0 300 222" role="img" aria-label="뒤에서 본 오른발이 안쪽으로 꺾이는 모식도"></svg></div>
 <div class="chart"><h3>위에서 <span class="muted" style="font-weight:400;font-size:12px">오른발, 안쪽 돌아감</span></h3><svg id="figT" viewBox="0 0 300 222" role="img" aria-label="위에서 본 오른발이 안쪽으로 돌아가는 모식도"></svg></div>
</div>
<div class="legend"><span><i style="background:var(--s2)"></i>삐끗한 시행</span><span><i style="background:var(--s1)"></i>문제없던 두 시행의 평균(점선 발)</span></div>
<div class="play"><button class="btn" id="pl" aria-label="재생 또는 정지">재생</button><input type="range" id="sl" min="-50" max="240" step="1" value="138" aria-label="발이 닿은 뒤의 시각"><span id="pv" class="muted" style="min-width:210px;font-size:13px"></span></div>
<div class="moments"><button class="chip" data-p="0">발 닿기</button><button class="chip" data-p="45">첫 번째 꺾임</button><button class="chip" data-p="78">잠깐 돌아옴</button><button class="chip" data-p="138">꺾는 힘이 가장 큼</button><button class="chip" data-p="190">꺾임이 가장 큼</button></div>
<div class="rd" id="rd"></div>
<div class="g2" style="margin-top:12px" id="ch0"></div>
<p class="muted" style="font-size:12.5px">그림은 정강이를 고정해 두고 발이 얼마나 돌았는지만 보여 주는 모식도이며, 실제 뼈 모양이나 부상 장면이 아니다. 곡선은 Kristianslund 2011의 그림 1을 숫자로 읽은 어림값이다. 재생은 실제의 약 20분의 1 속도다.</p>

<div class="note"><b>핵심</b> · 발이 닿고 0.05초 안에 이미 갈라졌다. 삐끗한 시행은 안쪽으로 16°, 문제없던 두 시행은 5°와 6°였다. 잠깐 돌아오는 듯하다가 80 ms부터 다시 꺾여 138 ms에 꺾는 힘이 79 N·m로 가장 컸다. <b>발목이 돌아가는 것을 느끼고 힘을 주기에는 너무 짧은 시간</b>이다. 그래서 발이 닿기 전의 준비가 중요하다는 설명이 나온다.</div>

<h2>무슨 일이 있었나</h2>
<p style="font-size:14px">엘리트 여자 핸드볼 선수(22세)가 실험실에서 방향 바꾸기를 반복하다가 <b>우연히</b> 오른 발목을 접질렸다. 바깥쪽 인대 손상은 정형외과 의사가 확인했다. 속도(초속 4.6 m)와 방향을 바꾼 각도(38°)는 앞선 두 번(4.5와 4.4 m, 39°와 41°)과 거의 같았다.</p>
<div class="tablewrap"><table class="vs">
<tr><th>발이 닿은 뒤</th><th>삐끗한 시행</th><th>문제없던 두 시행</th></tr>
<tr><td><b>0~50 ms</b></td><td>안쪽 꺾임 16°, 안쪽 돌아감 8°. 발바닥이 누르는 중심이 바깥으로 약 2 cm 더 치우침</td><td>안쪽 꺾임 6°와 5°, 안쪽 돌아감 4°와 −1°</td></tr>
<tr><td><b>50~80 ms</b></td><td>잠깐 되돌아옴</td><td>안쪽 꺾임이 줄어 거의 0°</td></tr>
<tr><td><b>80~170 ms</b></td><td>누르는 중심이 바깥으로 8.4 cm까지 이동. 138 ms에 안쪽 꺾임 23°, 안쪽 돌아감 46°, 꺾는 힘 79 N·m</td><td>누르는 중심의 이동 3.3과 3.0 cm. 꺾는 힘은 대부분 반대 방향(바깥쪽)</td></tr>
<tr><td><b>꺾이는 속도의 최대</b></td><td class="num" style="text-align:left">초당 559°</td><td class="num" style="text-align:left">초당 166°와 221°</td></tr>
</table></div>
<p style="font-size:14px">선수는 80 ms쯤부터 발에서 <b>체중을 빼려 했다</b>. 바닥을 누르는 힘과 무릎에 걸린 힘이 함께 줄었다. 그래도 꺾임은 계속 커졌다. 저자들은 인대가 다친 때를 130~180 ms로 본다.</p>

<h2>근육이 따라올 시간이 있었나</h2>
<div class="chart"><p class="t">꺾임과 근육 반응의 시간</p><p class="d">ms · 주황은 꺾이는 쪽, 파랑은 근육 쪽 · 발판 실험은 발목이 돌기 시작한 때부터, 실제 부상은 발이 닿은 때부터 잰 시간이라 시작점이 다르다</p><div class="hb" style="margin-top:8px">{clock}</div></div>
<ul style="font-size:14px">
 <li><b>켜지는 것과 버티는 것은 다르다</b>: 근전도는 54 ms에 켜졌지만 발목이 실제로 바깥으로 되돌아가기 시작한 것은 176 ms였다. 저자들은 뒤꿈치가 닿을 때 갑자기 꺾이면 반사만으로 막기에 너무 늦다고 봤다(건강한 10명, Konradsen 1997).</li>
 <li><b>다른 의견</b>: 실제로 접질린 다른 한 명은 근육까지 잰 기록이 있다. 바깥쪽 종아리 근육이 40~45 ms에 켜져 74 ms에 최고가 됐고, 앞선 16번보다 훨씬 셌다. 저자들은 이 반사가 꺾임을 다루는 데 중요한 몫을 했을 것으로 본다(Gehring 2013). 반사가 쓸모없다는 뜻은 아니다. 다만 그때도 발목은 다쳤다.</li>
 <li><b>미리 준비하면 달라진다</b>: 발판이 기울 것을 알고 걸을 때는 발이 닿기 전부터 근육을 다르게 써서 발목을 조금 바깥으로 돌려 놓았다. 가장 큰 꺾임이 7% 줄었다. 보조기를 차면 14% 줄었다(건강한 남자 17명, Gehring 2014).</li>
 <li><b>이 아카이브의 측정</b>: 계단을 내려오는 한 사람의 장비골근은 발이 닿는 순간 그 시행 최대의 {PL[0]*100:.0f}%였고, 닿은 직후(주기 8%)에 {PL[8]*100:.0f}%로 올랐다. 평소 동작에서는 미리 세게 켜 두지 않을 수 있다는 한 사람의 예다.</li>
</ul>

<h2>얼마나 큰 힘인가</h2>
<div class="chart"><p class="t">발목을 안쪽으로 꺾는 힘과 버티는 힘</p><p class="d">N·m · 주황은 삐끗한 시행의 계산값, 파랑은 다른 연구의 측정값</p><div class="hb" style="margin-top:8px">{force}</div></div>
<ul style="font-size:14px">
 <li><b>근육의 힘만으로는 버티기 어려운 크기다</b>: 79 N·m는 건강한 젊은 사람이 바깥쪽 근육을 다 써서 버틴 값보다 크다. 게다가 그 최대치는 천천히 힘을 준 값이라, 0.1초 안에 낼 수 있는 힘은 더 작다.</li>
 <li><b>그래도 근육의 몫이 가장 크다</b>: 발목이 15° 꺾인 자세에서 다 켠 바깥쪽 근육은 목이 조금 높은 신발의 6배까지, 테이프나 보조기의 3배 넘게 버텼다(계산값, Ashton-Miller 1996). 발이 닿을 때 이미 켜져 있을 때의 이야기다.</li>
</ul>
<p class="muted" style="font-size:12.5px">시신의 발목은 고령이 많고 천천히 꺾었다. 살아 있는 젊은 인대는 더 강할 수 있고, 79 N·m는 근육과 인대가 함께 맡은 합계다. 네 숫자를 그대로 견주면 안 된다.</p>

<h2>발끝이 아래로 내려간 채 다친다는 말</h2>
<p style="font-size:14px">흔히 발끝이 아래로 내려간 채(저측굴곡) 안쪽으로 꺾인다고 배운다. 자세히 잰 아홉 번의 부상에서는 <b>꺾임이 가장 클 때 저측굴곡은 없었고 안쪽 돌아감이 있었다</b>(Fong 2012). 이 카드의 시행도 그 순간 발목은 오히려 위로 젖혀져 있었다.</p>
<div class="tablewrap"><table>
<tr><th>실제 부상</th><th class="num">안쪽 꺾임 최대</th><th class="num">그때까지</th><th class="num">저측굴곡 최대</th><th class="num">안쪽 돌아감 최대</th><th class="num">꺾이는 속도 (°/초)</th></tr>
{ctab}</table></div>
<p class="muted" style="font-size:12.5px">Fong 2012의 표 2. 저측굴곡 최대는 꺾임이 최대일 때가 아니라 발이 닿은 뒤 0.5초 안의 최대값이다. 음수는 발끝이 내내 위로 들려 있었다는 뜻. 중계 영상은 뼈대 모형을 화면에 맞춰 읽은 값이라 오차가 크다. 1초에 25~50장뿐인 영상에서 80 ms는 두세 장면이다.</p>
<ul style="font-size:14px">
 <li><b>{len(CASES)}번 가운데 {fast}번은 0.2초 안에</b> 꺾임이 최대가 됐다. 사례 24개를 모은 연구에서는 최대 꺾임이 평균 67.5°, 속도가 평균 초당 974°였다(Lysdal 2022).</li>
 <li><b>배구 부상 24건, 축구 부상도 비슷하다</b>: 배구는 저측굴곡이 크지 않은 채 빠르게 꺾였다(Skazalski 2018). 축구의 안쪽 꺾임 부상 12건은 꺾임이 12.5°에서 70°로 커지는 동안 저측굴곡은 7.5°에서 10°로 거의 그대로였다(Buckthorpe 2025).</li>
 <li><b>그래도 저측굴곡이 무관하다는 뜻은 아니다</b>: 시신 실험에서 앞쪽 인대(전거비인대)는 발끝이 내려가고 안쪽으로 꺾일 때 가장 크게 당겨졌다(Bahr 1998). 컴퓨터 계산에서는 발끝을 내린 채 닿을수록 접질림이 늘었다(Wright 2000). 점프 착지처럼 발끝부터 닿는 동작은 다를 수 있다.</li>
</ul>

<h2>발이 닿을 때의 각도</h2>
<ul style="font-size:14px">
 <li><b>살짝 안쪽으로 돌아간 채 닿았다</b>: 테니스 영상 다섯 건 가운데 네 건은 발이 닿을 때 이미 10~24° 꺾여 있었다(Fong 2012). 같은 선수의 다친 한 번과 다치지 않은 두 번을 견주면 14° 대 0~1°였다(Mok 2021).</li>
 <li><b>반대 근거</b>: 컴퓨터로 10명의 옆걸음 착지를 계산했을 때는 닿는 순간의 안쪽 꺾임이 접질림에 큰 영향을 주지 않았다(Wright 2000). 이 카드의 시행도 닿는 순간에는 두 시행과 비슷했고, 닿은 뒤에 갈라졌다.</li>
 <li><b>혼자 다치는 경우만 있는 것이 아니다</b>: 실내 종목 영상 445건에서 67%는 다른 선수와 닿아 생겼고, 55%는 <b>남의 발을 밟으며</b> 생겼다. 테니스와 배드민턴은 95% 넘게 혼자 다쳤다(Bagehorn 2024). 프로 축구 140건도 직접 부딪힘 50%, 간접 30%, 혼자 20%였다(Buckthorpe 2025).</li>
</ul>

<h2>다시 다치지 않게 한다고 알려진 것들</h2>
<div class="tablewrap"><table class="vs">
<tr><th>방법이나 요인</th><th>무엇이 관찰됐나</th><th>근거의 정도</th></tr>
<tr><td><b>전에 삔 적이 있음</b></td><td>남자 선수에서 다시 삘 오즈가 2.74배였다.</td><td>16개 연구, 3,636명을 묶은 값. 여자 선수는 735명뿐이라 같은 결론을 내리지 못했다(Mason 2022).</td></tr>
<tr><td><b>균형 훈련</b></td><td>삐는 위험이 0.59배로 줄었고, 전에 삔 사람에서는 0.49배였다.</td><td>17개 연구를 묶은 값(Wang 2023). 방향은 다른 분석과도 같다.</td></tr>
<tr><td><b>삔 뒤의 운동 재활</b></td><td>7~12개월에 다시 삔 오즈가 0.53배였다. 3~6개월에는 차이가 뚜렷하지 않았다(0.87배).</td><td>7개 임상시험, 1,417명. 가장 좋은 내용과 양은 정해지지 않았다(Bleakley 2019).</td></tr>
<tr><td><b>보조기</b></td><td>분석마다 말이 다르다. 재발을 막는 강한 근거라는 정리와, 0.43배지만 뚜렷하지 않다(p = .05)는 분석이 있다.</td><td>Doherty 2017과 Wang 2023. 훈련과 바로 견주면 효과가 비슷했다(0.98배).</td></tr>
<tr><td><b>삔 뒤 근육 반응이 느려짐</b></td><td>23개 연구를 묶으면 느려진다는 쪽이지만, 만성 발목 불안정 40명과 30명을 견준 연구에서는 차이가 없었다.</td><td>엇갈린다(Hoch 2014, Eechaute 2009). 반응 속도 하나로 불안정을 가려내기 어렵다.</td></tr>
</table></div>

<h2>환자에게 설명할 때</h2>
<ul style="font-size:14px">
 <li><b>"왜 버티지 못했을까요"라고 자책할 때</b>: 발이 닿고 0.2초 안에 끝나는 일이다. 알아차리고 힘을 줄 시간이 없었다고 말해 줄 수 있다.</li>
 <li><b>균형 훈련을 왜 하는지 물을 때</b>: 삐끗한 뒤에 더 빨리 버티려는 것보다, <b>발이 닿기 전에 발목을 준비해 두는 습관</b>을 기르는 쪽으로 설명하는 편이 이 카드의 숫자와 맞는다. 훈련이 실제로 그 길로 효과를 내는지는 확인되지 않았다.</li>
 <li><b>바깥쪽 종아리 근력 운동</b>: 근육은 이미 켜져 있을 때 신발이나 테이프보다 훨씬 크게 버틴다. 힘을 키우는 것과 제때 켜 두는 것을 함께 연습할 이유가 된다.</li>
 <li><b>보조기를 차야 하는지 물을 때</b>: 꺾임을 조금 줄여 주는 것은 실험에서 보였다. 다시 삐는 것을 막는지는 분석이 엇갈리고, 훈련과 견주면 비슷했다. 둘 가운데 꾸준히 할 수 있는 쪽을 고르자고 말할 수 있다.</li>
 <li><b>발끝을 내릴 때만 조심한다는 사람</b>: 방향을 바꾸며 발을 평평하게 디딜 때도 삔다. 발바닥 바깥쪽에 체중이 실리는 순간을 함께 살피게 한다.</li>
 <li><b>다 나았다고 느끼는 사람</b>: 재활의 차이는 3~6개월보다 7~12개월에 뚜렷했다. 아프지 않게 된 뒤에도 이어 갈 이유가 된다.</li>
</ul>
<p class="muted" style="font-size:12.5px">위 설명은 이 카드의 숫자에서 끌어낸 것이며, 치료 효과를 검증한 권고가 아니다.</p>

<h2>읽기 전에 알아 둘 점</h2>
<ul style="font-size:14px">
 <li><b>부상을 예측하지 않는다</b>: 한 번의 사고를 돌아본 기록이다. 비슷하게 꺾여도 다치지 않을 수 있다.</li>
 <li><b>한 사람, 한 번이다</b>: 여자 핸드볼 선수가 운동화를 신고 실험실에서 디딘 시행이다. 다른 사람, 다른 종목에 그대로 옮기면 안 된다. 아홉 사례도 서로 크게 다르다.</li>
 <li><b>발을 하나의 덩어리로 봤다</b>: 발목 관절과 그 아래 관절을 나누지 못했다. 그래서 어느 인대가 얼마나 당겨졌는지는 알 수 없다.</li>
 <li><b>꺾는 힘은 계산값이다</b>: 표식의 움직임과 바닥의 힘으로 거꾸로 구했다. 근육과 인대가 나눠 맡은 합계다.</li>
 <li><b>안쪽 꺾임 부상만 다룬다</b>: 프로 축구 140건에서는 48%였다. 발이 바깥으로 돌며 다치는 높은 발목 염좌(21%)와 바깥쪽 꺾임(18%)은 다른 이야기다(Buckthorpe 2025).</li>
</ul>
<details><summary style="cursor:pointer;color:var(--accent)">계산 방법</summary>
<ul style="font-size:13px">
 <li>곡선: 논문 그림 1과 2의 선을 화소에서 읽어 5 ms 간격의 숫자로 옮겼다. 문제없던 두 시행은 선이 겹쳐 하나씩 가르기 어려워 가운데 값 하나로 읽었다.</li>
 <li>확인: 본문에 적힌 값과 견줬다. 138 ms의 꺾는 힘은 79로 같고, 안쪽 꺾임은 24°(본문 23°), 안쪽 돌아감은 {[v for t,v in zip(T,C['internal_rotation']['sprain']) if t==140][0]:.0f}°(140 ms, 본문 46°는 138 ms)였다. 짧게 솟은 꼭대기는 몇 % 낮게 읽힌다(첫 번째 꺾임 15°, 본문 16°).</li>
 <li>그림의 발: 읽은 각도만큼 정강이에 대해 돌린 것이다. 주황 띠는 바깥쪽 인대가 놓인 쪽을 나타낼 뿐, 늘어난 길이를 계산한 것이 아니다.</li>
 <li>논문의 그림과 원문은 저장소에 없다.</li>
</ul></details>

<h2>출처</h2>
<ol class="ref">
 <li>Kristianslund E, Bahr R, Krosshaug T. Kinematics and kinetics of an accidental lateral ankle sprain. J Biomech 2011;44:2576–2578. {doi('10.1016/j.jbiomech.2011.07.014')} — 곡선의 출처</li>
 <li>Fong DTP, Ha SCW, Mok KM, Chan CWL, Chan KM. Kinematics analysis of ankle inversion ligamentous sprain injuries in sports: five cases from televised tennis competitions. Am J Sports Med 2012;40:2627–2632. {doi('10.1177/0363546512458259')} — 아홉 사례의 표</li>
 <li>Buckthorpe M, Verhagen E, D'Hooghe P, et al. Systematic video analysis of ankle sprain injuries in elite male football. Knee Surg Sports Traumatol Arthrosc 2025;33:4035–4049. {doi('10.1002/ksa.70049')}</li>
 <li>Konradsen L, Voigt M, Højsgaard C. Ankle inversion injuries. The role of the dynamic defense mechanism. Am J Sports Med 1997;25:54–58. {doi('10.1177/036354659702500110')}</li>
 <li>Gehring D, Wissler S, Mornieux G, Gollhofer A. How to sprain your ankle: a biomechanical case report of an inversion trauma. J Biomech 2013;46:175–178. {doi('10.1016/j.jbiomech.2012.09.016')}</li>
 <li>Gehring D, Wissler S, Lohrer H, et al. Expecting ankle tilts and wearing an ankle brace influence joint control. Gait Posture 2014;39:894–898. {doi('10.1016/j.gaitpost.2013.11.016')}</li>
 <li>Lysdal FG, Wang Y, Delahunt E, et al. What have we learnt from quantitative case reports of acute lateral ankle sprains. Sports Biomech 2022;21:359–379. {doi('10.1080/14763141.2022.2035801')}</li>
 <li>Ashton-Miller JA, Ottaviani RA, Hutchinson C, et al. What best protects the inverted weightbearing ankle against further inversion? Am J Sports Med 1996;24:800–809. {doi('10.1177/036354659602400616')}</li>
 <li>Ottaviani RA, Ashton-Miller JA, Wojtys EM. Inversion and eversion strengths in the weightbearing ankle of young women. Am J Sports Med 2001;29:219–225. {doi('10.1177/03635465010290021701')}</li>
 <li>Parenteau CS, Viano DC, Petit PY. Biomechanical properties of human cadaveric ankle-subtalar joints in quasi-static loading. J Biomech Eng 1998;120:105–111. {doi('10.1115/1.2834289')} — 시신 실험</li>
 <li>Bahr R, Pena F, Shine J, et al. Ligament force and joint motion in the intact ankle. Knee Surg Sports Traumatol Arthrosc 1998;6:115–121. {doi('10.1007/s001670050083')} — 시신 실험</li>
 <li>Wright IC, Neptune RR, van den Bogert AJ, et al. The influence of foot positioning on ankle sprains. J Biomech 2000;33:513–519. {doi('10.1016/S0021-9290(99)00218-3')} — 컴퓨터 계산</li>
 <li>Skazalski C, Kruczynski J, Bahr MA, et al. Landing-related ankle injuries do not occur in plantarflexion as once thought. Br J Sports Med 2018;52:74–82. {doi('10.1136/bjsports-2016-097155')}</li>
 <li>Mok KM, Ha SCW, Chan ZYS, et al. An inverted ankle joint orientation at foot strike could incite ankle inversion sprain. Foot 2021;48:101853. {doi('10.1016/j.foot.2021.101853')}</li>
 <li>Bagehorn T, de Zee M, Fong DTP, et al. Lateral ankle joint injuries in indoor and court sports: a systematic video analysis of 445 cases. Am J Sports Med 2024;52:1572–1584. {doi('10.1177/03635465241241760')}</li>
 <li>Mason J, Kniewasser C, Hollander K, et al. Intrinsic risk factors for ankle sprain differ between male and female athletes. Sports Med Open 2022;8:139. {doi('10.1186/s40798-022-00530-y')}</li>
 <li>Wang F, Guan Y, Bamber Z, et al. Preventive interventions for lateral ankle sprains. Clin Rehabil 2023;37:585–602. {doi('10.1177/02692155221137640')}</li>
 <li>Bleakley CM, Taylor JB, Dischiavi SL, et al. Rehabilitation exercises reduce reinjury post ankle sprain. Arch Phys Med Rehabil 2019;100:1367–1375. {doi('10.1016/j.apmr.2018.10.005')}</li>
 <li>Doherty C, Bleakley C, Delahunt E, et al. Treatment and prevention of acute and recurrent ankle sprain. Br J Sports Med 2017;51:113–125. {doi('10.1136/bjsports-2016-096178')}</li>
 <li>Hoch MC, McKeon PO. Peroneal reaction time after ankle sprain. Med Sci Sports Exerc 2014;46:546–556. {doi('10.1249/MSS.0b013e3182a6a93b')}</li>
 <li>Eechaute C, Vaes P, Duquet W, et al. Sudden ankle inversion measurements in patients with chronic ankle instability. Gait Posture 2009;30:82–86. {doi('10.1016/j.gaitpost.2009.03.006')}</li>
</ol>
<p class="muted" style="font-size:12.5px">1~3번은 원문을 확인했고, 4~21번은 PubMed에서 초록만 읽었다.</p>
<footer>교육용 자료다. 부상 진단이나 복귀 시점을 정하는 데 쓰지 말 것. 다른 부상 카드: <a href="{HAM}">달리기와 햄스트링</a> · <a href="{ELB}">투구와 팔꿈치 안쪽</a></footer>
</div>
<div class="tip" id="tip"></div>
'''
js='''<script>
const D=__D__,tip=document.getElementById('tip'),$=i=>document.getElementById(i),T=D.t;
const at=(a,t)=>{const u=Math.max(0,Math.min(T.length-1.0001,(t-T[0])/5)),i=Math.floor(u),f=u-i;return a[i]+(a[i+1]-a[i])*f},mn=(v,d=0)=>{const q=(+v).toFixed(d);return (+q===0?(0).toFixed(d):q).replace('-','−')};
const rot=(p,c,a)=>{const r=a*Math.PI/180,x=p[0]-c[0],y=p[1]-c[1];return [c[0]+x*Math.cos(r)-y*Math.sin(r),c[1]+x*Math.sin(r)+y*Math.cos(r)]};
const HEEL='<path d="M130 126 Q150 110 170 126 L177 172 Q150 184 123 172 Z"/><rect x="106" y="175" width="88" height="15" rx="7"/>',FOOT='<path d="M127 178 Q127 202 150 202 Q173 202 172 178 C172 152 187 118 185 84 Q182 52 160 42 Q138 34 126 46 Q119 56 121 82 C123 112 129 146 127 178 Z"/>',tx=(x,y,t,a)=>`<text x="${x}" y="${y}" font-size="12" text-anchor="${a||'middle'}" fill="var(--text-2)">${t}</text>`;
const arc=(c,r,a0,a1)=>{const p=a=>[c[0]+r*Math.sin(a*Math.PI/180),c[1]-r*Math.cos(a*Math.PI/180)],A=p(a0),B=p(a1);return `M${A[0].toFixed(1)} ${A[1].toFixed(1)}A${r} ${r} 0 0 ${a1>a0?1:0} ${B[0].toFixed(1)} ${B[1].toFixed(1)}`};
function back(a,b){const c=[150,116],L=rot([172,152],c,a),g=(q,f)=>`<g transform="rotate(${q.toFixed(1)} 150 116)" ${f}>${HEEL}</g>`;
 return `<path d="M128 6 L128 84 Q112 96 118 124 L130 122 Q150 100 170 122 L176 142 Q190 142 188 116 Q186 92 172 84 L172 6" fill="var(--surface-2)" stroke="var(--text-2)" stroke-width="2" stroke-linejoin="round"/>`+g(a,'fill="var(--s2)" fill-opacity=".28" stroke="var(--s2)" stroke-width="2.4" stroke-linejoin="round"')+g(b,'fill="none" stroke="var(--s1)" stroke-width="2" stroke-dasharray="5 4"')
 +`<path d="M182 138 L${L[0].toFixed(1)} ${L[1].toFixed(1)}" stroke="var(--s2)" stroke-width="6" stroke-linecap="round"/>`+tx(46,112,'안쪽')+tx(254,112,'바깥쪽')+tx(222,144,'바깥쪽 인대')+tx(150,216,'안쪽 꺾임 '+mn(a)+'°')}
function top_(a,b){const c=[150,166],g=(q,f)=>`<g transform="rotate(${(-q).toFixed(1)} 150 166)" ${f}>${FOOT}</g>`;
 return g(a,'fill="var(--s2)" fill-opacity=".28" stroke="var(--s2)" stroke-width="2.4" stroke-linejoin="round"')+g(b,'fill="none" stroke="var(--s1)" stroke-width="2" stroke-dasharray="5 4"')+`<circle cx="150" cy="166" r="17" fill="var(--surface-2)" stroke="var(--text-2)" stroke-width="2"/><path d="M150 158 V30 M144 38 L150 30 L156 38" fill="none" stroke="var(--text-2)" stroke-width="1.5" stroke-dasharray="3 3"/>`+tx(150,20,'정강이가 향한 앞')+tx(30,190,'안쪽')+tx(262,190,'바깥쪽')+tx(150,218,'안쪽 돌아감 '+mn(a)+'°')}
let t0=0;const sl=$('sl');let marks=[];
function show(){t0=+sl.value;const i=at(D.inv.sprain,t0),j=at(D.inv.control,t0),r=at(D.rot.sprain,t0),s=at(D.rot.control,t0),q=at(D.mom.sprain,t0),k=at(D.mom.control,t0);$('figB').innerHTML=back(i,j);$('figT').innerHTML=top_(r,s);
 const row=(n,v,mx,t,c)=>`<span>${n}</span><span class="bar"><i style="width:${Math.max(0,Math.min(100,v/mx*100))}%;background:${c}"></i></span><b>${t}</b>`;
 $('rd').innerHTML=row('안쪽 꺾임, 삐끗한 시행',i,60,mn(i)+'°','var(--s2)')+row('안쪽 꺾임, 문제없던 시행',j,60,mn(j)+'°','var(--s1)')+row('안쪽 돌아감, 삐끗한 시행',r,60,mn(r)+'°','var(--s2)')+row('안쪽 돌아감, 문제없던 시행',s,60,mn(s)+'°','var(--s1)')+row('꺾는 힘, 삐끗한 시행',q,90,mn(q)+' N·m','var(--s2)')+row('꺾는 힘, 문제없던 시행',k,90,mn(k)+' N·m','var(--s1)');
 $('pv').textContent=(t0>0?'+':t0<0?'−':'')+Math.abs(t0)+' ms · '+(t0<-3?'발이 닿기 전':t0<=5?'발 닿기':t0<=55?'첫 번째 꺾임':t0<=82?'잠깐 돌아옴':t0<128?'다시 꺾이는 중':t0<=148?'꺾는 힘이 가장 큰 때':t0<178?'계속 꺾이는 중':t0<=202?'꺾임이 가장 큰 때':'발이 떨어지는 중');marks.forEach(f=>f(t0))}
let A=0,pt=0,acc=0;const stop=()=>{cancelAnimationFrame(A);A=0;$('pl').textContent='재생'};
$('pl').onclick=()=>{if(A)return stop();$('pl').textContent='정지';pt=0;acc=+sl.value;const f=t=>{if(pt){acc+=(t-pt)*.05;if(acc>240)acc=-50}pt=t;sl.value=acc;show();A=requestAnimationFrame(f)};A=requestAnimationFrame(f)};
sl.oninput=()=>{stop();show()};document.querySelectorAll('.moments .chip').forEach(b=>b.onclick=()=>{stop();sl.value=b.dataset.p;show()});
function chart(host,{title,desc,s,unit,ymin,ymax,step,wide,ev,lab}){const el=document.createElement('div');el.className='chart';if(wide)el.style.gridColumn='1/-1';host.appendChild(el);
 const W=innerWidth<640||!wide?360:640,H=wide?230:210,m={l:36,r:14,t:22,b:30},iw=W-m.l-m.r,ih=H-m.t-m.b,x=v=>m.l+(v+50)/290*iw,y=v=>m.t+(ymax-v)/(ymax-ymin)*ih,S=[[s.sprain,'삐끗한 시행','var(--s2)'],[s.control,'문제없던 시행','var(--s1)']];let g=`<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${title}">`;
 for(let v=ymin;v<=ymax+1e-9;v+=step)g+=`<line x1="${m.l}" x2="${W-m.r}" y1="${y(v)}" y2="${y(v)}" stroke="${v===0?'var(--text-2)':'var(--grid)'}" ${v===0?'opacity=".6"':''}/><text x="${m.l-6}" y="${y(v)+4}" font-size="10" text-anchor="end" fill="var(--text-2)">${mn(v)}</text>`;
 [-50,0,50,100,150,200].forEach(v=>g+=`<text x="${x(v)}" y="${H-10}" font-size="10" text-anchor="middle" fill="var(--text-2)">${mn(v)}</text>`);
 (ev||[]).forEach(([v,t])=>g+=`<line x1="${x(v)}" x2="${x(v)}" y1="${m.t}" y2="${m.t+ih}" stroke="var(--text-2)" stroke-dasharray="3 3" opacity=".7"/><text x="${x(v)}" y="13" font-size="10" text-anchor="middle" fill="var(--text-2)">${t}</text>`);
 S.slice().reverse().forEach(([v,,c])=>g+=`<path d="${v.map((q,j)=>(j?'L':'M')+x(T[j]).toFixed(1)+' '+y(q).toFixed(1)).join('')}" fill="none" stroke="${c}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>`);
 lab.forEach(([t,k,dy],i)=>g+=`<text x="${x(t)}" y="${y(at(S[k][0],t))+dy}" font-size="11" text-anchor="middle" fill="var(--text)">${S[k][1]}</text>`);
 g+=`<line class="now" y1="${m.t}" y2="${m.t+ih}" stroke="var(--text)" opacity=".55"/>`+S.map(q=>`<circle class="nd" r="4.5" fill="${q[2]}" stroke="var(--surface)" stroke-width="2"/>`).join('')+`<line class="cx" y1="${m.t}" y2="${m.t+ih}" stroke="var(--text-2)" style="display:none"/><rect class="hit" x="${m.l-8}" y="${m.t}" width="${iw+16}" height="${ih}" fill="transparent"/></svg>`;
 el.innerHTML=`<p class="t">${title}</p><p class="d">${desc}</p><div class="legend">${S.map(q=>`<span><i style="background:${q[2]}"></i>${q[1]}</span>`).join('')}</div>${g}<button class="toggle">표로 보기</button><div class="datatable"><table><tr><th>시간(ms)</th>${S.map(q=>`<th class="num">${q[1]}</th>`).join('')}</tr>${T.map((t,j)=>j%4==2?`<tr><td>${mn(t)}</td>${S.map(q=>`<td class="num">${mn(q[0][j])}</td>`).join('')}</tr>`:'').join('')}</table></div>`;
 el.querySelector('.toggle').onclick=e=>{const d=el.querySelector('.datatable');d.classList.toggle('show');e.target.textContent=d.classList.contains('show')?'표 닫기':'표로 보기'};
 const sv=el.querySelector('svg'),hit=el.querySelector('.hit'),cx=el.querySelector('.cx'),now=el.querySelector('.now'),nd=el.querySelectorAll('.nd');
 hit.addEventListener('pointermove',e=>{const q=sv.createSVGPoint();q.x=e.clientX;q.y=e.clientY;const u=-50+(q.matrixTransform(sv.getScreenCTM().inverse()).x-m.l)/iw*290,j=Math.max(0,Math.min(T.length-1,Math.round((u+50)/5)));cx.setAttribute('x1',x(T[j]));cx.setAttribute('x2',x(T[j]));cx.style.display='';
  tip.innerHTML=`<b>${mn(T[j])} ms</b>`+S.map(z=>`<div class="r"><span><i style="background:${z[2]}"></i>${z[1]}</span><b>${mn(z[0][j])}${unit}</b></div>`).join('');tip.style.display='block';const w=tip.offsetWidth;tip.style.left=(scrollX+Math.max(4,Math.min(innerWidth-w-8,e.clientX+12)))+'px';tip.style.top=(scrollY+e.clientY+12)+'px'});
 hit.addEventListener('pointerleave',()=>{cx.style.display='none';tip.style.display='none'});
 marks.push(t=>{now.setAttribute('x1',x(t));now.setAttribute('x2',x(t));nd.forEach((c,i)=>{c.setAttribute('cx',x(t));c.setAttribute('cy',y(at(S[i][0],t)))})})}
const H0=$('ch0');
chart(H0,{title:'안쪽 꺾임',desc:'도(°) · 가로는 발이 닿은 뒤의 시간(ms) · 양수가 발바닥이 안쪽을 향하는 방향',s:D.inv,unit:'°',ymin:-10,ymax:40,step:10,wide:1,ev:[[0,'발 닿기'],[138,'꺾는 힘 최대']],lab:[[205,0,-14],[88,1,20]]});
chart(H0,{title:'안쪽 돌아감',desc:'도(°) · 양수가 발끝이 안쪽을 향하는 방향',s:D.rot,unit:'°',ymin:-30,ymax:60,step:30,ev:[[0,'발 닿기']],lab:[[90,0,-48],[212,1,-14]]});
chart(H0,{title:'발목을 안쪽으로 꺾는 힘',desc:'N·m · 음수는 바깥쪽으로 꺾는 방향',s:D.mom,unit:' N·m',ymin:-50,ymax:100,step:50,ev:[[0,'발 닿기']],lab:[[75,0,-52],[148,1,36]]});
show();
$('themeBtn').onclick=()=>{const r=document.documentElement,d=r.dataset.theme?r.dataset.theme==='dark':matchMedia('(prefers-color-scheme: dark)').matches;r.dataset.theme=d?'light':'dark'};
</script>
</body>
</html>
'''
js=js.replace('__D__',json.dumps(dict(t=T,inv=C['inversion'],rot=C['internal_rotation'],mom=C['inversion_moment']),separators=(',',':')))
head=f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>발목을 삐끗하는 0.2초 · Motion EMG Archive</title>
<meta name="claude:search" content="발목 염좌(안쪽 꺾임, 바깥쪽 인대 손상)를 다룬 부상 카드 12. 실험실에서 우연히 접질린 한 번과 문제없던 두 번의 꺾임 각도와 힘 비교, 비골근 반응 시간, 저측굴곡에 대한 오해, 실제 부상 아홉 사례, 균형 훈련과 보조기 근거를 정리.">
'''
(HOME/'card_ankle').mkdir(exist_ok=True); (HOME/'card_ankle/index.html').write_text(head+css+body+js,encoding='utf-8'); print('card_ankle/index.html',len(head+css+body+js))
