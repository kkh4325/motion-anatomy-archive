# -*- coding: utf-8 -*-
# Card 04b: stair ASCENT with measured trunk and arms — Lencioni 2019 Subject22, StepUp trial 52 (same subject and staircase as Card 03b,
# which is StepDown 49). Executed from build_cards.py (shares its namespace: css, JS, trunk_section, TRUNK_NOTE, REF_TRUNK, WALK_CARD,
# RUN_CARD, STAIRS_CARD, STAIRS_VIEWER, STAIRS2_CARD, STAIRSUP_CARD, STAIRSUP_VIEWER, STAIRSUP2_CARD, STAIRSUP2_VIEWER, HOME, json, re).
import numpy as _np
SA=json.load(open(HOME/'card_data_stairsup2.json')); SDD=json.load(open(HOME/'card_data_stairs2.json')); SUC=json.load(open(HOME/'card_data_stairsup.json'))
_AUa=json.load(open(HOME/'stairs_lencioni/artifact_urls.json')) if (HOME/'stairs_lencioni/artifact_urls.json').exists() else {'viewer':'STAIRS2_VIEWER_URL','card':'STAIRS2_CARD_URL'}
STAIRS2_VIEWER_A=_AUa['viewer']; STAIRS2_CARD_A=_AUa['card']
SSA=SA['simulation']; SCA=SA['source']['cycle']; STKA=SA['stairs']; SEA=SA['emg']; STOA=SA.get('trunk_so'); SGA=STKA['geometry']; LGA=STKA['left_grf_reconstruction']; CKA=LGA['selfcheck_right_single_support']; SUBA=STKA['subject']; ASA=STKA['authors_spatiotemporal']; TCA=STKA['toe_clearance_cm']
SKA=json.load(open(HOME/'stairs_lencioni/scale_ik_summary_stairsup2.json')); LRA=SKA['angle_ranges_deg']; STPA=SKA['standing_pose_deg']
EVA=json.load(open(HOME/'stairs_lencioni/stairsup2_events.json'))
_SMA=json.load(open(HOME/'viewer_stairsup2/motion.json')); SKMA=_SMA['meta']['km']
GKOA={'shock':'대퇴사두근 · 대둔근 · 중둔근 (굽힌 다리로 체중 받기)','kneeext':'대퇴사두근 · 대둔근 (몸 끌어올리기, 구심성)','hipabd':'중둔근 · 대퇴근막장근 (골반 잡기)','pf':'비복근 · 가자미근 (발끝으로 밀어 올리기)','swing':'장요근 · 대퇴직근 · 전경골근 (다리 들어 넘기기)','kneeflex':'햄스트링 · 전경골근 (발 놓기 준비)','trunk':'척추기립근 · 다열근 · 복근 (움직임 측정 · 활성은 모델 추정 SO)'}
def km_rows_stairsup2(V): return ''.join(f'<tr><td><b>{k["ko"]}</b></td><td class="num">{k["pct"]}%</td><td>{GKOA.get(k["group"],k["group"])}</td><td>{k["desc"]}</td><td><a href="{V}#simple-km{k["id"]}{"-srcso" if k["id"]=="trunk" else ""}">열기</a></td></tr>\n' for k in SKMA)
def mxa(a): v=[(x,i) for i,x in enumerate(a) if x is not None]; return max(v)
def mna(a): v=[(x,i) for i,x in enumerate(a) if x is not None]; return min(v)
AA=SA['angles']; MA=SA['moments_Nm_per_kg']; TMA=SA['trunk_moments_Nm_per_kg']; ECA=SEA['channels']; GA=SA['grf_BW']['vertical']
stpa=SCA['stance_pct']; toPa=round(stpa); lhsa=round((SCA['contralateral_HS'][0]-SCA['HS'])/SCA['duration_s']*100); ltoa=round((SCA['contralateral_TO'][0]-SCA['HS'])/SCA['duration_s']*100)
gmax_a,gmi_a=mxa(GA)
kem_a,kei_a=mxa(MA['knee_extension_moment']); kfm_a,kfmi_a=mna(MA['knee_extension_moment']); pfm_a,pfi_a=mna(MA['ankle_dorsiflexion_moment']); hem_a,hei_a=mna(MA['hip_flexion_moment']); hfm_a,hfi_a=mxa(MA['hip_flexion_moment'])
kfa_a,kfai_a=mxa(AA['knee_flexion']); kmin_a,kmini_a=min((x,i) for i,x in enumerate(AA['knee_flexion'][:toPa+1]) if x is not None); hfa_a,hfai_a=mxa(AA['hip_flexion']); hmin_a,hmini_a=mna(AA['hip_flexion']); dfa_a,dfi_a=mxa(AA['ankle_dorsiflexion']); pfa_a,pfai_a=mna(AA['ankle_dorsiflexion'])
lex_max_a,lexi_a=mxa(AA['lumbar_extension']); lex_min_a,lexmi_a=mna(AA['lumbar_extension']); lb_max_a,_=mxa(AA['lumbar_bending']); lb_min_a,_=mna(AA['lumbar_bending']); lr_max_a,_=mxa(AA['lumbar_rotation']); lr_min_a,_=mna(AA['lumbar_rotation'])
lmx_a,lmxi_a=mxa(TMA['lumbar_extension_moment']); lmn_a,lmni_a=mna(TMA['lumbar_extension_moment']); lbm_a=max(abs(mxa(TMA['lumbar_bending_moment'])[0]),abs(mna(TMA['lumbar_bending_moment'])[0])); lrm_a=max(abs(mxa(TMA['lumbar_rotation_moment'])[0]),abs(mna(TMA['lumbar_rotation_moment'])[0]))
pha={p['abbr']:p for p in SA['phases']}
acta=SA['activation']; apka={k:mxa(v) for k,v in acta.items()}
emg_pka={c:int(max((x if x is not None else -1,i) for i,x in enumerate(ECA[c]['cycle_emg']))[1]) for c in ECA}
good_a=[c for c in ECA if ECA[c]['r']>=0.5]; poor_a=[c for c in ECA if ECA[c]['r']<0.2]
cmcRa=SSA['cmc_residuals']; rraRa=SSA['rra_residuals']
KOA={'TA':'전경골근','SOL':'가자미근','GASMED':'내측 비복근','PL':'장비골근','RF':'대퇴직근','VM':'내측광근','BF':'대퇴이두근','GMAX':'대둔근'}
# --- the light first touch of the right foot on the plate before real loading (measured GRF) ---
def _first_touch():
    try:
        L=open(HOME/'rajagopal_sim/ExpData/grf_stairsup2.mot',encoding='utf-8').read().split('\n'); i=[k for k,l in enumerate(L) if l.strip()=='endheader'][0]
        H=L[i+1].split('\t'); D=_np.array([[float(x) for x in l.split('\t')] for l in L[i+2:] if l.strip()])
        t=D[:,0]; fy=D[:,H.index('R_ground_force_vy')]; bw=STKA['mass']['kg']*9.81
        on=float(EVA['RFS1']); half=float(t[(t>=on)&(fy>0.5*bw)][0]); low=(t>=on)&(t<half)&(fy<0.2*bw); rise=float(t[low].max()) if low.any() else on; pre=(t>=on)&(t<=rise)
        return {'on':on,'half':half,'rise':rise,'pre_max_N':float(fy[pre].max()) if pre.any() else 0.0,'pre_max_BW':float(fy[pre].max()/bw) if pre.any() else 0.0,'dur':rise-on}
    except Exception as e: print('first-touch check skipped:',e); return None
FT=_first_touch()
# --- our IK vs the authors' LAMB angles of the same trial (different joint-coordinate definitions: compare after removing the mean offset) ---
def _authors_cmp():
    try:
        AU=EVA['authors_angles']; names=AU['names']; V=_np.array(AU['values'],dtype=float)
        if V.shape[0]!=len(names): V=V.T
        ta=SCA['HS']+_np.array(AU['pct'],dtype=float)/100*(ASA['t_end_authors']-SCA['HS']); pct=_np.array(SA['pct'],dtype=float); to=SCA['HS']+pct/100*SCA['duration_s']
        out=[]
        for nm,key,ko in (('HipFlx','hip_flexion','고관절'),('KneeFlx','knee_flexion','무릎'),('AnkleFlx','ankle_dorsiflexion','발목'),('PelvisFlx','pelvis_tilt','골반 경사')):
            ours=_np.array([_np.nan if x is None else x for x in AA[key]],dtype=float); m=(~_np.isnan(ours))&(to>=ta[0])&(to<=ta[-1])
            th=_np.interp(to[m],ta,V[names.index(nm)]); o=ours[m]; r=float(_np.corrcoef(o,th)[0,1]); d=o-th; rms=float(_np.sqrt(_np.mean((d-d.mean())**2)))
            out.append((ko,rms,r))
        return out
    except Exception as e: print('authors-angle comparison skipped:',e); return None
ACMP=_authors_cmp()
acmp_txt=('저자들의 LAMB 관절각(같은 시행, 다른 관절 좌표 정의)과 평균 차이를 뺀 뒤 비교하면 '+', '.join(f'{ko} RMS {rms:.1f}°' for ko,rms,r in ACMP)+f'(r {min(r for _,_,r in ACMP):.2f}~{max(r for _,_,r in ACMP):.2f}). ') if ACMP else ''
# --- per-leg reserve torques and tracking errors (the left leg carries the reconstructed floor push-off) ---
def _leg_quality():
    out={'r_res':None,'r_res_name':'','l_res':None,'l_res_name':'','l_res_from':None,'l_res_to':None,'r_track':None,'l_track':None,'l_track_name':'','l_track_max':None}
    RV=SSA['cmc_reserve_max_Nm']; KO={'hip_flexion':'고관절 굴곡','hip_adduction':'고관절 내전','hip_rotation':'고관절 회전','knee_angle':'무릎','ankle_angle':'발목'}
    def nm(k): return KO.get(k.replace('_reserve','')[:-2],k)
    r=[(v,k) for k,v in RV.items() if k.endswith('_r_reserve')]; l=[(v,k) for k,v in RV.items() if k.endswith('_l_reserve')]
    if r: out['r_res'],k=max(r); out['r_res_name']=nm(k)
    if l: out['l_res'],k=max(l); out['l_res_name']=nm(k)
    try:
        def read_sto(path):
            L=path.read_text(encoding='utf-8').split('\n'); i=[k for k,x in enumerate(L) if x.strip()=='endheader'][0]; H=L[i+1].split('\t'); D=_np.array([[float(x) for x in x_.split('\t') if x!=''] for x_ in L[i+2:] if x_.strip()]); return H,D
        H,F=read_sto(HOME/'rajagopal_sim/CMC/stairsup2/results/cmc_Actuation_force.sto'); t=F[:,0]
        big=_np.zeros(len(t),bool)
        for k in RV:
            if k.endswith('_l_reserve') and k in H: big|=_np.abs(F[:,H.index(k)])>10
        if big.any(): out['l_res_from']=int(round((t[big].min()-SCA['HS'])/SCA['duration_s']*100)); out['l_res_to']=int(round((t[big].max()-SCA['HS'])/SCA['duration_s']*100))
        HP,P=read_sto(HOME/'rajagopal_sim/CMC/stairsup2/results/cmc_pErr.sto'); rt=[];lt=[]
        for k in HP[1:]:
            if 'pelvis' in k or 'lumbar' in k or 'arm' in k or 'elbow' in k or 'pro_sup' in k or 'wrist' in k: continue
            v=_np.degrees(P[:,HP.index(k)]); e=(float(_np.sqrt(_np.mean(v**2))),float(_np.abs(v).max()),k)
            (rt if k.endswith('_r') else lt).append(e)
        if rt: out['r_track']=max(rt)[0]
        if lt: m=max(lt); out['l_track']=m[0]; out['l_track_max']=m[1]; out['l_track_name']=KO.get(m[2][:-2],m[2])
    except Exception as e: print('leg-quality detail skipped:',e)
    return out
LQ=_leg_quality()
lq_txt=(f"예비 토크 최대: 오른다리 {LQ['r_res']:.0f} N·m({LQ['r_res_name']})"+(f", 왼다리 {LQ['l_res']:.0f} N·m({LQ['l_res_name']}"+(f", 왼발이 바닥을 밀고 떠나는 {LQ['l_res_from']}~{LQ['l_res_to']}% 구간에 몰림 — 재구성 반력과 느린 목표함수의 영향" if LQ['l_res_from'] is not None else '')+")" if LQ['l_res'] is not None else '')
        +(f"; 운동학 추적 RMS: 오른다리 ≤ {LQ['r_track']:.1f}°, 왼다리 ≤ {LQ['l_track']:.1f}°({LQ['l_track_name']}, 순간 최대 {LQ['l_track_max']:.0f}°)" if LQ['r_track'] is not None else f"; 운동학 추적 RMS ≤ {SSA['cmc_tracking_max_rms_deg']}°")
        +f". 오른다리 입각기의 모멘트·근활성은 측정 반력으로 계산돼 이 영향이 작지만, 왼발 바닥 밀기 구간(0~{ltoa}%)의 왼다리 값은 쓰지 말 것.") if LQ['r_res'] is not None else f"예비 토크 최대 {max(SSA['cmc_reserve_max_Nm'].values())} N·m, 운동학 추적 RMS ≤ {SSA['cmc_tracking_max_rms_deg']}°."
# --- CMC optimizer setting actually used (disclosed on the card) ---
def _cmc_setting():
    p=HOME/'rajagopal_sim/CMC/stairsup2/cmc_setup_stairsup2_retry.xml'
    if not p.exists(): p=HOME/'rajagopal_sim/CMC/stairsup2/cmc_setup_stairsup2.xml'
    s=p.read_text(encoding='utf-8'); g=lambda tag:(re.search(rf'<{tag}>\s*([^<]+?)\s*</{tag}>',s) or [None,None])[1]
    return {'fast':(g('use_fast_optimization_target') or 'true').strip().lower()=='true','tol':(g('optimization_convergence_tolerance') or g('optimizer_convergence_criterion') or '1e-4').strip(),'maxiter':g('optimizer_max_iterations'),'file':p.name}
CMS=_cmc_setting()
cmc_set_txt=(f"CMC는 다른 카드와 같은 기본 설정(빠른 목표함수: 관절 가속도를 제약으로 정확히 맞춤)으로는 <b>2.595 s(주기 13%, 왼발이 바닥을 밀고 오른발에 체중이 실리기 시작하는 구간)에서 최적화가 실패</b>해(Ipopt '탐색 방향이 너무 작음', 수렴 기준을 1e-3으로 풀어도 같은 자리), 가속도 오차를 벌점으로 두는 <b>느린 목표함수</b>(OpenSim use_fast_optimization_target = false, 수렴 기준 {CMS['tol']})로 전 구간을 다시 풀었다. 그 대가로 왼발이 바닥을 미는 구간에서 왼다리 예비 토크와 추적 오차가 커졌다(아래 ID 절의 다리별 수치)."
             if not CMS['fast'] else f"CMC는 다른 카드와 같은 설정(빠른 목표함수, 수렴 기준 {CMS['tol']})으로 풀었다.")
# --- same-person descent (Card 03b) and ascent I (Card 04) values for the comparison tables ---
SCD2=SDD['source']['cycle']; AD2=SDD['angles']; MD2=SDD['moments_Nm_per_kg']; ECD2=SDD['emg']['channels']; GD2=SDD['grf_BW']['vertical']; TMD2=SDD['trunk_moments_Nm_per_kg']; LGD=SDD['stairs']['left_grf_reconstruction']; STOD=SDD.get('trunk_so')
kem_d2,kei_d2=mxa(MD2['knee_extension_moment']); pfm_d2,pfi_d2=mna(MD2['ankle_dorsiflexion_moment']); hem_d2,hei_d2=mna(MD2['hip_flexion_moment']); hfm_d2,hfi_d2=mxa(MD2['hip_flexion_moment']); gmax_d2,gmi_d2=mxa(GD2); kfa_d2,kfai_d2=mxa(AD2['knee_flexion']); lmx_d2,lmxi_d2=mxa(TMD2['lumbar_extension_moment']); lexmax_d2,_=mxa(AD2['lumbar_extension']); lexmin_d2,_=mna(AD2['lumbar_extension'])
emg_pkd2={c:int(max((x if x is not None else -1,i) for i,x in enumerate(ECD2[c]['cycle_emg']))[1]) for c in ECD2}
SCU1=SUC['source']['cycle']; AU1=SUC['angles']; MU1=SUC['moments_Nm_per_kg']; GU1=SUC['grf_BW']['vertical']; SSU1=SUC['simulation']; TCU1=SUC['stairs']['toe_clearance_cm']; ECU1=SUC['emg']['channels']
kem_u1,kei_u1=mxa(MU1['knee_extension_moment']); pfm_u1,pfi_u1=mna(MU1['ankle_dorsiflexion_moment']); hem_u1,hei_u1=mna(MU1['hip_flexion_moment']); hfm_u1,hfi_u1=mxa(MU1['hip_flexion_moment']); gmax_u1,gmi_u1=mxa(GU1); kfa_u1,kfai_u1=mxa(AU1['knee_flexion']); kmin_u1,kmini_u1=min((x,i) for i,x in enumerate(AU1['knee_flexion'][:round(SCU1['stance_pct'])+1]) if x is not None)
emg_pku1={c:int(max((x if x is not None else -1,i) for i,x in enumerate(ECU1[c]['cycle_emg']))[1]) for c in ECU1}
def _rr(R,keys): return max(v['rms'] for k,v in R.items() if k in keys)
def _cmp_updown2():
    R=[]
    def row(label,u,d): R.append(f'<tr><td>{label}</td><td class="num">{u}</td><td class="num">{d}</td></tr>')
    row('시행 · 주기 (오른발 접지 → 접지)',f"StepUp 52 · 1단(반력판) → 윗단 · {SCA['duration_s']:.2f} s",f"StepDown 49 · 1단(반력판) → 바닥 · {SCD2['duration_s']:.2f} s")
    row('걸음의 성격','바닥에 선 자세에서 계단에 <b>올라서는 한 걸음</b>','계단 위에서 바닥으로 <b>내려서는 마지막 걸음</b>')
    row('저자 보고 속도 / 분속',f"{ASA['speed_m_s']:.2f} m/s / {ASA['cadence']:.0f}",f"{SDD['stairs']['authors_spatiotemporal']['speed_m_s']:.2f} m/s / {SDD['stairs']['authors_spatiotemporal']['cadence']:.0f}")
    row('입각기',f"{stpa}%",f"{SCD2['stance_pct']}%")
    row('접지 때 발목 / 무릎 / 고관절',f"{AA['ankle_dorsiflexion'][0]:.0f}° / {AA['knee_flexion'][0]:.0f}° / {AA['hip_flexion'][0]:.0f}°",f"{AD2['ankle_dorsiflexion'][0]:.0f}° / {AD2['knee_flexion'][0]:.0f}° / {AD2['hip_flexion'][0]:.0f}°")
    row('접지 방식','발 전체(발목 거의 중립)','발끝부터(저측굴곡)')
    row('무릎 굴곡 최대 (유각)',f"{kfa_a:.0f}° ({kfai_a}%)",f"{kfa_d2:.0f}° ({kfai_d2}%)")
    row('수직 반력 최대 (오른발, 측정)',f"{gmax_a:.2f} BW ({gmi_a}%)",f"{gmax_d2:.2f} BW ({gmi_d2}%)")
    row('무릎 신전 모멘트 최대',f"{kem_a:.2f} N·m/kg ({kei_a}%)",f"{kem_d2:.2f} N·m/kg ({kei_d2}%)")
    row('무릎 일하는 방식','짧아지며 폄 (구심성, 에너지 생성)','늘어나며 버팀 (원심성, 에너지 흡수)')
    row('고관절 신전 모멘트 최대',f"{-hem_a:.2f} N·m/kg ({hei_a}%)",f"{-hem_d2:.2f} N·m/kg ({hei_d2}%)")
    row('고관절 굴곡 모멘트 최대',f"{hfm_a:.2f} N·m/kg ({hfi_a}%)",f"{hfm_d2:.2f} N·m/kg ({hfi_d2}%)")
    row('발목 저측굴곡 모멘트 최대',f"{-pfm_a:.2f} N·m/kg ({pfi_a}%)",f"{-pfm_d2:.2f} N·m/kg ({pfi_d2}%)")
    row('몸통 굽힘 (골반 기준, 측정)',f"{-lex_max_a:.0f}~{-lex_min_a:.0f}°",f"{-lexmax_d2:.0f}~{-lexmin_d2:.0f}°")
    row('요추 신전 모멘트 최대 (몸통 측정)',f"{lmx_a:.2f} N·m/kg ({lmxi_a}%)",f"{lmx_d2:.2f} N·m/kg ({lmxi_d2}%)")
    if STOA and STOD: row('체간 SO 최장근 최대 (R, 모델 추정)',f"{STOA['groups']['erector_lt']['r']['peak']:.2f} ({STOA['groups']['erector_lt']['r']['peak_pct']}%)",f"{STOD['groups']['erector_lt']['r']['peak']:.2f} ({STOD['groups']['erector_lt']['r']['peak_pct']}%)")
    row('왼발 반력 재구성 자체 검사 (수직 RMS)',f"{CKA['rms_pctBW'][1]}% BW",f"{LGD['selfcheck_right_single_support']['rms_pctBW'][1]}% BW")
    row('EMG–CMC 상관 r 평균 (8근육)',f"{SEA['summary']['r_mean']:.2f}",f"{SDD['emg']['summary']['r_mean']:.2f}")
    for c in ('VM','RF','GMAX','BF','SOL','GASMED','PL','TA'):
        if c in ECA and c in ECD2: row(f'EMG 최대 시점 · {KOA[c]}',f"{emg_pka[c]}% (r {ECA[c]['r']:.2f})",f"{emg_pkd2[c]}% (r {ECD2[c]['r']:.2f})")
    return ''.join(R)
def _cmp_up12():
    R=[]
    def row(label,a,b): R.append(f'<tr><td>{label}</td><td class="num">{a}</td><td class="num">{b}</td></tr>')
    row('데이터셋 · 사람',f"Lencioni 2019 · Subject22 (남 {SUBA['age']}세, {SUBA['height_m']*100:.0f} cm, {SUBA['mass_kg']:.0f} kg 실측)","Camargo 2021 · AB25 (체중 약 55 kg·키 약 1.67 m 추정)")
    row('걸음의 성격','바닥에서 두 단 계단에 <b>올라서는 한 걸음</b> (1단 → 윗단)','계단 위 <b>정상 상태</b> 걸음 (3단 → 5단)')
    row('단 높이 / 디딤판',f"{SGA['riser_m']*100:.0f} / {SGA['tread_m']*100:.0f} cm",f"{SUC['stairs']['geometry']['riser_m']*100:.1f} / {SUC['stairs']['geometry']['tread_m']*100:.1f} cm")
    row('주기 시간 / 입각기',f"{SCA['duration_s']:.2f} s / {stpa}%",f"{SCU1['duration_s']:.2f} s / {SCU1['stance_pct']}%")
    row('전진 속도 (주기 평균)',f"{SSA['speed_m_s']:.2f} m/s",f"{SSU1['speed_m_s']:.2f} m/s")
    row('접지 때 발목 / 무릎 / 고관절',f"{AA['ankle_dorsiflexion'][0]:.0f}° / {AA['knee_flexion'][0]:.0f}° / {AA['hip_flexion'][0]:.0f}°",f"{AU1['ankle_dorsiflexion'][0]:.0f}° / {AU1['knee_flexion'][0]:.0f}° / {AU1['hip_flexion'][0]:.0f}°")
    row('입각기 무릎 최소 굴곡',f"{kmin_a:.0f}° ({kmini_a}%)",f"{kmin_u1:.0f}° ({kmini_u1}%)")
    row('무릎 굴곡 최대 (유각)',f"{kfa_a:.0f}° ({kfai_a}%)",f"{kfa_u1:.0f}° ({kfai_u1}%)")
    row('수직 반력 최대',f"{gmax_a:.2f} BW ({gmi_a}%)",f"{gmax_u1:.2f} BW ({gmi_u1}%)")
    row('무릎 신전 모멘트 최대',f"{kem_a:.2f} N·m/kg ({kei_a}%)",f"{kem_u1:.2f} N·m/kg ({kei_u1}%)")
    row('고관절 신전 모멘트 최대',f"{-hem_a:.2f} N·m/kg ({hei_a}%)",f"{-hem_u1:.2f} N·m/kg ({hei_u1}%)")
    row('발목 저측굴곡 모멘트 최대',f"{-pfm_a:.2f} N·m/kg ({pfi_a}%)",f"{-pfm_u1:.2f} N·m/kg ({pfi_u1}%)")
    row('발끝–윗단 모서리 간격 (발 놓을 단)',f"{TCA['landing_cm']:.0f} cm" if TCA.get('landing_cm') is not None else '–',f"{TCU1['landing_cm']:.0f} cm (중간 단 위 {TCU1['intermediate_cm']:.0f} cm)")
    row('몸통·팔',f"마커로 측정 (몸통 굽힘 {-lex_max_a:.0f}~{-lex_min_a:.0f}°)",'마커 없음 → 고정 (뷰어 동작은 합성)')
    row('반대발 반력','바닥·윗단 구간 재구성 (질량중심 가속도)','2·4단 재구성 (같은 사람의 다른 시행)')
    row('RRA 잔차 모멘트 RMS (최대 축)',f"{_rr(rraRa,('MX','MY','MZ')):.0f} N·m",f"{_rr(SSU1['rra_residuals'],('MX','MY','MZ')):.0f} N·m")
    row('EMG 채널 / EMG–CMC r 평균',f"8 / {SEA['summary']['r_mean']:.2f}",f"10(+외복사근) / {SUC['emg']['summary']['r_mean']:.2f}")
    for c,c1 in (('VM','VM'),('RF','RF'),('BF','BF'),('SOL','SOL'),('GASMED','GASMED'),('TA','TA')):
        if c in ECA and c1 in ECU1: row(f'EMG 최대 시점 · {KOA[c]}',f"{emg_pka[c]}% (r {ECA[c]['r']:.2f})",f"{emg_pku1[c1]}% (r {ECU1[c1]['r']:.2f})")
    return ''.join(R)
CMP_UD2=_cmp_updown2(); CMP_U12=_cmp_up12()
knee_cmp2=(f"이 사람은 무릎 신전 모멘트가 오르기 {kem_a:.2f}, 내려가기 {kem_d2:.2f} N·m/kg로 <b>오르기가 더 컸다</b> — Protopapadaki 2007(젊은 성인 33명, 오르기가 무릎 +0.17 N·m/kg 큼)과 같은 방향이다. 다만 이 오르기는 바닥에서 올라서는 첫걸음이라 정상 상태 걸음보다 끌어올리는 일이 클 수 있다."
           if kem_a>kem_d2 else f"이 사람은 무릎 신전 모멘트가 오르기 {kem_a:.2f}, 내려가기 {kem_d2:.2f} N·m/kg로 <b>내려가기가 더 컸다</b>. Protopapadaki 2007(젊은 성인 33명)은 오르기가 무릎 +0.17 N·m/kg 크다고 보고했으므로 이 사람·이 시행의 결과를 일반화하지 말 것.")
_cmc_knee2=(f"몸을 끌어올리는 구간의 무릎 폄을 CMC는 대퇴직근({apka['rect_fem'][0]:.2f}, {apka['rect_fem'][1]}%)에 더 많이, 광근({apka['vasti'][0]:.2f}, {apka['vasti'][1]}%)에 적게 배분했다. 측정 EMG는 내측광근이 {emg_pka['VM']}%, 대퇴직근이 {emg_pka['RF']}%에 최대다."
            if apka['rect_fem'][0]>apka['vasti'][0] else f"무릎 폄은 CMC에서 광근({apka['vasti'][0]:.2f}, {apka['vasti'][1]}%)이 대퇴직근({apka['rect_fem'][0]:.2f}, {apka['rect_fem'][1]}%)보다 크게 나왔고, 측정 EMG 내측광근 최대({emg_pka['VM']}%)와 시점을 견줘 볼 것.")
if STOA:
    TGa=STOA['groups']; era=TGa['erector_lt']; ila=TGa['erector_il']; mfa=TGa['multifidus']; abda=[(TGa[g][s]['peak'],g,s,TGa[g][s]['peak_pct']) for g in ('rect_abd','int_obl','ext_obl','trans_abd') for s in ('r','l')]; abmaxa=max(abda)
    GNa={'rect_abd':'복직근','int_obl':'내복사근','ext_obl':'외복사근','trans_abd':'복횡근'}; RESa=STOA['lumbar_reserve_Nm']; resmaxa=max(RESa['lumbar_ext']['max'],RESa['lumbar_bend']['max'],RESa['lumbar_rot']['max'])
    TRUNK_NOTE['stairsup2']=(f"<b>읽는 법</b> · 이 시행은 <b>몸통·팔 마커가 있어</b> 요추 각도가 측정값이다(골반 기준 몸통 굽힘 {-lex_max_a:.0f}~{-lex_min_a:.0f}°, 옆 굽힘 {lb_min_a:.0f}~{lb_max_a:.0f}°, 회전 {lr_min_a:.0f}~{lr_max_a:.0f}°; 기립 자세에서 {-STPA['lumbar_extension']:.0f}° 굽힘). "
     f"요추 모멘트는 신전 최대 {lmx_a:.2f} N·m/kg({lmxi_a}%), 측굴 최대 {lbm_a:.2f}, 회전 {lrm_a:.2f}로 같은 사람의 내려가기({lmx_d2:.2f})와 견줄 수 있고, 걷기(0.40 / 0.33 / 0.19)보다 크다. 그 위에서 돌린 정적 최적화의 체간 활성도는 최장근 R {era['r']['peak']:.2f}({era['r']['peak_pct']}%) / L {era['l']['peak']:.2f}({era['l']['peak_pct']}%), 장늑근 R {ila['r']['peak']:.2f} / L {ila['l']['peak']:.2f}, 다열근 R {mfa['r']['peak']:.2f} / L {mfa['l']['peak']:.2f}, 가장 큰 복근은 {GNa[abmaxa[1]]} {'R' if abmaxa[2]=='r' else 'L'} {abmaxa[0]:.2f}({abmaxa[3]}%). SO가 남긴 요추 예비 토크는 최대 {resmaxa:.1f} N·m. "
     "계단 오르기 I(Camargo, 몸통 고정)과 달리 이 값들은 실제 몸통 움직임에 대한 추정이지만, <b>이 데이터셋에는 체간 EMG가 없어 측정으로 검증하지 않았다</b>. "
     "<b>한계</b> · 보행 카드와 같음(단일 요추 관절, 중립 자세 경로, 공동수축 과소추정, 광배근 제외, 극근은 최장근 값으로 대체, 대요근 중복) + 왼발 반력이 재구성값이라 왼발 지지 구간(0~"+f"{ltoa}%, {lhsa}~100%)의 체간 모멘트·활성도는 그만큼 흔들림, 몸통 마커가 피부 위 6개(뺨 2·C7·등·어깨 2)라 요추 분절 움직임은 알 수 없음.")
ft_txt=(f" 반력판은 {FT['on']:.2f} s에 20 N을 넘지만 처음 {FT['dur']*1000:.0f} ms 동안은 최대 {FT['pre_max_N']:.0f} N({FT['pre_max_BW']:.2f} BW)의 <b>가벼운 첫 닿음</b>이고, {FT['rise']:.2f} s부터 실리기 시작해 {FT['half']:.2f} s에 체중의 절반을 넘는다(그동안 왼발이 바닥에서 몸을 받친다). 주기 0%는 이 첫 닿음이다." if FT and FT['dur']>0.03 else '')
STAIRSUP2_HTML=f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>계단 오르기 II 카드 (몸통·팔 측정) · Motion EMG Archive</title>
<meta name="claude:search" content="계단 오르기(stair ascent) 한 걸음을 OpenSim Rajagopal 2016 모델과 Lencioni 2019 공개 데이터셋(Sci Data, figshare, CC BY 4.0; 피험자 Subject22 — 계단 내려가기 II 카드와 같은 사람·같은 계단; LAMB 마커 29개(머리·몸통·팔 포함)·반력판·표면 EMG 8채널)으로 정리한 동작 해부학 카드 04b. 바닥에서 두 단 계단에 올라서는 한 걸음, 몸통과 팔을 측정값으로 움직인 계단 오르기, 왼발 반력 재구성(질량중심 가속도), OpenSim 4.6 IK·RRA·CMC·ID, McFadyen & Winter 1988 오르기 5위상, 관절각·요추 각도·모멘트·지면반력·근활성 곡선, CMC-EMG 대조, 같은 사람의 오르기 vs 내려가기 비교표, 오르기 I vs II 비교표, 발끝-단 모서리 간격, 체간 SO 추정, 계단이 그려진 3D 뷰어 링크. stair ascent card with measured trunk and arms, step-up onto a two-step staircase, Lencioni dataset, EMG validation.">
{css}
</head>
<body>
<div class="wrap">
<header>
 <div>
  <div class="kicker">Motion EMG Archive · Card 04b</div>
  <h1>계단 오르기 II (Stair ascent · 몸통·팔 측정)</h1>
  <p class="sub">공개 계단 보행 데이터셋(Lencioni 2019, Sci Data, CC BY 4.0) + OpenSim 공개 모델로 만든 동작 해부학 카드 · <b>계단 내려가기 II 카드와 같은 사람·같은 계단</b>의 오르기 시행 · 바닥에 선 자세에서 두 단 계단에 <b>올라서는 한 걸음</b> · 머리·몸통·팔 마커로 <b>전신 움직임을 측정값으로 계산</b> · 다리 근활성은 같은 시행의 EMG 8채널과 대조(r 평균 {SEA['summary']['r_mean']:.2f}) · 왼발 반력은 재구성 · 템플릿 v0.3 · 2026-12-15</p>
 </div>
 <div style="display:flex;gap:8px;flex-wrap:wrap"><a class="btn" href="{STAIRSUP2_VIEWER}" style="text-decoration:none">3D 뷰어 열기</a><a class="btn" href="{STAIRS2_CARD_A}" style="text-decoration:none">계단 내려가기 II 카드 (같은 사람)</a><a class="btn" href="{STAIRSUP_CARD}" style="text-decoration:none">계단 오르기 I 카드 (Camargo)</a><a class="btn" href="{STAIRS_CARD}" style="text-decoration:none">계단 내려가기 I 카드</a><a class="btn" href="{WALK_CARD}" style="text-decoration:none">보행 카드</a><a class="btn" href="{RUN_CARD}" style="text-decoration:none">달리기 카드</a><button class="btn" id="themeBtn">다크/라이트</button><button class="btn" id="copyBtn">JSON 복사</button></div>
</header>

<div class="src">
 <b>재료</b> · 3D 애니메이션: <a href="{STAIRSUP2_VIEWER}">계단 오르기 3D 뷰어 II</a> (두 단 계단을 논문 치수대로 그리고, OpenSim이 계산한 뼈 자세와 근육 경로로 재생; 하지 근육은 BodyParts3D 해부 메시를 경로에 맞춰 변형, <b>몸통·팔은 마커로 측정한 움직임</b>, 허리·배 근육 색은 정적 최적화 추정, 팔 근육은 활성도 없음) · 해부학 파라미터: <b>Rajagopal 2016 full-body model</b> ·
 동작 데이터: <b>Lencioni 등 2019</b> 공개 데이터셋(Sci Data; figshare, CC BY 4.0) 피험자 <b>Subject{SUBA['id']}</b> — <a href="{STAIRS2_CARD_A}">계단 내려가기 II 카드</a>와 <b>같은 사람</b>(걷기·달리기·Camargo 계단 카드와는 다른 사람; 남, {SUBA['age']}세, 키 {SUBA['height_m']*100:.0f} cm, 체중 {SUBA['mass_kg']:.0f} kg 실측; RRA 질량 보정 뒤 {SSA['mass_kg']} kg) · 같은 두 단 나무 계단(단 높이 {SGA['riser_m']*100:.0f} cm, 첫 단 디딤판 {SGA['tread_m']*100:.0f} cm, 반력판은 첫 단 아래 하나) 오르기 시행 StepUp 52 · 마커 200 Hz(LAMB 프로토콜 29개: 뺨 2·C7·등·어깨 2·팔꿈치 2·손목 2 + 하지 18) · 반력 800 Hz · 표면 EMG 오른쪽 8채널 800 Hz. OpenSim 4.6으로 Scale(내려가기 II와 공유) → IK(마커 RMS {SSA['ik_marker_rms_cm']} cm) → RRA ×3 → 근력 {SSA['pipeline'].split('근력 ')[1].split('배')[0]}배 보정 → CMC → ID 직접 계산 ·
 오른발 주기 기준: <b>1단(반력판) 접지 {SCA['HS']} s → 윗단 접지 {SCA['HS_next']} s</b> ({SCA['duration_s']} s · toe-off {SCA['TO']} s = {stpa}%; 왼발은 바닥 → 윗단) · 위상 구분: McFadyen & Winter 1988의 오르기 5단계를 이 피험자의 사건으로 나눔(아래) · 저자 보고 속도 {ASA['speed_m_s']:.2f} m/s, 분속 {ASA['cadence']:.0f}
</div>

<h2>이 데이터의 특이사항 <span class="tag">읽기 전에</span></h2>
<ul style="font-size:14px">
 <li><b>같은 사람, 같은 계단, 다른 시행</b>: <a href="{STAIRS2_CARD_A}">계단 내려가기 II(Card 03b)</a>는 이 사람의 StepDown 49, 이 카드는 StepUp 52다. 같은 세션의 같은 마커·반력판·EMG 전극이므로 두 카드의 수치를 직접 비교할 수 있다(아래 <a href="#updown2">오르기 vs 내려가기</a> 표). 계단 오르기 I(Camargo AB25)과는 다른 사람·다른 계단이라 <a href="#up12">오르기 I vs II</a> 표는 경향 비교용이다.</li>
 <li><b>올라서는 한 걸음이지 정상 상태 걸음이 아니다</b>: 이 데이터셋의 계단은 두 단뿐이라 피험자는 바닥에 선 자세에서 오른발을 1단(반력판)에 올리고 몸을 끌어올린 뒤 윗단(2단 높이의 블록)에 오른발을 놓는다. 즉 한 주기에 몸이 바닥 높이에서 {SSA['cycle_rise_m']*100:.0f} cm 올라가고(오른발은 1단 → 윗단, 왼발은 바닥 → 윗단), 정지 상태에서 출발하므로 속도({ASA['speed_m_s']:.2f} m/s)가 느리고 입각기({stpa}%)가 길다. 계단 위에서 정상 상태인 걸음(Card 04, 3단 → 5단)과 성격이 다르니 수치를 규준처럼 쓰지 말 것.{ft_txt}</li>
 <li><b>몸통·팔이 측정값</b>: 머리(뺨 2)·C7·등(흉추 후만 꼭지)·어깨·팔꿈치·손목 마커가 있어 요추 3자유도와 어깨·팔꿈치를 자유롭게 두고 IK를 풀었다(손목만 마커가 없어 고정). 계단 오르기 I(Card 04)에서 몸통·팔을 골반에 고정하고 화면 동작을 합성했던 한계가 여기서는 없다. 단, 모델의 요추는 한 관절(골반–몸통)이고 몸통 마커는 피부 위 6개라 분절별 척추 움직임은 아니며, 기립 자세(데이터셋 standing trial, 내려가기 II와 같은 Scale)에서 몸통은 골반 기준 {-STPA['lumbar_extension']:.0f}° 굽힘, 팔꿈치 {STPA['elbow_flex_r']:.0f}°였다.</li>
 <li><b>왼발 반력은 재구성값</b>: 반력판이 첫 단 아래 하나뿐이라 오른발(1단) 반력만 측정됐다. 왼발이 바닥을 밀어내는 0~{ltoa}%와 윗단에 닿은 뒤 {lhsa}~100%의 왼발 반력은 <b>전신 질량중심 가속도</b>(모델 질량 분포 + IK, 6 Hz 저역통과)에서 F<sub>왼</sub> = m(a<sub>COM</sub>+g) − F<sub>오른</sub>으로 재구성했고, 압력중심은 바닥에서는 발 앞부분(엄지·5번 발허리 중점, 밀어내는 구간), 윗단에서는 측정한 오른발 오르기 입각기의 압력중심 궤적을 발 좌표계로 옮겨 넣었다. 같은 식을 오른발 단독 지지 구간({CKA['window_s'][0]}–{CKA['window_s'][1]} s)에 적용해 측정값과 비교하면 수직력 RMS 오차 {CKA['rms_N'][1]} N(체중의 {CKA['rms_pctBW'][1]}%), 앞뒤 {CKA['rms_N'][0]} N, 좌우 {CKA['rms_N'][2]} N(치우침 {CKA['bias_N'][1]} N). 재구성한 왼발 수직력 최대 {LGA['left_peak_Fy_BW']:.2f} BW(바닥 밀어내기), 두 발 합 {LGA['total_Fy_min_BW']:.2f}~{LGA['total_Fy_max_BW']:.2f} BW. 오른발 주기의 오른발 반력(1단)은 전부 측정값이다.</li>
 <li><b>반력판 압력중심 보정과 계단 위치</b>: 데이터셋의 압력중심은 반력판 평면(단 윗면보다 18 cm 아래) 기준이라 단 윗면으로 옮겼다(P = P<sub>판</sub> + h·(F<sub>x</sub>,0,F<sub>z</sub>)/F<sub>y</sub>, h = 0.18 m). 1단 앞 모서리 위치는 같은 계단의 내려가기 시행 내보내기에서 가져왔고(이 시행에서 가장 뒤쪽에 실린 압력중심은 그 모서리보다 {(EVA['stairs']['nosing1_x_lab']['this_trial_cop_bound']-EVA['stairs']['nosing1_x_lab']['used'])*100:.0f} cm 앞에 있어 모순이 없다), 윗단 블록의 앞 모서리는 발 마커가 내려앉는 위치로 정했다.</li>
 <li><b>주기 끝</b>: 윗단에는 반력판이 없어 발뒤꿈치·발끝 마커가 멈추는 순간으로 윗단 접지({SCA['HS_next']} s)를 정했다. 저자들의 스트라이드 끝({ASA['t_end_authors']} s)은 이보다 뒤이므로 저자 평균 곡선과 백분율이 조금 어긋난다.</li>
 <li><b>EMG 정규화</b>: 한 시행에 한 걸음만 있어 각 채널을 <b>이 걸음 안의 최대값</b>으로 정규화했다(내려가기 II와 같은 방식, 걷기·달리기 카드는 시행 최대). 채널은 전경골근·가자미근·내측 비복근·장비골근·대퇴직근·내측광근·대퇴이두근·대둔근(오른쪽)이고 체간·중둔근 EMG는 없다.</li>
 <li><b>잔차와 CMC 설정</b>: RRA 뒤 골반 잔차 모멘트 RMS {_rr(rraRa,('MX','MY','MZ')):.1f} N·m(최대 {max(v['max'] for k,v in rraRa.items() if k in ('MX','MY','MZ')):.0f}), 잔차 힘 RMS {_rr(rraRa,('FX','FY','FZ')):.1f} N. {cmc_set_txt}</li>
 <li><b>EMG 대조</b>: 오른쪽 8근육 r 평균 {SEA['summary']['r_mean']:.2f}(같은 사람의 내려가기 {SDD['emg']['summary']['r_mean']:.2f}, 오르기 I {SUC['emg']['summary']['r_mean']:.2f}, 걷기 0.43). {'·'.join(KOA[c] for c in good_a) if good_a else '없음'}은 r ≥ 0.5로 타이밍이 맞고, {'·'.join(KOA[c] for c in poor_a) if poor_a else '없음'}은 r &lt; 0.2로 맞지 않는다. {_cmc_knee2} 환자 설명은 EMG 모드로 할 것.</li>
</ul>

<h2>주기 요약</h2>
<div class="tiles" id="tiles"></div>
<div class="phbar"><span>입각기 (stance) {stpa}% · 지면반력 기준</span><span>유각기 {round(100-stpa,1)}%</span></div>
<div class="phases" id="phases"></div>
<p class="muted" style="font-size:12px">{SA['phase_note']}. 한 주기에 몸이 바닥 높이에서 {SSA['cycle_rise_m']*100:.0f} cm 올라가며(오른발은 1단 → 윗단) 앞으로 {SSA['cycle_advance_m']:.2f} m 나아간다. 두 발이 함께 땅에 있는 구간은 0~{ltoa}%와 {lhsa}~{toPa}%. 골반이 가장 빠르게 올라가는 속도 {SSA['pelvis_vy_max_m_s']:.2f} m/s.</p>

<h2>핵심 순간과 근육군 <span class="tag">환자 설명용 · 3D 뷰어 연동</span></h2>
<p class="sub">환자에게 보여줄 때는 뷰어의 <b>환자 설명 모드</b>(쉬운 말·큰 글씨·0.25배속)를 켜고 핵심 순간 버튼을 누르면 그 순간에서 멈추고 해당 근육군만 색이 남습니다. 아래 링크는 그 장면으로 바로 열립니다. 이 뷰어에서는 몸통과 팔이 측정값대로 움직이고, 허리·배 근육 색은 모델 추정(SO)입니다.</p>
<div class="tablewrap"><table>
<tr><th>순간</th><th class="num">오른발 주기</th><th>강조 근육군</th><th>환자용 설명</th><th>뷰어</th></tr>
{km_rows_stairsup2(STAIRSUP2_VIEWER)}</table></div>
<div class="note"><b>장면 코드 읽는 법</b> · 뷰어 주소 끝의 # 뒤가 장면 코드다. <code>simple</code> 환자 설명 모드 · <code>km</code>+순간(land/accept/pullup/balance/push/clear/place/trunk) · <code>p47</code> 주기 47%에서 멈춤 · <code>g</code>+근육군(hipext/hipflex/hipabd/hipadd/kneeext/kneeflex/pf/df/shock/swing/trunk/arm/foot) · <code>v</code>+시점(side/front/back/iso) · <code>s25</code> 0.25배속 · <code>play</code>/<code>pause</code> · <code>srcso</code> 다리+체간 정적 최적화 활성도 · <code>srcemg</code> EMG 측정값. <code>L1</code>/<code>L2</code> 겉층/중간층까지 벗기기 · <code>ghost</code> 벗긴 근육을 반투명으로 남김 · <code>iso.vasmed_r.vaslat_r</code> 고른 근육만 보기(<code>hide.</code>는 숨기기 · 근육 키는 뷰어 '근육 고르기·벗기기' 패널에서 복사). 붙임표(-)로 이어 쓴다. 예: <a href="{STAIRSUP2_VIEWER}#simple-kmpullup-vside-s25-pause">#simple-kmpullup-vside-s25-pause</a>. 같은 사람의 <a href="{STAIRS2_VIEWER_A}#simple-kmlower-vside-s25-pause">내려가기 II '천천히 내리기'</a>를 나란히 열면 두 방향을 비교해 보여줄 수 있다. 인터넷이 없는 곳에서는 오프라인 묶음 파일(stairsup2_viewer_offline.html) 하나로 같은 기능을 쓴다.</div>

<h2>관절 운동학 (IK)</h2>
<p class="sub">마커 데이터 역운동학(내려가기 II와 같은 기립 시행으로 Scale 후 IK, 마커 RMS 오차 {SSA['ik_marker_rms_cm']} cm) 결과. 모두 오른쪽 다리, 굴곡/배측굴곡 양(+). 접지 순간 무릎 {AA['knee_flexion'][0]:.0f}°·고관절 {AA['hip_flexion'][0]:.0f}° 굽힌 채 발 전체가 1단에 놓이고(발목 {AA['ankle_dorsiflexion'][0]:.0f}°), 입각기에 무릎은 {kmin_a:.0f}°({kmini_a}%)까지, 고관절은 {hmin_a:.0f}°({hmini_a}%)까지 펴진다. 발목은 입각 초반 {dfa_a:.0f}° 배측굴곡({dfi_a}%)에서 toe-off 무렵 {-pfa_a:.0f}° 저측굴곡({pfai_a}%)으로 밀어낸다. 유각에서 무릎 최대 {kfa_a:.0f}°({kfai_a}%), 고관절 최대 {hfa_a:.0f}°({hfai_a}%)로 다리를 윗단 위로 든다. <b>요추(골반–몸통) 각도도 측정값</b>: 몸통 굽힘 {-lex_max_a:.0f}~{-lex_min_a:.0f}°(아래 체간 절). {acmp_txt}호버로 값 확인.</p>
<div class="grid3" id="angleCharts"></div>

<h2>지면반력과 관절 모멘트 (ID)</h2>
<p class="sub">지면반력은 체중(BW)으로, 모멘트는 체질량(N·m/kg)으로 정규화. 모멘트는 내부(근육) 모멘트이며 굴곡/배측굴곡 양(+). 오른발 수직 반력(측정)은 몸을 끌어올리는 {gmi_a}%에 {gmax_a:.2f} BW로 최대(정지 상태에서 출발하므로 접지 직후 봉우리가 뚜렷하지 않다). 무릎 신전 모멘트는 체중 받기~끌어올리기 {kei_a}%에 <b>{kem_a:.2f} N·m/kg</b>로 최대(같은 사람의 내려가기 {kem_d2:.2f}, 오르기 I {kem_u1:.2f}){f", 입각 후반({kfmi_a}%)에는 무릎 굴곡 모멘트 {-kfm_a:.2f}로 뒤집힌다" if kfm_a<-0.1 else ""}. 고관절 신전 모멘트 최대 {-hem_a:.2f} N·m/kg({hei_a}%), 발목 저측굴곡 모멘트는 밀어 올리는 {pfi_a}%에 {-pfm_a:.2f} N·m/kg(내려가기 {-pfm_d2:.2f}). 요추 신전 모멘트 최대 {lmx_a:.2f} N·m/kg({lmxi_a}%; 몸통 측정값 기준).</p>
<div class="note">관절 모멘트(ID)와 근활성(CMC)은 RRA로 다듬은 구간 <b>{SSA['cmc_window_s'][0]:.3f}–{SSA['cmc_window_s'][1]:.3f} s</b>에서 계산했다(CMC 결과는 {SSA['cmc_window_s'][0]:.3f} s부터 나와 주기 첫 {SSA['cmc_stitch_pct']}%는 주기 끝의 값으로 이어 붙였고 그래프에 '이음새'로 표시; ID는 첫 {SSA['id_stitch_pct']}%). 오른발 입각기의 오른다리 모멘트는 측정 반력만 쓰므로 왼발 재구성의 영향을 받지 않는다. 품질: RRA 잔차 힘 RMS ≤ {_rr(rraRa,('FX','FY','FZ'))} N, 잔차 모멘트 RMS ≤ {_rr(rraRa,('MX','MY','MZ'))} N·m(최대 {max(v['max'] for k,v in rraRa.items() if k in ('MX','MY','MZ'))}); CMC 잔차 힘 RMS ≤ {_rr(cmcRa,('FX','FY','FZ'))} N(최대 {max(v['max'] for k,v in cmcRa.items() if k in ('FX','FY','FZ'))}), 잔차 모멘트 RMS ≤ {_rr(cmcRa,('MX','MY','MZ'))} N·m(최대 {max(v['max'] for k,v in cmcRa.items() if k in ('MX','MY','MZ'))}), {lq_txt} CMC 설정은 위 특이사항 참고.</div>
<div class="grid2" id="forceCharts"></div>

<h2>근활성 추정 (CMC) <span class="tag">시뮬레이션 · 같은 시행 EMG와 대조</span></h2>
<p class="sub">Computed Muscle Control이 추정한 활성도(0~1). 근육군은 모델 내 분할 근육을 평균. {_cmc_knee2} 종아리는 비복근({apka['gastroc'][0]:.2f}, {apka['gastroc'][1]}%)·가자미근({apka['soleus'][0]:.2f}, {apka['soleus'][1]}%)이 밀어 올리는 구간에 켜지고(측정 EMG 가자미근 최대 {emg_pka['SOL']}%, 내측 비복근 {emg_pka['GASMED']}%), 전경골근은 {apka['tib_ant'][0]:.2f}({apka['tib_ant'][1]}%)까지 올라간다(EMG 최대 {emg_pka['TA']}%). 대둔근 CMC 최대 {apka['glut_max'][0]:.2f}({apka['glut_max'][1]}%; EMG 최대 {emg_pka['GMAX']}%), 중둔근 {apka['glut_med'][0]:.2f}({apka['glut_med'][1]}%; EMG 없음). 3D 뷰어의 다리 근육 색이 이 값이다 — <b>r이 낮은 근육(아래 표)의 크기는 쓰지 말고</b> 타이밍 정도만 경향으로 볼 것(환자 설명은 EMG 모드로).</p>
<div class="grid3" id="actCharts"></div>

<h2>EMG 대조 (검증) <span class="tag">같은 피험자 · 같은 시행 · 오른쪽 8근육</span></h2>
<p class="sub">표면 EMG 포락선(측정)과 CMC 활성도(추정)를 주기 위에 겹쳤다. 두 신호는 <b>각각 자기 최대값으로 정규화</b>해 타이밍·모양만 비교한다(진폭 비교 아님). r = 피어슨 상관, 지연 = 교차상관 최대 지연(+면 CMC가 EMG보다 늦음), on/off 일치 = 각 신호 최대의 20% 기준 켜짐/꺼짐이 같은 시간 비율. 비교 구간 {SEA['window_s'][0]:.3f}–{SEA['window_s'][1]:.3f} s. r 평균 {SEA['summary']['r_mean']:.2f}(같은 사람의 내려가기 {SDD['emg']['summary']['r_mean']:.2f}, 오르기 I {SUC['emg']['summary']['r_mean']:.2f}, 걷기 0.43, 달리기 0.23). 장비골근(PL)은 모델의 perlong과 비교.</p>
<div class="tiles" id="emgTiles"></div>
<div class="grid3" id="emgCharts"></div>
<div class="tablewrap"><table id="emgTable"></table></div>
<div class="note" id="emgNote"></div>

<h2 id="updown2">오르기 vs 내려가기 <span class="tag">같은 사람 · 같은 계단 · 다른 시행</span></h2>
<p class="sub">이 카드(StepUp 52, 1단 → 윗단)와 <a href="{STAIRS2_CARD_A}">계단 내려가기 II 카드</a>(StepDown 49, 1단 → 바닥)의 오른쪽 다리·몸통 수치를 나란히 둔다. 같은 세션의 같은 반력판·전극이라 측정 조건이 같고, 두 시행 모두 몸통이 측정값이라 <b>요추 각도·모멘트까지 비교</b>할 수 있다. 오르기는 근육이 <b>짧아지며 몸을 들어 올리는(구심성)</b> 동작이고 내려가기는 <b>늘어나며 몸을 받쳐 내리는(원심성)</b> 동작이라는 것이 두 열의 차이다(McFadyen & Winter 1988). {knee_cmp2}</p>
<div class="tablewrap"><table>
<tr><th>항목</th><th class="num">오르기 II (이 카드)</th><th class="num">내려가기 II (Card 03b)</th></tr>
{CMP_UD2}</table></div>
<div class="note">EMG 최대 시점은 각 동작의 오른발 주기(접지 0% → 다음 접지 100%) 기준이며, 두 시행 모두 걸음 안 최대로 정규화했지만 전극 상태가 같아도 한 걸음 최대값은 비교 기준이 아니므로 크기는 비교하지 않는다. 광근은 오르기에서 체중 받기~끌어올리기에, 내려가기에서는 천천히 내리는 구간에 최대인 것이 교과서적 차이다.</div>

<h2 id="up12">오르기 I vs II <span class="tag">다른 사람 · 다른 계단 · 경향 비교</span></h2>
<p class="sub"><a href="{STAIRSUP_CARD}">계단 오르기 I(Card 04, Camargo AB25)</a>은 계단 위 정상 상태 걸음이고 이 카드는 바닥에서 올라서는 한 걸음이다. 사람·계단·속도·반력 재구성 방식이 모두 달라 수치 차이를 "오르기의 개인차"로 읽지 말고, <b>접지 자세·무릎 가동범위·모멘트의 순서</b>처럼 두 사람에게 같은 것과, <b>속도·입각기·반력 봉우리</b>처럼 걸음의 성격에 따라 달라지는 것을 가르는 데 쓸 것.</p>
<div class="tablewrap"><table>
<tr><th>항목</th><th class="num">오르기 II (이 카드)</th><th class="num">오르기 I (Card 04)</th></tr>
{CMP_U12}</table></div>

{trunk_section('stairsup2') if STOA else ''}<h2>위상별 해부학 표</h2>
<p class="sub">각 위상 중간 지점의 관절각(IK)과 CMC 상위 3개 근육군, 그리고 문헌 EMG 기반 주동근(McFadyen & Winter 1988의 계단 오르기 근전도 요약)을 나란히 둠. 두 열이 다른 곳이 "시뮬레이션 한계" 또는 "이 피험자 특성"으로 읽을 지점.</p>
<div class="tablewrap"><table id="phaseTable"></table></div>

<h2>근육 파라미터 (Rajagopal 2016) <span class="tag">모델 XML에서 자동 추출</span></h2>
<p class="sub">Hill형 근육 모델의 핵심 4개 파라미터와 기시·정지 분절(일반 모델 값, 이 피험자용 Scale·근력 보정 전). 열 머리글 클릭으로 정렬.</p>
<div class="filters" id="muscleFilters"></div>
<div class="tablewrap"><table id="muscleTable"></table></div>

<h2>임상 해석 메모</h2>
<ul style="font-size:14px">
 <li><b>굽힌 다리로 체중 받기 (0~{pha['WA']['end']}%)</b>: 무릎 {AA['knee_flexion'][0]:.0f}°·고관절 {AA['hip_flexion'][0]:.0f}° 굽힌 채 발 전체가 1단에 놓인다(발목 {AA['ankle_dorsiflexion'][0]:.0f}°, 같은 사람의 내려가기 발끝 접지와 다름). 바닥의 왼발이 밀어내며 체중을 넘겨주는 동안({ltoa}%까지) 오른발 수직 반력이 {GA[ltoa] if GA[ltoa] is not None else 0:.2f} BW까지 들어오고 고관절 신전 모멘트가 {-hem_a:.2f} N·m/kg({hei_a}%)로 최대 — 대둔근·햄스트링이 앞으로 굽힌 몸통({-AA['lumbar_extension'][0]:.0f}°, 측정)이 더 꺾이지 않게 잡으면서 엉덩이를 펴기 시작한다. 측정 EMG 대둔근 최대 {emg_pka['GMAX']}%, 내측광근 {emg_pka['VM']}%, 대퇴직근 {emg_pka['RF']}%.</li>
 <li><b>몸 끌어올리기 ({pha['PU']['start']}~{pha['PU']['end']}%)</b>: 무릎이 {AA['knee_flexion'][pha['PU']['start']]:.0f}°에서 {kmin_a:.0f}°로 펴지며 골반이 최대 {SSA['pelvis_vy_max_m_s']:.2f} m/s로 올라간다. 무릎 신전 모멘트 최대 <b>{kem_a:.2f} N·m/kg({kei_a}%)</b>, 수직 반력 최대 {gmax_a:.2f} BW({gmi_a}%) — 대퇴사두근의 <b>구심성</b> 일이 계단 오르기의 핵심이며, 정지 상태에서 한 단을 올라서는 이 걸음은 <b>스텝업(step-up) 운동 그 자체</b>다. <b>사두근 약화·무릎 관절염·슬개대퇴 통증에서 오르기가 힘들고 난간을 잡거나 몸을 앞으로 숙이는 이유</b>가 이 숫자다. 치료 목표로 삼을 지점: 높이 {SGA['riser_m']*100:.0f} cm 스텝업을 손 안 짚고 올라가기.</li>
 <li><b>앞으로 옮기기·밀어 올리기 ({pha['FCN']['start']}~{pha['FCN']['end']}%)</b>: 한 다리로 선 채 몸을 앞·위로 보내고, 발목 저측굴곡 모멘트가 {-pfm_a:.2f} N·m/kg({pfi_a}%)로 최대. 종아리(가자미근 EMG 최대 {emg_pka['SOL']}%, 내측 비복근 {emg_pka['GASMED']}%, 장비골근 {emg_pka['PL']}%)가 뒤꿈치를 들어 마지막으로 밀어 준다 — 뒤꿈치 들기(heel rise) 근력이 오르기 속도를 좌우한다. 반대 발이 윗단에 닿은 뒤({lhsa}%) 이 발이 떠난다({toPa}%). 중둔근·대퇴근막장근이 골반을 잡는 구간이기도 하다(이 데이터셋에 중둔근 EMG는 없음).</li>
 <li><b>발 들어 넘기기 ({pha['FCL']['start']}~{pha['FCL']['end']}%)</b>: 무릎 {kfa_a:.0f}°({kfai_a}%), 고관절 {hfa_a:.0f}°({hfai_a}%)까지 굽혀 다리를 윗단 위로 든다. 발끝(엄지 마커)이 윗단 앞 모서리를 {f"약 <b>{TCA['landing_cm']:.0f} cm</b> 위로" if TCA.get('landing_cm') is not None else ''} 지난다({pha['FCL']['end']}%). 전경골근이 발끝을 든다(EMG 최대 {emg_pka['TA']}%, CMC {apka['tib_ant'][0]:.2f}). 계단 오르기에서 넘어지는 사고는 발끝이 모서리에 걸리는 이 구간에서 나므로, 고관절·무릎 굴곡 가동범위와 발목 배측굴곡을 환자에게 설명할 지점.</li>
 <li><b>발 놓기 ({pha['FP']['start']}~100%)</b>: 무릎을 약 {AA['knee_flexion'][92]:.0f}° 굽힌 채 발을 윗단 위에 놓는다. 햄스트링(대퇴이두근 EMG 최대 {emg_pka['BF']}%)이 앞으로 나간 다리를 멈추고, 전경골근은 닿을 때까지 발끝을 들어 둔다.</li>
 <li><b>몸통·팔 (측정)</b>: 몸통은 한 주기 내내 골반 기준 {-lex_max_a:.0f}~{-lex_min_a:.0f}° 앞으로 굽힌 채이고(같은 사람의 내려가기 {-lexmax_d2:.0f}~{-lexmin_d2:.0f}°) 옆 굽힘 {lb_min_a:.0f}~{lb_max_a:.0f}°, 회전 {lr_min_a:.0f}~{lr_max_a:.0f}°. 팔은 어깨 굽힘 {LRA['arm_flex_r'][0]:.0f}~{LRA['arm_flex_r'][1]:.0f}°(오른쪽), 팔꿈치 {LRA['elbow_flex_r'][0]:.0f}~{LRA['elbow_flex_r'][1]:.0f}°. 요추 신전 모멘트 최대 {lmx_a:.2f} N·m/kg({lmxi_a}%). 체간 근활성(SO)은 위 체간 절 — 모델 추정이며 체간 EMG가 없어 검증하지 않았다. 몸을 앞으로 숙이는 것은 체중을 디딘 발 위로 옮기는 정상 전략이지만, 무릎 신전근이 약한 환자는 이를 과장해 무릎 모멘트를 줄이는 보상(몸통 앞 굽힘 증가)을 쓰므로 비교 기준으로 쓸 것.</li>
 <li><b>오르기 vs 내려가기 (같은 사람)</b>: {knee_cmp2} 발목 저측굴곡 모멘트는 오르기 {-pfm_a:.2f}, 내려가기 {-pfm_d2:.2f} N·m/kg, 고관절 신전 모멘트는 오르기 {-hem_a:.2f}, 내려가기 {-hem_d2:.2f} N·m/kg. 환자에게는 "올라갈 때는 허벅지 앞·엉덩이·종아리가 <b>밀어 올리고</b>, 내려갈 때는 허벅지 앞과 종아리가 <b>버티며 내려 준다</b>"로 두 뷰어를 나란히 보여 주면 된다.</li>
 <li><b>모델·데이터 한계</b>: 공개 데이터셋 피험자 1명의 한 걸음(바닥에서 올라서는 첫걸음, 정상 상태 아님), 왼발 반력 재구성, 요추 1관절, 손목 고정, EMG는 걸음 안 최대로 정규화, CMC는 느린 목표함수로 풀었고 EMG 대조 r 평균 {SEA['summary']['r_mean']:.2f}. Hicks 2015 원칙대로 <b>관절각·요추 각도·측정 반력·오른다리 모멘트</b>는 믿고 읽되, CMC 근활성 크기는 EMG r이 낮은 근육에서 쓰지 말고 체간 활성도는 추정값으로만 볼 것.</li>
</ul>

<h2>참고문헌</h2>
<ol class="ref">
 <li>Lencioni T, Carpinella I, Rabuffetti M, Marzegan A, Ferrarin M. Human kinematic, kinetic and EMG data during different walking and stair ascending and descending tasks. <i>Sci Data</i>. 2019;6:309. <a href="https://doi.org/10.1038/s41597-019-0323-z">doi:10.1038/s41597-019-0323-z</a> — 이 카드의 동작 데이터(figshare 컬렉션 <a href="https://doi.org/10.6084/m9.figshare.c.4494755">10.6084/m9.figshare.c.4494755</a>, CC BY 4.0; 피험자 Subject{SUBA['id']}, StepUp 52). 50명(6~72세), 평지·발끝·발뒤꿈치 보행, 계단 오르내리기; LAMB 마커 29개(머리·몸통·팔 포함), 반력판 1개, EMG 8채널.</li>
 <li>Harrington ME, Zavatsky AB, Lawson SE, Yuan Z, Theologis TN. Prediction of the hip joint centre in adults, children and patients with cerebral palsy based on magnetic resonance imaging. <i>J Biomech</i>. 2007;40(3):595-602. <a href="https://doi.org/10.1016/j.jbiomech.2006.02.003">doi:10.1016/j.jbiomech.2006.02.003</a> — 골반 마커로 고관절 중심을 추정하는 회귀식(Scale의 대퇴 길이 측정에 사용).</li>
 <li>McFadyen BJ, Winter DA. An integrated biomechanical analysis of normal stair ascent and descent. <i>J Biomech</i>. 1988;21(9):733-44. <a href="https://doi.org/10.1016/0021-9290(88)90282-5">doi:10.1016/0021-9290(88)90282-5</a> — 계단 오르내리기 위상 체계(오르기: 체중 수용·끌어올리기·전방 이동·발 들어 넘기기·발 놓기)와 근전도·모멘트·파워 패턴.</li>
 <li>Protopapadaki A, Drechsler WI, Cramp MC, Coutts FJ, Scott OM. Hip, knee, ankle kinematics and kinetics during stair ascent and descent in healthy young individuals. <i>Clin Biomech (Bristol)</i>. 2007;22(2):203-10. <a href="https://doi.org/10.1016/j.clinbiomech.2006.09.010">doi:10.1016/j.clinbiomech.2006.09.010</a> — 젊은 성인 33명(계단 18 cm)의 오르기·내려가기 규준 운동학·운동역학.</li>
 <li>Riener R, Rabuffetti M, Frigo C. Stair ascent and descent at different inclinations. <i>Gait Posture</i>. 2002;15(1):32-44. <a href="https://doi.org/10.1016/s0966-6362(01)00162-x">doi:10.1016/s0966-6362(01)00162-x</a> — 경사(24·30·42°)별 관절각·모멘트·파워(같은 연구소의 선행 연구).</li>
 <li>Novak AC, Brouwer B. Sagittal and frontal lower limb joint moments during stair ascent and descent in young and older adults. <i>Gait Posture</i>. 2011;33(1):54-60. <a href="https://doi.org/10.1016/j.gaitpost.2010.09.024">doi:10.1016/j.gaitpost.2010.09.024</a> — 시상면·전두면 모멘트, 노인 비교.</li>
 <li>Rajagopal A, Dembia CL, DeMers MS, Delp DD, Hicks JL, Delp SL. Full-Body Musculoskeletal Model for Muscle-Driven Simulation of Human Gait. <i>IEEE Trans Biomed Eng</i>. 2016;63(10):2068-79. <a href="https://doi.org/10.1109/TBME.2016.2586891">doi:10.1109/TBME.2016.2586891</a> — 근골격 모델.</li>
 <li>Handsfield GG, Meyer CH, Hart JM, Abel MF, Blemker SS. Relationships of 35 lower limb muscles to height and body mass quantified using MRI. <i>J Biomech</i>. 2014;47(3):631-8. <a href="https://doi.org/10.1016/j.jbiomech.2013.12.002">doi:10.1016/j.jbiomech.2013.12.002</a> — 키·체중에 따른 근육 부피 회귀식(근력 보정 {SSA['pipeline'].split('근력 ')[1].split('배')[0]}배의 근거).</li>
 <li>Hicks JL, Uchida TK, Seth A, Rajagopal A, Delp SL. Is my model good enough? Best practices for verification and validation of musculoskeletal models and simulations of movement. <i>J Biomech Eng</i>. 2015;137(2):020905. <a href="https://doi.org/10.1115/1.4029304">doi:10.1115/1.4029304</a> — 잔차·예비 토크·EMG 대조 기준.</li>
 {REF_TRUNK} <li>BodyParts3D, The Database Center for Life Science (DBCLS). <a href="https://lifesciencedb.jp/bp3d/">lifesciencedb.jp/bp3d</a> · CC BY-SA 2.1 JP — 3D 뷰어의 근육·몸통·팔 뼈 메시. Mitsuhashi N, et al. BodyParts3D: 3D structure database for anatomical concepts. <i>Nucleic Acids Res</i>. 2009;37:D782-5.</li>
</ol>

<h2>이 카드를 다른 동작으로 복제하려면</h2>
<ol style="font-size:14px">
 <li><b>같은 사람의 반대 방향 시행</b>: 같은 세션의 계단 오르기 시행을 내보낸다(stairs_lencioni/export_lencioni_up.py). 계단 위치는 반력판 압력중심이 아니라 같은 계단의 다른 시행과 맞춰 두고, 반력판 접지가 가벼운 첫 닿음인지 수직력 곡선으로 확인한다.</li>
 <li><b>Scale 재사용</b>: 같은 피험자·같은 기립 시행이면 Scale 모델을 그대로 쓰고 IK부터 다시 푼다(stairs_lencioni/make_ik_stairsup2.py). 몸통·팔 마커가 있으면 요추·어깨·팔꿈치를 자유롭게 둔다.</li>
 <li><b>반대발 반력 재구성</b>: 오르기에서는 반대발이 바닥을 미는 구간과 윗단에 닿은 뒤를 전신 질량중심 가속도로 재구성하고(stairs_lencioni/reconstruct_left_grf_up.py), 측정된 발의 단독 지지 구간으로 오차를 스스로 검사해 카드에 적는다.</li>
 <li><b>파이프라인</b>: IK → RRA ×3 → 근력 보정(Handsfield 2014) → CMC → ID (stairs_lencioni/make_dynamics_stairsup2.py, rajagopal_sim/run_pipeline_stairsup2.py). CMC가 실패하면 수렴 기준·목표함수를 바꿔 다시 풀되(rajagopal_sim/rerun_cmc_stairsup2.py) 어떤 설정으로 풀었는지 카드에 적는다.</li>
 <li><b>위상</b>: 오르기는 반대발 toe-off(체중 받기 끝), 무릎 폄 완료(끌어올리기 끝), toe-off, 발끝의 윗단 모서리 통과(발 들어 넘기기 끝)로 나눈다(build_card_data.py stairsup2).</li>
 <li><b>같은 사람의 두 동작</b>이 있으면 카드에 비교표를 두고, 다른 사람의 같은 동작은 경향 비교로만 둔다.</li>
</ol>

<footer>데이터와 모델은 각 저작권자의 공개 라이선스를 따름(Lencioni 2019 데이터: CC BY 4.0, figshare 파일은 CC0 표기). 이 카드의 수치는 공개 데이터셋 피험자 1명의 한 걸음이며 규준치가 아님. 생성: OpenSim 4.6 파이프라인(stairs_lencioni/export_lencioni_up.py → make_ik_stairsup2.py → reconstruct_left_grf_up.py → make_dynamics_stairsup2.py → rajagopal_sim/run_pipeline_stairsup2.py → rerun_cmc_stairsup2.py) → build_card_data.py stairsup2 → build_cards.py → 이 페이지 (체간: trunk/transplant_trunk.py stairsup2 → SO → trunk/so_summary.py).</footer>
</div>
<div class="tip" id="tip"></div>
<script id="data" type="application/json">{json.dumps(SA,ensure_ascii=False).replace('</','<\\/')}</script>
{JS}
</body>
</html>
'''
(HOME/'card_stairsup2').mkdir(exist_ok=True)
(HOME/'card_stairsup2/index.html').write_text(STAIRSUP2_HTML,encoding='utf-8'); print('stairsup2 card',len(STAIRSUP2_HTML),'bytes; viewer url',STAIRSUP2_VIEWER)
