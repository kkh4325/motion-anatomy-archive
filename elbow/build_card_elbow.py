# -*- coding: utf-8 -*-
"""Card 11: baseball pitching, the moment the inner-elbow load peaks (100 pitchers, group values). Writes card_elbow/index.html from elbow/elbow_100.json and elbow/figure_pitch.json.
Style comes from card_sit/index.html.   usage: python3 elbow/build_card_elbow.py"""
import json,re,pathlib
HOME=pathlib.Path(__file__).resolve().parent.parent; SITE='https://kkh4325.github.io/motion-anatomy-archive/'
D=json.load(open(HOME/'elbow/elbow_100.json')); FG=json.load(open(HOME/'elbow/figure_pitch.json')); EMG=json.load(open(HOME/'pitch/digiovine1992.json'))['muscles']
S=D['summary']; N=D['pitchers']; V=lambda k,d=0,w='mean':f'{S[k][w]:.{d}f}'
base=(HOME/'card_sit/index.html').read_text(encoding='utf-8'); css=re.search(r'<style>.*?</style>',base,re.S).group(0)
css=css.replace('</style>','''.duo{display:grid;grid-template-columns:1fr 1fr;gap:12px}.duo .chart{padding:10px;min-width:0}.duo svg{max-width:360px;margin:0 auto;display:block;width:100%}.duo h3{margin:0 0 4px;font-size:15px}
.rd{display:grid;grid-template-columns:auto 1fr auto;gap:5px 10px;align-items:center;font-size:13px;margin:10px 0 0}.rd .bar{height:9px;border-radius:0 4px 4px 0;background:var(--surface-2);overflow:hidden}.rd .bar i{display:block;height:100%;border-radius:0 4px 4px 0}.rd b{font-variant-numeric:tabular-nums;text-align:right;min-width:72px;white-space:nowrap}
.play{display:flex;gap:10px;align-items:center;margin:10px 0 4px;flex-wrap:wrap}.play input[type=range]{flex:1 1 200px;min-width:0}.moments{display:flex;gap:6px;flex-wrap:wrap}
.chart svg text{font-variant-numeric:tabular-nums}td.num{white-space:nowrap}.g2{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:12px}.g2 .chart{min-width:0}
.hr{display:grid;grid-template-columns:230px 1fr 84px;gap:8px 10px;align-items:center;font-size:13px;margin:9px 0}.hr .bar{order:1}.hr b{order:2;text-align:right}.hb .bar{height:14px;background:none}.hb .bar i{display:block;height:100%;border-radius:0 4px 4px 0}.hb b{font-variant-numeric:tabular-nums;white-space:nowrap}
.split{display:grid;grid-template-columns:minmax(0,1fr) 240px;gap:14px;align-items:center}
body{word-break:keep-all;overflow-wrap:break-word}.tablewrap td:first-child{min-width:104px}
@media (max-width:640px){.duo{gap:8px}.split{grid-template-columns:1fr}.split svg{max-width:240px;margin:0 auto}.hr{grid-template-columns:1fr auto;gap:3px 10px}.hr .bar{grid-column:1/-1;order:3}}
</style>''')
doi=lambda d:f'<a href="https://doi.org/{d}">{d}</a>'
F=D['form_vs_normalised']; sg=lambda x:('+' if x>0 else '−' if x<0 else '')+f'{abs(x):.2f}'
def fr(k):
    r,(a,b)=F[k]['r'],F[k]['ci']; return f'<td class="num">{sg(r)} <span class="muted">({sg(a)}~{sg(b)})</span></td><td>'+('같은 방향' if a*b>0 else '뚜렷하지 않음')+'</td>'
rows=''.join(f'<tr><td><b>{n}</b></td><td class="num">{h}</td><td class="num">{l}</td>{fr(k)}</tr>' for n,h,l,k in [
 ('공의 속도','시속 137 km','시속 134 km','speed'),('팔꿈치를 펴는 속도 (°/초)','2704','2509','max_elbow_extension_velo'),('앞무릎을 펴는 속도 (°/초)','361','264','lead_knee_extension_angular_velo_max'),
 ('어깨가 뒤로 젖혀진 최대 각도','160°','166°','max_shoulder_external_rotation'),('공을 놓을 때 몸통의 옆 기울기','23°','19°','torso_lateral_tilt_br'),('앞발이 닿을 때 팔꿈치 굽힘','99°','94°','elbow_flexion_fp'),
 ('앞발이 닿을 때 어깨 벌림','91°','86°','shoulder_abduction_fp'),('앞발이 닿을 때 어깨 젖힘 (작으면 "늦은 팔")','54°','60°','shoulder_external_rotation_fp')])
emg=''.join(f'<tr><td><b>{n}</b></td><td class="num">{EMG[k]["mean"][2]}%</td><td class="num">{EMG[k]["mean"][3]}%</td><td>{t}</td></tr>' for k,n,t in [('fcu','척측수근굴근','안쪽을 가장 잘 버텨 주는 근육(Park 2004)'),('fds','천지굴근','둘째로 돕는 근육(Park 2004)'),('fcr','요측수근굴근','도움이 됨(Lin 2007)'),('pron_teres','원회내근','도움이 가장 작음(Park 2004)'),('triceps','상완삼두근','부담이 최고일 때 가장 큰 몫(Buffi 2015, 모델 계산)')])
PV=SITE+'pitch/viewer/index.html'; P1=SITE+'pitch/index.html'; P2=SITE+'pitch2/index.html'; HAM=SITE+'hamstring/index.html'
hang=S['peak']['mean']/.30/9.81; W=D['within']; B=D['between']; fifth=D['speed_fifths']
top=round(-S['t_peak_mer']['mean'])
hb=[('투구 중 팔꿈치 전체에 걸린 값<br><span class="muted">'+f'{N}명 평균</span>',S['peak']['mean'],f"{V('peak')} N·m",'var(--s2)'),('시신의 원래 인대가 끊어진 값<br><span class="muted">Bernholt 2019</span>',36.9,'37 ± 10','var(--s1)'),('시신의 원래 인대가 끊어진 값<br><span class="muted">Lynch 2013</span>',25.42,'25 ± 7','var(--s1)'),('새로 이어 붙인 인대, 수술 직후 상태<br><span class="muted">Bernholt 2019, 도킹 방식</span>',18.3,'18 ± 4','var(--s1)')]
hbar=''.join(f'<div class="hr"><span>{n}</span><b>{t}</b><span class="bar"><i style="width:{v/1.2:.1f}%;background:{c}"></i></span></div>' for n,v,t,c in hb)
xy=[p for f in FG['frames'] for p in f]; fit=lambda k,pad:(min(p[k] for p in xy)-pad,max(p[k] for p in xy)+pad); sx,fy=fit(0,.12),fit(1,.12); SC=min(284/(sx[1]-sx[0]),284/(fy[1]-fy[0]),228/1.72); X0=150-SC*(sx[0]+sx[1])/2; Y0=150-SC*(fy[0]+fy[1])/2
body=f'''</head>
<body>
<div class="wrap">
<header>
 <div>
  <div class="kicker">Motion EMG Archive · Card 11 · 위험이 커지는 순간</div>
  <h1>투구, 팔꿈치 안쪽 부담이 커지는 순간</h1>
  <p class="sub">투수 {N}명의 직구를 겹쳐 보고, <b>팔꿈치 안쪽이 벌어지려는 힘</b>이 언제 얼마나 커지는지 봅니다. 다치는 장면을 재현한 카드가 아닙니다.</p>
 </div>
 <div style="display:flex;gap:8px;flex-wrap:wrap"><a class="btn" href="{PV}#simple-kmmer" style="text-decoration:none">3D로 보기 (팔 최대로 젖히기)</a><a class="btn" href="{P1}" style="text-decoration:none">오타니형 투구 카드</a><a class="btn" href="{P2}" style="text-decoration:none">야마모토형 투구 카드</a><button class="btn" id="themeBtn">다크/라이트</button></div>
</header>

<h2 style="margin-top:0">한눈에 보기</h2>
<div class="duo">
 <div class="chart"><h3>옆에서 <span class="muted" style="font-weight:400;font-size:12px">오른쪽이 홈</span></h3><svg id="figS" viewBox="0 0 300 246" role="img" aria-label="공을 던지는 투수의 옆모습"></svg></div>
 <div class="chart"><h3>포수 쪽에서 <span class="muted" style="font-weight:400;font-size:12px">오른손 투수</span></h3><svg id="figF" viewBox="0 0 300 246" role="img" aria-label="공을 던지는 투수를 포수 쪽에서 본 모습"></svg></div>
</div>
<div class="play"><button class="btn" id="pl" aria-label="재생 또는 정지">재생</button><input type="range" id="sl" min="-150" max="60" step="1" value="-{top}" aria-label="투구의 시각"><span id="pv" class="muted" style="min-width:210px;font-size:13px"></span></div>
<div class="moments"><button class="chip" data-p="{FG['fc_ms']}">앞발 닿기</button><button class="chip" data-p="-50">젖히기 시작</button><button class="chip" data-p="-{top}">부담이 가장 큰 순간</button><button class="chip" data-p="0">가장 뒤로 젖혀짐</button><button class="chip" data-p="{FG['br_ms']}">공 놓기</button></div>
<div class="rd" id="rd"></div>
<div class="g2" style="margin-top:12px" id="ch0"></div>
<p class="muted" style="font-size:12.5px">움직이는 사람은 카드 07에 쓴 대학 투수 한 명(던지는 손은 오른손)이고, 아래 숫자와 곡선은 {N}명 평균이다. 팔꿈치의 주황 원이 클수록 안쪽 부담이 크다. 시간 0은 어깨가 가장 뒤로 젖혀진 순간이고, 재생은 실제의 약 20분의 1 속도다.</p>

<div class="note"><b>핵심</b> · 안쪽 부담은 공을 놓을 때가 아니라 <b>팔이 가장 뒤로 젖혀지기 직전</b>에 가장 크다. {N}명이 모두 그랬다. 평균 {V('peak')} N·m로, 젖힘이 끝나기 {top} ms 전, 공을 놓기 {V('t_peak_br')} ms 전이다. 공을 놓는 순간에는 평균 {V('at_br')} N·m로 거의 사라진다.</div>

<h2>어떤 힘인가</h2>
<div class="split"><div>
<p style="font-size:14px;margin-top:0">몸통과 위팔이 먼저 앞으로 돌면 아래팔과 공은 뒤에 남으려 한다. 그 사이에서 팔꿈치는 <b>바깥으로 꺾이려는 힘</b>(외반)을 받는다. 안쪽은 벌어지고 바깥쪽은 눌린다.</p>
<p style="font-size:14px">이 카드의 숫자는 그 힘에 맞서 팔꿈치가 안쪽으로 버티는 크기(내반 모멘트)다. 평균 {V('peak')} N·m는 팔꿈치에서 30 cm 떨어진 손목에 약 <b>{hang:.0f} kg</b>을 매달아 옆으로 꺾는 크기와 같다.</p>
<p style="font-size:14px;margin-bottom:0">근육, 인대, 뼈가 나눠 맡은 <b>합계</b>이며, 인대 하나가 받는 힘이 아니다.</p></div>
<svg viewBox="0 0 240 210" role="img" aria-label="팔꿈치 안쪽은 벌어지고 바깥쪽은 눌리는 모식도"><g fill="var(--surface-2)" stroke="var(--text-2)" stroke-width="1.6" stroke-linejoin="round"><path d="M104 12 L136 12 L138 66 Q152 74 166 86 L162 104 L84 104 Q78 90 90 78 L102 66 Z"/><path d="M124 113 L166 126 L154 200 L132 196 Z"/><path d="M86 107 L116 111 L122 194 L102 192 Z"/></g>
<path d="M164 100 L163 128" stroke="var(--s2)" stroke-width="7" stroke-linecap="round"/><g stroke="var(--s2)" stroke-width="2.2" fill="none"><path d="M182 104 V86 M177 92 L182 86 L187 92"/><path d="M182 122 V140 M177 134 L182 140 L187 134"/></g><g stroke="var(--s1)" stroke-width="2.2" fill="none"><path d="M64 82 V98 M59 92 L64 98 L69 92"/><path d="M64 130 V114 M59 120 L64 114 L69 120"/></g>
<g font-size="12" fill="var(--text-2)"><text x="194" y="108">안쪽</text><text x="194" y="123">벌어짐</text><text x="14" y="104">바깥쪽</text><text x="14" y="119">눌림</text><text x="146" y="30">위팔뼈</text></g></svg></div>
<p class="muted" style="font-size:12.5px">그림은 이해를 돕는 모식도다. 주황 띠가 안쪽 곁인대(척골측부인대)이고, 벌어진 정도는 과장했다.</p>

<h2>언제, 얼마나</h2>
<div class="tablewrap"><table>
<tr><th>{N}명</th><th class="num">평균 ± 표준편차</th><th class="num">가장 작은 ~ 큰 사람</th></tr>
<tr><td><b>안쪽 부담의 최대</b></td><td class="num">{V('peak')} ± {S['peak']['sd']:.0f} N·m</td><td class="num">{S['peak']['min']:.0f} ~ {S['peak']['max']:.0f}</td></tr>
<tr><td><b>체중 1 kg당</b></td><td class="num">{V('perkg',2)} ± {S['perkg']['sd']:.2f} N·m</td><td class="num">{S['perkg']['min']:.1f} ~ {S['perkg']['max']:.1f}</td></tr>
<tr><td><b>앞발이 닿은 뒤 최대까지</b></td><td class="num">{V('fc_peak')} ± {S['fc_peak']['sd']:.0f} ms</td><td class="num">{S['fc_peak']['min']:.0f} ~ {S['fc_peak']['max']:.0f}</td></tr>
<tr><td><b>최대에서 공 놓기까지</b></td><td class="num">{V('t_peak_br')} ± {S['t_peak_br']['sd']:.0f} ms</td><td class="num">{S['t_peak_br']['min']:.0f} ~ {S['t_peak_br']['max']:.0f}</td></tr>
<tr><td><b>최대의 80%를 넘는 시간</b></td><td class="num">{V('above80')} ± {S['above80']['sd']:.0f} ms</td><td class="num">{S['above80']['min']:.0f} ~ {S['above80']['max']:.0f}</td></tr>
<tr><td><b>그 순간의 팔꿈치 굽힘</b></td><td class="num">{V('flex_peak')} ± {S['flex_peak']['sd']:.0f}°</td><td class="num">{S['flex_peak']['min']:.0f} ~ {S['flex_peak']['max']:.0f}</td></tr>
<tr><td><b>그 순간의 어깨 젖힘</b></td><td class="num">{V('er_peak')} ± {S['er_peak']['sd']:.0f}°</td><td class="num">{S['er_peak']['min']:.0f} ~ {S['er_peak']['max']:.0f}</td></tr>
</table></div>
<p style="font-size:14px">앞발이 닿을 때 {V('at_fc')} N·m였던 부담이 0.1초도 안 되어 {V('peak')} N·m가 된다. 팔꿈치를 직각보다 조금 더 굽힌 채 어깨가 거의 끝까지 젖혀진 자세다. 이 시점은 30년 전 연구와도 같다(Fleisig 1995, 젖힘이 끝나기 조금 전).</p>

<h2>인대 하나로는 버틸 수 없는 크기</h2>
<div class="chart"><p class="t">팔꿈치 전체의 부담과 인대의 한계</p><p class="d">N·m · 주황은 살아 있는 투수의 계산값, 파랑은 시신 실험에서 인대가 끊어진 값</p><div class="hb" style="margin-top:8px">{hbar}</div></div>
<ul style="font-size:14px">
 <li><b>{N}명 모두</b> 시신에서 인대가 끊어진 평균값(37 N·m)을 넘는다. 그런데도 끊어지지 않는 것은 <b>근육과 뼈가 함께 맡기 때문</b>이다.</li>
 <li><b>대략 3분의 1씩</b>: 인대, 근육, 뼈의 맞물림이 비슷하게 나눈다는 모델 계산이 있다(McCutcheon 2025에서 정리). 그렇다면 인대의 몫은 약 {S['peak']['mean']/3:.0f} N·m로, 시신에서 끊어진 값과 비슷하다. 숫자만 보면 여유가 거의 없다.</li>
 <li><b>근육이 없다고 가정하면</b> 인대가 한계의 3.3배를 받아야 했다. 고등학교 투수 한 명을 컴퓨터로 계산한 결과다(Buffi 2015).</li>
</ul>
<p class="muted" style="font-size:12.5px">시신 실험의 팔은 대체로 젊은 투수보다 나이가 많고, 힘도 천천히 준다. 젊은 투수의 살아 있는 인대는 더 강할 수 있어 두 숫자를 그대로 견주면 안 된다.</p>

<h2>누가 나눠 맡나 <span class="tag">다른 연구의 근전도</span></h2>
<div class="tablewrap"><table class="vs">
<tr><th>근육</th><th class="num">앞발 닿기~젖힘 끝</th><th class="num">젖힘 끝~공 놓기</th><th>팔꿈치 안쪽에 하는 일</th></tr>
{emg}</table></div>
<p style="font-size:14px"><b>때가 조금 어긋난다.</b> 손목·손가락을 굽히는 근육은 부담이 최고인 구간보다 <b>그다음 구간</b>에서 더 크게 켜진다. Buffi 2015의 계산에서도 이 근육들의 버팀은 부담이 최고를 지난 뒤에 가장 컸고, 최고인 순간에는 상완삼두근의 몫이 가장 컸다.</p>
<p class="muted" style="font-size:12.5px">근전도는 DiGiovine 1992의 평균이다. 손으로 버티는 최대 힘 검사를 100%로 보며, 구간 전체의 평균이라 순간의 최고값은 아니다. 이 카드의 투수를 잰 값이 아니다.</p>

<h2>빠른 공은 부담도 큰가</h2>
<div class="g2" id="ch1"></div>
<ul style="font-size:14px">
 <li><b>사람끼리 견주면 느슨하다</b>: 이 {N}명에서는 구속이 빠를수록 부담이 컸지만(상관 {B['speed']['r']:.2f}), 몸무게와의 관계가 더 컸다({B['mass']['r']:.2f}). 비슷한 구속에서도 사람에 따라 {fifth[3]['lo']:.0f}~{fifth[3]['hi']:.0f} N·m로 갈린다.</li>
 <li><b>프로 투수 64명에서는 더 약했다</b>: 사람끼리는 구속이 부담 차이의 8%만 설명했다. 그러나 <b>같은 투수가 더 빠르게 던질 때</b>는 거의 나란히 커졌다(96%, Slowik 2019).</li>
 <li><b>우리 자료로는 뒤의 말을 확인하지 못했다</b>: 한 사람이 던진 공들의 구속 차이가 보통 시속 {W['speed_range_kmh_median']:.1f} km뿐이라 비교할 폭이 없다.</li>
</ul>

<h2>폼은 얼마나 관련이 있나</h2>
<p style="font-size:14px">왼쪽 두 칸은 프로·대학 투수 523명을 부담이 큰 쪽과 작은 쪽으로 나눈 값이다(McCutcheon 2025). 오른쪽은 같은 항목을 우리 {N}명에서 다시 본 것이다. 부담은 모두 체중과 키로 나눴다.</p>
<div class="tablewrap"><table>
<tr><th>항목</th><th class="num">부담이 큰 174명</th><th class="num">작은 174명</th><th class="num">우리 {N}명의 상관 (95% 구간)</th><th>우리 자료</th></tr>
{rows}</table></div>
<p style="font-size:14px">방향은 여덟 항목 모두 같지만 크기가 작다. 큰 연구에서도 열한 가지를 다 합쳐 부담 차이의 40%만 설명했다. <b>한 가지 폼을 고치면 부담이 준다고 말할 근거는 아니다.</b> 빠른 공을 만드는 동작이 부담도 키우는 경우가 많아서, 부담만 줄이려다 구속이 떨어질 수 있다.</p>

<h2>정말 이 부담 때문에 다치나</h2>
<ul style="font-size:14px">
 <li><b>가장 큰 추적 연구</b>: 건강한 프로 신인 305명을 재 두고 몇 해를 지켜봤다. 31명이 인대 수술을 받았다. 움직임을 잰 248명 가운데 수술한 28명의 부담은 100.8 N·m, 나머지는 94.3 N·m였다. 10 N·m 클 때마다 위험이 26% 높았다(95% 구간 1~56%). 구속, 그리고 체중과 키로 나눈 부담은 뚜렷한 관련이 없었다(Fleisig 2025).</li>
 <li><b>그런데 겹치는 폭이 크다</b>: 두 집단의 차이는 6.5 N·m인데, 같은 집단 안의 개인차가 16~18 N·m다. 이 숫자로 누가 다칠지 가려낼 수 없다.</li>
 <li><b>반대 의견</b>: 앞날의 부상을 맞히는 근거가 약하고, 하루 측정값과 단순한 계산 모델에 기대는 것이 문제라는 비판이 있다(Giordano 2026).</li>
 <li><b>구속을 둘러싼 결과는 엇갈린다</b>: 메이저리그 투수 1,327명에서는 최고 구속이 가장 강한 관련 요인이었지만 전체 차이의 7%만 설명했다(Chalmers 2016). 비슷한 투수끼리 짝지은 연구에서는 구속 차이가 없었고, 직구 비율이 높은 쪽이 더 다쳤다(Keller 2016).</li>
</ul>

<h2>부담을 키우거나 버팀을 줄인다고 알려진 것들</h2>
<div class="tablewrap"><table class="vs">
<tr><th>요인</th><th>무엇이 관찰됐나</th><th>근거의 정도</th></tr>
<tr><td><b>많이 던지기</b> (청소년)</td><td>한 해 100이닝을 넘긴 9~14세 투수는 심한 부상이 3.5배였다(95% 구간 1.16~10.44).</td><td>481명을 10년 추적했다. 다친 사람이 5%라 구간이 넓다(Fleisig 2011).</td></tr>
<tr><td><b>지친 채로, 아픈 채로 던지기</b></td><td>수술한 청소년 투수가 더 자주 그랬다. 과사용과 피로가 가장 강하게 관련됐다.</td><td>다친 뒤에 물어본 조사라 기억에 기댄다(Olsen 2006).</td></tr>
<tr><td><b>손가락 굽힘근의 피로</b></td><td>4이닝 뒤 가운뎃손가락 힘이 21% 줄었다. 쥐는 힘은 5%만 줄어 악력으로는 놓치기 쉽다.</td><td>18명 실험이다. 부상으로 이어지는지는 모른다(Mullaney 2025).</td></tr>
<tr><td><b>구종</b></td><td>고교 투수의 직구 68, 변화구 62, 체인지업 59 N·m로 직구가 가장 컸다.</td><td>실험실 측정이다. 커브를 일찍 배우면 위험하다는 말은 10년 추적에서 확인되지 않았다(Hodakowski 2025, Fleisig 2011).</td></tr>
</table></div>

<h2>환자에게 설명할 때</h2>
<ul style="font-size:14px">
 <li><b>언제 부담이 가장 큰지 물을 때</b>: "공을 놓을 때가 아니라, 팔이 뒤로 다 젖혀지기 바로 전"이라고 짚어 줄 수 있다.</li>
 <li><b>공을 놓을 때나 던진 뒤에 아프다고 할 때</b>: 공을 놓는 순간에는 안쪽이 벌어지려는 부담이 거의 없고, 던진 뒤 잠깐 다시 생겨도 평균 {max(D['curve']['varus_Nm']['mean'][32:]):.0f} N·m 정도다. 팔꿈치가 빠르게 펴졌다 멈추는 때이므로 다른 구조도 함께 살펴볼 이유가 된다.</li>
 <li><b>살살 던지면 괜찮은지 물을 때</b>: 대학 투수 19명이 60% 힘으로 던졌을 때 부담은 73, 전력에서 93 N·m였다(Wolf 2025). 힘을 40% 뺀다고 느껴도 부담은 <b>21%만</b> 줄었다.</li>
 <li><b>구속이 느리니 안전하다는 사람</b>: 다른 사람과의 구속 비교로는 내 부담을 알기 어렵다. 같은 사람이 평소보다 세게 던질 때 부담이 함께 커진다는 점이 설명에 더 쓸모 있다.</li>
 <li><b>인대만 걱정하는 사람</b>: 부담의 큰 몫은 근육이 맡는다. 손목과 손가락을 굽히는 힘, 특히 피로가 오는지 함께 보는 이유가 된다.</li>
</ul>
<p class="muted" style="font-size:12.5px">위 설명은 이 카드의 숫자에서 끌어낸 것이며, 치료 효과를 검증한 권고가 아니다.</p>

<h2>읽기 전에 알아 둘 점</h2>
<ul style="font-size:14px">
 <li><b>부상을 예측하지 않는다</b>: 부담이 커지는 때와 크기만 보여 준다.</li>
 <li><b>직접 잰 힘이 아니다</b>: 몸에 붙인 표식의 움직임으로 거꾸로 계산한 값이다. 계산법에 따라 크기가 달라진다. 같은 공을 이 아카이브에서 따로 계산하니 18% 컸다(카드 07). 다른 연구의 숫자와 크기를 바로 견주지 말고, 때와 방향을 보는 것이 안전하다.</li>
 <li><b>대상</b>: 대학 {D['levels']['college']}명, 독립 리그 {D['levels']['independent']}명, 고등학교 {D['levels']['high_school']}명, 마이너리그 {D['levels']['milb']}명. 평균 {V('mass')} kg, 시속 {V('speed')} km. <b>어린 선수에게 그대로 옮기면 안 된다.</b> 성장기에는 인대보다 성장판 쪽이 다치는 경우도 있다.</li>
 <li><b>실험실에서 던진 직구뿐이다</b>: 경기의 전력투구나 많이 던진 뒤의 상태가 아니다.</li>
 <li><b>이름이 붙은 선수의 자료가 아니다</b>: 익명 투수들이다. 오타니형·야마모토형 카드도 폼이 비슷한 익명 투수다.</li>
</ul>
<details><summary style="cursor:pointer;color:var(--accent)">계산 방법</summary>
<ul style="font-size:13px">
 <li>자료: OpenBiomechanics Project의 공개 투구 411개(100명). 앞발이 닿은 시각이 없는 {D['skipped'].get('no foot-contact time',0)}개와, 그 시각이 젖힘 끝의 50~250 ms 전 범위를 벗어난 {D['skipped'].get('foot contact not 50-250 ms before MER',0)}개를 빼고 {D['pitches']}개를 썼다. {N}명이 모두 남았다.</li>
 <li>안쪽 부담: 자료 제공자가 계산한 팔꿈치 내반 모멘트. 각 투구의 최대가 제공자의 요약 값과 맞는지 모두 확인했다.</li>
 <li>평균: 한 사람의 공을 먼저 평균하고, 그다음 {N}명을 평균했다. 곡선은 어깨가 가장 뒤로 젖혀진 시각에 맞춰 겹쳤다. 최고 시각이 사람마다 조금 달라 평균 곡선의 꼭대기는 각자 최고값의 평균({V('peak')})보다 낮은 {max(D['curve']['varus_Nm']['mean']):.0f} N·m다.</li>
 <li>상관의 95% 구간: {N}명을 4,000번 다시 뽑아 구했다. 여러 항목을 함께 봤으므로 구간이 0에 가까운 항목은 우연일 수 있다.</li>
 <li>같은 투수 안의 비교: 공이 세 개 이상인 {W['pitchers']}명, 상관 {W['r']:.2f}. 구속의 폭이 좁아 결론에 쓰지 않았다.</li>
</ul></details>

<h2>출처</h2>
<ol class="ref">
 <li>Driveline Baseball Research and Development, Boddy K. The OpenBiomechanics Project (OBP) [dataset]. <a href="https://openbiomechanics.org">openbiomechanics.org</a> · <a href="https://github.com/drivelineresearch/openbiomechanics">GitHub</a> · CC BY-NC-SA 4.0 (비상업, 같은 조건으로 공유)</li>
 <li>Fleisig GS, Slowik JS, Wychgram C, et al. Risk factors for an ulnar collateral ligament injury resulting in surgery: a prospective longitudinal study of 305 professional baseball pitchers. Orthop J Sports Med 2025;13(7). {doi('10.1177/23259671251351339')}</li>
 <li>McCutcheon TW, Slowik JS, Fleisig GS. Kinematic parameters associated with elbow varus torque in elite adult baseball pitchers. Orthop J Sports Med 2025;13(2). {doi('10.1177/23259671241300560')}</li>
 <li>Buffi JH, Werner K, Kepple T, et al. Computing muscle, ligament, and osseous contributions to the elbow varus moment during baseball pitching. Ann Biomed Eng 2015;43:404–415. {doi('10.1007/s10439-014-1144-z')}</li>
 <li>Wolf JH, Kinney S, Waterman BR, et al. Differences in pitching kinetics and kinematics during various effort level pitching. Orthop J Sports Med 2025;13(9). {doi('10.1177/23259671251356631')}</li>
 <li>Mullaney M, Kwiecien S, Fink A, et al. Fatigue of the dynamic stabilizers of the medial elbow in baseball pitchers. Orthop J Sports Med 2025;13(3). {doi('10.1177/23259671241306435')}</li>
 <li>DiGiovine NM, Jobe FW, Pink M, Perry J. J Shoulder Elbow Surg 1992;1:15–25. {doi('10.1016/S1058-2746(09)80011-6')} — 근전도</li>
 <li>Slowik JS, Aune KT, Diffendaffer AZ, et al. Fastball velocity and elbow-varus torque in professional baseball pitchers. J Athl Train 2019;54:296–301. {doi('10.4085/1062-6050-558-17')}</li>
 <li>Fleisig GS, Andrews JR, Dillman CJ, Escamilla RF. Kinetics of baseball pitching with implications about injury mechanisms. Am J Sports Med 1995;23:233–239. {doi('10.1177/036354659502300218')}</li>
 <li>Giordano KA, Oliver GD. The limitations of elbow valgus torque as an injury predictor. Arthroscopy 2026;42:440–442. {doi('10.1002/arj.70098')} — 논평</li>
 <li>Chalmers PN, Erickson BJ, Ball B, et al. Am J Sports Med 2016;44:2130–2135. {doi('10.1177/0363546516634305')}</li>
 <li>Keller RA, Marshall NE, Guest JM, et al. J Shoulder Elbow Surg 2016;25:671–675. {doi('10.1016/j.jse.2015.12.027')}</li>
 <li>Fleisig GS, Andrews JR, Cutter GR, et al. Risk of serious injury for young baseball pitchers: a 10-year prospective study. Am J Sports Med 2011;39:253–257. {doi('10.1177/0363546510384224')}</li>
 <li>Olsen SJ, Fleisig GS, Dun S, et al. Risk factors for shoulder and elbow injuries in adolescent baseball pitchers. Am J Sports Med 2006;34:905–912. {doi('10.1177/0363546505284188')}</li>
 <li>Hodakowski A, Dowling B, Streepy J, et al. Am J Sports Med 2025;53:3515–3520. {doi('10.1177/03635465251388396')}</li>
 <li>Bernholt DL, et al. J Shoulder Elbow Surg 2019. {doi('10.1016/j.jse.2019.04.061')} — 시신 실험</li>
 <li>Lynch JL, et al. Am J Sports Med 2013. {doi('10.1177/0363546513482567')} — 시신 실험</li>
 <li>Park MC, Ahmad CS. Dynamic contributions of the flexor-pronator mass to elbow valgus stability. J Bone Joint Surg Am 2004;86:2268–2274. {doi('10.2106/00004623-200410000-00020')} — 시신 실험</li>
 <li>Lin F, Kohli N, Perlmutter S, et al. Muscle contribution to elbow joint valgus stability. J Shoulder Elbow Surg 2007;16:795–802. {doi('10.1016/j.jse.2007.03.024')} — 시신 실험</li>
</ol>
<p class="muted" style="font-size:12.5px">2~7번은 원문이나 표를 확인했고, 8~19번은 PubMed에서 초록만 읽었다.</p>
<footer>교육용 자료다. 부상 진단이나 복귀 시점을 정하는 데 쓰지 말 것. 이 카드의 계산 결과는 바탕 자료와 같은 CC BY-NC-SA 4.0이다. <a href="{HAM}">첫 부상 카드: 달리기와 햄스트링</a></footer>
</div>
<div class="tip" id="tip"></div>
'''
js='''<script>
const D=__D__,G=__G__,R5=__R__,tip=document.getElementById('tip'),$=i=>document.getElementById(i),T=D.t;
const at=(a,t)=>{const u=Math.max(0,Math.min(T.length-1.0001,(t-T[0])/5)),i=Math.floor(u),f=u-i;return a[i]+(a[i+1]-a[i])*f};
const J={};G.joints.forEach((n,i)=>J[n]=i);
function pose(t){const u=Math.max(0,Math.min(T.length-1.0001,(t-T[0])/5)),i=Math.floor(u),f=u-i;return G.frames[i].map((p,j)=>p.map((v,k)=>v+(G.frames[i+1][j][k]-v)*f))}
function fig(P,view,load){const q=n=>{const p=P[J[n]];return view=='s'?[__X0__+p[0]*__SC__,236-p[2]*__SC__]:[__Y0__+p[1]*__SC__,236-p[2]*__SC__]},c='var(--text-2)',L=(a,b,w,o,k)=>{const A=q(a),B=q(b);return `<line x1="${A[0].toFixed(1)}" y1="${A[1].toFixed(1)}" x2="${B[0].toFixed(1)}" y2="${B[1].toFixed(1)}" stroke="${k||c}" stroke-width="${w}" stroke-linecap="round" opacity="${o||1}"/>`};
 const S=q('shoulder_jc'),GS=q('glove_shoulder_jc'),RH=q('rear_hip'),LH=q('lead_hip'),N=q('thorax_prox'),E=q('elbow_jc'),H=q('hand_jc'),m=[(RH[0]+LH[0])/2,(RH[1]+LH[1])/2],l=Math.hypot(N[0]-m[0],N[1]-m[1])||1,hd=[N[0]+(N[0]-m[0])/l*21,N[1]+(N[1]-m[1])/l*21],r=Math.max(0,load)/112;
 return `<line x1="8" x2="292" y1="240" y2="240" stroke="var(--grid)" stroke-width="2"/>`+L('rear_hip','rear_knee_jc',8,.45)+L('rear_knee_jc','rear_ankle_jc',7,.45)+L('lead_hip','lead_knee_jc',8,.75)+L('lead_knee_jc','lead_ankle_jc',7,.75)+L('glove_shoulder_jc','glove_elbow_jc',6,.4)+L('glove_elbow_jc','glove_wrist_jc',5,.4)
 +`<path d="M${S} L${GS} L${LH} L${RH} Z" fill="var(--grid)" stroke="${c}" stroke-width="2" stroke-linejoin="round"/><circle cx="${hd[0]}" cy="${hd[1]}" r="13" fill="var(--grid)" stroke="${c}" stroke-width="2"/>`
 +`<circle cx="${E[0]}" cy="${E[1]}" r="${(5+r*20).toFixed(1)}" fill="var(--s2)" opacity=".45"/>`+L('shoulder_jc','elbow_jc',9)+L('elbow_jc','wrist_jc',8)+L('wrist_jc','hand_jc',7)+(t0<=G.br_ms?`<circle cx="${H[0]}" cy="${H[1]}" r="5.5" fill="var(--surface)" stroke="${c}" stroke-width="2"/>`:'')
 +`<circle cx="${E[0]}" cy="${E[1]}" r="5.5" fill="var(--s2)" stroke="var(--surface)" stroke-width="1.5"/>`}
let t0=0;const sl=$('sl');let mark=()=>{};
function show(){t0=+sl.value;const P=pose(t0),v=at(D.v,t0),e=at(D.e,t0),s=at(D.s,t0);$('figS').innerHTML=fig(P,'s',v);$('figF').innerHTML=fig(P,'f',v);
 const row=(n,q,mx,t,c)=>`<span>${n}</span><span class="bar"><i style="width:${Math.max(0,Math.min(100,q/mx*100))}%;background:${c}"></i></span><b>${t}</b>`;
 $('rd').innerHTML=row('팔꿈치 안쪽 부담',v,120,v.toFixed(0).replace('-','−')+' N·m','var(--s2)')+row('어깨 젖힘(바깥돌림)',s,180,s.toFixed(0).replace('-','−')+'°','var(--s1)')+row('팔꿈치 굽힘',e,180,e.toFixed(0)+'°','var(--s1)');
 $('pv').textContent=(t0>0?'+':t0<0?'−':'')+Math.abs(t0)+' ms · '+(t0<G.fc_ms?'앞발이 닿기 전':t0<-55?'앞발이 닿은 뒤':t0<-22?'빠르게 젖혀지는 중':t0<-3?'부담이 가장 큰 때':t0<=6?'가장 뒤로 젖혀짐':t0<G.br_ms-3?'앞으로 뿌리는 중':t0<=G.br_ms+3?'공 놓기':'팔 멈추기');mark(t0)}
let A=0,pt=0;const stop=()=>{cancelAnimationFrame(A);A=0;$('pl').textContent='재생'};
let acc=0;$('pl').onclick=()=>{if(A)return stop();$('pl').textContent='정지';pt=0;acc=+sl.value;const f=t=>{if(pt){acc+=(t-pt)*.05;if(acc>60)acc=-150}pt=t;sl.value=acc;show();A=requestAnimationFrame(f)};A=requestAnimationFrame(f)};
sl.oninput=()=>{stop();show()};document.querySelectorAll('.moments .chip').forEach(b=>b.onclick=()=>{stop();sl.value=b.dataset.p;show()});
function chart(host,{title,desc,xs,series,cols,ymin,ymax,step,xt,xl,band,marks,pts,rangeOf,wide}){const el=document.createElement('div');el.className='chart';if(wide)el.style.gridColumn='1/-1';host.appendChild(el);
 const W=innerWidth<640?360:640,H=230,m={l:40,r:18,t:22,b:30},iw=W-m.l-m.r,ih=H-m.t-m.b,x0=pts?pts[0]:xs[0],x1=pts?pts[1]:xs[xs.length-1],x=v=>m.l+(v-x0)/(x1-x0)*iw,y=v=>m.t+(ymax-v)/(ymax-ymin)*ih,mn=v=>String(v).replace('-','−');let s=`<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${title}">`;
 for(let v=ymin;v<=ymax+1e-9;v+=step)s+=`<line x1="${m.l}" x2="${W-m.r}" y1="${y(v)}" y2="${y(v)}" stroke="var(--grid)"/><text x="${m.l-6}" y="${y(v)+4}" font-size="10" text-anchor="end" fill="var(--text-2)">${mn(v)}</text>`;
 xt.forEach(v=>s+=`<text x="${x(v)}" y="${H-10}" font-size="10" text-anchor="middle" fill="var(--text-2)">${mn(v)}</text>`);
 (marks||[]).forEach(([v,n,a])=>s+=`<line x1="${x(v)}" x2="${x(v)}" y1="${m.t}" y2="${m.t+ih}" stroke="var(--text-2)" stroke-width="1" stroke-dasharray="3 3" opacity=".7"/><text x="${x(v)}" y="13" font-size="10" text-anchor="${a||'middle'}" fill="var(--text-2)">${n}</text>`);
 if(band)s+=`<path d="${xs.map((v,j)=>(j?'L':'M')+x(v).toFixed(1)+' '+y(band[1][j]).toFixed(1)).join('')}${xs.map((_,j)=>xs.length-1-j).map(j=>'L'+x(xs[j]).toFixed(1)+' '+y(band[0][j]).toFixed(1)).join('')}Z" fill="${cols[0]}" opacity=".18"/>`;
 if(rangeOf)rangeOf.forEach((q,j)=>s+=`<line x1="${x(xs[j])}" x2="${x(xs[j])}" y1="${y(q[0])}" y2="${y(q[1])}" stroke="${cols[0]}" stroke-width="2" stroke-linecap="round" opacity=".45"/>`);
 series.forEach((q,i)=>{s+=`<path d="${q.v.map((v,j)=>(j?'L':'M')+x(xs[j]).toFixed(1)+' '+y(v).toFixed(1)).join('')}" fill="none" stroke="${cols[i]}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>`;if(pts)q.v.forEach((v,j)=>s+=`<circle cx="${x(xs[j])}" cy="${y(v)}" r="4.5" fill="${cols[i]}" stroke="var(--surface)" stroke-width="2"/>`)});
 s+=`<line class="now" y1="${m.t}" y2="${m.t+ih}" stroke="var(--text)" style="display:none"/><circle class="nd" r="5" fill="${cols[0]}" stroke="var(--surface)" stroke-width="2" style="display:none"/><line class="cx" y1="${m.t}" y2="${m.t+ih}" stroke="var(--text-2)" style="display:none"/><rect class="hit" x="${m.l-8}" y="${m.t}" width="${iw+16}" height="${ih}" fill="transparent"/></svg>`;
 const ex=band?j=>`±${(band[1][j]-series[0].v[j]).toFixed(0)}`:j=>`${rangeOf[j][0].toFixed(0)}~${rangeOf[j][1].toFixed(0)}`,eh=band?'표준편차':'가장 작은~큰 사람',tj=xs.map((_,j)=>j).filter(j=>pts||j%3==0);
 el.innerHTML=`<p class="t">${title}</p><p class="d">${desc}</p>${s}<button class="toggle">표로 보기</button><div class="datatable"><table><tr><th>${xl}</th><th class="num">${series[0].name}</th><th class="num">${eh}</th></tr>${tj.map(j=>`<tr><td>${mn(xs[j])}</td><td class="num">${mn(series[0].v[j].toFixed(0))}</td><td class="num">${ex(j)}</td></tr>`).join('')}</table></div>`;
 el.querySelector('.toggle').onclick=e=>{const d=el.querySelector('.datatable');d.classList.toggle('show');e.target.textContent=d.classList.contains('show')?'표 닫기':'표로 보기'};
 const sv=el.querySelector('svg'),hit=el.querySelector('.hit'),cx=el.querySelector('.cx'),now=el.querySelector('.now'),nd=el.querySelector('.nd');
 hit.addEventListener('pointermove',ev=>{const q=sv.createSVGPoint();q.x=ev.clientX;q.y=ev.clientY;const u=x0+(q.matrixTransform(sv.getScreenCTM().inverse()).x-m.l)/iw*(x1-x0);let j=0;xs.forEach((v,i)=>{if(Math.abs(v-u)<Math.abs(xs[j]-u))j=i});cx.setAttribute('x1',x(xs[j]));cx.setAttribute('x2',x(xs[j]));cx.style.display='';
  tip.innerHTML=`<b>${xl} ${mn(xs[j])}</b><br>${series[0].name}: ${mn(series[0].v[j].toFixed(0))} N·m<br>${eh}: ${ex(j)}`;tip.style.display='block';const w=tip.offsetWidth;tip.style.left=Math.max(4,Math.min(innerWidth-w-8,ev.clientX+12))+'px';tip.style.top=(ev.clientY+12)+'px'});
 hit.addEventListener('pointerleave',()=>{cx.style.display='none';tip.style.display='none'});
 return t=>{now.style.display=nd.style.display='';now.setAttribute('x1',x(t));now.setAttribute('x2',x(t));nd.setAttribute('cx',x(t));nd.setAttribute('cy',y(at(series[0].v,t)))}}
mark=chart($('ch0'),{title:'팔꿈치 안쪽 부담의 시간 흐름',desc:'N·m · 선은 평균, 띠는 ± 표준편차 · 가로는 어깨가 가장 뒤로 젖혀진 순간부터의 시간(ms)',xs:T,series:[{name:'안쪽 부담',v:D.v}],cols:['var(--s2)'],band:[D.v.map((v,j)=>v-D.sd[j]),D.v.map((v,j)=>v+D.sd[j])],ymin:-40,ymax:140,step:20,xt:[-150,-100,-50,0,50],xl:'시간(ms)',marks:[[-__FC__,'앞발 닿기'],[0,'젖힘 끝','end'],[__BR__,'공 놓기','start']],wide:1});
chart($('ch1'),{title:'구속에 따른 안쪽 부담',desc:'N·m · 구속 순서로 20명씩 다섯 묶음 · 점은 평균, 세로선은 가장 작은 사람부터 큰 사람까지 · 가로는 시속 km',xs:R5.map(r=>r.speed),series:[{name:'평균',v:R5.map(r=>r.peak)}],cols:['var(--s2)'],rangeOf:R5.map(r=>[r.lo,r.hi]),ymin:0,ymax:200,step:50,xt:[125,130,135,140,145],pts:[120,150],xl:'시속(km)',wide:1});
show();
$('themeBtn').onclick=()=>{const r=document.documentElement,d=r.dataset.theme?r.dataset.theme==='dark':matchMedia('(prefers-color-scheme: dark)').matches;r.dataset.theme=d?'light':'dark'};
</script>
</body>
</html>
'''
c=D['curve']; js=js.replace('__D__',json.dumps(dict(t=D['t_ms'],v=c['varus_Nm']['mean'],sd=c['varus_Nm']['sd'],e=c['elbow_flexion']['mean'],s=c['shoulder_er']['mean']),separators=(',',':'))).replace('__G__',json.dumps({k:FG[k] for k in('joints','frames','fc_ms','br_ms')},separators=(',',':'))).replace('__R__',json.dumps(fifth)).replace('__SC__',f'{SC:.1f}').replace('__X0__',f'{X0:.1f}').replace('__Y0__',f'{Y0:.1f}').replace('__FC__',V('fc_mer')).replace('__BR__',V('mer_br'))
head=f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>투구, 팔꿈치 안쪽 부담이 커지는 순간 · Motion EMG Archive</title>
<meta name="claude:search" content="야구 투구에서 팔꿈치 안쪽(척골측부인대 쪽) 부담이 커지는 순간을 다룬 부상 카드 11. 투수 100명의 직구에서 내반 모멘트의 시점과 크기, 인대의 한계, 근육의 몫, 구속과 폼의 관계, 추적 연구와 반대 의견을 정리.">
'''
(HOME/'card_elbow').mkdir(exist_ok=True); (HOME/'card_elbow/index.html').write_text(head+css+body+js,encoding='utf-8'); print('card_elbow/index.html',len(head+css+body+js))
