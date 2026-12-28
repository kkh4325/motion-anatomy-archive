# -*- coding: utf-8 -*-
# Viewer meta for the two lifts (keys stoop, squat; one viewer, viewer_lift). Executed from trunk/merge_motion.py stoop|squat (shares M, C = card data, S = static optimization summary, HOME, json, np, LIFT_CARD, LIFT_VIEWER).
ph=C['phases']; pb={p['abbr']:(p['start'],p['end']) for p in ph}; LO=round(C['liftoff_pct']); PK=C['peaks']; AT=C['at_lumbar_peak']; A=C['angles']; SQ=trial=='squat'; EL=json.load(open(HOME/'lift/lift_events.json')); TE=EL['trials'][trial]; dur=C['source']['cycle']['duration_s']
O_=json.load(open(HOME/f'card_data_{"stoop" if SQ else "squat"}.json')); OP=O_['peaks']; T_=S['trunk']; em=lambda n: (C['emg']['channels'][n]['peak']+C['emg']['left'][n]['peak'])/2*100
NAME={'stoop':'허리 굽혀 들기','squat':'쪼그려 앉아 들기'}; er=max((T_['erector_lt'][s]['peak'],T_['erector_lt'][s]['peak_pct']) for s in 'rl'); oer=max(json.load(open(HOME/f'trunk/so_{"stoop" if SQ else "squat"}.json'))['trunk']['erector_lt'][s]['peak'] for s in 'rl')
# box (a drawing: only its mass is known): stands on the floor until lift-off, then follows the hands. Its centre keeps a fixed distance from the middle of the two finger points.
BX={'d':0.26,'h':0.24,'w':0.20}
def _pt(r,l):
    x,y,z,w=r[:4]; u=np.array([x,y,z]); c=2*np.cross(u,l); return l+w*c+np.cross(u,c)+r[4:7]
_f=np.array([(_pt(np.array(a,float),np.array([0.01,-0.09,0.0]))+_pt(np.array(b,float),np.array([0.01,-0.09,0.0])))/2 for a,b in zip(M['bodies']['hand_r'],M['bodies']['hand_l'])]); _t0=TE['liftoff_s']; _f0=np.array([np.interp(_t0,mt,_f[:,i]) for i in range(3)]); _b0=np.array([_f0[0]+0.02,BX['h']/2,_f0[2]])
M['box']={**BX,'P':[[round(float(x),4) for x in (_b0 if t<=_t0 else np.maximum(_b0+f-_f0,[-9,BX['h']/2,-9]))] for t,f in zip(mt,_f)]}
# measured EMG of both legs: the left muscles use the left channels
_E=json.load(open(HOME/f'emg/emg_{trial}_envelopes.json')); _te=np.array(_E['time']); M['emg']['left']={n:[round(float(x),3) for x in np.interp(mt,_te,d['env'])] for n,d in _E['left'].items()}
pc=lambda k: PK[k]['pct']; v0=lambda k: f'{PK[k]["peak"]:.0f}'; ov=lambda k: f'{OP[k]["peak"]:.0f}'
if not SQ:
    PHD={'ST':'물건 앞에 똑바로 서 있습니다.',
     'DN':f'무릎은 거의 편 채(약 {PK["knee_flexion"]["peak"]:.0f}°) 엉덩이와 허리를 굽혀 손을 바닥 쪽으로 내립니다. 물건을 잡기 전인데도 숙인 상체의 무게가 허리에 걸립니다.',
     'GR':f'몸통이 {v0("trunk_inclination")}°까지 숙여졌습니다(90°면 바닥과 나란함). 두 손이 물건을 잡습니다.',
     'UP':f'엉덩이와 허리를 펴서 상체와 물건을 함께 들어 올립니다. 허리와 엉덩이에 걸리는 부담이 가장 큰 구간입니다. 허벅지 뒤와 종아리가 다리 뒤쪽에서 버팁니다.',
     'HD':'거의 다 선 채 물건을 가슴 높이로 가져옵니다. 허리 부담은 크게 줄었습니다.'}
    KM=[{'id':'reach','pct':round((pb['DN'][0]+pb['DN'][1])/2),'ko':'숙이기','group':'trunk','view':'side','desc':'무릎을 편 채 상체를 숙입니다. 아직 빈손이지만 상체 무게만으로 허리와 엉덩이에 부담이 커지기 시작합니다.'},
     {'id':'grasp','pct':pc('trunk_inclination'),'ko':'가장 깊이','group':'hipext','view':'side','desc':f'몸통이 {v0("trunk_inclination")}° 기울었습니다. 허리는 {v0("lumbar_flexion")}°, 엉덩이는 약 {v0("hip_flexion")}° 굽혀졌고 무릎은 거의 펴져 있습니다. 이렇게 깊이 숙이면 실제로는 인대와 근막이 허리를 많이 받쳐 허리 근육이 덜 일하기도 합니다. 이 모델은 그 부분을 계산하지 않습니다.'},
     {'id':'liftoff','pct':LO,'ko':'물건 떼기','group':'kneeflex','view':'side','desc':f'물건이 바닥에서 떨어지는 순간입니다. 물건은 허리 관절에서 앞으로 {C["at_liftoff"]["object_arm_cm"]:.0f} cm 떨어져 있습니다. 허벅지 뒤 근육의 측정 신호가 이 사람 최대의 약 {em("ST"):.0f}%까지 올라갑니다.'},
     {'id':'lumbar','pct':AT['pct'],'ko':'허리 부담 최대','group':'trunk','view':'side','desc':f'허리에 걸리는 힘(모멘트)이 {v0("lumbar")} N·m로 가장 큽니다. 이 중 상체 무게가 {AT["upper_body_Nm"]:.0f}, 2 kg 물건이 {AT["object_Nm"]:.0f}, 몸을 들어 올리는 움직임이 {AT["movement_Nm"]:.0f} N·m입니다. 쪼그려 앉아 들 때의 최대는 {ov("lumbar")} N·m였습니다.'},
     {'id':'legs','pct':PK['knee_flexor_side']['pct'],'ko':'다리 뒤쪽 버티기','group':'pf','view':'back','desc':f'몸이 발 앞쪽으로 나가 있어 무릎이 뒤로 젖혀지려 합니다. 허벅지 뒤와 종아리가 다리 뒤에서 버팁니다. 허벅지 앞(외측광근)의 측정 신호는 최대의 {em("VL"):.0f}%로 거의 쉬고 있습니다.'},
     {'id':'rise','pct':round((LO+pb['UP'][1])/2+4),'ko':'몸 세우기','group':'hipext','view':'side','desc':'엉덩이와 허리를 펴며 올라옵니다. 상체가 설수록 허리에서 상체 무게까지의 거리가 짧아져 부담이 빠르게 줄어듭니다.'},
     {'id':'hold','pct':96,'ko':'가슴 높이','group':'trunk','view':'iso','desc':f'물건을 가슴 높이로 들고 섰습니다. 허리에 걸리는 힘은 약 {C["moments_Nm"]["lumbar_extension"][96]:.0f} N·m로, 가장 클 때의 {C["moments_Nm"]["lumbar_extension"][96]/PK["lumbar"]["peak"]*100:.0f}%입니다.'}]
    GR={'hipext':{'desc':f'숙인 상체를 다시 세우는 주된 근육입니다. 두 엉덩이에 걸리는 힘은 최대 {v0("hip_both")} N·m로, 쪼그려 앉아 들 때({ov("hip_both")})보다 큽니다.'},
     'kneeext':{'desc':f'이 자세에서는 허벅지 앞 근육이 거의 일하지 않습니다. 외측광근의 측정 신호가 이 사람 최대의 {em("VL"):.0f}%입니다.'},
     'kneeflex':{'ko':'허벅지 뒤 (햄스트링)','short':'허벅지 뒤','desc':f'엉덩이를 펴면서 무릎이 뒤로 젖혀지지 않게 잡습니다. 측정 신호가 이 사람 최대의 약 {em("ST"):.0f}%로, 쪼그려 앉아 들 때보다 훨씬 큽니다.'},
     'pf':{'ko':'종아리 (비복근·가자미근)','short':'종아리','desc':f'몸이 앞으로 넘어가지 않게 발목을 붙잡습니다. 안쪽 종아리의 측정 신호는 최대의 약 {em("GASMED"):.0f}%입니다.'},
     'df':{'ko':'정강이 앞 (전경골근)','short':'정강이 앞','desc':f'계산은 이 근육이 일한다고 보지만, 실제로 잰 신호는 최대의 {em("TA"):.0f}%로 거의 쉬고 있었습니다. 이 근육은 색을 믿지 마세요.'},
     'trunk':{'ko':'허리·배 — 모델 추정(측정 아님)','short':'허리·배','desc':f'숙인 상체와 물건을 붙잡는 허리 근육입니다. 최장근의 계산값이 {er[1]}%에서 가장 큽니다({er[0]:.2f}, 쪼그려 앉아 들 때 {oer:.2f}). 깊이 숙이면 인대가 대신 받쳐 실제 근육 일은 이보다 작을 수 있습니다.'}}
else:
    PHD={'ST':'물건 앞에 똑바로 서 있습니다.',
     'DN':'엉덩이와 무릎을 함께 굽혀 몸 전체를 낮춥니다. 허벅지 앞 근육이 늘어나면서 내려가는 속도를 잡습니다.',
     'GR':f'무릎이 {v0("knee_flexion")}°까지 굽혀졌고 몸통은 {v0("trunk_inclination")}°만 숙였습니다. 두 손이 물건을 잡습니다.',
     'UP':'무릎과 엉덩이를 함께 펴서 몸 전체와 물건을 들어 올립니다. 허리, 엉덩이, 무릎에 걸리는 부담이 모두 이 구간의 처음에 가장 큽니다.',
     'HD':'거의 다 선 채 물건을 가슴 높이로 가져옵니다. 허리와 무릎의 부담은 크게 줄었습니다.'}
    KM=[{'id':'reach','pct':round((pb['DN'][0]+pb['DN'][1])/2),'ko':'앉기','group':'kneeext','view':'side','desc':'엉덩이와 무릎을 함께 굽혀 내려갑니다. 허벅지 앞 근육이 늘어나면서 몸이 털썩 내려가지 않게 잡습니다.'},
     {'id':'grasp','pct':pc('knee_flexion'),'ko':'가장 깊이','group':'kneeext','view':'side','desc':f'무릎 {v0("knee_flexion")}°, 엉덩이 {v0("hip_flexion")}°, 발목 약 {v0("ankle_dorsiflexion")}° 굽혔고 발뒤꿈치는 바닥에 붙어 있습니다. 허리는 {v0("lumbar_flexion")}°만 굽혀졌습니다. 무릎과 발목이 뻣뻣하면 이 자세가 나오지 않습니다.'},
     {'id':'liftoff','pct':LO,'ko':'물건 떼기','group':'kneeext','view':'side','desc':f'물건이 바닥에서 떨어지는 순간입니다. 물건은 허리 관절에서 앞으로 {C["at_liftoff"]["object_arm_cm"]:.0f} cm 떨어져 있어, 허리를 굽혀 들 때({O_["at_liftoff"]["object_arm_cm"]:.0f} cm)와 비슷합니다. 앉는다고 물건이 저절로 몸에 가까워지지는 않습니다.'},
     {'id':'lumbar','pct':AT['pct'],'ko':'허리 부담 최대','group':'trunk','view':'side','desc':f'허리에 걸리는 힘(모멘트)이 {v0("lumbar")} N·m로 가장 큽니다. 상체 무게가 {AT["upper_body_Nm"]:.0f}, 2 kg 물건이 {AT["object_Nm"]:.0f}, 몸을 들어 올리는 움직임이 {AT["movement_Nm"]:.0f} N·m입니다. 허리를 굽혀 들 때({ov("lumbar")})보다 작지만 사라지지는 않습니다.'},
     {'id':'legs','pct':pc('knee_both'),'ko':'무릎으로 밀기','group':'kneeext','view':'front','desc':f'무릎을 펴는 힘이 두 다리 합쳐 {v0("knee_both")} N·m로 가장 큽니다. 허리를 굽혀 들 때는 이 힘이 거의 없습니다. 외측광근의 측정 신호는 이 사람 최대의 약 {em("VL"):.0f}%입니다.'},
     {'id':'rise','pct':round((LO+pb['UP'][1])/2+2),'ko':'몸 세우기','group':'hipext','view':'side','desc':f'무릎과 엉덩이를 함께 펴며 올라옵니다. 몸 전체의 무게중심이 약 {C["com_travel_m"]["body"]*100:.0f} cm 움직입니다. 허리를 굽혀 들 때({O_["com_travel_m"]["body"]*100:.0f} cm)의 약 두 배라서 여러 번 반복하면 더 힘듭니다.'},
     {'id':'hold','pct':96,'ko':'가슴 높이','group':'trunk','view':'iso','desc':f'물건을 가슴 높이로 들고 섰습니다. 허리에 걸리는 힘은 약 {C["moments_Nm"]["lumbar_extension"][96]:.0f} N·m로, 두 방법이 비슷합니다.'}]
    GR={'hipext':{'desc':f'굽힌 엉덩이를 펴 몸을 들어 올립니다. 두 엉덩이에 걸리는 힘은 최대 {v0("hip_both")} N·m입니다(허리를 굽혀 들 때 {ov("hip_both")}).'},
     'kneeext':{'desc':f'이 자세의 주역입니다. 굽힌 무릎을 펴 몸 전체를 들어 올립니다. 외측광근의 측정 신호가 이 사람 최대의 약 {em("VL"):.0f}%입니다. 대퇴직근은 계산값이 측정보다 훨씬 작게 나와 색을 믿지 마세요.'},
     'kneeflex':{'ko':'허벅지 뒤 (햄스트링)','short':'허벅지 뒤','desc':f'엉덩이 펴기를 돕습니다. 측정 신호는 이 사람 최대의 약 {em("ST"):.0f}%로, 허리를 굽혀 들 때보다 작습니다.'},
     'pf':{'ko':'종아리 (비복근·가자미근)','short':'종아리','desc':'정강이가 앞으로 기운 채 무너지지 않게 발목을 붙잡습니다.'},
     'df':{'ko':'정강이 앞 (전경골근)','short':'정강이 앞','desc':f'깊이 앉을 때 몸이 뒤로 넘어가지 않게 정강이를 앞으로 당깁니다. 계산값은 거의 0이지만 실제로 잰 신호는 최대의 약 {em("TA"):.0f}%였습니다.'},
     'trunk':{'ko':'허리·배 — 모델 추정(측정 아님)','short':'허리·배','desc':f'앞으로 기운 상체와 물건을 붙잡는 허리 근육입니다. 최장근의 계산값은 {er[1]}%에서 {er[0]:.2f}로, 허리를 굽혀 들 때({oer:.2f})보다 조금 작습니다.'}}
GR.update({'hipflex':{'ko':'엉덩이 앞 (장요근·대퇴직근)','short':'엉덩이 앞','desc':'몸을 내릴 때 골반과 허벅지를 가까이 당기는 엉덩이 앞쪽 근육입니다.'},'hipabd':{'desc':'두 다리로 버티는 동안 무릎과 골반이 옆으로 흔들리지 않게 잡는 근육입니다. 근전도 측정은 없습니다.'},'hipadd':{'desc':'허벅지 안쪽 근육입니다. 깊이 굽힌 자세에서는 뒤쪽 섬유가 엉덩이 펴기를 돕습니다.'},'arm':{'desc':'팔은 마커로 측정한 움직임입니다. 팔 근육은 자료가 없어 색이 변하지 않습니다.'}})
M['meta']={'title':'들어올리기 3D 뷰어','doc_title':'들어올리기 3D 뷰어 · 허리 굽혀 들기와 쪼그려 앉아 들기','subline_prefix':f'{NAME[trial]} · 바닥의 2 kg 물건 · {dur:.1f} s','stride_m':1.2,'cycle_title':NAME[trial],'card_url':LIFT_CARD,'card_label':'들어올리기 카드로','self_url':LIFT_VIEWER,'stance_frac':round(LO/100,3),'oneshot':True,'src0':'so','no_cmc':True,
 'cam_x':0.16,'cam_y':0.86,'cam_r':0.92,'fit_bar':True,'pct_word':'동작','loop_label':'들어올리기 반복','km_title':'들어올리기의 핵심 순간으로 이동 (일시정지, 해당 근육군 강조)','bar_spans':[{'start':0,'end':LO,'ko':'내려가기'},{'start':LO+0.6,'end':100,'ko':'들어 올리기'}],'group_order':['trunk','hipext','kneeext','kneeflex','pf','df','hipflex','hipabd','hipadd','arm','foot'],
 'emg_n':6,'emg_both':True,'emg_unit':'1 = 이 사람이 72번 들고 내릴 때 나온 최대','lift':trial,'alt':[{'key':'stoop','file':'motion.json','ko':NAME['stoop']},{'key':'squat','file':'motion_squat.json','ko':NAME['squat']}],
 'status_text':f'{NAME[trial]} · 구간 0.0–{dur:.1f} s · 물건이 바닥에서 떨어짐 {TE["liftoff_s"]:.2f} s ({LO}%) · 다리·허리·배 활성도: OpenSim 4.6 정적 최적화(SO), 허리 근육은 지렛대 길이를 MRI 문헌값으로 보정 · 표면 근전도: 양쪽 다리 6근육(최대 수축 측정이 없어 이 사람의 72번 동작 중 최대를 1로 표시)','phases':[{k:p[k] for k in ('abbr','ko','start','end')} for p in ph],'phd':PHD,'km':KM,'groups':GR,
 'foot_data':'자료: MMH 공개 데이터셋(Mohseni 등 2026, bioRxiv, CC BY 4.0) 참가자 S04(25세 남성)가 2 kg 물건을 바닥에서 가슴 높이로 든 두 번의 동작 · 몸 움직임과 발의 힘은 측정값 · 손에 걸린 힘은 물건 무게와 손의 움직임으로 추정 · 근육 색은 정적 최적화 추정, 다리 6근육은 근전도로 바꿔 볼 수 있음 · 허리는 관절 하나로 단순화해 둥글게 말린 허리 모양은 표현하지 못함 · 상자는 그림 · 근육 모양 BodyParts3D © DBCLS (CC BY-SA 2.1 JP)'}
