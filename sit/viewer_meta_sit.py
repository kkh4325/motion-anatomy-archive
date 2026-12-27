# -*- coding: utf-8 -*-
# Viewer meta for the stand-to-sit trial. Executed from trunk/merge_motion.py sit (shares M, C = card data, S = trunk SO summary, HOME, json, np, SIT_CARD, SIT_VIEWER).
ph=C['phases']; pb={p['abbr']:(p['start'],p['end']) for p in ph}; SC=round(C['sit']['seat_contact_pct']); K=C['sit']['kinematics']; SR=C['sit']['seat_reconstruction']; ST_=C['sit']['stool']
A=C['angles']; G=C['grf_BW']; Mo=C['moments_Nm_per_kg']; E=C['emg']; mv=E['mvc']
def mx(a,hi=101): v=[(x,i) for i,x in enumerate(a) if x is not None and i<=hi]; return max(v)
def mn(a,hi=101): v=[(x,i) for i,x in enumerate(a) if x is not None and i<=hi]; return min(v)
kem,kei=mx(Mo['knee_extension_moment'],SC); hem,hei=mn(Mo['hip_flexion_moment'],SC); ff,ffi=mx(G['feet_vertical']); hfmax,hfi=mx(A['hip_flexion'])
# EMG colours in %MVC (1 = 50 %MVC), as in the sit-to-stand viewer: several channels stay below 7 %MVC and would otherwise light up as if they worked hard
FULLMVC=50
for ch_,sc_ in ((c,mv[c]['peak_mvc_pct']/FULLMVC) for c in M['emg']['channels']):
    for k_ in ('channels','cycle'): M['emg'][k_][ch_]=[None if v is None else round(min(1.0,v*sc_),4) for v in M['emg'][k_][ch_]]
epk=lambda c: mv[c]['peak_pct']; emv=lambda c: mv[c]['peak_mvc_pct']
T=S['trunk']; er_r,er_l=T['erector_lt']['r'],T['erector_lt']['l']
# viewer EMG: one soleus channel for the one soleus of the model
ch=M['emg']['channels']
if 'SOLM' in ch and 'SOLL' in ch: v=(np.array(ch['SOLM'])+np.array(ch['SOLL']))/2; ch['SOL']=[round(float(x),4) for x in v]
vmin=-K['pelvis_vy_min_m_s']; vsc=-K['pelvis_vy_at_contact_m_s']; lowmid=round((pb['LO'][0]+pb['LO'][1])/2)
PHD={'ST':f'서 있다가 엉덩이를 뒤로 빼면서 몸통을 앞으로 숙이기 시작합니다. 엉덩이만 뒤로 보내면 뒤로 넘어지므로, 몸통을 앞으로 숙여 무게를 발 위에 남겨 둡니다.',
     'LO':f'엉덩이와 무릎을 함께 굽혀 몸을 천천히 내립니다. 허벅지 앞과 엉덩이 근육이 늘어나면서 브레이크를 겁니다. 내려가는 속도는 최대 초속 {vmin:.2f} m였고 의자에 닿을 때는 {vsc:.2f} m로 줄었습니다.',
     'SL':f'엉덩이가 의자에 닿고({SC}%) 체중이 두 발에서 의자로 넘어갑니다. 허벅지 앞 근육의 측정 신호가 빠르게 꺼집니다.',
     'TU':f'의자가 체중의 대부분을 받친 상태에서 숙였던 몸통을 세웁니다. 수직에서 {K["trunk_lean_max_deg"]:.0f}°까지 숙였던 몸통이 끝에는 {K["trunk_lean_end_deg"]:.0f}°가 됩니다.'}
KM=[{'id':'lean','pct':max(3,pb['ST'][1]),'ko':'몸통 숙이기','group':'trunk','view':'side','desc':'엉덩이를 뒤로 빼면서 몸통을 앞으로 숙입니다. 숙이지 않고 엉덩이만 뒤로 보내면 무게가 발뒤꿈치 뒤로 넘어가 털썩 주저앉게 됩니다. 허리 근육 색은 측정이 아니라 모델 추정입니다.'},
    {'id':'lower','pct':lowmid,'ko':'천천히 내려가기','group':'kneeext','view':'side','desc':f'무릎과 엉덩이를 함께 굽히며 내려갑니다. 허벅지 앞 근육은 짧아지는 것이 아니라 늘어나면서 힘을 씁니다. 계단을 내려갈 때와 같은 브레이크 역할입니다. 골반은 이 무렵 가장 빠르게 내려갑니다(초속 {vmin:.2f} m, {K["pelvis_vy_min_pct"]}%).'},
    {'id':'hip','pct':hei,'ko':'엉덩이로 버티기','group':'hipext','view':'side','desc':f'앞으로 숙인 몸통이 떨어지지 않게 엉덩이 뒤 근육이 버팁니다(고관절 신전 모멘트 최대 {-hem:.2f} N·m/kg, {hei}%, 한 다리). 대둔근은 이 자료에 근전도가 없어 색이 모델 추정입니다. 허벅지 뒤는 계산한 색이 밝지만 측정 근전도는 최대 수축의 {emv("BF"):.0f}%뿐이었습니다.'},
    {'id':'knee','pct':kei,'ko':'무릎으로 버티기','group':'kneeext','view':'side','desc':f'무릎이 굽혀지는 것을 막는 힘이 가장 큰 때입니다(한 다리 {kem:.2f} N·m/kg, {kei}%). 측정 근전도는 내측광근이 최대 수축의 {emv("VM"):.0f}%({epk("VM")}%), 외측광근이 {emv("VL"):.0f}%({epk("VL")}%)까지 올라갔습니다. 이 힘이 모자라면 마지막에 털썩 앉게 됩니다.'},
    {'id':'contact','pct':SC,'ko':'의자에 닿기','group':'shock','view':'side','desc':f'엉덩이가 의자에 닿는 순간({SC}%)입니다. 무릎 {A["knee_flexion"][SC]:.0f}°, 엉덩이 {A["hip_flexion"][SC]:.0f}° 굽힌 자세입니다. 두 발은 닿기 직전 체중의 {ff:.2f}배({ffi}%)까지 받았고, 닿은 뒤에는 의자가 체중을 넘겨받습니다. 닿을 때까지 힘을 풀지 않는 것이 부드럽게 앉는 요령입니다.'},
    {'id':'trunk','pct':int(er_r['peak_pct']),'ko':'허리 받치기','group':'trunk','view':'back','desc':f'앞으로 숙인 몸통이 떨어지지 않게 허리 근육이 붙잡습니다. 모델 추정으로 최장근은 오른쪽 {er_r["peak"]:.2f}({er_r["peak_pct"]}%) · 왼쪽 {er_l["peak"]:.2f}({er_l["peak_pct"]}%)에서 가장 큽니다. 측정한 근전도가 아니라 계산한 값입니다.'},
    {'id':'sit','pct':98,'ko':'다 앉음','group':'trunk','view':'side','desc':f'의자가 체중의 {SR["seat_Fy_end_BW"]*100:.0f}%를 받칩니다(계산한 값). 몸통은 아직 수직에서 {K["trunk_lean_end_deg"]:.0f}° 숙여 있습니다. 녹화는 여기서 끝나 등을 완전히 세우는 모습은 보이지 않습니다.'}]
GR={'hipext':{'desc':f'내려가는 동안 숙인 몸통과 굽혀지는 엉덩이를 붙잡아 주는 근육입니다. 늘어나면서 힘을 씁니다. 고관절 신전 모멘트가 {hei}%에 {-hem:.2f} N·m/kg로 가장 큽니다(한 다리). 대둔근 근전도는 이 자료에 없어 색은 모델 추정입니다.'},
    'hipflex':{'ko':'엉덩이 굽히기 (장요근·대퇴직근)','short':'엉덩이 굽히기','desc':'처음에 엉덩이를 접기 시작할 때 돕는 엉덩이 앞쪽 근육입니다. 그 뒤로는 몸무게가 엉덩이를 굽혀 주므로 큰 힘이 필요하지 않습니다.'},
    'hipabd':{'desc':'두 다리로 앉는 동안 무릎이 안으로 모이지 않게 허벅지를 바깥에서 잡아 주는 근육입니다. 이 자료에는 근전도가 없어 모델 추정만 있습니다.'},
    'hipadd':{'desc':'허벅지 안쪽 근육입니다. 뒤쪽 섬유는 엉덩이가 깊이 굽혀진 자세에서 엉덩이가 더 접히지 않게 돕습니다.'},
    'kneeext':{'desc':f'앉기의 주역입니다. 늘어나면서 브레이크를 걸어 몸을 천천히 내립니다(무릎 신전 모멘트 최대 {kem:.2f} N·m/kg, {kei}%). 측정 근전도도 이 근육들이 가장 컸습니다(내측광근 최대 수축의 {emv("VM"):.0f}%, 외측광근 {emv("VL"):.0f}%).'},
    'kneeflex':{'ko':'허벅지 뒤 (햄스트링)','short':'허벅지 뒤','desc':f'무릎을 굽히는 근육이지만 앉을 때는 숙인 몸통을 뒤에서 붙잡는 일을 돕습니다. 측정 근전도는 최대 수축의 {max(emv("BF"),emv("ST")):.0f}% 이하로 거의 쉬고 있었습니다. 계산한 색(CMC)은 이보다 훨씬 밝으니, 이 근육은 색을 EMG로 바꿔서 보세요.'},
    'pf':{'ko':'종아리 (비복근·가자미근)','short':'종아리','desc':f'서 있는 동안 몸이 앞으로 쏠리지 않게 붙잡는 종아리 근육입니다. 이 녹화에서는 맨 처음에 가장 크고(안쪽 종아리 최대 수축의 {emv("GASMED"):.0f}%) 내려가면서 줄어듭니다.'},
    'df':{'ko':'정강이 앞 (전경골근)','short':'정강이 앞','desc':f'무게가 발뒤꿈치 쪽으로 넘어갈 때 정강이를 앞으로 당겨 뒤로 넘어지지 않게 하는 근육입니다. 측정 근전도는 {epk("TA")}%에 최대(최대 수축의 {emv("TA"):.0f}%)였습니다.'},
    'shock':{'ko':'의자에 닿을 때 (허벅지 앞·엉덩이·정강이 앞)','short':'의자에 닿기','desc':'의자에 닿기 직전 함께 브레이크를 거는 근육들입니다. 허벅지 앞은 무릎을, 엉덩이와 허벅지 뒤는 엉덩이를, 정강이 앞은 발목을 붙잡습니다.'},
    'trunk':{'ko':'몸통 (허리·배) — 움직임은 측정 · 근활성은 모델 추정(SO)','desc':f'머리·몸통·팔 마커가 있어 몸통 움직임은 측정값입니다. 몸통은 수직에서 {K["trunk_lean_max_deg"]:.0f}°({K["trunk_lean_max_pct"]}%)까지 숙였다가 다시 섭니다. 허리·배 근육 색은 측정값이 아니라 정적 최적화(SO) 추정값입니다(이 자료에 몸통 근전도 없음).'},
    'arm':{'desc':'팔은 어깨·팔꿈치·손목 마커로 측정한 움직임입니다. 내려가면서 두 손이 허벅지 위로 옮겨 갑니다. 팔 근육의 색은 없습니다.'}}
bf_c=E['channels']['BF']['cmc_peak']; rf_c=max(x for x in C['activation']['rect_fem'] if x is not None)
assert bf_c>0.5 and rf_c>0.5 and emv('BF')<7   # the notes below state these mismatches as facts
rfnote=f' · CMC의 대퇴직근({rf_c:.2f})·대퇴이두근({bf_c:.2f}) 색은 측정(최대 {emv("RF"):.0f} · {emv("BF"):.0f} %MVC)보다 과대'
M['meta']={'title':'앉기 3D 뷰어','doc_title':'앉기 3D 뷰어 · Rajagopal 2016 + EMG','subline_prefix':f'의자에 앉기 (의자 높이 {ST_["height_m"]*100:.0f} cm) · {C["source"]["cycle"]["duration_s"]:.2f} s','stride_m':1.2,
  'cycle_title':'의자에 앉기','card_url':SIT_CARD,'card_label':'앉기 카드로','self_url':SIT_VIEWER,'stance_frac':round(SC/100,3),'oneshot':True,'emg_full_mvc':FULLMVC,'cam_x':-0.08,'cam_y':0.62,'cam_r':1.12,'pct_word':'동작','loop_label':'앉기 반복','km_title':'앉기의 핵심 순간으로 이동 (일시정지, 해당 근육군 강조)',
  'stool':{'x':ST_['center_x']-0.03,'z':ST_['center_z'],'h':ST_['height_m'],'w':0.38,'d':0.34},'bar_spans':[{'start':0,'end':SC,'ko':'의자에 닿기 전'},{'start':SC+0.8,'end':100,'ko':'앉음'}],'group_order':['kneeext','hipext','hipflex','hipabd','hipadd','kneeflex','pf','df','shock','trunk','arm','foot'],'emg_n':12,
  'status_text':f'구간 0.00–{C["source"]["cycle"]["duration_s"]:.2f} s · 의자에 닿음 {C["sit"]["seat_contact_s"]:.2f} s ({SC}%) · 활성도: OpenSim 4.6 CMC + 표면 EMG 12채널(오른쪽) + 체간 SO 추정 · 의자 반력은 재구성'+rfnote,
  'phases':[{'abbr':p['abbr'],'ko':p['ko'],'start':p['start'],'end':p['end']} for p in ph],'phd':PHD,'km':KM,'groups':GR,
  'foot_data':f'자료: Gait120 공개 데이터셋(Boo 등 2025, Sci Data, figshare, CC BY 4.0) 피험자 S013의 의자에 앉기 1회 + Rajagopal 2016 모델 · 다리 근육 색은 CMC(같은 시행 EMG와 대조, r 평균 {E["summary"]["r_mean"]:.2f}) · 몸통·팔 움직임은 마커 측정값, 허리·배 근육 색은 정적 최적화 추정(측정 아님) · 의자가 받치는 힘과 좌우 발 분배는 재구성(측정 아님) · 의자는 높이만 실제 값, 모양은 그림 · 근육 모양 BodyParts3D © DBCLS (CC BY-SA 2.1 JP)'}
