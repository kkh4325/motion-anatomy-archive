# -*- coding: utf-8 -*-
# Viewer meta for the sit-to-stand trial. Executed from trunk/merge_motion.py sts (shares M, C = card data, S = trunk SO summary, HOME, json, np, STS_CARD, STS_VIEWER).
ph=C['phases']; pb={p['abbr']:(p['start'],p['end']) for p in ph}; SO=round(C['sts']['seat_off_pct']); K=C['sts']['kinematics']; SR=C['sts']['seat_reconstruction']; ST_=C['sts']['stool']
A=C['angles']; G=C['grf_BW']; Mo=C['moments_Nm_per_kg']; E=C['emg']; mv=E['mvc']
def mx(a,lo=0): v=[(x,i) for i,x in enumerate(a) if x is not None and i>=lo]; return max(v)
def mn(a,lo=0): v=[(x,i) for i,x in enumerate(a) if x is not None and i>=lo]; return min(v)
kem,kei=mx(Mo['knee_extension_moment'],SO); hem,hei=mn(Mo['hip_flexion_moment'],SO); pfm,pfi=mn(Mo['ankle_dorsiflexion_moment'],SO); ff,ffi=mx(G['feet_vertical']); hfmax,hfi=mx(A['hip_flexion']); dfmax,dfi=mx(A['ankle_dorsiflexion'])
# EMG colours in %MVC (1 = 50 %MVC) instead of each channel's own maximum: several channels stay below 7 %MVC and would otherwise light up as if they worked hard
FULLMVC=50
for ch_,sc_ in ((c,mv[c]['peak_mvc_pct']/FULLMVC) for c in M['emg']['channels']):
    for k_ in ('channels','cycle'): M['emg'][k_][ch_]=[None if v is None else round(min(1.0,v*sc_),4) for v in M['emg'][k_][ch_]]
epk=lambda c: mv[c]['peak_pct']; emv=lambda c: mv[c]['peak_mvc_pct']
T=S['trunk']; er_r,er_l=T['erector_lt']['r'],T['erector_lt']['l']; LX=[x for x in A['lumbar_extension'] if x is not None]
# viewer EMG: one soleus channel for the one soleus of the model
ch=M['emg']['channels']
if 'SOLM' in ch and 'SOLL' in ch: v=(np.array(ch['SOLM'])+np.array(ch['SOLL']))/2; ch['SOL']=[round(float(x),4) for x in v]
PHD={'FM':f'아직 의자에 앉은 채 몸통을 앞으로 숙입니다. 수직에서 {K["trunk_lean_max_deg"]:.0f}°까지 숙이면서 몸의 무게가 엉덩이에서 발 위로 옮겨 가기 시작합니다. 발목은 정강이가 앞으로 나갈 수 있게 굽혀집니다. 이때 허벅지 앞이 밝게 보이는 것은 계산 오차입니다. 실제로 잰 근육 신호는 거의 쉬고 있었습니다.',
     'MT':f'엉덩이가 의자에서 떨어지는 순간입니다. 앞으로 숙이던 힘이 위로 올라가는 힘으로 바뀌고, 두 발이 체중의 {ff:.2f}배까지 받습니다. 허벅지 앞 근육과 엉덩이 근육이 가장 크게 일하는 구간입니다.',
     'EX':'엉덩이와 무릎을 함께 펴서 몸을 위로 올립니다. 올라갈수록 무릎과 엉덩이에 걸리는 부담은 줄고, 종아리가 몸이 앞으로 넘어가지 않게 붙잡습니다. 이 녹화는 다 선 순간에 끝나서 그 뒤 균형 잡기는 들어 있지 않습니다.'}
KM=[{'id':'lean','pct':round(SO*0.6),'ko':'몸통 숙이기','group':'trunk','view':'side','desc':f'엉덩이는 의자에 있고 몸통이 앞으로 숙여집니다. 어깨가 무릎 위쪽으로 나가야 몸의 무게가 발 위로 옮겨 갑니다. 덜 숙이면 엉덩이가 떨어지지 않거나 뒤로 주저앉습니다. 허리 근육 색은 측정이 아니라 모델 추정입니다.'},
    {'id':'liftoff','pct':SO,'ko':'엉덩이 떼기','group':'shock','view':'side','desc':f'엉덩이가 의자에서 떨어지는 순간({SO}%)입니다. 의자가 받치던 무게가 모두 두 발로 넘어와 곧 체중의 {ff:.2f}배({ffi}%)가 됩니다. 무릎 {A["knee_flexion"][SO]:.0f}°, 엉덩이 {A["hip_flexion"][SO]:.0f}° 굽힌 자세라 허벅지 앞과 엉덩이 근육에 가장 힘든 순간입니다. 정강이 앞 근육(측정 근전도도 {epk("TA")}% 시점에 가장 큼)이 정강이를 앞으로 잡아 줍니다.'},
    {'id':'knee','pct':kei,'ko':'무릎 펴기','group':'kneeext','view':'side','desc':f'무릎을 펴는 힘이 가장 큰 때입니다(한 다리 {kem:.2f} N·m/kg, {kei}%). 측정 근전도에서 내측광근은 최대 수축의 {emv("VM"):.0f}%({epk("VM")}%), 외측광근은 {emv("VL"):.0f}%({epk("VL")}%)까지 올라갔습니다. 의자가 낮을수록 이 부담이 커집니다.'},
    {'id':'hip','pct':hei,'ko':'엉덩이 펴기','group':'hipext','view':'side','desc':f'굽혔던 엉덩이를 펴 몸통을 세우며 올라갑니다(고관절 신전 모멘트 최대 {-hem:.2f} N·m/kg, {hei}%). 대둔근은 이 자료에 근전도가 없어 색이 모델 추정입니다.'},
    {'id':'rise','pct':round((pb['EX'][0]+pb['EX'][1])/2),'ko':'올라가기','group':'pf','view':'side','desc':f'엉덩이와 무릎을 함께 펴며 올라갑니다. 정강이가 뒤로 서면서 종아리가 몸이 앞으로 넘어가지 않게 붙잡습니다(측정한 안쪽 종아리 근전도는 {epk("GASMED")}% 시점에 가장 큼). 종아리 근전도는 최대 수축의 10% 이하로 작았습니다.'},
    {'id':'stand','pct':98,'ko':'다 일어섬','group':'pf','view':'front','desc':'무릎과 엉덩이가 다 펴진 순간입니다. 녹화는 여기서 끝나 그 뒤 균형 잡기는 보이지 않습니다. 어지럽거나 균형이 약한 분은 바로 걷지 말고 여기서 잠깐 멈추는 것이 안전합니다.'},
    {'id':'trunk','pct':int(er_r['peak_pct']),'ko':'허리 받치기','group':'trunk','view':'back','desc':f'앞으로 숙인 몸통이 떨어지지 않게 허리 근육이 붙잡습니다. 모델 추정으로 최장근은 오른쪽 {er_r["peak"]:.2f}({er_r["peak_pct"]}%) · 왼쪽 {er_l["peak"]:.2f}({er_l["peak_pct"]}%)에서 가장 큽니다. 측정한 근전도가 아니라 계산한 값입니다.'}]
GR={'hipext':{'desc':f'굽혔던 엉덩이를 펴 몸통을 세우고 몸을 들어 올리는 근육입니다. 고관절 신전 모멘트가 {hei}%에 {-hem:.2f} N·m/kg로 가장 큽니다(한 다리). 대둔근 근전도는 이 자료에 없어 색은 모델 추정입니다.'},
    'hipflex':{'ko':'엉덩이 굽히기 (장요근·대퇴직근)','short':'엉덩이 굽히기','desc':'앉은 자세에서 골반과 몸통을 앞으로 숙이기 시작하는 엉덩이 앞쪽 근육입니다.'},
    'hipabd':{'desc':'두 다리로 일어서는 동안 무릎이 안으로 모이지 않게 허벅지를 바깥에서 잡아 주는 근육입니다. 이 자료에는 근전도가 없어 모델 추정만 있습니다.'},
    'hipadd':{'desc':'허벅지 안쪽 근육입니다. 뒤쪽 섬유는 엉덩이가 깊이 굽혀진 자세에서 엉덩이 펴기를 돕습니다.'},
    'kneeext':{'desc':f'일어서기의 주역입니다. 엉덩이가 떨어진 뒤 무릎을 펴 몸을 들어 올립니다(무릎 신전 모멘트 최대 {kem:.2f} N·m/kg, {kei}%). 측정 근전도도 이 근육들이 가장 컸습니다(내측광근 최대 수축의 {emv("VM"):.0f}%, 외측광근 {emv("VL"):.0f}%).'},
    'kneeflex':{'ko':'허벅지 뒤 (햄스트링)','short':'허벅지 뒤','desc':f'무릎을 굽히는 근육이지만 일어설 때는 엉덩이 펴기를 돕습니다. 측정 대퇴이두근 근전도는 뒤로 갈수록 커져 {epk("BF")}%에 최대(최대 수축의 {emv("BF"):.0f}%)였습니다.'},
    'pf':{'ko':'종아리로 버티기 (비복근·가자미근)','short':'종아리','desc':f'몸이 발 위로 넘어온 뒤 앞으로 쏠리지 않게 붙잡는 종아리 근육입니다. 측정 근전도는 최대 수축의 10% 이하로 작습니다.'},
    'df':{'ko':'정강이 앞 (전경골근)','short':'정강이 앞','desc':f'발을 바닥에 붙이고 정강이를 앞으로 잡아당겨 몸이 발 위로 오게 하는 정강이 앞 근육입니다. 측정 근전도는 엉덩이가 떨어질 무렵({epk("TA")}%)에 최대(최대 수축의 {emv("TA"):.0f}%)였습니다.'},
    'shock':{'ko':'엉덩이 떼기 (허벅지 앞·엉덩이·정강이 앞)','short':'엉덩이 떼기','desc':'엉덩이가 의자에서 떨어질 때 함께 일하는 근육들입니다. 허벅지 앞 근육은 무릎을, 엉덩이와 허벅지 뒤 근육은 엉덩이를 펴고, 정강이 앞 근육은 정강이를 앞으로 잡습니다.'},
    'trunk':{'ko':'몸통 (허리·배) — 움직임은 측정 · 근활성은 모델 추정(SO)','desc':f'머리·몸통·팔 마커가 있어 몸통 움직임은 측정값입니다. 몸통은 수직에서 {K["trunk_lean_max_deg"]:.0f}°({K["trunk_lean_max_pct"]}%)까지 숙였다가 섭니다. 허리·배 근육 색은 측정값이 아니라 정적 최적화(SO) 추정값입니다(이 자료에 몸통 근전도 없음).'},
    'arm':{'desc':'팔은 어깨·팔꿈치·손목 마커로 측정한 움직임입니다. 이 사람은 처음에 손을 허벅지 위에 올려 두었습니다. 팔 근육의 색은 없습니다.'}}
M['meta']={'title':'일어서기 3D 뷰어','doc_title':'일어서기 3D 뷰어 · Rajagopal 2016 + EMG','subline_prefix':f'의자에서 일어서기 (의자 높이 {ST_["height_m"]*100:.0f} cm) · {C["source"]["cycle"]["duration_s"]:.2f} s','stride_m':1.2,
  'cycle_title':'의자에서 일어서기','card_url':STS_CARD,'card_label':'일어서기 카드로','self_url':STS_VIEWER,'stance_frac':round(SO/100,3),'oneshot':True,'emg_full_mvc':FULLMVC,'cam_x':-0.08,'cam_y':0.62,'cam_r':1.12,'pct_word':'동작','loop_label':'일어서기 반복','km_title':'일어서기의 핵심 순간으로 이동 (일시정지, 해당 근육군 강조)',
  'stool':{'x':ST_['center_x']-0.03,'z':ST_['center_z'],'h':ST_['height_m'],'w':0.38,'d':0.34},'bar_spans':[{'start':0,'end':SO,'ko':'앉음'},{'start':SO+0.8,'end':100,'ko':'엉덩이 뗌'}],'group_order':['hipext','hipflex','hipabd','hipadd','kneeext','kneeflex','pf','df','shock','trunk','arm','foot'],'emg_n':12,
  'status_text':f'구간 0.00–{C["source"]["cycle"]["duration_s"]:.2f} s · 엉덩이 뗌 {C["sts"]["seat_off_s"]:.2f} s ({SO}%) · 활성도: OpenSim 4.6 CMC + 표면 EMG 12채널(오른쪽) + 체간 SO 추정 · 의자 반력은 재구성 · 앉아 있는 동안 앞 허벅지(대퇴직근)의 CMC 색은 실측보다 훨씬 밝음(모델 오차) → 그 구간은 활성도를 EMG로 바꿔 볼 것',
  'phases':[{'abbr':p['abbr'],'ko':p['ko'],'start':p['start'],'end':p['end']} for p in ph],'phd':PHD,'km':KM,'groups':GR,
  'foot_data':f'자료: Gait120 공개 데이터셋(Boo 등 2025, Sci Data, figshare, CC BY 4.0) 피험자 S013의 의자에서 일어서기 1회 + Rajagopal 2016 모델 · 다리 근육 색은 CMC(같은 시행 EMG와 대조, r 평균 {E["summary"]["r_mean"]:.2f}) · 몸통·팔 움직임은 마커 측정값, 허리·배 근육 색은 정적 최적화 추정(측정 아님) · 의자가 받치는 힘과 좌우 발 분배는 재구성(측정 아님) · 의자는 높이만 실제 값, 모양은 그림 · 근육 모양 BodyParts3D © DBCLS (CC BY-SA 2.1 JP)'}
