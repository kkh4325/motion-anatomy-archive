# -*- coding: utf-8 -*-
# Card 05: sit-to-stand — Gait120 S013, SitToStand trial 04. Executed from build_cards.py (shares its namespace: css, JS, trunk_section,
# TRUNK_NOTE, REF_TRUNK, WALK_CARD, RUN_CARD, STAIRS_CARD, STAIRSUP2_CARD, HOME, json, re).
STS_CARD='https://kkh4325.github.io/motion-anatomy-archive/sts/index.html'; STS_VIEWER='https://kkh4325.github.io/motion-anatomy-archive/sts/viewer/index.html'; SIT_CARD_URL='https://kkh4325.github.io/motion-anatomy-archive/sit/index.html'
Q=json.load(open(HOME/'card_data_sts.json')); QS=Q['simulation']; QC=Q['source']['cycle']; QT=Q['sts']; QE=Q['emg']; QMV=QE['mvc']; QO=Q.get('trunk_so'); QSUB=QT['subject']; QST=QT['stool']; QR=QT['seat_reconstruction']; QK=QT['kinematics']; QFS=QR['foot_split']; QCK=QR['selfcheck_after_seat_off']
QKM=json.load(open(HOME/'viewer_sts/motion.json'))['meta']['km']; so=round(QT['seat_off_pct'])
_sp=QR['thigh_split']; SPL=f". 이 힘은 압력중심 위치에 따라 골반(엉덩이뼈)과 두 허벅지에 지렛대 원리로 나눠 실었다(허벅지 몫 {_sp['thigh_share_start_min_median_max'][1]*100:.0f}~{_sp['thigh_share_start_min_median_max'][3]*100:.0f} %, 접촉 위치는 가정). 전부 골반에 걸면 모델이 허벅지 무게까지 고관절 굴곡근으로 들고 있게 된다."
GKOQ={'shock':'대퇴사두근 · 대둔근 · 햄스트링 · 전경골근 (엉덩이 떼기)','kneeext':'대퇴사두근 (무릎 펴기, 구심성)','hipext':'대둔근 · 햄스트링 (엉덩이 펴기, 구심성)','pf':'비복근 · 가자미근 (앞으로 넘어가지 않게)','trunk':'척추기립근 · 다열근 · 복근 (움직임 측정 · 활성은 모델 추정 SO)'}
def km_rows_sts(V): return ''.join(f'<tr><td><b>{k["ko"]}</b></td><td class="num">{k["pct"]}%</td><td>{GKOQ.get(k["group"],k["group"])}</td><td>{k["desc"]}</td><td><a href="{V}#simple-km{k["id"]}{"-srcso" if k["group"]=="trunk" else ""}">열기</a></td></tr>\n' for k in QKM)
def mxq(a,lo=0): return max((x,i) for i,x in enumerate(a) if x is not None and i>=lo)
def mnq(a,lo=0): return min((x,i) for i,x in enumerate(a) if x is not None and i>=lo)
aq=Q['angles']; mq=Q['moments_Nm_per_kg']; tq=Q['trunk_moments_Nm_per_kg']; gq=Q['grf_BW']; cq=QE['channels']; phq={p['abbr']:p for p in Q['phases']}; pkq={k:mxq(v) for k,v in Q['activation'].items()}
kemq,keiq=mxq(mq['knee_extension_moment'],so); hemq,heiq=mnq(mq['hip_flexion_moment'],so); pfmq,pfiq=mnq(mq['ankle_dorsiflexion_moment'],so); ffq,ffiq=mxq(gq['feet_vertical'])
kemlq,keilq=mxq(mq['knee_extension_moment_l'],so); hemlq,heilq=mnq(mq['hip_flexion_moment_l'],so)
hfq,hfiq=mxq(aq['hip_flexion']); kfq,kfiq=mxq(aq['knee_flexion']); dfq,dfiq=mxq(aq['ankle_dorsiflexion']); lexq,lexiq=mnq(aq['lumbar_extension']); lexxq,_=mxq(aq['lumbar_extension']); lmq,lmiq=mxq(tq['lumbar_extension_moment'],so)
rrq=lambda R,ks,k='rms': max(v[k] for n,v in R.items() if n in ks)
RRq=QS['rra_residuals']; CRq=QS['cmc_residuals']; RVq=QS['cmc_reserve_max_Nm']; rvkq=max(RVq,key=lambda k:RVq[k]); FQ=('FX','FY','FZ'); MQ=('MX','MY','MZ')
KOQ={'TA':'전경골근','VL':'외측광근','VM':'내측광근','RF':'대퇴직근','BF':'대퇴이두근','ST':'반건양근','GASMED':'내측 비복근','GASLAT':'외측 비복근','SOLM':'가자미근(안쪽)','SOLL':'가자미근(바깥쪽)','PL':'장비골근','PB':'단비골근'}
flatq=[c for c in cq if cq[c]['cmc_peak']<0.05]; goodq=[c for c in cq if cq[c]['r']>=0.5 and c not in flatq]; poorq=[c for c in cq if cq[c]['r']<0.2 and c not in flatq]; rfs=[x for x in Q['activation']['rect_fem'][:so-6] if x is not None]; quietq=[c for c in QMV if QMV[c]['peak_mvc_pct']<7]
kl=lambda L: '·'.join(KOQ[c] for c in L) if L else '없음'
fsq=QS['pipeline'].split('근력 ')[1].split('배')[0]
if QO:
    TQ=QO['groups']; e_=TQ['erector_lt']; i_=TQ['erector_il']; m_=TQ['multifidus']; ab=max((TQ[g][s]['peak'],g,s,TQ[g][s]['peak_pct']) for g in ('rect_abd','int_obl','ext_obl','trans_abd') for s in 'rl'); RQ=QO['lumbar_reserve_Nm']; rq=max(RQ[k]['max'] for k in ('lumbar_ext','lumbar_bend','lumbar_rot'))
    TRUNK_NOTE['sts']=(f"<b>읽는 법</b> · 몸통·팔 마커가 있어 요추 각도는 측정값이다(골반 기준 몸통 굽힘 {-lexxq:.0f}~{-lexq:.0f}°). 엉덩이를 뗀 뒤 요추 신전 모멘트는 최대 {lmq:.2f} N·m/kg({lmiq}%)이고, 정적 최적화가 추정한 활성도는 최장근 R {e_['r']['peak']:.2f}({e_['r']['peak_pct']}%) / L {e_['l']['peak']:.2f}({e_['l']['peak_pct']}%), 장늑근 R {i_['r']['peak']:.2f} / L {i_['l']['peak']:.2f}, 다열근 R {m_['r']['peak']:.2f} / L {m_['l']['peak']:.2f}, 가장 큰 복근은 { {'rect_abd':'복직근','int_obl':'내복사근','ext_obl':'외복사근','trans_abd':'복횡근'}[ab[1]]} {ab[2].upper()} {ab[0]:.2f}({ab[3]}%)다. SO가 남긴 요추 예비 토크는 최대 {rq:.1f} N·m. "
      "<b>이 자료에는 체간 EMG가 없어 측정으로 검증하지 않았다.</b> <b>한계</b> · 단일 요추 관절, 중립 자세 근육 경로(깊게 숙인 자세에서 오차가 커짐), 공동수축 과소추정, 광배근 제외. 손을 허벅지에 올려 두고 있어서 팔로 민 힘이 있었다면 허리 부담은 이보다 작다(측정 없음).")
mvrow=lambda c: f"{KOQ[c]} {QMV[c]['peak_mvc_pct']:.0f}%MVC({QMV[c]['peak_pct']}%)"
TR5=trunk_section('sts') if QO else ''
if QO:
    n5=lambda g: sum(TQ[g][s]['n_fascicles'] for s in 'rl'); a5='다발 166개(장늑근 24 · 최장근 34 · 다열근 38 · 내복사근 12 · 외복사근 6 · 복직근 2 · 복횡근 2 · 요방형근 26 · 대요근 요추부 22)'; G5=[('장늑근','erector_il'),('최장근','erector_lt'),('다열근','multifidus'),('내복사근','int_obl'),('외복사근','ext_obl'),('복직근','rect_abd'),('복횡근','trans_abd'),('요방형근','quad_lumb'),('대요근 요추부','psoas_lumbar')]; N5=sum(n5(g) for _,g in G5)
    assert TR5.count(a5)==1; TR5=TR5.replace(a5,f"다발 {N5}개("+' · '.join(f'{k} {n5(g)}' for k,g in G5)+f"; 다른 카드의 166개 중 깊게 숙인 자세에서 지나치게 늘어나 힘을 낼 수 없는 {166-N5}개는 뺌)")
# literature check for the unmeasured muscles: time each curve first passes 20 % of its peak and stays above it until the peak, relative to seat-off
def on20(a):
    v=[0 if x is None else x for x in a]; k=max(range(len(v)),key=v.__getitem__); i=k
    while i>0 and v[i-1]>=0.2*v[k]: i-=1
    return (i-QT['seat_off_pct'])/100*QC['duration_s']
gmm=(lambda v: sum(v)/len(v))([x for x in Q['activation']['glut_max'][so:] if x is not None]); _w=lambda t: f'{abs(t):.2f}초 '+('전' if t<0 else '뒤')
ONTXT=f"이 카드에서 최대의 20 %를 넘는 때로 재면 외측광근 EMG는 {_w(on20(QMV['VL']['cycle_mvc_pct']))}, 최장근(모델 추정)은 {_w(on20(QO['groups']['erector_lt']['r']['cycle']))}이다(켜짐을 정하는 기준이 논문과 다름)." if QO else ''
STS_HTML=f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>의자에서 일어서기 카드 · Motion EMG Archive</title>
<meta name="claude:search" content="의자에서 일어서기(sit-to-stand, STS)를 OpenSim Rajagopal 2016 모델과 Gait120 공개 데이터셋(Boo 2025 Sci Data, figshare, CC BY 4.0; 피험자 S013)으로 정리한 동작 해부학 카드 05. 몸통 숙이기·엉덩이 떼기·펴서 일어서기 위상(Schenkman 1990), 관절각·모멘트·지면반력·의자 반력 재구성, CMC 근활성과 표면 EMG 12채널 대조, %MVC, 체간 정적 최적화, 3D 뷰어 링크. sit-to-stand card, chair rise, OpenSim, EMG validation.">
{css}
</head>
<body>
<div class="wrap">
<header>
 <div>
  <div class="kicker">Motion EMG Archive · Card 05</div>
  <h1>의자에서 일어서기 (Sit-to-stand)</h1>
  <p class="sub">공개 데이터셋(Gait120, Sci Data 2025, CC BY 4.0) + OpenSim 공개 모델로 만든 동작 해부학 카드 · 높이 {QST['height_m']*100:.0f} cm 의자에 앉았다가 일어서는 <b>한 번의 동작</b>(시작 0 % → 다 선 때 100 %) · 머리·몸통·팔까지 측정 · 다리 근활성은 같은 시행의 EMG {QE['summary']['n']}채널과 대조(광근·전경골근은 일치, 대퇴직근·대퇴이두근은 불일치, 나머지는 판단 불가) · <b>의자가 받치는 힘은 재구성</b></p>
 </div>
 <div style="display:flex;gap:8px;flex-wrap:wrap"><a class="btn" href="{STS_VIEWER}" style="text-decoration:none">3D 뷰어 열기</a><a class="btn" href="{SIT_CARD_URL}" style="text-decoration:none">앉기 카드</a><a class="btn" href="{WALK_CARD}" style="text-decoration:none">보행 카드</a><a class="btn" href="{RUN_CARD}" style="text-decoration:none">달리기 카드</a><a class="btn" href="{STAIRSUP2_CARD}" style="text-decoration:none">계단 오르기 II 카드</a><a class="btn" href="{STAIRS_CARD}" style="text-decoration:none">계단 내려가기 I 카드</a><button class="btn" id="themeBtn">다크/라이트</button><button class="btn" id="copyBtn">JSON 복사</button></div>
</header>

<div class="src">
 <b>재료</b> · 3D 애니메이션: <a href="{STS_VIEWER}">일어서기 3D 뷰어</a> · 해부학 파라미터: <b>Rajagopal 2016 full-body model</b> ·
 동작 데이터: <b>Gait120</b>(Boo 등 2025, Sci Data; figshare, CC BY 4.0) 피험자 <b>{QSUB['id']}</b>(남, {QSUB['age']}세, 키 {QSUB['height_m']*100:.0f} cm, 체중 {QSUB['mass_kg']:.1f} kg; 다른 카드들과 다른 사람)의 일어서기 4번째 시행 · 등받이 없는 의자 높이 {QST['height_m']*100:.0f} cm, 맨발, 스스로 정한 속도 · 마커 39개 100 Hz(머리·몸통·팔 포함) · 반력판 1개 2000 Hz(두 발 함께) · 표면 EMG 오른쪽 12채널 2000 Hz와 근육별 최대 수의 수축(MVC). OpenSim 4.6으로 Scale → IK(마커 RMS {QS['ik_marker_rms_cm']} cm, 머리 마커 제외) → 의자 반력 재구성 → RRA ×3 → 근력 {fsq}배 보정 → 근육 값 개정(Lai 2017) → CMC → ID 직접 계산 ·
 동작 시간 <b>{QC['duration_s']:.2f} s</b>, 엉덩이가 의자에서 떨어지는 때 <b>{QT['seat_off_s']:.2f} s = {QT['seat_off_pct']:.0f} %</b> · 위상 구분: Schenkman 1990의 4단계 중 앞의 3단계(마지막 선 자세 잡기는 녹화 구간에 없음)
</div>

<h2>이 데이터의 특이사항 <span class="tag">읽기 전에</span></h2>
<ul style="font-size:14px">
 <li><b>주기가 아니라 한 번의 동작</b>: 걷기·계단 카드의 0~100 %는 "오른발 접지에서 다음 접지"이지만, 여기서는 데이터 제공자가 잘라 둔 동작의 시작(앉은 자세)부터 끝(선 자세)까지다. 끝과 시작이 이어지지 않으므로 뷰어도 끝에서 잠깐 멈춘 뒤 처음으로 돌아간다.</li>
 <li><b>선 뒤의 균형 잡기는 없다</b>: 데이터 제공자가 자른 구간이 고관절이 아직 펴지고 있는 때에 끝난다. 그래서 일어선 뒤 흔들림이나 정지 능력은 이 카드로 볼 수 없다.</li>
 <li><b>의자 반력은 측정값이 아니다</b>: 의자에 반력판이 없어서, 앉아 있는 동안 두 발의 측정 반력과 몸의 움직임만으로는 설명되지 않는 힘을 골반에 걸린 의자 반력으로 계산했다(시작 때 의자 {QR['seat_Fy_start_BW']:.2f} BW, 두 발 {QR['foot_Fy_start_BW']:.2f} BW). 엉덩이가 떨어진 뒤에는 이 힘이 0이어야 하므로 그 구간에서 남는 힘으로 방법을 스스로 검사했다: 힘 RMS {max(QCK['force_rms_pctBW']):.1f} % BW, 모멘트 RMS 최대 {max(QCK['moment_rms_Nm']):.0f} N·m(앞뒤로 숙이는 축). <b>엉덩이가 떨어지기 전 고관절·허리 모멘트는 이 재구성에 크게 좌우되므로 쓰지 말 것</b>{SPL}</li>
 <li><b>좌우 발 분배는 가정</b>: 두 발이 반력판 하나에 있어서, 합력의 압력중심이 두 발 사이 어디에 있는지로 나눴다(두 발의 앞뒤 압력중심은 같다고 가정). 오른발 몫은 엉덩이가 떨어진 뒤 {QFS['right_share_range_after_seat_off'][0]*100:.0f}~{QFS['right_share_range_after_seat_off'][1]*100:.0f} %였다. 좌우 차이를 근거로 비대칭을 해석하지 말 것.</li>
 <li><b>근육 값을 개정판으로 바꾼 카드</b>: 엉덩이와 무릎을 깊게 굽히면 Rajagopal 2016 모델의 근육이 지나치게 늘어나 수동 장력이 커진다. 처음 계산에서는 엉덩이를 뗄 때 고관절을 펴는 수동 모멘트가 약 84 N·m나 되어, 대둔근은 꺼지고 대퇴직근이 최대로 켜지는 엉뚱한 결과가 나왔다. 그래서 같은 문제를 고친 개정판(Lai 2017, RajagopalLaiUhlrich2023)의 섬유 길이·힘줄 길이·수동 장력·일부 경로를 이 피험자 크기에 맞춰 옮긴 뒤 다시 풀었다(수동 모멘트 약 41 N·m로 감소). <b>다른 카드들은 2016 값을 그대로 쓰므로 CMC 크기를 카드끼리 비교하지 말 것.</b></li>
 <li><b>앉아 있는 동안의 대퇴직근 CMC는 믿지 말 것</b>: 계산은 이 구간에서 대퇴직근을 {min(rfs):.1f}~{max(rfs):.1f}까지 켜지만 같은 때 측정 EMG는 5 %MVC 미만으로 쉬고 있다(r {cq['RF']['r']:.2f}). 깊게 굽힌 고관절을 펴려는 모델의 수동 장력이 개정 뒤에도 약 41 N·m 남아 있어서 고관절 굴곡근이 그만큼 버티도록 풀린 결과로 보인다. 뷰어에서도 이 구간의 앞 허벅지 색은 '활성도: EMG' 모드로 볼 것(이 동작의 EMG 색은 50 %MVC를 1로 칠한다).</li>
 <li><b>손</b>: 처음 절반 가까이 두 손이 허벅지 앞쪽에 머물러 있다. 손으로 민 힘은 재지 않았으므로 0으로 두었다. 실제로 밀었다면 다리와 허리의 모멘트는 이 카드 값보다 작다.</li>
 <li><b>EMG 크기를 처음으로 %MVC로 읽을 수 있는 카드</b>: 근육별 최대 수의 수축 자료가 함께 있다. 다만 {kl(quietq)}은 최대가 7 %MVC도 되지 않아 거의 쉬는 상태이고, 이런 채널의 상관 r은 잡음의 영향을 크게 받는다. 대둔근·중둔근·몸통 EMG는 이 자료에 없다.</li>
 <li><b>건강한 젊은 남성 1명의 한 번</b>이다. 규준치가 아니며 노인·환자와 비교하는 기준값으로 쓰지 말 것. 데이터셋 자체가 건강한 남성(20~59세)만 포함한다.</li>
</ul>

<h2>동작 요약</h2>
<div class="tiles" id="tiles"></div>
<div class="phbar"><span>의자에 앉음 {so}%</span><span>엉덩이 뗌 ~ 선 자세 {100-so}%</span></div>
<div class="phases" id="phases"></div>
<p class="muted" style="font-size:12px">{Q['phase_note']}. 골반이 가장 빠르게 올라가는 속도 {QK['pelvis_vy_max_m_s']:.2f} m/s({QK['pelvis_vy_max_pct']}%), 몸통 최대 숙임 {QK['trunk_lean_max_deg']:.0f}°({QK['trunk_lean_max_pct']}%, 수직 기준).</p>

<h2>핵심 순간과 근육군 <span class="tag">환자 설명용 · 3D 뷰어 연동</span></h2>
<p class="sub">뷰어의 <b>환자 설명 모드</b>(쉬운 말·큰 글씨·0.25배속)에서 핵심 순간 버튼을 누르면 그 순간에서 멈추고 해당 근육군만 색이 남습니다. 아래 링크는 그 장면으로 바로 열립니다.</p>
<div class="tablewrap"><table>
<tr><th>순간</th><th class="num">동작</th><th>강조 근육군</th><th>환자용 설명</th><th>뷰어</th></tr>
{km_rows_sts(STS_VIEWER)}</table></div>
<div class="note"><b>장면 코드 읽는 법</b> · 뷰어 주소 끝의 # 뒤가 장면 코드다. <code>simple</code> 환자 설명 모드 · <code>km</code>+순간({'/'.join(k['id'] for k in QKM)}) · <code>p41</code> 동작 41%에서 멈춤 · <code>g</code>+근육군(hipext/hipflex/hipabd/hipadd/kneeext/kneeflex/pf/df/shock/trunk/arm/foot) · <code>v</code>+시점(side/front/back/iso) · <code>s25</code> 0.25배속 · <code>play</code>/<code>pause</code> · <code>srcemg</code> EMG 측정값 · <code>srcso</code> 다리+체간 정적 최적화. 붙임표(-)로 이어 쓴다. 예: <a href="{STS_VIEWER}#simple-kmliftoff-vside-s25-pause">#simple-kmliftoff-vside-s25-pause</a>. 뷰어의 주황 화살표는 의자가 받치는 힘(재구성)이다.</div>

<h2>관절 운동학 (IK)</h2>
<p class="sub">앉은 자세에서 고관절 {aq['hip_flexion'][0]:.0f}°·무릎 {aq['knee_flexion'][0]:.0f}° 굽힘으로 시작한다. 몸통을 숙이면서 고관절이 {hfq:.0f}°({hfiq}%)까지 더 굽혀지고, 엉덩이가 떨어질 무렵 발목이 {dfq:.0f}° 배측굴곡({dfiq}%)으로 최대가 된 뒤 무릎과 고관절이 함께 펴진다. 끝에서 무릎 {aq['knee_flexion'][-1]:.0f}°, 고관절 {aq['hip_flexion'][-1]:.0f}°, 발목 {aq['ankle_dorsiflexion'][-1]:.0f}°. 데이터 제공자가 계산해 둔 관절각과 견주면 고관절·무릎·발목 r은 모두 0.97 이상이었다(좌표 정의가 달라 절대값은 몇 도씩 다름). 굴곡/배측굴곡 양(+). 호버로 값 확인.</p>
<div class="grid3" id="angleCharts"></div>

<h2>지면반력과 관절 모멘트 (ID)</h2>
<p class="sub">반력은 체중(BW), 모멘트는 체질량(N·m/kg, <b>한 다리</b>)으로 정규화. 모멘트는 내부(근육) 모멘트이며 굴곡/배측굴곡 양(+). 두 발 합친 수직 반력은 {ffiq}%에 {ffq:.2f} BW로 최대. 엉덩이가 떨어진 뒤 오른다리 최대값은 무릎 신전 <b>{kemq:.2f} N·m/kg({keiq}%)</b>, 고관절 신전 <b>{-hemq:.2f}({heiq}%)</b>, 발목 저측굴곡 {-pfmq:.2f}({pfiq}%); 왼다리는 무릎 신전 {kemlq:.2f}, 고관절 신전 {-hemlq:.2f}(좌우 분배 가정에 따름). 회색 구간(엉덩이가 떨어지기 전)의 고관절 모멘트는 의자 반력 재구성에 좌우된다.</p>
<div class="note">계산 구간 <b>{QS['cmc_window_s'][0]:.3f}–{QS['cmc_window_s'][1]:.3f} s</b>(그 밖의 처음과 끝은 가까운 값을 이어 표시). 품질: RRA 잔차 힘 RMS ≤ {rrq(RRq,FQ)} N, 잔차 모멘트 RMS ≤ {rrq(RRq,MQ)} N·m; CMC 잔차 힘 RMS ≤ {rrq(CRq,FQ)} N(최대 {rrq(CRq,FQ,'max')}), 잔차 모멘트 RMS ≤ {rrq(CRq,MQ)} N·m(최대 {rrq(CRq,MQ,'max')}), 예비 토크 최대 {RVq[rvkq]} N·m({rvkq.replace('_reserve','')}), 운동학 추적 RMS ≤ {QS['cmc_tracking_max_rms_deg']}°.</div>
<div class="grid2" id="forceCharts"></div>

<h2>근활성 추정 (CMC) <span class="tag">시뮬레이션 · 같은 시행 EMG와 대조</span></h2>
<p class="sub">Computed Muscle Control이 추정한 활성도(0~1). 광근 최대 {pkq['vasti'][0]:.2f}({pkq['vasti'][1]}%), 대퇴직근 {pkq['rect_fem'][0]:.2f}({pkq['rect_fem'][1]}%), 대둔근 {pkq['glut_max'][0]:.2f}({pkq['glut_max'][1]}%, EMG 없음), 전경골근 {pkq['tib_ant'][0]:.2f}({pkq['tib_ant'][1]}%), 비복근 {pkq['gastroc'][0]:.2f}({pkq['gastroc'][1]}%), 가자미근 {pkq['soleus'][0]:.2f}({pkq['soleus'][1]}%). 측정 EMG 최대 시점은 내측광근 {QMV['VM']['peak_pct']}%, 외측광근 {QMV['VL']['peak_pct']}%, 전경골근 {QMV['TA']['peak_pct']}%, 대퇴이두근 {QMV['BF']['peak_pct']}%. 엉덩이가 떨어지기 전의 고관절 근육 활성, 특히 대퇴직근은 위 특이사항에 적은 이유로 쓰지 말 것.</p>
<div class="grid3" id="actCharts"></div>

<h2>EMG 대조 (검증) <span class="tag">같은 피험자 · 같은 시행 · 오른쪽 12채널</span></h2>
<p class="sub">표면 EMG 포락선(측정)과 CMC 활성도(추정)를 겹쳤다. 두 신호는 <b>각각 자기 최대값으로 정규화</b>해 타이밍·모양만 비교한다. r = 피어슨 상관, 지연 = 교차상관 최대 지연(+면 CMC가 늦음), on/off 일치 = 각 신호 최대의 20 % 기준. r ≥ 0.5: {kl(goodq)}. r &lt; 0.2: {kl(poorq)}. 판단 불가: {kl(flatq)}(CMC가 0.05 미만으로 거의 일정해 r에 뜻이 없음). 짧은 동작(1.6 s) 한 번이라 r은 한두 개의 봉우리가 겹치는지로 정해진다.</p>
<div class="tiles" id="emgTiles"></div>
<div class="grid3" id="emgCharts"></div>
<div class="tablewrap"><table id="emgTable"></table></div>
<div class="note" id="emgNote"></div>
<h3>최대 수의 수축 대비 크기 (%MVC)</h3>
<p class="sub">같은 날 잰 근육별 최대 수의 수축(MVC)으로 나눈 값. {mvrow('VM')}, {mvrow('VL')}, {mvrow('TA')}, {mvrow('BF')} 순으로 크다. 피험자가 MVC를 얼마나 최대로 냈는지, 전극 위치와 관절 각도가 달라지는 영향이 있어 근력의 몇 %를 썼다는 뜻으로 바로 읽지 말 것.</p>
<div class="tablewrap"><table id="mvcTable"></table></div>
<div class="note"><b>다른 연구와 견주면</b> · Goulart 1999(건강한 성인 20명, 팔짱)에서 허리 척추세움근은 엉덩이가 떨어지기 평균 0.19초 전, 대퇴사두근은 0.10초 전, 햄스트링은 0.05초 전에 켜졌고 가자미근은 0.13초 뒤에 켜졌다. {ONTXT} Bryanton 2018의 젊은 성인 11명에서는 엉덩이를 뗀 뒤 대둔근의 평균 활동이 최대 수축의 약 13 %였다(그림에서 읽은 값). 이 카드의 대둔근은 EMG가 없는 모델 추정이고 같은 구간 평균이 {gmm:.2f}이다. 활성도와 %MVC는 같은 단위가 아니므로 크기 차례 정도만 견줄 수 있다.</div>

{TR5}<h2>위상별 해부학 표</h2>
<p class="sub">각 위상 중간 지점의 관절각(IK)과 CMC 상위 3개 근육군, 문헌 요약을 나란히 둠. 문헌은 다른 대상(노인 10명)과 다른 모델의 결과라 순서와 역할만 비교한다.</p>
<div class="tablewrap"><table id="phaseTable"></table></div>

<h2>근육 파라미터 (Rajagopal 2016) <span class="tag">모델 XML에서 자동 추출</span></h2>
<p class="sub">Hill형 근육 모델의 핵심 4개 파라미터와 기시·정지 분절(2016 일반 모델 값; 이 카드의 계산에는 Scale·근력 보정과 Lai 2017 개정값을 더 적용함). 열 머리글 클릭으로 정렬.</p>
<div class="filters" id="muscleFilters"></div>
<div class="tablewrap"><table id="muscleTable"></table></div>

<h2>임상 해석 메모</h2>
<ul style="font-size:14px">
 <li><b>몸통 숙이기 (0~{phq['FM']['end']}%)</b>: 몸통이 수직에서 {QK['trunk_lean_max_deg']:.0f}°까지 숙여지며 무게가 발 위로 옮겨 간다. 전경골근이 켜지며 정강이를 앞으로 잡는다(EMG 최대 {QMV['TA']['peak_mvc_pct']:.0f} %MVC, {QMV['TA']['peak_pct']}%). 환자가 뒤로 주저앉으면 다리 힘만이 아니라 <b>숙이는 양과 발 위치</b>를 먼저 볼 지점이다. 발을 뒤로 당겨 놓고 일어서면 고관절 최대 모멘트가 작아진다(Janssen 2002 종설).</li>
 <li><b>엉덩이 떼기 ({phq['MT']['start']}~{phq['MT']['end']}%)</b>: 두 발의 수직 반력이 {ffq:.2f} BW까지 오른다. 무릎 {aq['knee_flexion'][so]:.0f}°·고관절 {aq['hip_flexion'][so]:.0f}° 굽힌 자세에서 무릎 신전 {kemq:.2f}, 고관절 신전 {-hemq:.2f} N·m/kg(한 다리)이 거의 같은 때 필요하다. 이 순간이 가장 힘들다.</li>
 <li><b>펴서 일어서기 ({phq['EX']['start']}~{phq['EX']['end']}%)</b>: 무릎과 고관절을 함께 편다. 광근 EMG는 {QMV['VM']['peak_pct']}% 무렵 최대를 지나 줄고, 대퇴이두근은 뒤로 갈수록 커진다({QMV['BF']['peak_pct']}%). Caruthers 2016(젊은 건강인 모델 연구)에서는 대둔근이 가장 큰 힘을 냈고 가자미근이 몸을 위로 올리는 데 크게 기여했다. 이 카드의 자료에는 대둔근 EMG가 없어 이 점을 측정으로 확인하지 못했다.</li>
 <li><b>다 일어설 무렵</b>: 종아리의 활동은 작지만 이때 상대적으로 커진다(내측 비복근 최대 {QMV['GASMED']['peak_mvc_pct']:.0f} %MVC, {QMV['GASMED']['peak_pct']}%). 기립성 어지럼이나 균형 문제가 있는 환자는 일어선 뒤 바로 걷기 전에 멈추도록 교육할 지점.</li>
 <li><b>의자 높이</b>: 낮출수록 무릎 부담이 커진다. 무릎 높이의 115 %에서 65 %로 낮추면 최대 무릎 모멘트가 거의 두 배였고 고관절은 12 % 미만으로만 변했다(Rodosky 1989, 젊은 성인). 의자를 높이면 무릎 모멘트는 최대 60 %, 고관절은 최대 50 % 줄고, 팔걸이를 쓰면 고관절 모멘트가 약 50 % 줄 수 있다(Janssen 2002). 무릎이 아프거나 약한 환자의 운동 난도를 조절하는 손잡이로 쓸 수 있다.</li>
 <li><b>좌우 차이</b>: 건강한 젊은 사람도 근육 힘의 좌우 차이가 있었고(Caruthers 2016), 발을 앞뒤로 어긋나게 두면 좌우 모멘트가 달라진다(Gillette 2012). 만성 편마비 12명에서는 마비쪽 무릎 신전 모멘트가 작았고, 그 비대칭이 근력 비대칭과 강하게 관련됐다(Roy 2007). 이 카드의 좌우 값은 분배를 가정한 것이라 비교 기준으로 쓸 수 없다.</li>
 <li><b>천장관절</b>: 한쪽 천장관절 기능장애가 있는 여성 6명은 일어설 때 최대 고관절 모멘트가 안 아픈 쪽 0.75±0.22, 아픈 쪽 0.47±0.29 N·m/kg로 달랐고, 아픈 쪽 고관절을 덜 굽혔다(Capobianco 2018).</li>
 <li><b>모델·데이터 한계</b>: 한 사람의 한 번, 의자 반력 재구성, 좌우 분배 가정, 손으로 민 힘 모름, 요추 1관절. <b>관절각과 두 발 합친 반력</b>은 측정에 가깝게 읽고, <b>엉덩이가 떨어진 뒤의 모멘트</b>는 분배 가정을 감안해 읽고, <b>CMC 크기</b>는 EMG r이 낮은 근육에서 쓰지 말 것.</li>
</ul>

<h2>참고문헌</h2>
<ol class="ref">
 <li>Boo J, Seo D, Kim M, Koo S. Comprehensive human locomotion and electromyography dataset: Gait120. <i>Sci Data</i>. 2025;12:1023. <a href="https://doi.org/10.1038/s41597-025-05391-0">doi:10.1038/s41597-025-05391-0</a> — 이 카드의 동작 데이터(figshare <a href="https://doi.org/10.6084/m9.figshare.27677016">10.6084/m9.figshare.27677016</a>, CC BY 4.0). 건강한 남성 120명, 걷기·계단·경사·일어서기·앉기. 여기서는 구간을 잘라 새 좌표로 옮기고 다시 계산했다.</li>
 <li>Schenkman M, Berger RA, Riley PO, Mann RW, Hodge WA. Whole-body movements during rising to standing from sitting. <i>Phys Ther</i>. 1990;70(10):638-48. <a href="https://doi.org/10.1093/ptj/70.10.638">doi:10.1093/ptj/70.10.638</a> — 4위상 구분의 출처(건강인 9명).</li>
 <li>Janssen WGM, Bussmann HBJ, Stam HJ. Determinants of the sit-to-stand movement: a review. <i>Phys Ther</i>. 2002;82(9):866-79. <a href="https://pubmed.ncbi.nlm.nih.gov/12201801/">PMID 12201801</a> — 의자 높이·팔걸이·발 위치의 영향 종설.</li>
 <li>Rodosky MW, Andriacchi TP, Andersson GB. The influence of chair height on lower limb mechanics during rising. <i>J Orthop Res</i>. 1989;7(2):266-71. <a href="https://doi.org/10.1002/jor.1100070215">doi:10.1002/jor.1100070215</a> — 의자 높이 65~115 %에서 관절 모멘트.</li>
 <li>Millington PJ, Myklebust BM, Shambes GM. Biomechanical analysis of the sit-to-stand motion in elderly persons. <i>Arch Phys Med Rehabil</i>. 1992;73(7):609-17. <a href="https://pubmed.ncbi.nlm.nih.gov/1622314/">PMID 1622314</a> — 65~76세 10명의 근육이 켜지는 순서.</li>
 <li>Caruthers EJ, Thompson JA, Chaudhari AMW, Schmitt LC, Best TM, Saul KR, Siston RA. Muscle Forces and Their Contributions to Vertical and Horizontal Acceleration of the Center of Mass During Sit-to-Stand Transfer in Young, Healthy Adults. <i>J Appl Biomech</i>. 2016;32(5):487-503. <a href="https://doi.org/10.1123/jab.2015-0291">doi:10.1123/jab.2015-0291</a> — 근육별 힘과 몸 중심 가속 기여(모델).</li>
 <li>Gillette JC, Stevermer CA. The effects of symmetric and asymmetric foot placements on sit-to-stand joint moments. <i>Gait Posture</i>. 2012;35(1):78-82. <a href="https://doi.org/10.1016/j.gaitpost.2011.08.010">doi:10.1016/j.gaitpost.2011.08.010</a></li>
 <li>Roy G, Nadeau S, Gravel D, Piotte F, Malouin F, McFadyen BJ. Side difference in the hip and knee joint moments during sit-to-stand and stand-to-sit tasks in individuals with hemiparesis. <i>Clin Biomech (Bristol)</i>. 2007;22(7):795-804. <a href="https://doi.org/10.1016/j.clinbiomech.2007.03.007">doi:10.1016/j.clinbiomech.2007.03.007</a></li>
 <li>Capobianco RA, Feeney DF, Jeffers JR, Nelson-Wong E, Morreale J, Grabowski AM, Enoka RM. Patients with sacroiliac joint dysfunction exhibit altered movement strategies when performing a sit-to-stand task. <i>Spine J</i>. 2018;18(8):1434-40. <a href="https://doi.org/10.1016/j.spinee.2018.03.008">doi:10.1016/j.spinee.2018.03.008</a> — 환자 6명, 대조군 6명.</li>
 <li>Harrington ME, et al. Prediction of the hip joint centre in adults, children and patients with cerebral palsy based on magnetic resonance imaging. <i>J Biomech</i>. 2007;40(3):595-602. <a href="https://doi.org/10.1016/j.jbiomech.2006.02.003">doi:10.1016/j.jbiomech.2006.02.003</a> — 고관절 중심 회귀식.</li>
 <li>Goulart FR, Valls-Solé J. Patterned electromyographic activity in the sit-to-stand movement. <i>Clin Neurophysiol</i>. 1999;110(9):1634-40. <a href="https://doi.org/10.1016/S1388-2457(99)00109-1">doi:10.1016/S1388-2457(99)00109-1</a> — 허리·다리 근육이 켜지는 시각.</li>
 <li>Bryanton MA, Bilodeau M. The influence of knee extensor fatigue on lower extremity muscle activity during chair rise in young and older adults. <i>Eur J Appl Physiol</i>. 2019;119(1):61-71. <a href="https://doi.org/10.1007/s00421-018-3999-4">doi:10.1007/s00421-018-3999-4</a> — 대둔근 크기(%MVC).</li>
 <li>Rajagopal A, Dembia CL, DeMers MS, Delp DD, Hicks JL, Delp SL. Full-Body Musculoskeletal Model for Muscle-Driven Simulation of Human Gait. <i>IEEE Trans Biomed Eng</i>. 2016;63(10):2068-79. <a href="https://doi.org/10.1109/TBME.2016.2586891">doi:10.1109/TBME.2016.2586891</a> — 근골격 모델.</li>
 <li>Lai AKM, Arnold AS, Wakeling JM. Why are Antagonist Muscles Co-activated in My Simulation? A Musculoskeletal Model for Analysing Human Locomotor Tasks. <i>Ann Biomed Eng</i>. 2017;45(12):2762-74. <a href="https://doi.org/10.1007/s10439-017-1920-7">doi:10.1007/s10439-017-1920-7</a> — 깊은 굽힘에서 수동 장력을 줄인 개정 근육 값.</li>
 <li>Uhlrich SD, Jackson RW, Seth A, Kolesar JA, Delp SL. Muscle coordination retraining inspired by musculoskeletal simulations reduces knee contact force. <i>Sci Rep</i>. 2022;12:9842. <a href="https://doi.org/10.1038/s41598-022-13386-9">doi:10.1038/s41598-022-13386-9</a> — 공개된 개정 모델 파일(RajagopalLaiUhlrich2023)의 두 번째 출처.</li>
 <li>Handsfield GG, Meyer CH, Hart JM, Abel MF, Blemker SS. Relationships of 35 lower limb muscles to height and body mass quantified using MRI. <i>J Biomech</i>. 2014;47(3):631-8. <a href="https://doi.org/10.1016/j.jbiomech.2013.12.002">doi:10.1016/j.jbiomech.2013.12.002</a> — 근력 보정 {fsq}배의 근거.</li>
 <li>Hicks JL, Uchida TK, Seth A, Rajagopal A, Delp SL. Is my model good enough? Best practices for verification and validation of musculoskeletal models and simulations of movement. <i>J Biomech Eng</i>. 2015;137(2):020905. <a href="https://doi.org/10.1115/1.4029304">doi:10.1115/1.4029304</a> — 잔차·예비 토크·EMG 대조 기준.</li>
 {REF_TRUNK} <li>BodyParts3D, The Database Center for Life Science (DBCLS). <a href="https://lifesciencedb.jp/bp3d/">lifesciencedb.jp/bp3d</a> · CC BY-SA 2.1 JP — 3D 뷰어의 근육·몸통·팔 뼈 메시.</li>
</ol>

<h2>이 카드를 다른 동작으로 복제하려면</h2>
<ol style="font-size:14px">
 <li><b>시행 고르기</b>: 마커 빈칸, 엉덩이가 떨어지는 시점, 발 움직임, EMG 상태로 후보를 거른다(sts/survey_sts.py). 같은 사람이 같은 의자에 앉는 반대 방향 동작은 <a href="{SIT_CARD_URL}">앉기 카드</a>(Card 06)에 있다.</li>
 <li><b>내보내기·Scale·IK</b>: sts/export_gait120.py → sts/make_scale_ik_sts.py → sts/check_ik_sts.py(데이터 제공자의 관절각과 비교).</li>
 <li><b>재지 않은 힘</b>: 의자나 손잡이처럼 반력판이 없는 접촉은 역동역학의 남는 힘으로 재구성하고, 접촉이 없는 구간의 남는 힘으로 스스로 검사해 카드에 적는다(sts/reconstruct_seat_sts.py).</li>
 <li><b>파이프라인</b>: sts/make_dynamics_sts.py → rajagopal_sim/run_pipeline_sts.py(RRA ×3 → 근력 보정 → 근육 값 개정 rajagopal_sim/refine_muscles_lai.py → CMC → ID) → sts/finish_sts.sh → build_cards.py.</li>
</ol>

<footer>데이터와 모델은 각 저작권자의 공개 라이선스를 따름(Gait120: CC BY 4.0). 이 카드의 수치는 공개 데이터셋 피험자 1명의 한 동작이며 규준치가 아님.</footer>
</div>
<div class="tip" id="tip"></div>
<script id="data" type="application/json">{json.dumps(Q,ensure_ascii=False).replace('</','<\\/')}</script>
{JS}
</body>
</html>
'''
(HOME/'card_sts').mkdir(exist_ok=True)
(HOME/'card_sts/index.html').write_text(STS_HTML,encoding='utf-8'); print('sts card',len(STS_HTML),'bytes')
