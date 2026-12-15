# -*- coding: utf-8 -*-
# Card 03b: stair descent with measured trunk and arms (Lencioni 2019 open dataset). Executed from build_cards.py (shares its namespace:
# css, JS, trunk_section, TRUNK_NOTE, REF_TRUNK, WALK_CARD, RUN_CARD, STAIRS_CARD, STAIRS_VIEWER, HOME, json, re).
SD2=json.load(open(HOME/'card_data_stairs2.json')); _AU2=json.load(open(HOME/'stairs_lencioni/artifact_urls.json')) if (HOME/'stairs_lencioni/artifact_urls.json').exists() else {'viewer':'STAIRS2_VIEWER_URL','card':'STAIRS2_CARD_URL'}
STAIRS2_VIEWER=_AU2['viewer']; STAIRS2_CARD=_AU2['card']
SS2=SD2['simulation']; SC2=SD2['source']['cycle']; STK2=SD2['stairs']; SE2=SD2['emg']; STO2=SD2['trunk_so']; SG2=STK2['geometry']; LG=STK2['left_grf_reconstruction']; CK=LG['selfcheck_right_single_support']; SUBJ=STK2['subject']; AST=STK2['authors_spatiotemporal']
SK2=json.load(open(HOME/'stairs_lencioni/scale_ik_summary_stairs2.json')); LR2=SK2['angle_ranges_deg']; STP2=SK2['standing_pose_deg']
_SM2=json.load(open(HOME/'viewer_stairs2/motion.json')); SKM2=_SM2['meta']['km']
GKO2={'pf':'비복근 · 가자미근 · 비골근 (종아리, 늘어나면서 버티기)','shock':'대퇴사두근 · 중둔근 · 전경골근 (충격 흡수)','hipabd':'중둔근 · 대퇴근막장근 (골반 잡기)','kneeext':'대퇴사두근 (늘어나면서 브레이크)','kneeflex':'햄스트링 · 박근 (무릎 접기)','swing':'장요근 · 대퇴직근 · 전경골근 (다리 보내기)','trunk':'척추기립근 · 다열근 · 복근 (움직임 측정 · 활성은 모델 추정 SO)'}
def km_rows_stairs2(V): return ''.join(f'<tr><td><b>{k["ko"]}</b></td><td class="num">{k["pct"]}%</td><td>{GKO2.get(k["group"],k["group"])}</td><td>{k["desc"]}</td><td><a href="{V}#simple-km{k["id"]}{"-srcso" if k["id"]=="trunk" else ""}">열기</a></td></tr>\n' for k in SKM2)
def mx2(a): v=[(x,i) for i,x in enumerate(a) if x is not None]; return max(v)
def mn2(a): v=[(x,i) for i,x in enumerate(a) if x is not None]; return min(v)
A2=SD2['angles']; M2=SD2['moments_Nm_per_kg']; TM2=SD2['trunk_moments_Nm_per_kg']; EC2=SE2['channels']
g1,gi=mx2(SD2['grf_BW']['vertical']); kem,kei=mx2(M2['knee_extension_moment']); pfm,pfi=mn2(M2['ankle_dorsiflexion_moment']); hfm,hfi=mx2(M2['hip_flexion_moment']); hem,hei=mn2(M2['hip_flexion_moment'])
kfa,kfi=mx2(A2['knee_flexion']); hfa,hfai=mx2(A2['hip_flexion']); dfa,dfi=mx2(A2['ankle_dorsiflexion']); pfa,pfai=mn2(A2['ankle_dorsiflexion']); kmin,kmini=mn2(A2['knee_flexion'])
lex_max,lexi=mx2(A2['lumbar_extension']); lex_min,lexmi=mn2(A2['lumbar_extension']); lb_max,_=mx2(A2['lumbar_bending']); lb_min,_=mn2(A2['lumbar_bending']); lr_max,_=mx2(A2['lumbar_rotation']); lr_min,_=mn2(A2['lumbar_rotation'])
lmx,lmxi=mx2(TM2['lumbar_extension_moment']); lmn,lmni=mn2(TM2['lumbar_extension_moment']); lbm=max(abs(mx2(TM2['lumbar_bending_moment'])[0]),abs(mn2(TM2['lumbar_bending_moment'])[0])); lrm=max(abs(mx2(TM2['lumbar_rotation_moment'])[0]),abs(mn2(TM2['lumbar_rotation_moment'])[0]))
ph2={p['abbr']:p for p in SD2['phases']}; stp2=SC2['stance_pct']; lhs2=round((SC2['contralateral_HS'][0]-SC2['HS'])/SC2['duration_s']*100); lto2=round((SC2['contralateral_TO'][0]-SC2['HS'])/SC2['duration_s']*100)
act2=SD2['activation']; apk2={k:mx2(v) for k,v in act2.items()}
emg_pk2={c:int(max((x if x is not None else -1,i) for i,x in enumerate(EC2[c]['cycle_emg']))[1]) for c in EC2}
cmcR2=SS2['cmc_residuals']; rraR2=SS2['rra_residuals']
TG=STO2['groups']; er=TG['erector_lt']; il=TG['erector_il']; mf=TG['multifidus']; abd=[(TG[g][s]['peak'],g,s,TG[g][s]['peak_pct']) for g in ('rect_abd','int_obl','ext_obl','trans_abd') for s in ('r','l')]; abmax=max(abd)
GN={'rect_abd':'복직근','int_obl':'내복사근','ext_obl':'외복사근','trans_abd':'복횡근'}; RES=STO2['lumbar_reserve_Nm']; resmax=max(RES['lumbar_ext']['max'],RES['lumbar_bend']['max'],RES['lumbar_rot']['max'])
TRUNK_NOTE['stairs2']=(f"<b>읽는 법</b> · 이 시행은 <b>몸통·팔 마커가 있어</b> 요추 각도가 측정값이다(골반 기준 몸통 굽힘 {-lex_max:.0f}~{-lex_min:.0f}°, 옆 굽힘 {lb_min:.0f}~{lb_max:.0f}°, 회전 {lr_min:.0f}~{lr_max:.0f}°; 기립 자세에서 {-STP2['lumbar_extension']:.0f}° 굽힘). "
 f"요추 모멘트는 신전 최대 {lmx:.2f} N·m/kg({lmxi}%), 측굴 최대 {lbm:.2f}, 회전 {lrm:.2f}로 걷기(0.40 / 0.33 / 0.19)보다 크고 달리기(1.34 / 1.08 / 0.55)보다 작다. 그 위에서 돌린 정적 최적화의 체간 활성도는 최장근 R {er['r']['peak']:.2f}({er['r']['peak_pct']}%) / L {er['l']['peak']:.2f}({er['l']['peak_pct']}%), 장늑근 R {il['r']['peak']:.2f} / L {il['l']['peak']:.2f}, 다열근 R {mf['r']['peak']:.2f} / L {mf['l']['peak']:.2f}, 가장 큰 복근은 {GN[abmax[1]]} {'R' if abmax[2]=='r' else 'L'} {abmax[0]:.2f}({abmax[3]}%). SO가 남긴 요추 예비 토크는 최대 {resmax:.1f} N·m. "
 "Camargo 계단 카드(몸통 고정)와 달리 이 값들은 실제 몸통 움직임에 대한 추정이지만, <b>이 데이터셋에는 체간 EMG가 없어 측정으로 검증하지 않았다</b>. "
 "<b>한계</b> · 보행 카드와 같음(단일 요추 관절, 중립 자세 경로, 공동수축 과소추정, 광배근 제외, 극근은 최장근 값으로 대체, 대요근 중복) + 왼발 반력이 재구성값이라 왼발 지지 구간(0~"+f"{lto2}%, {lhs2}~100%)의 체간 모멘트·활성도는 그만큼 흔들림, 몸통 마커가 피부 위 6개(뺨 2·C7·등·어깨 2)라 요추 분절 움직임은 알 수 없음.")
STAIRS2_HTML=f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>계단 내려가기 II 카드 (몸통·팔 측정) · Motion EMG Archive</title>
<meta name="claude:search" content="계단 내려가기(stair descent) 한 걸음을 OpenSim Rajagopal 2016 모델과 Lencioni 2019 공개 데이터셋(Sci Data, figshare, CC BY 4.0; 피험자 Subject22, LAMB 마커 29개(머리·몸통·팔 포함)·반력판·표면 EMG 8채널)으로 정리한 동작 해부학 카드 03b. 몸통과 팔을 측정값으로 움직인 계단 내려가기, 왼발 반력 재구성(질량중심 가속도), OpenSim 4.6 Scale·IK·RRA·CMC·ID, McFadyen & Winter 1988 5위상, 관절각·요추 각도·모멘트·지면반력·근활성 곡선, CMC-EMG 대조 신뢰도 표, 체간 SO 추정, 계단이 그려진 3D 뷰어 링크. stair descent card with measured trunk and arms, Lencioni dataset, EMG validation.">
{css}
</head>
<body>
<div class="wrap">
<header>
 <div>
  <div class="kicker">Motion EMG Archive · Card 03b</div>
  <h1>계단 내려가기 II (Stair descent · 몸통·팔 측정)</h1>
  <p class="sub">공개 계단 보행 데이터셋(Lencioni 2019, Sci Data, CC BY 4.0) + OpenSim 공개 모델로 만든 동작 해부학 카드 · 머리·몸통·팔 마커가 있어 <b>전신 움직임을 측정값으로 계산</b> · 다리 근활성은 같은 시행의 EMG 8채널과 대조 · 왼발 반력은 재구성 · 템플릿 v0.3 · 2026-12-13</p>
 </div>
 <div style="display:flex;gap:8px;flex-wrap:wrap"><a class="btn" href="{STAIRS2_VIEWER}" style="text-decoration:none">3D 뷰어 열기</a><a class="btn" href="{STAIRSUP2_CARD}" style="text-decoration:none">계단 오르기 II 카드 (같은 사람)</a><a class="btn" href="{STAIRS_CARD}" style="text-decoration:none">계단 카드 (Camargo)</a><a class="btn" href="{WALK_CARD}" style="text-decoration:none">보행 카드</a><a class="btn" href="{RUN_CARD}" style="text-decoration:none">달리기 카드</a><button class="btn" id="themeBtn">다크/라이트</button><button class="btn" id="copyBtn">JSON 복사</button></div>
</header>

<div class="src">
 <b>재료</b> · 3D 애니메이션: <a href="{STAIRS2_VIEWER}">계단 내려가기 3D 뷰어 II</a> (두 단 계단을 논문 치수대로 그리고, OpenSim이 계산한 뼈 자세와 근육 경로로 재생; 하지 근육은 BodyParts3D 해부 메시를 경로에 맞춰 변형, <b>몸통·팔은 마커로 측정한 움직임</b>, 허리·배 근육 색은 정적 최적화 추정, 팔 근육은 활성도 없음) · 해부학 파라미터: <b>Rajagopal 2016 full-body model</b> ·
 동작 데이터: <b>Lencioni 등 2019</b> 공개 데이터셋(Sci Data; figshare, CC BY 4.0) 피험자 <b>Subject{SUBJ['id']}</b> — 걷기·달리기·Camargo 계단 카드와 <b>다른 사람</b>(남, {SUBJ['age']}세, 키 {SUBJ['height_m']*100:.0f} cm, 체중 {SUBJ['mass_kg']:.0f} kg 실측; RRA 질량 보정 뒤 {SS2['mass_kg']} kg) · 두 단 나무 계단(단 높이 {SG2['riser_m']*100:.0f} cm, 첫 단 디딤판 {SG2['tread_m']*100:.0f} cm, 반력판은 첫 단 아래 하나) 내려가기 시행 StepDown 49 · 마커 200 Hz(LAMB 프로토콜 29개: 뺨 2·C7·등·어깨 2·팔꿈치 2·손목 2 + 하지 18) · 반력 800 Hz · 표면 EMG 오른쪽 8채널 800 Hz. OpenSim 4.6으로 Scale → IK → RRA ×3 → 근력 {SS2['pipeline'].split('근력 ')[1].split('배')[0]}배 보정 → CMC → ID 직접 계산 ·
 오른발 주기 기준: <b>1단(반력판) 접지 {SC2['HS']} s → 바닥 접지 {SC2['HS_next']} s</b> ({SC2['duration_s']} s · toe-off {SC2['TO']} s = {stp2}%; 왼발은 2단 → 바닥) · 위상 구분: McFadyen & Winter 1988의 5단계를 이 피험자의 사건으로 나눔(아래) · 저자 보고 속도 {AST['speed_m_s']:.2f} m/s, 분속 {AST['cadence']:.0f}
</div>

<h2>이 데이터의 특이사항 <span class="tag">읽기 전에</span></h2>
<ul style="font-size:14px">
 <li><b>몸통·팔이 측정값</b>: 이 데이터셋은 머리(뺨 2)·C7·등(흉추 후만 꼭지)·어깨·팔꿈치·손목 마커가 있어 요추 3자유도와 어깨·팔꿈치를 자유롭게 두고 IK를 풀었다(손목만 마커가 없어 고정). Camargo 계단 카드(Card 03)에서 몸통·팔을 골반에 고정하고 화면 동작을 합성했던 한계가 여기서는 없다. 단, 모델의 요추는 한 관절(골반–몸통)이고 몸통 마커는 피부 위 6개라 분절별 척추 움직임은 아니며, 기립 자세(데이터셋 standing trial)에서 몸통은 골반 기준 {-STP2['lumbar_extension']:.0f}° 굽힘, 팔꿈치 {STP2['elbow_flex_r']:.0f}°였다.</li>
 <li><b>왼발 반력은 재구성값</b>: 반력판이 첫 단 아래 하나뿐이라 오른발(1단) 반력만 측정됐다. 왼발이 2단에 있는 0~{lto2}%와 바닥에 닿은 {lhs2}~100%의 왼발 반력은 <b>전신 질량중심 가속도</b>(모델 질량 분포 + IK, 6 Hz 저역통과)에서 F<sub>왼</sub> = m(a<sub>COM</sub>+g) − F<sub>오른</sub>으로 재구성했고, 압력중심은 2단에서는 발 앞부분(엄지·5번 발허리 중점), 바닥에서는 측정한 오른발 압력중심 궤적을 발 좌표계로 옮겨 넣었다. 같은 식을 오른발 단독 지지 구간({CK['window_s'][0]}–{CK['window_s'][1]} s)에 적용해 측정값과 비교하면 수직력 RMS 오차 {CK['rms_N'][1]} N(체중의 {CK['rms_pctBW'][1]}%), 앞뒤 {CK['rms_N'][0]} N, 좌우 {CK['rms_N'][2]} N(치우침 {CK['bias_N'][1]} N). 재구성한 왼발 수직력 최대 {LG['left_peak_Fy_BW']:.2f} BW, 두 발 합 {LG['total_Fy_min_BW']:.2f}~{LG['total_Fy_max_BW']:.2f} BW. 오른발 주기의 오른발 반력(1단)은 전부 측정값이다.</li>
 <li><b>반력판 압력중심 보정</b>: 데이터셋의 압력중심은 반력판 평면(단 윗면보다 18 cm 아래) 기준이라 단 윗면으로 옮겼다(P = P<sub>판</sub> + h·(F<sub>x</sub>,0,F<sub>z</sub>)/F<sub>y</sub>, h = 0.18 m).</li>
 <li><b>주기 끝</b>: 데이터셋의 한 시행은 반력판 접지에서 시작해 다음 접지 뒤 조금까지(총 {AST['t_end_authors']-SC2['HS']:.2f} s)이고, 다음 접지는 바닥이라 반력판이 없어 발끝 마커로 바닥 접지({SC2['HS_next']} s)를 정했다. 저자들의 스트라이드 끝(마커 기준보다 0.11 s 뒤)과 다르므로 저자 평균 곡선과 백분율이 조금 어긋난다.</li>
 <li><b>EMG 정규화</b>: 한 시행에 한 걸음만 있어 각 채널을 <b>이 걸음 안의 최대값</b>으로 정규화했다(걷기·달리기 카드는 시행 최대). 채널은 전경골근·가자미근·내측 비복근·장비골근·대퇴직근·내측광근·대퇴이두근·대둔근(오른쪽)이고 체간·중둔근 EMG는 없다.</li>
 <li><b>잔차</b>: RRA 뒤 골반 잔차 모멘트 RMS {max(v['rms'] for k,v in rraR2.items() if k in ('MX','MY','MZ')):.1f} N·m(최대 {max(v['max'] for k,v in rraR2.items() if k in ('MX','MY','MZ')):.0f}), 잔차 힘 RMS {max(v['rms'] for k,v in rraR2.items() if k in ('FX','FY','FZ')):.1f} N. 큰 값이 있으면 두 발이 함께 땅에 있는 구간(재구성 반력)과 관련이 있다.</li>
 <li><b>EMG 대조</b>: 오른쪽 8근육 r 평균 {SE2['summary']['r_mean']:.2f}(걷기 0.43, 달리기 0.23, Camargo 계단 {STAIRS_R_MEAN:.2f}). 근육별 값은 아래 EMG 절.</li>
</ul>

<h2>주기 요약</h2>
<div class="tiles" id="tiles"></div>
<div class="phbar"><span>입각기 (stance) {stp2}% · 지면반력 기준</span><span>유각기 {round(100-stp2,1)}%</span></div>
<div class="phases" id="phases"></div>
<p class="muted" style="font-size:12px">{SD2['phase_note']}. 한 주기에 한 단({SS2['cycle_descent_m']*100:.0f} cm)을 내려가며 앞으로 {SS2['cycle_advance_m']:.2f} m 나아간다(첫 단 디딤판 {SG2['tread_m']*100:.0f} cm 뒤 바닥). 두 발이 함께 땅에 있는 구간은 0~{lto2}%와 {lhs2}~{round(stp2)}%.</p>

<h2>핵심 순간과 근육군 <span class="tag">환자 설명용 · 3D 뷰어 연동</span></h2>
<p class="sub">환자에게 보여줄 때는 뷰어의 <b>환자 설명 모드</b>(쉬운 말·큰 글씨·0.25배속)를 켜고 핵심 순간 버튼을 누르면 그 순간에서 멈추고 해당 근육군만 색이 남습니다. 아래 링크는 그 장면으로 바로 열립니다. 이 뷰어에서는 몸통과 팔이 측정값대로 움직이고, 허리·배 근육 색은 모델 추정(SO)입니다.</p>
<div class="tablewrap"><table>
<tr><th>순간</th><th class="num">오른발 주기</th><th>강조 근육군</th><th>환자용 설명</th><th>뷰어</th></tr>
{km_rows_stairs2(STAIRS2_VIEWER)}</table></div>
<div class="note"><b>장면 코드 읽는 법</b> · 뷰어 주소 끝의 # 뒤가 장면 코드다. <code>simple</code> 환자 설명 모드 · <code>km</code>+순간(land/accept/balance/lower/handoff/pull/place/trunk) · <code>p47</code> 주기 47%에서 멈춤 · <code>g</code>+근육군(hipext/hipflex/hipabd/hipadd/kneeext/kneeflex/pf/df/shock/swing/trunk/arm/foot) · <code>v</code>+시점(side/front/back/iso) · <code>s25</code> 0.25배속 · <code>play</code>/<code>pause</code> · <code>srcso</code> 다리+체간 정적 최적화 활성도 · <code>srcemg</code> EMG 측정값. <code>L1</code>/<code>L2</code> 겉층/중간층까지 벗기기(깊은 근육 드러냄) · <code>ghost</code> 벗긴 근육을 반투명으로 남김 · <code>iso.soleus_r.soleus_l</code> 고른 근육만 보기(<code>hide.</code>는 고른 근육 숨기기 · 근육 키는 뷰어 '근육 고르기·벗기기' 패널에서 복사). 붙임표(-)로 이어 쓴다. 예: <a href="{STAIRS2_VIEWER}#simple-kmtrunk-vback-srcso-s25-pause">#simple-kmtrunk-vback-srcso-s25-pause</a>. 뷰어의 '링크 복사' 버튼이 지금 장면의 코드를 만들어 준다. 인터넷이 없는 곳에서는 오프라인 묶음 파일(stairs2_viewer_offline.html) 하나로 같은 기능을 쓴다.</div>

<h2>관절 운동학 (IK)</h2>
<p class="sub">마커 데이터 역운동학(데이터셋 기립 시행으로 Scale 후 IK, 마커 RMS 오차 {SS2['ik_marker_rms_cm']} cm) 결과. 모두 오른쪽 다리, 굴곡/배측굴곡 양(+). 접지 순간 발목 {A2['ankle_dorsiflexion'][0]:.0f}°, 무릎 {A2['knee_flexion'][0]:.0f}°, 고관절 {A2['hip_flexion'][0]:.0f}°. 입각기에 발목은 {dfa:.0f}° 배측굴곡({dfi}%)까지, 무릎은 toe-off 직전 {A2['knee_flexion'][round(stp2)]:.0f}°까지 굽혀지고 유각 최대 {kfa:.0f}°({kfi}%). 발을 놓기 전 발목 {A2['ankle_dorsiflexion'][95]:.0f}°({pfai}%에 최소 {pfa:.0f}°). <b>요추(골반–몸통) 각도도 측정값</b>: 몸통 굽힘 {-lex_max:.0f}~{-lex_min:.0f}°(아래 체간 절). 저자들의 LAMB 관절각(같은 시행, 다른 관절 좌표 정의)과 기립 자세 기준으로 비교하면 고관절 RMS 1.5°, 무릎 2.1°, 발목 4.7°, 골반 경사 0.9°(r 0.94~1.00). 호버로 값 확인.</p>
<div class="grid3" id="angleCharts"></div>

<h2>지면반력과 관절 모멘트 (ID)</h2>
<p class="sub">지면반력은 체중(BW)으로, 모멘트는 체질량(N·m/kg)으로 정규화. 모멘트는 내부(근육) 모멘트이며 굴곡/배측굴곡 양(+). 오른발 수직 반력(측정)은 접지 뒤 {gi}%에 {g1:.2f} BW로 솟고(걷기의 1.1~1.2 BW보다 큼), 무릎 신전 모멘트는 천천히 내리는 구간 {kei}%에 <b>{kem:.2f} N·m/kg</b>로 걷기(0.74)의 약 {kem/0.74:.1f}배(Camargo 계단 2.15, 달리기 3.2). 발목 저측굴곡 모멘트 최대 {-pfm:.2f} N·m/kg({pfi}%). 고관절은 굴곡 모멘트 최대 {hfm:.2f} N·m/kg({hfi}%), 신전 최대 {-hem:.2f}({hei}%).</p>
<div class="note">관절 모멘트(ID)와 근활성(CMC)은 RRA로 다듬은 구간 <b>{SS2['cmc_window_s'][0]:.3f}–{SS2['cmc_window_s'][1]:.3f} s</b>에서 계산했다(CMC 결과는 {SS2['cmc_window_s'][0]:.3f} s부터 나와 주기 첫 {SS2['cmc_stitch_pct']}%는 주기 끝의 값으로 이어 붙였고 그래프에 '이음새'로 표시; ID는 첫 {SS2['id_stitch_pct']}%). 오른발 입각기의 오른다리 모멘트는 측정 반력만 쓰므로 왼발 재구성의 영향을 받지 않는다. 품질: RRA 잔차 힘 RMS ≤ {max(v['rms'] for k,v in rraR2.items() if k in ('FX','FY','FZ'))} N, 잔차 모멘트 RMS ≤ {max(v['rms'] for k,v in rraR2.items() if k in ('MX','MY','MZ'))} N·m(최대 {max(v['max'] for k,v in rraR2.items() if k in ('MX','MY','MZ'))}); CMC 잔차 힘 RMS ≤ {max(v['rms'] for k,v in cmcR2.items() if k in ('FX','FY','FZ'))} N(최대 {max(v['max'] for k,v in cmcR2.items() if k in ('FX','FY','FZ'))}), 잔차 모멘트 RMS ≤ {max(v['rms'] for k,v in cmcR2.items() if k in ('MX','MY','MZ'))} N·m(최대 {max(v['max'] for k,v in cmcR2.items() if k in ('MX','MY','MZ'))}), 예비 토크 최대 {max(SS2['cmc_reserve_max_Nm'].values())} N·m, 운동학 추적 RMS ≤ {SS2['cmc_tracking_max_rms_deg']}°.</div>
<div class="grid2" id="forceCharts"></div>

<h2>근활성 추정 (CMC) <span class="tag">시뮬레이션 · 같은 시행 EMG와 대조</span></h2>
<p class="sub">Computed Muscle Control이 추정한 활성도(0~1). 근육군은 모델 내 분할 근육을 평균. CMC는 대퇴직근을 최대 {apk2['rect_fem'][0]:.2f}({apk2['rect_fem'][1]}%), 광근 {apk2['vasti'][0]:.2f}({apk2['vasti'][1]}%), 비복근 {apk2['gastroc'][0]:.2f}({apk2['gastroc'][1]}%), 가자미근 {apk2['soleus'][0]:.2f}({apk2['soleus'][1]}%), 전경골근 {apk2['tib_ant'][0]:.2f}({apk2['tib_ant'][1]}%)로 배분했다. 측정 EMG의 최대 시점은 내측광근 {emg_pk2['VM']}%, 대퇴직근 {emg_pk2['RF']}%, 내측 비복근 {emg_pk2['GASMED']}%, 가자미근 {emg_pk2['SOL']}%, 전경골근 {emg_pk2['TA']}%, 대퇴이두근 {emg_pk2['BF']}%, 장비골근 {emg_pk2['PL']}%, 대둔근 {emg_pk2['GMAX']}%. 3D 뷰어의 다리 근육 색이 CMC 값이다 — 근육별 신뢰도는 아래 EMG 절의 r·지연으로 판단하고, 환자 설명에는 EMG 모드를 함께 쓸 것.</p>
<div class="grid3" id="actCharts"></div>

<h2>EMG 대조 (검증) <span class="tag">같은 피험자 · 같은 시행 · 오른쪽 8근육</span></h2>
<p class="sub">표면 EMG 포락선(측정)과 CMC 활성도(추정)를 주기 위에 겹쳤다. 두 신호는 <b>각각 자기 최대값으로 정규화</b>해 타이밍·모양만 비교한다(진폭 비교 아님). r = 피어슨 상관, 지연 = 교차상관 최대 지연(+면 CMC가 EMG보다 늦음), on/off 일치 = 각 신호 최대의 20% 기준 켜짐/꺼짐이 같은 시간 비율. 비교 구간 {SE2['window_s'][0]:.3f}–{SE2['window_s'][1]:.3f} s. r 평균 {SE2['summary']['r_mean']:.2f}(걷기 0.43, 달리기 0.23, Camargo 계단 {STAIRS_R_MEAN:.2f}). 장비골근(PL)은 모델의 perlong과 비교.</p>
<div class="tiles" id="emgTiles"></div>
<div class="grid3" id="emgCharts"></div>
<div class="tablewrap"><table id="emgTable"></table></div>
<div class="note" id="emgNote"></div>

{trunk_section('stairs2')}<h2>위상별 해부학 표</h2>
<p class="sub">각 위상 중간 지점의 관절각(IK)과 CMC 상위 3개 근육군, 그리고 문헌 EMG 기반 주동근(McFadyen & Winter 1988의 계단 내려가기 근전도 요약)을 나란히 둠. 두 열이 다른 곳이 "시뮬레이션 한계" 또는 "이 피험자 특성"으로 읽을 지점.</p>
<div class="tablewrap"><table id="phaseTable"></table></div>

<h2>근육 파라미터 (Rajagopal 2016) <span class="tag">모델 XML에서 자동 추출</span></h2>
<p class="sub">Hill형 근육 모델의 핵심 4개 파라미터와 기시·정지 분절(일반 모델 값, 이 피험자용 Scale·근력 보정 전). 열 머리글 클릭으로 정렬.</p>
<div class="filters" id="muscleFilters"></div>
<div class="tablewrap"><table id="muscleTable"></table></div>

<h2>임상 해석 메모</h2>
<ul style="font-size:14px">
 <li><b>닿기와 체중 받기 (0~{ph2['WA']['end']}%)</b>: 접지 때 발목 {A2['ankle_dorsiflexion'][0]:.0f}°, 발목 저측굴곡 모멘트 최대 {-pfm:.2f} N·m/kg({pfi}%) — 종아리가 늘어나면서 받는 첫 충격 흡수(EMG 내측 비복근 최대 {emg_pk2['GASMED']}%, 가자미근 {emg_pk2['SOL']}%). 수직 반력 {g1:.2f} BW({gi}%)와 무릎 신전 모멘트 {M2['knee_extension_moment'][gi]:.2f} N·m/kg. Riener 2002(같은 연구소, 경사별 계단)·McFadyen & Winter 1988의 그림과 같은 순서.</li>
 <li><b>앞으로 옮기기 ({ph2['FCN']['start']}~{ph2['FCN']['end']}%)</b>: 골반 높이가 거의 수평으로 머물고 한 다리로 선다. 고관절 {A2['hip_flexion'][min(99,ph2['FCN']['start']+5)]:.0f}°, 무릎 {A2['knee_flexion'][min(99,ph2['FCN']['start']+5)]:.0f}°. 몸통은 골반 기준 {-A2['lumbar_extension'][min(99,ph2['FCN']['start']+5)]:.0f}° 앞으로 굽힌 채다(측정값).</li>
 <li><b>천천히 내리기 ({ph2['CL']['start']}~{ph2['CL']['end']}%)</b>: 무릎이 {A2['knee_flexion'][ph2['CL']['start']]:.0f}°→{A2['knee_flexion'][round(stp2)]:.0f}°로 굽혀지며 몸을 바닥으로 내리고, 발목은 {dfa:.0f}° 배측굴곡({dfi}%)까지. 무릎 신전 모멘트 <b>{kem:.2f} N·m/kg({kei}%)</b>가 주기 최대 — 대퇴사두근의 원심성 브레이크(EMG 내측광근 최대 {emg_pk2['VM']}%). <b>무릎 앞 통증·사두근 약화에서 내려가기가 더 힘든 이유</b>가 이 숫자다. 반대 발이 {lhs2}%에 바닥에 닿은 뒤 {round(stp2)}%에 발을 뗀다.</li>
 <li><b>다리 당겨 넘기기 ({ph2['LP']['start']}~{ph2['LP']['end']}%)</b>: 무릎 최대 {kfa:.0f}°({kfi}%), 고관절 최대 {hfa:.0f}°({hfai}%). 전경골근(CMC {apk2['tib_ant'][0]:.2f} at {apk2['tib_ant'][1]}%, EMG 최대 {emg_pk2['TA']}%)이 발끝을 들어 단 모서리를 넘긴다. 대퇴이두근 EMG 최대 {emg_pk2['BF']}%. 발끝이 걸려 넘어지는 사고가 이 구간에서 나므로, 발목 배측굴곡·무릎 굴곡 가동범위를 환자에게 설명할 지점.</li>
 <li><b>발 놓기 ({ph2['FP']['start']}~100%)</b>: 무릎을 {A2['knee_flexion'][92]:.0f}°로 펴고 발목 {A2['ankle_dorsiflexion'][95]:.0f}°로 바닥을 찾는다. 장비골근 EMG 최대 {emg_pk2['PL']}% — 발을 놓기 전 발 바깥쪽을 잡아 안정시키는 근육.</li>
 <li><b>몸통·팔 (측정)</b>: 몸통은 한 주기 내내 골반 기준 {-lex_max:.0f}~{-lex_min:.0f}° 굽힌 채이고 옆 굽힘 {lb_min:.0f}~{lb_max:.0f}°, 회전 {lr_min:.0f}~{lr_max:.0f}°. 팔은 어깨 굽힘 {LR2['arm_flex_r'][0]:.0f}~{LR2['arm_flex_r'][1]:.0f}°(오른쪽), 팔꿈치 {LR2['elbow_flex_r'][0]:.0f}~{LR2['elbow_flex_r'][1]:.0f}°로 작게 흔든다. 요추 신전 모멘트 최대 {lmx:.2f} N·m/kg({lmxi}%). 체간 근활성(SO)은 위 체간 절 — 모델 추정이며 체간 EMG가 없어 검증하지 않았다.</li>
 <li><b>모델·데이터 한계</b>: 공개 데이터셋 피험자 1명의 한 걸음(다른 카드의 피험자와 다른 사람), 왼발 반력 재구성, 요추 1관절, 손목 고정, EMG는 걸음 안 최대로 정규화, EMG 대조 r 평균 {SE2['summary']['r_mean']:.2f}. Hicks 2015 원칙대로 <b>관절각·요추 각도·측정 반력·오른다리 모멘트</b>는 믿고 읽되, CMC 근활성 크기는 EMG r이 낮은 근육에서 쓰지 말고 체간 활성도는 추정값으로만 볼 것.</li>
</ul>

<h2>참고문헌</h2>
<ol class="ref">
 <li>Lencioni T, Carpinella I, Rabuffetti M, Marzegan A, Ferrarin M. Human kinematic, kinetic and EMG data during different walking and stair ascending and descending tasks. <i>Sci Data</i>. 2019;6:309. <a href="https://doi.org/10.1038/s41597-019-0323-z">doi:10.1038/s41597-019-0323-z</a> — 이 카드의 동작 데이터(figshare 컬렉션 <a href="https://doi.org/10.6084/m9.figshare.c.4494755">10.6084/m9.figshare.c.4494755</a>, CC BY 4.0; 피험자 Subject{SUBJ['id']}, StepDown 49). 50명(6~72세), 평지·발끝·발뒤꿈치 보행, 계단 오르내리기; LAMB 마커 29개(머리·몸통·팔 포함), 반력판 1개, EMG 8채널.</li>
 <li>Harrington ME, Zavatsky AB, Lawson SE, Yuan Z, Theologis TN. Prediction of the hip joint centre in adults, children and patients with cerebral palsy based on magnetic resonance imaging. <i>J Biomech</i>. 2007;40(3):595-602. <a href="https://doi.org/10.1016/j.jbiomech.2006.02.003">doi:10.1016/j.jbiomech.2006.02.003</a> — 골반 마커로 고관절 중심을 추정하는 회귀식(Scale의 대퇴 길이 측정에 사용).</li>
 <li>McFadyen BJ, Winter DA. An integrated biomechanical analysis of normal stair ascent and descent. <i>J Biomech</i>. 1988;21(9):733-44. <a href="https://doi.org/10.1016/0021-9290(88)90282-5">doi:10.1016/0021-9290(88)90282-5</a> — 계단 오르내리기 위상 체계와 근전도·모멘트·파워 패턴.</li>
 <li>Riener R, Rabuffetti M, Frigo C. Stair ascent and descent at different inclinations. <i>Gait Posture</i>. 2002;15(1):32-44. <a href="https://doi.org/10.1016/s0966-6362(01)00162-x">doi:10.1016/s0966-6362(01)00162-x</a> — 경사(24·30·42°)별 관절각·모멘트·파워(같은 연구소의 선행 연구).</li>
 <li>Protopapadaki A, Drechsler WI, Cramp MC, Coutts FJ, Scott OM. Hip, knee, ankle kinematics and kinetics during stair ascent and descent in healthy young individuals. <i>Clin Biomech (Bristol)</i>. 2007;22(2):203-10. <a href="https://doi.org/10.1016/j.clinbiomech.2006.09.010">doi:10.1016/j.clinbiomech.2006.09.010</a> — 젊은 성인 33명의 계단(18 cm) 오르내리기 규준 운동학·운동역학.</li>
 <li>Reeves ND, Spanjaard M, Mohagheghi AA, Baltzopoulos V, Maganaris CN. The demands of stair descent relative to maximum capacities in elderly and young adults. <i>J Electromyogr Kinesiol</i>. 2008;18(2):218-27. <a href="https://doi.org/10.1016/j.jelekin.2007.06.003">doi:10.1016/j.jelekin.2007.06.003</a> — 내려가기가 최대 근력 대비 얼마나 요구하는지(노인 비교).</li>
 <li>Novak AC, Brouwer B. Sagittal and frontal lower limb joint moments during stair ascent and descent in young and older adults. <i>Gait Posture</i>. 2011;33(1):54-60. <a href="https://doi.org/10.1016/j.gaitpost.2010.09.024">doi:10.1016/j.gaitpost.2010.09.024</a> — 시상면·전두면 모멘트, 노인 비교.</li>
 <li>Rajagopal A, Dembia CL, DeMers MS, Delp DD, Hicks JL, Delp SL. Full-Body Musculoskeletal Model for Muscle-Driven Simulation of Human Gait. <i>IEEE Trans Biomed Eng</i>. 2016;63(10):2068-79. <a href="https://doi.org/10.1109/TBME.2016.2586891">doi:10.1109/TBME.2016.2586891</a> — 근골격 모델.</li>
 <li>Handsfield GG, Meyer CH, Hart JM, Abel MF, Blemker SS. Relationships of 35 lower limb muscles to height and body mass quantified using MRI. <i>J Biomech</i>. 2014;47(3):631-8. <a href="https://doi.org/10.1016/j.jbiomech.2013.12.002">doi:10.1016/j.jbiomech.2013.12.002</a> — 키·체중에 따른 근육 부피 회귀식(근력 보정 {SS2['pipeline'].split('근력 ')[1].split('배')[0]}배의 근거).</li>
 <li>Hicks JL, Uchida TK, Seth A, Rajagopal A, Delp SL. Is my model good enough? Best practices for verification and validation of musculoskeletal models and simulations of movement. <i>J Biomech Eng</i>. 2015;137(2):020905. <a href="https://doi.org/10.1115/1.4029304">doi:10.1115/1.4029304</a> — 잔차·예비 토크·EMG 대조 기준.</li>
 {REF_TRUNK} <li>BodyParts3D, The Database Center for Life Science (DBCLS). <a href="https://lifesciencedb.jp/bp3d/">lifesciencedb.jp/bp3d</a> · CC BY-SA 2.1 JP — 3D 뷰어의 근육·몸통·팔 뼈 메시. Mitsuhashi N, et al. BodyParts3D: 3D structure database for anatomical concepts. <i>Nucleic Acids Res</i>. 2009;37:D782-5.</li>
</ol>

<h2>이 카드를 다른 동작으로 복제하려면</h2>
<ol style="font-size:14px">
 <li><b>동작 데이터</b>: 마커(.trc) + 지면반력(.mot) 한 시행. 반력판이 한 발에만 있으면 다른 발의 반력을 전신 질량중심 가속도로 재구성하고(stairs_lencioni/reconstruct_left_grf.py), 측정된 발의 단독 지지 구간으로 오차를 스스로 검사해 카드에 적는다.</li>
 <li><b>몸통·팔 마커가 있으면</b> 요추·어깨·팔꿈치를 자유롭게 두고 IK를 푼다(stairs_lencioni/make_scale_ik_stairs2.py: 마커 위치는 피험자 기립 자료에서 정의, 정적 맞춤은 해부학적 마커만, 좌우 평균 스케일). 없으면 Card 03처럼 고정하고 그 사실을 적는다.</li>
 <li><b>환경 기하</b>: 계단 치수를 논문·반력판·발 마커로 재서 motion.json의 meta.stairs에 넣으면 뷰어(v8)가 단을 그린다.</li>
 <li><b>주기와 위상</b>: 접지→접지. 위상 경계는 이벤트(반대발 접지·이지)와 골반 수직 속도·발끝 마커로 계산(build_card_data.py stairs2).</li>
 <li><b>파이프라인</b>: Scale(기립 시행) → IK → RRA ×3 → 근력 보정(Handsfield 2014) → CMC → ID (stairs_lencioni/make_dynamics_stairs2.py, run_pipeline_stairs2.py).</li>
 <li><b>EMG가 있으면</b>: 포락선(emg/process_emg_stairs2.py) → CMC 대조(validate_emg_cmc2.py stairs2). 데이터셋의 채널 이름을 모델 근육에 대응시킨다(장비골근 → perlong).</li>
 <li><b>문헌 3편</b>: 데이터셋 논문 1 + 위상 체계 논문 1 + 그 동작의 규준 논문 1.</li>
</ol>

<footer>데이터와 모델은 각 저작권자의 공개 라이선스를 따름(Lencioni 2019 데이터: CC BY 4.0, figshare 파일은 CC0 표기). 이 카드의 수치는 공개 데이터셋 피험자 1명의 한 걸음이며 규준치가 아님. 생성: OpenSim 4.6 파이프라인(stairs_lencioni/make_scale_ik_stairs2.py → reconstruct_left_grf.py → run_pipeline_stairs2.py) → build_card_data.py stairs2 → build_cards.py → 이 페이지 (체간: trunk/transplant_trunk.py stairs2 → SO → trunk/so_summary.py).</footer>
</div>
<div class="tip" id="tip"></div>
<script id="data" type="application/json">{json.dumps(SD2,ensure_ascii=False).replace('</','<\\/')}</script>
{JS}
</body>
</html>
'''
(HOME/'card_stairs2').mkdir(exist_ok=True)
(HOME/'card_stairs2/index.html').write_text(STAIRS2_HTML,encoding='utf-8'); print('stairs2 card',len(STAIRS2_HTML),'bytes; viewer url',STAIRS2_VIEWER)
