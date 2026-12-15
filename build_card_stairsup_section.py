# -*- coding: utf-8 -*-
# Card 04: stair ASCENT of the same Camargo 2021 subject/staircase/trial as Card 03 (steady-state cycle step 3 -> step 5).
# Executed from build_cards.py (shares its namespace: css, JS, trunk_section, TRUNK_NOTE, REF_TRUNK, WALK_CARD, RUN_CARD, STAIRS_CARD,
# STAIRS_VIEWER, STAIRS2_CARD, STAIRSUP_CARD, STAIRSUP_VIEWER, SD (descent card data), HOME, json, re).
import numpy as _np
SU=json.load(open(HOME/'card_data_stairsup.json'))
SSU=SU['simulation']; SCU=SU['source']['cycle']; STKU=SU['stairs']; SEU=SU['emg']; STOU=SU.get('trunk_so'); SGU=STKU['geometry']; DSU=STKU['donor_selfcheck']; TCU=STKU['toe_clearance_cm']
LA_U=TCU['intermediate_step']-1; LM_U=TCU['intermediate_step']; LB_U=TCU['landing_step']
def _dsp_text(d):
    if not d: return ''
    parts=[]
    lab=d.get('thigh_labels') or {}
    labs=[f"{k.split('_')[0]} 허벅지 {v['frames']}프레임" for k,v in lab.items() if isinstance(v,dict)]
    if labs: parts.append('라벨 교정 '+'·'.join(labs))
    parts.append(f"튐 보간 마커 {len(d.get('markers',{}))}개 {d.get('n_frames',0)}프레임")
    seg=(d.get('cluster') or {}).get('segments',{})
    parts.append(('강체 복원 '+'·'.join(f"{k} {v['frames']}프레임" for k,v in seg.items())) if seg else '강체 복원 없음')
    return '('+'; '.join(parts)+', 시행 전체 200 Hz)'
_dsp_txt=_dsp_text(SU['stairs'].get('marker_despike'))
_SMU=json.load(open(HOME/'viewer_stairsup/motion.json')); SKMU=_SMU['meta']['km']; SUBU=_SMU.get('upper_body',{'arm_flex_deg':[0,0],'elbow_deg':[0,0],'lean_deg':0})
_EU=json.load(open(HOME/'emg/emg_stairsup_envelopes.json'))
GKOU={'shock':'대퇴사두근 · 대둔근 · 중둔근 (굽힌 다리로 체중 받기)','kneeext':'대퇴사두근 · 대둔근 (몸 끌어올리기, 구심성)','hipabd':'중둔근 · 대퇴근막장근 (골반 잡기)','pf':'비복근 · 가자미근 (발끝으로 밀어 올리기)','swing':'장요근 · 대퇴직근 · 전경골근 (다리 들어 넘기기)','kneeflex':'햄스트링 · 전경골근 (발 놓기 준비)'}
def km_rows_stairsup(V): return ''.join(f'<tr><td><b>{k["ko"]}</b></td><td class="num">{k["pct"]}%</td><td>{GKOU.get(k["group"],k["group"])}</td><td>{k["desc"]}</td><td><a href="{V}#simple-km{k["id"]}">열기</a></td></tr>\n' for k in SKMU)
def mxu(a): v=[(x,i) for i,x in enumerate(a) if x is not None]; return max(v)
def mnu(a): v=[(x,i) for i,x in enumerate(a) if x is not None]; return min(v)
AU=SU['angles']; MU=SU['moments_Nm_per_kg']; TMU=SU['trunk_moments_Nm_per_kg']; ECU=SEU['channels']; GU=SU['grf_BW']['vertical']
stpu=SCU['stance_pct']; toPu=round(stpu); lhsu=round((SCU['contralateral_HS'][0]-SCU['HS'])/SCU['duration_s']*100); ltou=round((SCU['contralateral_TO'][0]-SCU['HS'])/SCU['duration_s']*100)
gmax_u,gmi_u=mxu(GU); gA,gAi=max((x,i) for i,x in enumerate(GU[:toPu//2+1]) if x is not None); gB,gBi=max((x,i) for i,x in enumerate(GU) if x is not None and toPu//2<=i<=toPu)
kem_u,kei_u=mxu(MU['knee_extension_moment']); kfm_u,kfmi_u=mnu(MU['knee_extension_moment']); pfm_u,pfi_u=mnu(MU['ankle_dorsiflexion_moment']); hem_u,hei_u=mnu(MU['hip_flexion_moment']); hfm_u,hfi_u=mxu(MU['hip_flexion_moment'])
kfa_u,kfai_u=mxu(AU['knee_flexion']); kmin_u,kmini_u=min((x,i) for i,x in enumerate(AU['knee_flexion'][:toPu+1]) if x is not None); hfa_u,hfai_u=mxu(AU['hip_flexion']); hmin_u,hmini_u=mnu(AU['hip_flexion']); dfa_u,dfi_u=mxu(AU['ankle_dorsiflexion']); pfa_u,pfai_u=mnu(AU['ankle_dorsiflexion'])
lmx_u,lmxi_u=mxu(TMU['lumbar_extension_moment'])
phu={p['abbr']:p for p in SU['phases']}
actu=SU['activation']; apku={k:mxu(v) for k,v in actu.items()}
def rru(c): return f"r {ECU[c]['r']:.2f}, 지연 {ECU[c]['lag_ms']:+d} ms"
emg_pku={c:int(max((x if x is not None else -1,i) for i,x in enumerate(ECU[c]['cycle_emg']))[1]) for c in ECU}
good_u=[c for c in ECU if ECU[c]['r']>=0.5]; poor_u=[c for c in ECU if ECU[c]['r']<0.2]
cmcRu=SSU['cmc_residuals']; rraRu=SSU['rra_residuals']
# measured external oblique timing (not compared with CMC: no trunk muscle in the leg model)
_te=_np.array(_EU['time']); _eo=_np.array(_EU['channels']['EO']['env']); _in=(_te>=SCU['HS'])&(_te<=SCU['HS_next']); eo_pct_u=int(round(100*(_te[_in][_np.argmax(_eo[_in])]-SCU['HS'])/SCU['duration_s']))
# descent card values for the same-subject comparison
SCD=SD['source']['cycle']; AD=SD['angles']; MD=SD['moments_Nm_per_kg']; ECD=SD['emg']['channels']; GD=SD['grf_BW']['vertical']; TMD=SD['trunk_moments_Nm_per_kg']
kem_d,kei_d=mxu(MD['knee_extension_moment']); pfm_d,pfi_d=mnu(MD['ankle_dorsiflexion_moment']); hem_d,hei_d=mnu(MD['hip_flexion_moment']); hfm_d,hfi_d=mxu(MD['hip_flexion_moment']); gmax_d,gmi_d=mxu(GD); kfa_d,kfai_d=mxu(AD['knee_flexion']); lmx_d,_=mxu(TMD['lumbar_extension_moment'])
emg_pkd={c:int(max((x if x is not None else -1,i) for i,x in enumerate(ECD[c]['cycle_emg']))[1]) for c in ECD}
KOU={'GASMED':'내측 비복근','TA':'전경골근','SOL':'가자미근','VM':'내측광근','VL':'외측광근','RF':'대퇴직근','BF':'대퇴이두근','ST':'반건양근','GRAC':'박근','GMED':'중둔근'}
def _cmp_rows():
    R=[]
    def row(label,u,d): R.append(f'<tr><td>{label}</td><td class="num">{u}</td><td class="num">{d}</td></tr>')
    row('주기 (오른발 접지 → 접지)',f"{LA_U}단 → {LB_U}단 · {SCU['duration_s']:.2f} s",f"3단 → 1단 · {SCD['duration_s']:.2f} s")
    row('입각기',f"{stpu}%",f"{SCD['stance_pct']}%")
    row('접지 때 발목 / 무릎 / 고관절',f"{AU['ankle_dorsiflexion'][0]:.0f}° / {AU['knee_flexion'][0]:.0f}° / {AU['hip_flexion'][0]:.0f}°",f"{AD['ankle_dorsiflexion'][0]:.0f}° / {AD['knee_flexion'][0]:.0f}° / {AD['hip_flexion'][0]:.0f}°")
    row('접지 방식','발 전체(발목 거의 중립)','발끝부터(저측굴곡)')
    row('무릎 굴곡 최대 (유각)',f"{kfa_u:.0f}° ({kfai_u}%)",f"{kfa_d:.0f}° ({kfai_d}%)")
    row('수직 반력 최대',f"{gmax_u:.2f} BW ({gmi_u}%)",f"{gmax_d:.2f} BW ({gmi_d}%)")
    row('무릎 신전 모멘트 최대',f"{kem_u:.2f} N·m/kg ({kei_u}%)",f"{kem_d:.2f} N·m/kg ({kei_d}%)")
    row('무릎 일하는 방식','짧아지며 폄 (구심성, 에너지 생성)','늘어나며 버팀 (원심성, 에너지 흡수)')
    row('고관절 신전 모멘트 최대',f"{-hem_u:.2f} N·m/kg ({hei_u}%)",f"{-hem_d:.2f} N·m/kg ({hei_d}%)")
    row('고관절 굴곡 모멘트 최대',f"{hfm_u:.2f} N·m/kg ({hfi_u}%)",f"{hfm_d:.2f} N·m/kg ({hfi_d}%)")
    row('발목 저측굴곡 모멘트 최대',f"{-pfm_u:.2f} N·m/kg ({pfi_u}%)",f"{-pfm_d:.2f} N·m/kg ({pfi_d}%)")
    row('요추 신전 모멘트 최대 (참고, 몸통 고정 모델)',f"{lmx_u:.2f} N·m/kg",f"{lmx_d:.2f} N·m/kg")
    row('EMG–CMC 상관 r 평균 (10근육)',f"{SEU['summary']['r_mean']:.2f}",f"{SD['emg']['summary']['r_mean']:.2f}")
    for c in ('VM','VL','RF','GMED','BF','ST','GRAC','SOL','GASMED','TA'):
        if c in ECU and c in ECD: row(f'EMG 최대 시점 · {KOU[c]}',f"{emg_pku[c]}% (r {ECU[c]['r']:.2f})",f"{emg_pkd[c]}% (r {ECD[c]['r']:.2f})")
    return ''.join(R)
CMP_ROWS=_cmp_rows()
knee_cmp=(f"이 피험자는 무릎 신전 모멘트가 오르기 {kem_u:.2f}, 내려가기 {kem_d:.2f} N·m/kg로 <b>내려가기가 더 컸다</b>. 젊은 성인 33명을 잰 Protopapadaki 2007은 오르기의 무릎·고관절 모멘트가 내려가기보다 크다고 보고했으므로(무릎 +0.17 N·m/kg) 이 사람·이 시행의 결과를 일반화하지 말 것(내려가기 쪽 값이 문헌보다 크다)."
          if kem_u<kem_d else f"무릎 신전 모멘트는 오르기 {kem_u:.2f}, 내려가기 {kem_d:.2f} N·m/kg로 오르기가 컸다 — Protopapadaki 2007(젊은 성인 33명, 오르기가 무릎 +0.17 N·m/kg 큼)과 같은 방향이다.")
_cmc_knee=(f"몸을 끌어올리는 구간의 무릎 폄을 CMC는 대퇴직근({apku['rect_fem'][0]:.2f}, {apku['rect_fem'][1]}%)에 더 많이, 광근({apku['vasti'][0]:.2f}, {apku['vasti'][1]}%)에 적게 배분했다. 측정 EMG는 내·외측광근이 접지 직후~끌어올리기({emg_pku['VM']}·{emg_pku['VL']}%)에 최대이고 대퇴직근은 {emg_pku['RF']}%에 최대다."
           if apku['rect_fem'][0]>apku['vasti'][0] else f"무릎 폄은 CMC에서 광근({apku['vasti'][0]:.2f}, {apku['vasti'][1]}%)이 대퇴직근({apku['rect_fem'][0]:.2f})보다 크게 나왔고, 측정 EMG 내·외측광근 최대({emg_pku['VM']}·{emg_pku['VL']}%)와 시점이 비슷하다.")
TRUNK_NOTE['stairsup']=(f"<b>읽는 법</b> · 이 시행은 몸통 마커가 없어 요추를 0°로 고정한 모델이다(계단 내려가기 I과 같음). 요추 모멘트(신전 최대 {lmx_u:.2f} N·m/kg, {lmxi_u}%)와 그 위에서 돌린 정적 최적화의 체간 활성도는 골반 잔차 모멘트가 큰 모델의 <b>참고값</b>이며 측정으로 검증하지 않았다. "
 f"측정한 외복사근 EMG는 오른발 주기 {eo_pct_u}%에 최대였다"+(f"(모델 추정 외복사근 R {STOU['groups']['ext_obl']['r']['peak']:.2f} at {STOU['groups']['ext_obl']['r']['peak_pct']}% / L {STOU['groups']['ext_obl']['l']['peak']:.2f} at {STOU['groups']['ext_obl']['l']['peak_pct']}%)" if STOU else "")+". "
 "<b>한계</b> · 보행 카드와 같음(단일 요추 관절, 중립 자세 경로, 공동수축 과소추정, 광배근 제외, 극근은 최장근 값으로 대체, 대요근 중복) + 몸통 고정 + 2·4단 반력 재구성. 체간은 이 카드에서 결론을 내리지 말 것.")
STAIRSUP_HTML=f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>계단 오르기 카드 · Motion EMG Archive</title>
<meta name="claude:search" content="계단 오르기(stair ascent) 한 주기를 OpenSim Rajagopal 2016 모델과 Camargo 2021 공개 데이터셋(CC BY 4.0, 피험자 AB25 — 계단 내려가기 I 카드와 같은 사람·같은 계단·같은 시행)으로 정리한 동작 해부학 카드. OpenSim 4.6 IK·RRA·CMC·ID, McFadyen & Winter 1988 오르기 5위상(체중 받기·몸 끌어올리기·앞으로 옮기기·발 들어 넘기기·발 놓기), 관절각·모멘트·지면반력·근활성 곡선, CMC-EMG 대조, 같은 사람의 오르기 vs 내려가기 비교표, 발끝-단 모서리 간격, 체간 SO 추정(참고용), 계단이 그려진 3D 뷰어 링크. stair ascent card, stair climbing, Camargo dataset, EMG validation.">
{css}
</head>
<body>
<div class="wrap">
<header>
 <div>
  <div class="kicker">Motion EMG Archive · Card 04</div>
  <h1>계단 오르기 (Stair ascent)</h1>
  <p class="sub">공개 계단 보행 데이터셋(Camargo 2021, CC BY 4.0) + OpenSim 공개 모델로 만든 동작 해부학 카드 · <b>계단 내려가기 I 카드와 같은 사람·같은 계단·같은 시행</b>의 오르기 구간 · 다리 근활성은 같은 시행의 EMG와 대조(r 평균 {SEU['summary']['r_mean']:.2f}) · 체간은 몸통 마커가 없어 참고용 · 템플릿 v0.3 · 2026-12-14</p>
 </div>
 <div style="display:flex;gap:8px;flex-wrap:wrap"><a class="btn" href="{STAIRSUP_VIEWER}" style="text-decoration:none">3D 뷰어 열기</a><a class="btn" href="{STAIRS_CARD}" style="text-decoration:none">계단 내려가기 I 카드 (같은 사람)</a><a class="btn" href="{STAIRSUP2_CARD}" style="text-decoration:none">계단 오르기 II 카드 (몸통·팔 측정)</a><a class="btn" href="{STAIRS2_CARD}" style="text-decoration:none">계단 II 카드 (몸통·팔 측정)</a><a class="btn" href="{WALK_CARD}" style="text-decoration:none">보행 카드</a><a class="btn" href="{RUN_CARD}" style="text-decoration:none">달리기 카드</a><button class="btn" id="themeBtn">다크/라이트</button><button class="btn" id="copyBtn">JSON 복사</button></div>
</header>

<div class="src">
 <b>재료</b> · 3D 애니메이션: <a href="{STAIRSUP_VIEWER}">계단 오르기 3D 뷰어</a> (측정한 계단 치수대로 단을 그리고, OpenSim이 계산한 뼈 자세와 근육 경로로 재생; 하지 근육은 BodyParts3D 해부 메시를 경로에 맞춰 변형, 몸통·팔은 마커가 없어 계산은 골반에 고정, 화면의 움직임은 합성(측정 아님, 뷰어에서 끌 수 있음)·활성도 없음) · 해부학 파라미터: <b>Rajagopal 2016 full-body model</b> ·
 동작 데이터: <b>Camargo 등 2021</b> 공개 데이터셋(Mendeley Data, CC BY 4.0) 피험자 <b>AB25</b> — <a href="{STAIRS_CARD}">계단 내려가기 I 카드</a>와 <b>같은 사람</b>(걷기·달리기 카드와는 다른 사람; 체중은 평지 보행 수직 반력에서 55.4 kg로 추정, RRA 질량 보정 뒤 {SSU['mass_kg']} kg; 키는 정적 마커로 약 1.67 m 추정) · 계단 4번(단 높이 {SGU['riser_m']*100:.1f} cm · 디딤판 {SGU['tread_m']*100:.1f} cm, 5단 + 상단 플랫폼, 반력판은 바닥·1·3·5단·플랫폼에만) · 시행 Stair_4_R_01_05의 <b>앞부분(오르기 구간)</b> — 같은 시행의 뒷부분이 내려가기 카드 · 마커 200 Hz(하지 28개, 몸통 없음) · 반력 1000 Hz · 표면 EMG 오른쪽 11채널 1000 Hz. OpenSim 4.6으로 Scale(내려가기와 공유) → IK(마커 RMS {SSU['ik_marker_rms_cm']} cm) → RRA ×3 → 근력 {SSU['pipeline'].split('근력 ')[1].split('배')[0]}배 보정 → CMC → ID 직접 계산 ·
 오른발 주기 기준: <b>{LA_U}단 접지 {SCU['HS']} s → {LB_U}단 접지 {SCU['HS_next']} s</b> ({SCU['duration_s']} s · toe-off {SCU['TO']} s = {stpu}%; 왼발은 {LA_U-1}단 → {LM_U}단) · 위상 구분: McFadyen & Winter 1988의 오르기 5단계를 이 피험자의 사건으로 나눔(아래)
</div>

<h2>이 데이터의 특이사항 <span class="tag">읽기 전에</span></h2>
<ul style="font-size:14px">
 <li><b>같은 사람, 같은 계단, 같은 시행</b>: 시행 Stair_4_R_01_05는 평지 걷기 → 계단 오르기 → (플랫폼에서 돌아) 계단 내려가기 → 걷기로 이어진다. 이 카드는 그 앞부분의 오르기, <a href="{STAIRS_CARD}">계단 내려가기 I(Card 03)</a>은 뒷부분의 내려가기다. 반력판·마커·EMG 전극이 모두 같으므로 두 카드의 수치를 직접 비교할 수 있다(아래 <a href="#updown">오르기 vs 내려가기</a> 표).</li>
 <li><b>주기 선택</b>: 오른발 <b>{LA_U}단 → {LB_U}단</b>으로, 계단 위에서 정상 상태인 걸음이다. 바닥에서 1단으로 올라서는 첫걸음(평지→계단 전환, 골반 전진이 디딤판 두 개보다 16 cm 큼)은 쓰지 않았다. 내려가기 카드(3단 → 1단)와 같은 3단 반력판에서 시작한다. 한 주기에 두 단({SSU['cycle_rise_m']*100:.0f} cm)을 올라가며 앞으로 {SSU['cycle_advance_m']:.2f} m 나아간다(디딤판 두 개 {2*SGU['tread_m']:.2f} m).</li>
 <li><b>몸통·팔 고정</b>: 데이터셋에 몸통 마커가 없어 요추·어깨 관절을 잠그고(팔꿈치 20°) 계산했다. 3D 뷰어의 몸통·팔 움직임은 측정이 아니라 보기 위한 <b>합성 동작</b>(몸통 {SUBU['lean_deg']:.0f}° 앞 기울임, 골반 기울기 상쇄, 팔 앞뒤 {SUBU['arm_flex_deg'][0]:.0f}~{SUBU['arm_flex_deg'][1]:.0f}° 흔들기, 팔꿈치 {SUBU['elbow_deg'][0]:.0f}~{SUBU['elbow_deg'][1]:.0f}°)이며 뷰어에서 끌 수 있고 이 카드의 어떤 수치에도 쓰이지 않았다. 다리의 관절각·모멘트·근활성은 그대로 쓸 수 있지만 요추 모멘트와 체간 근활성은 <b>참고용</b>이다.</li>
 <li><b>2·4단 반력은 재구성값</b>: 반력판이 1·3·5단과 바닥·플랫폼에만 있어 왼발이 딛는 {LA_U-1}단·{LM_U}단의 반력은 측정되지 않았다. 같은 피험자가 왼발로 1단·3단 반력판을 디딘 다른 오르기 시행의 스탠스를 마커로 찾은 접지·이지 시각에 맞춰 시간 정규화하고 압력중심을 발 좌표계로 옮겨 넣었다(접지·이지 시각은 10개 시행 {STKU['marker_contact_calibration']['n']}개 스탠스로 보정, 치우침 제거 뒤 SD 약 {STKU['marker_contact_calibration']['onset_sd_s']*1000:.0f}/{STKU['marker_contact_calibration']['offset_sd_s']*1000:.0f} ms). 같은 방법으로 측정된 오른발 3단 스탠스를 다른 시행의 스탠스로 재구성해 비교하면 수직력 RMS 오차 {DSU['rms_Fy_N']} N(체중의 {DSU['rms_Fy_pctBW']}%), 앞뒤 {DSU['rms_Fx_N']} N, 최대 {DSU['peak_Fy_measured_N']:.0f} vs {DSU['peak_Fy_donor_N']:.0f} N, 압력중심 RMS {DSU['cop_rms_cm_when_loaded']} cm, 충격량 비 {DSU['impulse_ratio_donor_over_measured']}였다. <b>오른발 주기의 오른발 반력({LA_U}단·{LB_U}단)은 전부 측정값</b>이다.</li>
 <li><b>마커 원자료 정제</b>: 이 시행의 마커 원자료에는 (1) 허벅지 판의 앞·뒤 마커(Thigh_Front/Rear) 라벨이 몇 프레임씩 서로 바뀌는 구간, (2) 한두 프레임짜리 튐(양쪽 ASIS 약 5 cm 등), (3) 한 마커만 수십 ms 동안 12 cm쯤 벗어나는 구간이 있었다. 내보내기 단계에서 세 가지를 차례로 고쳤다{_dsp_txt}: 앞·뒤 라벨은 무릎이 굽은 동안 발목 마커가 있는 쪽을 뒤로 보고 해부학적으로 정하고, 튐은 7프레임 이동 중앙값에서 20 mm 넘게 벗어난 프레임(앞뒤 1프레임 포함)을 이웃 프레임으로 보간하고, 벗어난 마커는 같은 분절 마커 묶음(골반·허벅지·정강이·발, 4개씩)의 강체 맞춤(Kabsch)에서 25 mm 넘게 어긋나면 나머지 셋으로 다시 놓았다. 보정 전에는 IK가 튐을 그대로 따라가 골반 잔차 모멘트가 최대 366 N·m까지 치솟고 체간 복근 추정 활성도가 1.0으로 포화하는 인공물이 생겼다. 보정 뒤 IK 마커 오차는 평균 RMS {SSU['ik_marker_rms_cm']:.2f} cm, 어느 프레임에서도 한 마커 최대 5 cm 이내다.</li>
 <li><b>화면 방향</b>: 실험실에서는 오르기가 내려가기의 반대 방향이지만, 뷰어에서는 모든 동작이 왼쪽→오른쪽으로 진행하도록 내려가기 좌표계를 180° 돌렸다(계단이 오른쪽으로 올라간다). 수치에는 영향이 없다.</li>
 <li><b>잔차</b>: RRA 뒤에도 골반 잔차 모멘트가 RMS {max(v['rms'] for k,v in rraRu.items() if k in ('MX','MY','MZ')):.0f} N·m(최대 {max(v['max'] for k,v in rraRu.items() if k in ('MX','MY','MZ')):.0f})로 걷기·달리기 카드보다 크다. 두 발이 함께 땅에 있는 구간(재구성 반력으로 하중을 나누는 곳)과 몸통 고정 탓이며, 다리 관절의 모멘트(바닥에서 위로 계산되는 값)에는 영향이 작다.</li>
 <li><b>EMG 대조</b>: 오른쪽 10근육 r 평균 {SEU['summary']['r_mean']:.2f}(내려가기 {SD['emg']['summary']['r_mean']:.2f}). {'·'.join(KOU[c] for c in good_u) if good_u else '없음'}은 r ≥ 0.5로 타이밍이 맞고, {'·'.join(KOU[c] for c in poor_u) if poor_u else '없음'}은 r &lt; 0.2로 맞지 않는다. {_cmc_knee} 환자 설명은 EMG 모드로 할 것.</li>
</ul>

<h2>주기 요약</h2>
<div class="tiles" id="tiles"></div>
<div class="phbar"><span>입각기 (stance) {stpu}% · 지면반력 기준</span><span>유각기 {round(100-stpu,1)}%</span></div>
<div class="phases" id="phases"></div>
<p class="muted" style="font-size:12px">{SU['phase_note']}. 한 주기에 두 단(총 {SSU['cycle_rise_m']*100:.0f} cm)을 올라가며 앞으로 {SSU['cycle_advance_m']:.2f} m 나아간다. 두 발이 함께 땅에 있는 구간은 0~{ltou}%와 {lhsu}~{toPu}%. 골반이 가장 빠르게 올라가는 속도 {SSU['pelvis_vy_max_m_s']:.2f} m/s.</p>

<h2>핵심 순간과 근육군 <span class="tag">환자 설명용 · 3D 뷰어 연동</span></h2>
<p class="sub">환자에게 보여줄 때는 뷰어의 <b>환자 설명 모드</b>(쉬운 말·큰 글씨·0.25배속)를 켜고 핵심 순간 버튼을 누르면 그 순간에서 멈추고 해당 근육군만 색이 남습니다. 아래 링크는 그 장면으로 바로 열립니다. 몸통·팔 근육은 이 시행에 측정 자료가 없어 색이 변하지 않습니다.</p>
<div class="tablewrap"><table>
<tr><th>순간</th><th class="num">오른발 주기</th><th>강조 근육군</th><th>환자용 설명</th><th>뷰어</th></tr>
{km_rows_stairsup(STAIRSUP_VIEWER)}</table></div>
<div class="note"><b>장면 코드 읽는 법</b> · 뷰어 주소 끝의 # 뒤가 장면 코드다. <code>simple</code> 환자 설명 모드 · <code>km</code>+순간(land/accept/pullup/balance/push/clear/place) · <code>p47</code> 주기 47%에서 멈춤 · <code>g</code>+근육군(hipext/hipflex/hipabd/hipadd/kneeext/kneeflex/pf/df/shock/swing/trunk/arm/foot) · <code>v</code>+시점(side/front/back/iso) · <code>s25</code> 0.25배속 · <code>play</code>/<code>pause</code> · <code>srcso</code> 다리 정적 최적화 활성도 · <code>srcemg</code> EMG 측정값. <code>L1</code>/<code>L2</code> 겉층/중간층까지 벗기기 · <code>ghost</code> 벗긴 근육을 반투명으로 남김 · <code>iso.vasmed_r.vaslat_r</code> 고른 근육만 보기(<code>hide.</code>는 숨기기 · 근육 키는 뷰어 '근육 고르기·벗기기' 패널에서 복사). 붙임표(-)로 이어 쓴다. 예: <a href="{STAIRSUP_VIEWER}#simple-kmpullup-vside-s25-pause">#simple-kmpullup-vside-s25-pause</a>. 같은 장면을 내려가기 뷰어와 나란히 열면(<a href="{STAIRS_VIEWER}#simple-kmlower-vside-s25-pause">내려가기 '천천히 내리기'</a>) 같은 사람의 두 방향을 비교해 보여줄 수 있다.</div>

<h2>관절 운동학 (IK)</h2>
<p class="sub">마커 데이터 역운동학(내려가기와 같은 정적 시행으로 Scale, 마커 RMS 오차 {SSU['ik_marker_rms_cm']} cm) 결과. 모두 오른쪽 다리, 굴곡/배측굴곡 양(+). 접지 순간 무릎 {AU['knee_flexion'][0]:.0f}°·고관절 {AU['hip_flexion'][0]:.0f}°로 많이 굽힌 채 발 전체가 단에 놓이고(발목 {AU['ankle_dorsiflexion'][0]:.0f}°), 입각기에 무릎은 {kmin_u:.0f}°({kmini_u}%)까지, 고관절은 {hmin_u:.0f}°({hmini_u}%)까지 펴진다. 발목은 입각 초반 {dfa_u:.0f}° 배측굴곡({dfi_u}%)에서 toe-off 무렵 {-pfa_u:.0f}° 저측굴곡({pfai_u}%)으로 밀어낸다. 유각에서 무릎 최대 {kfa_u:.0f}°({kfai_u}%), 고관절 최대 {hfa_u:.0f}°({hfai_u}%)로 다리를 두 단 위로 들어 올린다 — 걷기(무릎 약 60°)보다 훨씬 큰 가동범위가 필요하다. 요추 각도는 0°로 고정(몸통 마커 없음). 호버로 값 확인.</p>
<div class="grid3" id="angleCharts"></div>

<h2>지면반력과 관절 모멘트 (ID)</h2>
<p class="sub">지면반력은 체중(BW)으로, 모멘트는 체질량(N·m/kg)으로 정규화. 모멘트는 내부(근육) 모멘트이며 굴곡/배측굴곡 양(+). 수직 반력은 두 봉우리 — 체중을 받는 {gAi}%에 {gA:.2f} BW, 밀어 올리는 {gBi}%에 {gB:.2f} BW(내려가기의 접지 직후 {gmax_d:.2f} BW와 다른 모양). 무릎 신전 모멘트는 체중 받기~끌어올리기 {kei_u}%에 <b>{kem_u:.2f} N·m/kg</b>로 최대이고 입각 후반({kfmi_u}%)에는 무릎 굴곡 모멘트 {-kfm_u:.2f}로 뒤집힌다. 고관절 신전 모멘트 최대 {-hem_u:.2f} N·m/kg({hei_u}%)로 걷기(약 0.5~0.9)보다 크고, 발목 저측굴곡 모멘트는 밀어 올리는 {pfi_u}%에 {-pfm_u:.2f} N·m/kg(걷기 1.70과 비슷, 내려가기 {-pfm_d:.2f}).</p>
<div class="note">관절 모멘트(ID)와 근활성(CMC)은 RRA로 다듬은 구간 <b>{SSU['cmc_window_s'][0]:.3f}–{SSU['cmc_window_s'][1]:.3f} s</b>에서 계산했고 오른발 주기 전체를 덮어 이어 붙인 곳이 없다. 품질: RRA 잔차 힘 RMS ≤ {max(v['rms'] for k,v in rraRu.items() if k in ('FX','FY','FZ'))} N, 잔차 모멘트 RMS ≤ {max(v['rms'] for k,v in rraRu.items() if k in ('MX','MY','MZ'))} N·m(최대 {max(v['max'] for k,v in rraRu.items() if k in ('MX','MY','MZ'))}); CMC 잔차 힘 RMS ≤ {max(v['rms'] for k,v in cmcRu.items() if k in ('FX','FY','FZ'))} N(최대 {max(v['max'] for k,v in cmcRu.items() if k in ('FX','FY','FZ'))}), 잔차 모멘트 RMS ≤ {max(v['rms'] for k,v in cmcRu.items() if k in ('MX','MY','MZ'))} N·m(최대 {max(v['max'] for k,v in cmcRu.items() if k in ('MX','MY','MZ'))}), 예비 토크 최대 {max(SSU['cmc_reserve_max_Nm'].values())} N·m, 운동학 추적 RMS ≤ {SSU['cmc_tracking_max_rms_deg']}°. 잔차 모멘트는 Hicks 2015 권고를 넘는다(위 특이사항 참고).</div>
<div class="grid2" id="forceCharts"></div>

<h2>근활성 추정 (CMC) <span class="tag">시뮬레이션 · 같은 시행 EMG와 대조</span></h2>
<p class="sub">Computed Muscle Control이 추정한 활성도(0~1). 근육군은 모델 내 분할 근육을 평균. {_cmc_knee} 종아리는 비복근({apku['gastroc'][0]:.2f}, {apku['gastroc'][1]}%)·가자미근({apku['soleus'][0]:.2f}, {apku['soleus'][1]}%)이 밀어 올리는 구간에 함께 켜지고(측정 EMG 가자미근 최대 {emg_pku['SOL']}%, 내측 비복근 {emg_pku['GASMED']}%), 전경골근은 발을 뗀 뒤 {apku['tib_ant'][0]:.2f}({apku['tib_ant'][1]}%)까지 올라간다(EMG 최대 {emg_pku['TA']}%). 대둔근 CMC 최대 {apku['glut_max'][0]:.2f}({apku['glut_max'][1]}%), 중둔근 {apku['glut_med'][0]:.2f}({apku['glut_med'][1]}%; EMG 최대 {emg_pku['GMED']}%). 3D 뷰어의 다리 근육 색이 이 값이다 — <b>r이 낮은 근육(아래 표)의 크기는 쓰지 말고</b> 전경골근·광근·가자미근의 타이밍 정도만 경향으로 볼 것(환자 설명은 EMG 모드로).</p>
<div class="grid3" id="actCharts"></div>

<h2>EMG 대조 (검증) <span class="tag">같은 피험자 · 같은 시행 · 오른쪽 10근육 (+외복사근)</span></h2>
<p class="sub">표면 EMG 포락선(측정)과 CMC 활성도(추정)를 주기 위에 겹쳤다. 두 신호는 <b>각각 자기 최대값으로 정규화</b>해 타이밍·모양만 비교한다(진폭 비교 아님). r = 피어슨 상관, 지연 = 교차상관 최대 지연(+면 CMC가 EMG보다 늦음), on/off 일치 = 각 신호 최대의 20% 기준 켜짐/꺼짐이 같은 시간 비율. 비교 구간 {SEU['window_s'][0]:.3f}–{SEU['window_s'][1]:.3f} s. r 평균 {SEU['summary']['r_mean']:.2f}(걷기 0.43, 달리기 0.23, 내려가기 {SD['emg']['summary']['r_mean']:.2f}). EMG는 같은 시행의 오르기 구간(걷기→오르기→걷기) 최대값으로 정규화했다. 외복사근(11번째 채널)은 다리 모델에 없어 체간 절에서 따로 비교.</p>
<div class="tiles" id="emgTiles"></div>
<div class="grid3" id="emgCharts"></div>
<div class="tablewrap"><table id="emgTable"></table></div>
<div class="note" id="emgNote"></div>

<h2 id="updown">오르기 vs 내려가기 <span class="tag">같은 사람 · 같은 계단 · 같은 시행</span></h2>
<p class="sub">이 카드(오르기, {LA_U}단 → {LB_U}단)와 <a href="{STAIRS_CARD}">계단 내려가기 I 카드</a>(3단 → 1단)의 오른쪽 다리 수치를 나란히 둔다. 같은 반력판·같은 전극이라 측정 조건이 같다. 오르기는 근육이 <b>짧아지며 몸을 들어 올리는(구심성, 에너지 생성)</b> 동작이고 내려가기는 <b>늘어나며 몸을 받쳐 내리는(원심성, 에너지 흡수)</b> 동작이라는 것이 두 열의 차이다(McFadyen & Winter 1988). {knee_cmp}</p>
<div class="tablewrap"><table>
<tr><th>항목</th><th class="num">오르기 (이 카드)</th><th class="num">내려가기 (Card 03)</th></tr>
{CMP_ROWS}</table></div>
<div class="note">EMG 최대 시점은 각 동작의 오른발 주기(접지 0% → 다음 접지 100%) 기준이며, 정규화 기준이 달라(오르기 구간 최대 vs 내려가기 구간 최대) 크기는 비교하지 않는다. 광근은 오르기에서 접지 직후~끌어올리기에, 내려가기에서는 천천히 내리는 구간에 최대인 것이 교과서적 차이다.</div>

{trunk_section('stairsup') if STOU else ''}<h2>위상별 해부학 표</h2>
<p class="sub">각 위상 중간 지점의 관절각(IK)과 CMC 상위 3개 근육군, 그리고 문헌 EMG 기반 주동근(McFadyen & Winter 1988의 계단 오르기 근전도 요약)을 나란히 둠. 두 열이 다른 곳이 "시뮬레이션 한계" 또는 "이 피험자 특성"으로 읽을 지점.</p>
<div class="tablewrap"><table id="phaseTable"></table></div>

<h2>근육 파라미터 (Rajagopal 2016) <span class="tag">모델 XML에서 자동 추출</span></h2>
<p class="sub">Hill형 근육 모델의 핵심 4개 파라미터와 기시·정지 분절(일반 모델 값, 이 피험자용 Scale·근력 보정 전). 열 머리글 클릭으로 정렬.</p>
<div class="filters" id="muscleFilters"></div>
<div class="tablewrap"><table id="muscleTable"></table></div>

<h2>임상 해석 메모</h2>
<ul style="font-size:14px">
 <li><b>굽힌 다리로 체중 받기 (0~{phu['WA']['end']}%)</b>: 무릎 {AU['knee_flexion'][0]:.0f}°·고관절 {AU['hip_flexion'][0]:.0f}° 굽힌 채 발 전체가 단에 놓인다(발목 {AU['ankle_dorsiflexion'][0]:.0f}°, 내려가기의 발끝 접지와 다름). 반대 발이 아래 단에서 떠나기 전({ltou}%)까지 수직 반력이 {gA:.2f} BW({gAi}%)로 들어오고, 고관절 신전 모멘트가 {-hem_u:.2f} N·m/kg({hei_u}%)로 최대 — 대둔근·햄스트링이 상체가 앞으로 꺾이지 않게 잡으면서 엉덩이를 펴기 시작한다. 측정 EMG 중둔근 최대 {emg_pku['GMED']}%, 내·외측광근 {emg_pku['VM']}·{emg_pku['VL']}%.</li>
 <li><b>몸 끌어올리기 ({phu['PU']['start']}~{phu['PU']['end']}%)</b>: 무릎이 {AU['knee_flexion'][phu['PU']['start']]:.0f}°에서 {kmin_u:.0f}°로 펴지며 골반이 최대 {SSU['pelvis_vy_max_m_s']:.2f} m/s로 올라간다. 무릎 신전 모멘트 최대 <b>{kem_u:.2f} N·m/kg({kei_u}%)</b> — 대퇴사두근의 <b>구심성</b> 일이 계단 오르기의 핵심이며(McFadyen & Winter 1988: 오르기 에너지 생성의 대부분이 무릎·발목), <b>사두근 약화·무릎 관절염·슬개대퇴 통증에서 오르기가 힘들고 난간을 잡거나 몸을 앞으로 숙이는 이유</b>가 이 숫자다. 치료 목표로 삼을 지점: 한 다리 스텝업 높이 {SGU['riser_m']*100:.0f} cm를 손 안 짚고 올라가기.</li>
 <li><b>앞으로 옮기기·밀어 올리기 ({phu['FCN']['start']}~{phu['FCN']['end']}%)</b>: 한 다리로 선 채 몸을 앞·위로 보내고, 발목 저측굴곡 모멘트가 {-pfm_u:.2f} N·m/kg({pfi_u}%)로 최대, 수직 반력 둘째 봉우리 {gB:.2f} BW({gBi}%). 종아리(가자미근 EMG 최대 {emg_pku['SOL']}%, 내측 비복근 {emg_pku['GASMED']}%)가 뒤꿈치를 들어 마지막으로 밀어 준다 — 뒤꿈치 들기(heel rise) 근력이 오르기 속도를 좌우한다. 반대 발이 위 단에 닿은 뒤({lhsu}%) 이 발이 떠난다({toPu}%). 중둔근·대퇴근막장근이 골반을 잡는 구간이기도 하다.</li>
 <li><b>발 들어 넘기기 ({phu['FCL']['start']}~{phu['FCL']['end']}%)</b>: 무릎 {kfa_u:.0f}°({kfai_u}%), 고관절 {hfa_u:.0f}°({hfai_u}%)까지 굽혀 다리를 두 단 위로 든다. 발끝(신발 앞끝 마커)이 중간 단({LM_U}단) 모서리를 약 <b>{TCU['intermediate_cm']:.0f} cm</b> 위로 지난다({phu['FCL']['end']}%). 전경골근이 발끝을 든다(EMG 최대 {emg_pku['TA']}%, CMC {apku['tib_ant'][0]:.2f}). 계단 오르기에서 넘어지는 사고는 발끝이 모서리에 걸리는 이 구간에서 나므로, 고관절·무릎 굴곡 가동범위(무릎 100° 이상)와 발목 배측굴곡을 환자에게 설명할 지점.</li>
 <li><b>발 놓기 ({phu['FP']['start']}~100%)</b>: 무릎을 약 {AU['knee_flexion'][92]:.0f}° 굽힌 채 발을 {LB_U}단 위에 놓는다(모서리 위 약 {TCU['landing_cm']:.0f} cm). 햄스트링(반건양근 EMG 최대 {emg_pku['ST']}%, 박근 {emg_pku['GRAC']}%)이 앞으로 나간 다리를 멈추고, 전경골근은 닿을 때까지 발끝을 들어 둔다. 발을 단 안쪽 깊숙이 놓지 않으면 다음 걸음에 뒤꿈치가 걸려 체중 받기가 불안정해진다.</li>
 <li><b>오르기 vs 내려가기 (같은 사람)</b>: {knee_cmp} 발목 저측굴곡 모멘트는 오르기 {-pfm_u:.2f}, 내려가기 {-pfm_d:.2f} N·m/kg, 고관절 신전 모멘트는 오르기 {-hem_u:.2f}, 내려가기 {-hem_d:.2f} N·m/kg. 환자에게는 "올라갈 때는 허벅지 앞·엉덩이·종아리가 <b>밀어 올리고</b>, 내려갈 때는 허벅지 앞과 종아리가 <b>버티며 내려 준다</b>"로 두 뷰어를 나란히 보여 주면 된다.</li>
 <li><b>체간 (참고용)</b>: 몸통 마커가 없어 고정한 모델의 요추 모멘트·SO 체간 활성도는 참고용이며, 측정한 외복사근 EMG({eo_pct_u}% 최대)만 실제값이다. 체간은 이 카드에서 결론을 내리지 말 것.</li>
 <li><b>모델·데이터 한계</b>: 공개 데이터셋 피험자 1명의 한 시행(걷기·달리기 피험자와 다른 사람), 체중·키 추정값, 2·4단 반력 재구성, 몸통·팔 고정, 잔차 모멘트 큼, EMG 대조 r 평균 {SEU['summary']['r_mean']:.2f}. Hicks 2015 원칙대로 <b>관절각·지면반력·무릎/고관절/발목 모멘트와 전경골근·광근·가자미근의 타이밍</b>은 믿고 읽되, <b>r이 낮은 근육의 CMC 크기와 체간 수치는 쓰지 말 것</b>.</li>
</ul>

<h2>참고문헌</h2>
<ol class="ref">
 <li>Camargo J, Ramanathan A, Flanagan W, Young A. A comprehensive, open-source dataset of lower limb biomechanics in multiple conditions of stairs, ramps, and level-ground ambulation and transitions. <i>J Biomech</i>. 2021;119:110320. <a href="https://doi.org/10.1016/j.jbiomech.2021.110320">doi:10.1016/j.jbiomech.2021.110320</a> — 이 카드의 동작 데이터(Mendeley Data 공개, CC BY 4.0; 피험자 AB25, Stair_4 오르기 구간). 22명, 계단 4높이·경사로·평지, 마커·반력·EMG·IMU·고니오미터.</li>
 <li>McFadyen BJ, Winter DA. An integrated biomechanical analysis of normal stair ascent and descent. <i>J Biomech</i>. 1988;21(9):733-44. <a href="https://doi.org/10.1016/0021-9290(88)90282-5">doi:10.1016/0021-9290(88)90282-5</a> — 계단 오르내리기 위상 체계(오르기: 체중 수용·끌어올리기·전방 이동·발 들어 넘기기·발 놓기)와 근전도·모멘트·파워 패턴; 오르기는 무릎·발목 신전근의 구심성 에너지 생성이 주.</li>
 <li>Protopapadaki A, Drechsler WI, Cramp MC, Coutts FJ, Scott OM. Hip, knee, ankle kinematics and kinetics during stair ascent and descent in healthy young individuals. <i>Clin Biomech (Bristol)</i>. 2007;22(2):203-10. <a href="https://doi.org/10.1016/j.clinbiomech.2006.09.010">doi:10.1016/j.clinbiomech.2006.09.010</a> — 젊은 성인 33명(계단 18 cm)의 오르기·내려가기 규준 운동학·운동역학; 오르기의 고관절·무릎 각도와 모멘트가 내려가기보다 큼.</li>
 <li>Riener R, Rabuffetti M, Frigo C. Stair ascent and descent at different inclinations. <i>Gait Posture</i>. 2002;15(1):32-44. <a href="https://doi.org/10.1016/s0966-6362(01)00162-x">doi:10.1016/s0966-6362(01)00162-x</a> — 경사(24·30·42°)별 관절각·모멘트·파워.</li>
 <li>Novak AC, Brouwer B. Sagittal and frontal lower limb joint moments during stair ascent and descent in young and older adults. <i>Gait Posture</i>. 2011;33(1):54-60. <a href="https://doi.org/10.1016/j.gaitpost.2010.09.024">doi:10.1016/j.gaitpost.2010.09.024</a> — 시상면·전두면 모멘트, 노인 비교.</li>
 <li>Rajagopal A, Dembia CL, DeMers MS, Delp DD, Hicks JL, Delp SL. Full-Body Musculoskeletal Model for Muscle-Driven Simulation of Human Gait. <i>IEEE Trans Biomed Eng</i>. 2016;63(10):2068-79. <a href="https://doi.org/10.1109/TBME.2016.2586891">doi:10.1109/TBME.2016.2586891</a> — 근골격 모델.</li>
 <li>Handsfield GG, Meyer CH, Hart JM, Abel MF, Blemker SS. Relationships of 35 lower limb muscles to height and body mass quantified using MRI. <i>J Biomech</i>. 2014;47(3):631-8. <a href="https://doi.org/10.1016/j.jbiomech.2013.12.002">doi:10.1016/j.jbiomech.2013.12.002</a> — 키·체중에 따른 근육 부피 회귀식(근력 보정 {SSU['pipeline'].split('근력 ')[1].split('배')[0]}배의 근거).</li>
 <li>Hicks JL, Uchida TK, Seth A, Rajagopal A, Delp SL. Is my model good enough? Best practices for verification and validation of musculoskeletal models and simulations of movement. <i>J Biomech Eng</i>. 2015;137(2):020905. <a href="https://doi.org/10.1115/1.4029304">doi:10.1115/1.4029304</a> — 잔차·예비 토크·EMG 대조 기준.</li>
 {REF_TRUNK} <li>BodyParts3D, The Database Center for Life Science (DBCLS). <a href="https://lifesciencedb.jp/bp3d/">lifesciencedb.jp/bp3d</a> · CC BY-SA 2.1 JP — 3D 뷰어의 근육·몸통·팔 뼈 메시. Mitsuhashi N, et al. BodyParts3D: 3D structure database for anatomical concepts. <i>Nucleic Acids Res</i>. 2009;37:D782-5.</li>
</ol>

<h2>이 카드를 다른 동작으로 복제하려면</h2>
<ol style="font-size:14px">
 <li><b>같은 시행의 다른 구간</b>: 조건 라벨(walk-stairascent → stairascent → stairascent-walk)로 구간을 자르고 반력판 접지로 주기를 정한다(stairs_up/export_camargo_up.py, 환경변수 ASCENT_CYCLE로 시작·끝 단 선택). 정상 상태 걸음을 고르고 전환 걸음은 피한다.</li>
 <li><b>진행 방향</b>: 모델의 골반 회전 좌표는 ±90°로 제한되므로 피험자가 −x로 가는 구간은 좌표계를 y축 둘레로 180° 돌려 +x로 만든다(계단 기하도 함께 뒤집고 뷰어 meta.stairs.dir = −1).</li>
 <li><b>Scale 재사용</b>: 같은 피험자·같은 정적 시행이면 Scale 모델을 그대로 쓰고 IK부터 다시 푼다(stairs_up/make_ik_up.py, make_dynamics_up.py, run_pipeline_stairsup.py).</li>
 <li><b>위상</b>: 오르기는 반대발 toe-off(체중 받기 끝), 무릎 폄 완료(끌어올리기 끝), toe-off, 발끝의 중간 단 모서리 통과(발 들어 넘기기 끝)로 나눈다(build_card_data.py stairsup).</li>
 <li><b>같은 사람의 두 동작</b>이 있으면 카드에 비교표를 두고, 정규화 기준이 다른 EMG 크기는 비교하지 않는다.</li>
</ol>

<footer>데이터와 모델은 각 저작권자의 공개 라이선스를 따름(Camargo 2021 데이터: CC BY 4.0). 이 카드의 수치는 공개 데이터셋 피험자 1명의 한 시행이며 규준치가 아님. 생성: OpenSim 4.6 파이프라인(stairs_up/export_camargo_up.py → make_ik_up.py → make_dynamics_up.py → run_pipeline_stairsup.py) → build_card_data.py stairsup → build_cards.py → 이 페이지 (체간: trunk/transplant_trunk.py stairsup → SO → trunk/so_summary.py, 참고용).</footer>
</div>
<div class="tip" id="tip"></div>
<script id="data" type="application/json">{json.dumps(SU,ensure_ascii=False).replace('</','<\\/')}</script>
{JS}
</body>
</html>
'''
(HOME/'card_stairsup').mkdir(exist_ok=True)
(HOME/'card_stairsup/index.html').write_text(STAIRSUP_HTML,encoding='utf-8'); print('stairsup card',len(STAIRSUP_HTML),'bytes; viewer url',STAIRSUP_VIEWER)
