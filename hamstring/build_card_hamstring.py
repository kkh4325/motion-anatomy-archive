# -*- coding: utf-8 -*-
"""Card 10: running, the moment hamstring demand grows (slow against fast running, same 28 runners). Writes card_hamstring/index.html from hamstring/speed_28.json.
Style comes from card_sit/index.html.   usage: python3 hamstring/build_card_hamstring.py"""
import json,re,pathlib
HOME=pathlib.Path(__file__).resolve().parent.parent; SITE='https://kkh4325.github.io/motion-anatomy-archive/'
D=json.load(open(HOME/'hamstring/speed_28.json')); L=D['late_swing']; C=D['curves']; TP=D['timing_pct']; N=D['n']
base=(HOME/'card_sit/index.html').read_text(encoding='utf-8'); css=re.search(r'<style>.*?</style>',base,re.S).group(0)
RL='--v1:#84b9f3;--v2:#338ced;--v3:#1757ac;'; RD='--v1:#b6d5f8;--v2:#519ced;--v3:#2370cd;'   # one-hue ramp for the three speeds (ordered)
css=css.replace('</style>',f''':root{{{RL}}}
@media (prefers-color-scheme: dark){{:root:where(:not([data-theme="light"])){{{RD}}}}}
:root[data-theme="dark"]{{{RD}}}
.duo{{display:grid;grid-template-columns:1fr 1fr;gap:12px}}.duo .chart{{padding:10px;min-width:0}}.duo svg{{max-width:340px;margin:0 auto;display:block;width:100%}}.duo h3{{margin:0 0 4px;font-size:15px}}
.rd{{display:grid;grid-template-columns:auto 1fr auto;gap:4px 8px;align-items:center;font-size:12.5px;margin-top:6px}}.rd .bar{{height:9px;border-radius:0 4px 4px 0;background:var(--surface-2);overflow:hidden}}.rd .bar i{{display:block;height:100%;border-radius:0 4px 4px 0}}.rd b{{font-variant-numeric:tabular-nums;text-align:right;min-width:62px}}
.play{{display:flex;gap:10px;align-items:center;margin:10px 0 4px;flex-wrap:wrap}}.play input[type=range]{{flex:1 1 200px;min-width:0}}.moments{{display:flex;gap:6px;flex-wrap:wrap}}
.chart svg text{{font-variant-numeric:tabular-nums}}td.num{{white-space:nowrap}}.g2{{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:12px}}.g2 .chart{{min-width:0}}
@media (max-width:640px){{.duo{{gap:8px}}.duo .rd{{grid-template-columns:1fr auto;grid-auto-flow:row dense;font-size:12px}}.duo .rd .bar{{grid-column:1/-1;margin-bottom:4px}}.duo .rd b{{min-width:0}}}}
body{{word-break:keep-all;overflow-wrap:break-word}}.rd b{{white-space:nowrap}}.tablewrap td:first-child{{min-width:104px}}
</style>''')
doi=lambda d:f'<a href="https://doi.org/{d}">{d}</a>'
m=lambda k,i,f='{:.1f}':f.format(L[k]['mean'][i]); s3=lambda k,f:''.join(f'<td class="num">{f(x)}</td>' for x in L[k]['mean']); ratio=lambda k:L[k]['mean'][2]/L[k]['mean'][0]
pct=lambda x:f'+{(x-1)*100:.1f}%'
rows=''
for k,name,f,ch in [('knee_absorbed_work_J_kg','다리를 멈추며 무릎에서 받아낸 에너지 (J/kg)','{:.2f}'.format,f'{ratio("knee_absorbed_work_J_kg"):.1f}배'),('knee_absorbed_power_W_kg','에너지를 받아내는 빠르기, 일률의 최대 (W/kg)','{:.1f}'.format,f'{ratio("knee_absorbed_power_W_kg"):.1f}배'),
  ('hip_extension_moment_Nm_kg','엉덩이를 펴는 모멘트 (N·m/kg)','{:.2f}'.format,f'{ratio("hip_extension_moment_Nm_kg"):.1f}배'),('knee_flexion_moment_Nm_kg','무릎을 굽히는 모멘트 (N·m/kg)','{:.2f}'.format,f'{ratio("knee_flexion_moment_Nm_kg"):.1f}배'),
  ('bf_stretch_rate_max','대퇴이두근 장두가 늘어나는 속도 (1초에 선 자세 길이의 몇 배)','{:.2f}'.format,f'{ratio("bf_stretch_rate_max"):.1f}배'),('bf_length_max','대퇴이두근 장두의 최대 길이 (선 자세보다)',pct,f'+{(L["bf_length_max"]["mean"][2]-L["bf_length_max"]["mean"][0])*100:.1f}%p')]:
    rows+=f'<tr><td><b>{name}</b></td>{s3(k,f)}<td class="num">{ch}</td><td class="num">{L[k]["n_larger_fast_than_slow"]}/{N}명</td></tr>'
# Chumanov 2011, table values: biceps femoris long head, per kg body mass, at 80-100 % of each runner's top speed
CH={'speed':[80,85,90,95,100],'swing':[10.4,11.1,12.0,12.5,13.2],'stance':[11.8,11.9,11.4,11.5,11.6],'work':[.31,.33,.36,.41,.46]}
kg=lambda f:f*70/9.81
VRUN=SITE+'run/viewer/index.html'; RUN=SITE+'run/index.html'; PITCH=SITE+'pitch/index.html'
body=f'''</head>
<body>
<div class="wrap">
<header>
 <div>
  <div class="kicker">Motion EMG Archive · Card 10 · 위험이 커지는 순간</div>
  <h1>달리기, 햄스트링 부담이 커지는 순간</h1>
  <p class="sub">같은 {N}명이 느리게 뛸 때와 빠르게 뛸 때를 나란히 놓고, 햄스트링이 <b>길어진 채로 힘을 쓰는 구간</b>이 어디이고 속도에 따라 얼마나 커지는지 봅니다. 다치는 장면을 재현한 카드가 아닙니다.</p>
 </div>
 <div style="display:flex;gap:8px;flex-wrap:wrap"><a class="btn" href="{VRUN}#simple-kmbrake" style="text-decoration:none">3D로 보기 (달리기, 착지 준비)</a><a class="btn" href="{RUN}" style="text-decoration:none">달리기 카드</a><button class="btn" id="themeBtn">다크/라이트</button></div>
</header>

<h2 style="margin-top:0">한눈에 보기</h2>
<div class="duo">
 <div class="chart"><h3>느리게 · 시속 9 km</h3><svg id="fig0" viewBox="0 0 300 300" role="img" aria-label="시속 9 km로 달리는 다리 옆모습"></svg><div class="rd" id="rd0"></div></div>
 <div class="chart"><h3>빠르게 · 시속 16 km</h3><svg id="fig2" viewBox="0 0 300 300" role="img" aria-label="시속 16 km로 달리는 다리 옆모습"></svg><div class="rd" id="rd2"></div></div>
</div>
<div class="play"><button class="btn" id="pl" aria-label="재생 또는 정지">재생</button><input type="range" id="sl" min="0" max="100" step="0.5" value="91" aria-label="달리기 한 주기의 진행"><span id="pv" class="muted" style="min-width:150px;font-size:13px"></span></div>
<div class="moments"><button class="chip" data-p="0">발 닿기</button><button class="chip" data-p="20">몸 받치기</button><button class="chip" data-p="65">다리 접기</button><button class="chip" data-p="80">길어지는 중</button><button class="chip" data-p="91">가장 세게 멈추는 순간</button><button class="chip" data-p="95">가장 긴 순간</button></div>
<p class="muted" style="font-size:12.5px">{N}명 평균 관절각으로 그린 다리 한쪽이다. 골반은 똑바로 세워 고정했다. 엉덩이 뒤에서 무릎 아래로 가는 선이 햄스트링(대퇴이두근 장두)이고, <b>주황일 때가 무릎이 펴지지 않게 붙잡는 구간</b>이다. 선이 굵을수록 더 세게 버틴다. 100%는 같은 발이 다시 닿는 순간이다.</p>

<div class="note"><b>핵심</b> · 햄스트링이 <b>길어진 채로 버티는 때는 발이 닿기 직전</b>(한 주기의 약 85~97%)이다. 앞으로 뻗어 나가는 정강이를 붙잡아 멈춘다. 속도가 1.8배가 되는 동안 최대 길이는 {(L["bf_length_max"]["mean"][2]-L["bf_length_max"]["mean"][0])*100:.1f}%p 늘었지만, 받아내는 에너지는 <b>{ratio("knee_absorbed_work_J_kg"):.1f}배</b>가 되었다.</div>

<h2>속도가 오르면 무엇이 커지나</h2>
<p style="font-size:14px">발이 닿기 전 구간(주기의 60~100%)에서 가장 큰 값이다. {N}명 평균이며, 오른쪽 끝은 느릴 때보다 빠를 때 값이 더 컸던 사람 수다.</p>
<div class="tablewrap"><table>
<tr><th>값</th><th class="num">시속 9 km</th><th class="num">12.6 km</th><th class="num">16.2 km</th><th class="num">변화</th><th class="num">커진 사람</th></tr>
{rows}</table></div>
<div class="g2" id="ch1" style="margin-top:14px"></div>
<p class="muted" style="font-size:12.5px">무릎에서 받아낸 에너지는 무릎 관절 전체의 값이라 종아리근육의 몫도 조금 들어 있다. 근육 하나의 힘이 아니다.</p>

<h2>전력 질주로 가면 <span class="tag">다른 연구의 계산값</span></h2>
<p style="font-size:14px">위 자료는 시속 16 km까지다. 전력 질주(평균 시속 28 km)는 12명을 잰 Chumanov 2011의 값을 빌렸다. 최고 속도의 80%에서 100%로 올리는 동안 대퇴이두근 장두에서 일어난 일이다.</p>
<div class="g2" id="ch2"></div>
<ul style="font-size:14px">
 <li><b>길이는 거의 그대로다.</b> 최대 길이는 선 자세의 1.12배에서 1.13배로, 속도에 따른 차이가 없었다.</li>
 <li><b>힘은 27% 커진다.</b> 발이 닿기 전 최대 힘이 체중 1 kg당 {CH["swing"][0]}에서 {CH["swing"][-1]} N이 된다. 70 kg인 사람이면 약 {kg(CH["swing"][0]):.0f} kg에서 {kg(CH["swing"][-1]):.0f} kg의 무게를 한 근육이 버티는 셈이다.</li>
 <li><b>길어지며 버티는 일은 48% 커진다.</b> 힘보다 더 가파르다.</li>
 <li><b>발이 닿은 동안의 힘은 커지지 않는다.</b> 이 구간에서 햄스트링은 짧아지면서 일한다.</li>
</ul>
<div class="note"><b>길이만으로는 설명되지 않는다</b> · 걸을 때도 햄스트링은 발이 닿기 직전에 가장 길어진다. 이 아카이브의 걷기 한 명은 선 자세의 1.07배로, 달리기 한 명(시속 14 km)과 같다. 걷기에서 다치지 않는 것은 길이가 짧아서가 아니라 <b>힘과 늘어나는 속도가 작기 때문</b>으로 볼 수 있다.</div>

<h2>정말 이 순간에 다치나</h2>
<ul style="font-size:14px">
 <li><b>측정 중에 다친 사람의 기록</b>: 경사 15%를 시속 19 km로 뛰던 스키 선수가 오른쪽 대퇴이두근 장두를 다쳤다. 거슬러 계산하니 손상이 시작됐을 수 있는 시간은 발이 닿기 전의 약 0.13초였고, 근육 길이는 선 자세보다 12% 길었다(Heiderscheit 2005). 전력 질주 중 다친 다른 한 사람도 발이 닿기 직전의 부담이 가장 컸다(Schache 2010).</li>
 <li><b>반대 의견</b>: 엘리트 단거리 선수 8명(시속 35 km)에서는 발이 닿은 <b>직후</b>에도 엉덩이를 펴고 무릎을 굽히는 힘이 크게 필요했다. 이 연구는 두 구간 모두 위험하다고 본다(Sun 2015).</li>
 <li><b>정리</b>: 다수의 근거는 발이 닿기 직전을 가리키지만 직접 증거는 적다(Kenneally-Dabrowski 2019).</li>
 <li><b>질주만의 문제도 아니다</b>: 독일 프로 축구 경기의 햄스트링 부상 52건 가운데 달리다 다친 것은 25건(48%)이고, 27건(52%)은 멈추기, 뻗기, 차기처럼 늘어나면서 다쳤다. 다친 근육은 79%가 대퇴이두근이었다(Gronwald 2022).</li>
</ul>

<h2>부담을 키운다고 알려진 것들</h2>
<div class="tablewrap"><table class="vs">
<tr><th>요인</th><th>왜 그렇게 보나</th><th>근거의 정도</th></tr>
<tr><td><b>더 빠른 달리기</b></td><td>다리를 멈추는 힘과 일이 커진다.</td><td>위의 두 자료에서 같은 방향으로 확인된다.</td></tr>
<tr><td><b>골반이 앞으로 기울기</b></td><td>햄스트링이 시작하는 뼈가 뒤·위로 가서 근육이 더 길어진다. 대퇴이두근의 당겨진 정도가 31.5% 커졌다는 측정이 있다.</td><td>엇갈린다. 미리 재 두고 추적한 연구 두 편 가운데 하나만 관련이 있었고, 다친 사람 수가 아주 적다(그 연구는 4명).</td></tr>
<tr><td><b>몸통이 옆으로 기울기</b></td><td>골반을 잡아 주는 힘이 줄어든다.</td><td>추적 연구 두 편에서 나중에 다친 사람이 더 기울었다. 둘 다 규모가 작다.</td></tr>
<tr><td><b>반대쪽 장요근의 당김</b></td><td>뒤에 있는 다리의 장요근이 골반을 앞으로 돌려 앞다리의 햄스트링을 25 mm 넘게 늘린다.</td><td>모델 계산이다. 사람의 부상으로 확인되지 않았다.</td></tr>
<tr><td><b>발을 너무 멀리 딛기</b></td><td>엉덩이가 더 굽고 땅을 디딜 때 제동이 커진다.</td><td>그럴듯하지만 자료가 부족하다.</td></tr>
</table></div>
<p class="muted" style="font-size:12.5px">아래 네 줄은 Bramah 2024가 정리한 내용을 옮긴 것이다. 이 논문의 결론은 한 가지 자세만으로 부상을 설명할 수 없다는 것이다.</p>

<h2>환자에게 설명할 때</h2>
<ul style="font-size:14px">
 <li><b>언제 당기는지 물을 때</b>: "앞으로 뻗은 다리를 땅에 딛기 바로 전, 정강이를 멈춰 세우는 순간"이라고 짚어 줄 수 있다.</li>
 <li><b>천천히 뛰어도 괜찮은데 빨리 뛰면 불안할 때</b>: 시속 9 km와 16 km는 받아내는 에너지가 {ratio("knee_absorbed_work_J_kg"):.1f}배 다르다. 조깅이 편하다는 것이 질주할 준비가 됐다는 뜻은 아니다.</li>
 <li><b>복귀 속도를 올릴 때</b>: 최고 속도의 80%에서 100% 사이에서도 버티는 일이 48% 커진다. 마지막 20%를 작은 단계로 나누는 이유가 된다.</li>
 <li><b>스트레칭만 하려는 사람</b>: 속도가 오를 때 크게 변하는 것은 길이가 아니라 길어진 채 버티는 힘이다. 힘을 기르는 연습이 함께 필요하다고 설명할 수 있다.</li>
</ul>
<p class="muted" style="font-size:12.5px">위 네 줄은 이 카드의 숫자에서 끌어낸 설명이며, 치료 효과를 검증한 권고가 아니다.</p>
<div class="note"><b>노르딕 햄스트링 운동은 효과가 있나</b> · 의견이 갈린다. 8,459명을 모은 분석은 부상이 약 절반(위험비 0.49, 95% 신뢰구간 0.32~0.74)이 된다고 했다(van Dyk 2019). 무작위 연구만 골라 다시 계산한 분석은 0.59(0.27~1.29)로, 효과가 있다고도 없다고도 말할 수 없다고 했다(Impellizzeri 2021).</div>

<h2>읽기 전에 알아 둘 점</h2>
<ul style="font-size:14px">
 <li><b>부상을 예측하지 않는다</b>: 부담이 커지는 구간과 크기만 보여 준다. 누가 언제 다칠지는 이 숫자로 알 수 없다.</li>
 <li><b>시속 16 km는 전력 질주가 아니다</b>: 그 위의 속도는 다른 연구의 값이다. 사람과 계산법이 달라 두 자료의 숫자를 이어서 읽으면 안 된다.</li>
 <li><b>달리기에 익숙한 어른 {N}명이고 남성이 27명이다</b>: 22~51세, 평균 35세, 70 kg. 트레드밀에서 뛰었다.</li>
 <li><b>근육 길이는 어림값이다</b>: 표준 크기의 모델 하나에 각자의 엉덩이·무릎 굽힘만 넣었다. 힘줄까지 포함한 길이이고, 근육 섬유의 길이가 아니다.</li>
 <li><b>이 자료에는 근전도가 없다</b>: 근육이 얼마나 켜졌는지는 달리기 카드(다른 한 사람, 시속 14 km)에서 볼 수 있다. 3D 보기도 그 사람의 움직임이다.</li>
</ul>
<details><summary style="cursor:pointer;color:var(--accent)">계산 방법</summary>
<ul style="font-size:13px">
 <li>자료: Fukuchi 2017의 공개 파일 가운데 논문에 실린 {N}명(RBDS001~028). 세 속도(2.5, 3.5, 4.5 m/s)의 관절각, 모멘트, 일률은 저자들이 계산해 공개한 곡선을 쓰고 양쪽 다리를 평균했다.</li>
 <li>나중에 추가된 참가자 가운데 029, 030, 032는 세 속도 자리에 같은 힘 기록이 올라가 있어 뺐다. 나머지는 느린 속도와 빠른 속도의 짝이 없다.</li>
 <li>한 주기의 시간: 발판의 수직 힘이 되풀이되는 간격으로 구했다. 평균 {D["stride_s"]["mean"][0]:.2f}, {D["stride_s"]["mean"][1]:.2f}, {D["stride_s"]["mean"][2]:.2f}초.</li>
 <li>근육 길이: Rajagopal 2016 모델의 근육 경로. 선 자세(모든 관절 0°)의 길이로 나눴다. 엉덩이의 옆·돌림 움직임은 넣지 않았다.</li>
 <li>받아낸 에너지: 무릎 일률이 음수인 부분을 주기의 60~100%에서 더했다. 최대가 나타난 때의 중앙값은 세 속도 모두 {TP["knee_absorbed_power_pct"]["median"][0]:.0f}%, 가장 긴 때는 {TP["bf_length_pct"]["median"][0]:.0f}, {TP["bf_length_pct"]["median"][1]:.0f}, {TP["bf_length_pct"]["median"][2]:.0f}%다.</li>
</ul></details>

<h2>출처</h2>
<ol class="ref">
 <li>Fukuchi RK, Fukuchi CA, Duarte M. A public dataset of running biomechanics and the effects of running speed on lower extremity kinematics and kinetics. PeerJ 2017;5:e3298. {doi('10.7717/peerj.3298')} · 자료 {doi('10.6084/m9.figshare.4543435')} · CC BY 4.0</li>
 <li>Chumanov ES, Heiderscheit BC, Thelen DG. Hamstring musculotendon dynamics during stance and swing phases of high-speed running. Med Sci Sports Exerc 2011;43:525–532. {doi('10.1249/MSS.0b013e3181f23fe8')}</li>
 <li>Bramah C, et al. Exploring the role of sprint biomechanics in hamstring strain injuries. Sports Med 2024. {doi('10.1007/s40279-023-01925-x')}</li>
 <li>Sun Y, et al. How joint torques affect hamstring injury risk in sprinting swing–stance transition. Med Sci Sports Exerc 2015. {doi('10.1249/MSS.0000000000000404')}</li>
 <li>Heiderscheit BC, et al. Identifying the time of occurrence of a hamstring strain injury during treadmill running: a case study. Clin Biomech 2005. {doi('10.1016/j.clinbiomech.2005.07.005')}</li>
 <li>Schache AG, Kim HJ, Morgan DL, Pandy MG. Hamstring muscle forces prior to and immediately following an acute sprinting-related muscle strain injury. Gait Posture 2010;32:136–140. {doi('10.1016/j.gaitpost.2010.03.006')}</li>
 <li>Kenneally-Dabrowski CJB, et al. Late swing or early stance? Scand J Med Sci Sports 2019. {doi('10.1111/sms.13437')}</li>
 <li>Gronwald T, et al. Hamstring injury patterns in professional male football (soccer): a systematic video analysis of 52 cases. Br J Sports Med 2022;56:165–171. {doi('10.1136/bjsports-2021-104769')}</li>
 <li>van Dyk N, Behan FP, Whiteley R. Br J Sports Med 2019;53:1362–1370. {doi('10.1136/bjsports-2018-100045')}</li>
 <li>Impellizzeri FM, McCall A, van Smeden M. Why methods matter in a meta-analysis. J Clin Epidemiol 2021;140:111–124. {doi('10.1016/j.jclinepi.2021.09.007')}</li>
 <li>Rajagopal A, et al. IEEE Trans Biomed Eng 2016;63:2068–2079. {doi('10.1109/TBME.2016.2586891')} — 근육 경로</li>
</ol>
<p class="muted" style="font-size:12.5px">5~10번은 초록만 확인했다.</p>
<footer>교육용 자료다. 부상 진단이나 복귀 시점을 정하는 데 쓰지 말 것.</footer>
</div>
<div class="tip" id="tip"></div>
'''
js='''<script>
const D=__D__,CH=__CH__,tip=document.getElementById('tip'),$=i=>document.getElementById(i);
const at=(a,p)=>{const i=Math.min(99,Math.floor(p)),t=p-i;return a[i]+(a[i+1]-a[i])*t};
// braking = the knee is still straightening while the net knee moment already pulls it into flexion
const brake=(v,p)=>p>=60&&at(D.knee_flexion_moment[v],p)>0?Math.max(0,at(D.knee_absorbed_power[v],p)):0;
function fig(v,p){const r=Math.PI/180,h=at(D.hip_flexion[v],p)*r,k=at(D.knee_flexion[v],p)*r,a=at(D.ankle_dorsiflexion[v],p)*r;
 const T=98,S=96,H=[118,72],P=(o,l,q)=>[o[0]+l*Math.sin(q),o[1]+l*Math.cos(q)],K=P(H,T,h),sh=h-k,A=P(K,S,sh),f=sh+a+Math.PI/2,toe=P(A,38,f),heel=P(A,-10,f);
 const I=[H[0]-17,H[1]+13],back=q=>[-Math.cos(q),Math.sin(q)],b=back(sh),bt=back(h),F=P(K,13,sh),J=[F[0]+b[0]*10,F[1]+b[1]*10],w=brake(v,p),mid=P(H,T*.55,h),M=[mid[0]+bt[0]*20,mid[1]+bt[1]*20];
 const ln=(a,b,w,c)=>`<line x1="${a[0].toFixed(1)}" y1="${a[1].toFixed(1)}" x2="${b[0].toFixed(1)}" y2="${b[1].toFixed(1)}" stroke="${c}" stroke-width="${w}" stroke-linecap="round"/>`,c='var(--text-2)';
 return `<g opacity=".55">${ln([H[0]+4,8],[H[0],H[1]-10],16,'var(--grid)')}</g><path d="M${H[0]-20} ${H[1]+12} L${H[0]-15} ${H[1]-22} L${H[0]+13} ${H[1]-20} L${H[0]+7} ${H[1]+6} Z" fill="var(--grid)" stroke="${c}" stroke-linejoin="round"/>${ln(H,K,9,c)}${ln(K,A,8,c)}${ln(heel,toe,7,c)}<circle cx="${H[0]}" cy="${H[1]}" r="6" fill="var(--surface)" stroke="${c}" stroke-width="2"/><circle cx="${K[0]}" cy="${K[1]}" r="6" fill="var(--surface)" stroke="${c}" stroke-width="2"/>
 <path d="M${I} Q${M} ${J}" fill="none" stroke="${w>.15?'var(--s2)':'var(--v2)'}" stroke-width="${(5+w*.95).toFixed(1)}" stroke-linecap="round"/><text x="292" y="292" font-size="11" text-anchor="end" fill="var(--text-2)">달리는 방향 →</text>`}
function rd(v,p){const l=(at(D.bf_length[v],p)-1)*100,s=at(D.bf_rate[v],p),w=brake(v,p),row=(n,q,mx,t,c)=>`<span>${n}</span><span class="bar"><i style="width:${Math.max(0,Math.min(100,q/mx*100))}%;background:${c}"></i></span><b>${t}</b>`;
 return row('길이(선 자세보다)',l,9,(l>=0?'+':'−')+Math.abs(l).toFixed(1)+'%','var(--v2)')+row('늘어나는 속도',s,1.2,s>0.02?s.toFixed(2)+' /초':'짧아짐','var(--v2)')+row('버티는 일률(무릎)',w,10.5,w.toFixed(1)+' W/kg','var(--s2)')}
const sl=$('sl');function show(){const p=+sl.value;for(const v of [0,2]){$('fig'+v).innerHTML=fig(v,p);$('rd'+v).innerHTML=rd(v,p)}
 $('pv').textContent=p.toFixed(0)+'% · '+(p<33?'발이 땅에 있음':p<40?'발 떼기 무렵':p<60?'다리 접기':p<85?'앞으로 뻗기':p<98?'정강이 멈추기':'발 닿기')}
let T=0,pt=0;const stop=()=>{cancelAnimationFrame(T);T=0;$('pl').textContent='재생'};
$('pl').onclick=()=>{if(T)return stop();$('pl').textContent='정지';pt=0;const f=t=>{if(pt)sl.value=(+sl.value+(t-pt)/1000*28)%100;pt=t;show();T=requestAnimationFrame(f)};T=requestAnimationFrame(f)};
sl.oninput=()=>{stop();show()};document.querySelectorAll('.moments .chip').forEach(b=>b.onclick=()=>{stop();sl.value=b.dataset.p;show()});show();
function chart(host,{title,desc,xs,series,cols,ymin,ymax,step,dec,xt,xf,pts,nolab}){const el=document.createElement('div');el.className='chart';host.appendChild(el);
 const W=420,H=230,m={l:40,r:pts||nolab?18:58,t:12,b:28},iw=W-m.l-m.r,ih=H-m.t-m.b,x0=xs[0],x1=xs[xs.length-1],x=v=>m.l+(v-x0)/(x1-x0)*iw,y=v=>m.t+(ymax-v)/(ymax-ymin)*ih;let s=`<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${title}">`;
 for(let v=ymin;v<=ymax+1e-9;v+=step)s+=`<line x1="${m.l}" x2="${W-m.r}" y1="${y(v)}" y2="${y(v)}" stroke="var(--grid)"/><text x="${m.l-6}" y="${y(v)+4}" font-size="10" text-anchor="end" fill="var(--text-2)">${v.toFixed(dec)}</text>`;
 xt.forEach(v=>s+=`<text x="${x(v)}" y="${H-8}" font-size="10" text-anchor="middle" fill="var(--text-2)">${v}%</text>`);
 series.forEach((q,i)=>{s+=`<path d="${q.v.map((v,j)=>(j?'L':'M')+x(xs[j]).toFixed(1)+' '+y(v).toFixed(1)).join('')}" fill="none" stroke="${cols[i]}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>`;if(pts)q.v.forEach((v,j)=>s+=`<circle cx="${x(xs[j])}" cy="${y(v)}" r="4" fill="${cols[i]}" stroke="var(--surface)" stroke-width="2"/>`)});
 if(!pts&&!nolab){const e=series.map(q=>({n:q.name,y:y(q.v[q.v.length-1])})).sort((a,b)=>a.y-b.y);for(let k=1;k<e.length;k++)if(e[k].y-e[k-1].y<12)e[k].y=e[k-1].y+12;const over=e[e.length-1].y-(m.t+ih);if(over>0)e.forEach(q=>q.y-=over);e.forEach(q=>s+=`<text x="${W-m.r+6}" y="${q.y+3.5}" font-size="10" fill="var(--text-2)">${q.n.replace(" km","")}</text>`)}
 s+=`<line class="cx" y1="${m.t}" y2="${m.t+ih}" stroke="var(--text-2)" style="display:none"/>`+series.map((q,i)=>`<circle class="dot" r="4" fill="${cols[i]}" stroke="var(--surface)" stroke-width="2" style="display:none"/>`).join('')+`<rect class="hit" x="${m.l-8}" y="${m.t}" width="${iw+16}" height="${ih}" fill="transparent"/></svg>`;
 const tj=pts?xs.map((_,j)=>j):xs.map((v,j)=>j).filter(j=>j%(x1-x0>50?10:5)==0);
 el.innerHTML=`<p class="t">${title}</p><p class="d">${desc}</p>${series.length>1?`<div class="legend">${series.map((q,i)=>`<span><i style="background:${cols[i]}"></i>${q.name}</span>`).join('')}</div>`:''}${s}<button class="toggle">표로 보기</button><div class="datatable"><table><tr><th>${xf}</th>${series.map(q=>`<th class="num">${q.name}</th>`).join('')}</tr>${tj.map(j=>`<tr><td>${xs[j]}%</td>${series.map(q=>`<td class="num">${q.v[j].toFixed(2)}</td>`).join('')}</tr>`).join('')}</table></div>`;
 el.querySelector('.toggle').onclick=e=>{const d=el.querySelector('.datatable');d.classList.toggle('show');e.target.textContent=d.classList.contains('show')?'표 닫기':'표로 보기'};
 const sv=el.querySelector('svg'),hit=el.querySelector('.hit'),cx=el.querySelector('.cx'),dots=el.querySelectorAll('.dot'),off=()=>{cx.style.display='none';dots.forEach(d=>d.style.display='none');tip.style.display='none'};
 hit.addEventListener('pointermove',ev=>{const q=sv.createSVGPoint();q.x=ev.clientX;q.y=ev.clientY;const u=x0+(q.matrixTransform(sv.getScreenCTM().inverse()).x-m.l)/iw*(x1-x0);let j=0;xs.forEach((v,i)=>{if(Math.abs(v-u)<Math.abs(xs[j]-u))j=i});cx.setAttribute('x1',x(xs[j]));cx.setAttribute('x2',x(xs[j]));cx.style.display='';
  series.forEach((q,i)=>{dots[i].style.display='';dots[i].setAttribute('cx',x(xs[j]));dots[i].setAttribute('cy',y(q.v[j]))});tip.innerHTML=`<b>${xf} ${xs[j]}%</b><br>`+series.map(q=>`${q.name}: ${q.v[j].toFixed(2)}`).join('<br>');tip.style.display='block';const w=tip.offsetWidth;tip.style.left=Math.max(4,Math.min(innerWidth-w-8,ev.clientX+12))+'px';tip.style.top=(ev.clientY+12)+'px'});
 hit.addEventListener('pointerleave',off)}
const V=['시속 9 km','시속 12.6 km','시속 16.2 km'],R=['var(--v1)','var(--v2)','var(--v3)'],late=[...Array(41)].map((_,i)=>i+60),all=[...Array(101)].map((_,i)=>i),ser=(k,x)=>V.map((n,i)=>({name:n,v:x.map(j=>D[k][i][j])}));
chart($('ch1'),{title:'무릎에서 버티는 일률',nolab:1,desc:'발이 닿기 전 · W/kg · 0보다 크면 멈추는 중',xs:late,series:ser('knee_absorbed_power',late),cols:R,ymin:-4,ymax:12,step:4,dec:0,xt:[60,70,80,90,100],xf:'주기'});
chart($('ch1'),{title:'엉덩이를 펴는 모멘트',desc:'발이 닿기 전 · N·m/kg',xs:late,series:ser('hip_extension_moment',late),cols:R,ymin:-1,ymax:2,step:.5,dec:1,xt:[60,70,80,90,100],xf:'주기'});
chart($('ch1'),{title:'대퇴이두근 장두의 길이',desc:'한 주기 전체 · 선 자세 = 1',xs:all,series:ser('bf_length',all),cols:R,ymin:.85,ymax:1.1,step:.05,dec:2,xt:[0,25,50,75,100],xf:'주기'});
chart($('ch2'),{title:'대퇴이두근 장두의 최대 힘',desc:'체중 1 kg당 N · Chumanov 2011',xs:CH.speed,series:[{name:'발이 닿기 전',v:CH.swing},{name:'발이 닿은 동안',v:CH.stance}],cols:['var(--s2)','var(--s1)'],ymin:0,ymax:15,step:5,dec:0,xt:CH.speed,xf:'최고 속도의',pts:1});
chart($('ch2'),{title:'길어지며 버티는 일',desc:'발이 닿기 전 · 체중 1 kg당 J · Chumanov 2011',xs:CH.speed,series:[{name:'버티는 일',v:CH.work}],cols:['var(--s2)'],ymin:0,ymax:.6,step:.2,dec:1,xt:CH.speed,xf:'최고 속도의',pts:1});
$('themeBtn').onclick=()=>{const r=document.documentElement,d=r.dataset.theme?r.dataset.theme==='dark':matchMedia('(prefers-color-scheme: dark)').matches;r.dataset.theme=d?'light':'dark'};
</script>
</body>
</html>
'''.replace('__D__',json.dumps({k:C[k] for k in ('hip_flexion','knee_flexion','ankle_dorsiflexion','knee_flexion_moment','hip_extension_moment','knee_absorbed_power','bf_length','bf_rate')},separators=(',',':'))).replace('__CH__',json.dumps(CH))
head='''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>달리기, 햄스트링 부담이 커지는 순간 · Motion EMG Archive</title>
<meta name="claude:search" content="달리기에서 햄스트링 부담이 커지는 순간을 다룬 부상 카드 10. 28명이 시속 9, 12.6, 16.2 km로 달린 측정값으로 발이 닿기 직전의 근육 길이, 늘어나는 속도, 받아내는 에너지를 비교하고 전력 질주 연구, 반대 의견, 예방 운동 근거를 정리.">
'''
(HOME/'card_hamstring').mkdir(exist_ok=True); (HOME/'card_hamstring/index.html').write_text(head+css+body+js,encoding='utf-8'); print('card_hamstring/index.html',len(head+css+body+js))
