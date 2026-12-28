# -*- coding: utf-8 -*-
# Viewer meta for the pitching trial. Executed from trunk/merge_motion.py pitch|pitch2 (shares M, C = card data, S = static optimization summary, HOME, json, np, PITCH_CARD, PITCH_VIEWER).
ph=C['phases']; E=C['events_pct']; PO=C['poi']; AR=C['arm']; G=C['grf_BW']; LT=C['literature_arm']['muscles']; PEV=json.load(open(HOME/f'pitch/{trial}_events.json')); EVS=PEV['events']
import sys as _sys; _sys.path.insert(0,str(HOME/'pitch')); from pitcher_types import TYPES; TY=TYPES[trial]
def mx(a): return max((x,i) for i,x in enumerate(a) if x is not None)
lm=lambda k,i: LT[k]['mean'][i]; fc=round(E['foot_contact']); mer=E['mer']; br=E['release']; lead,leadi=mx(G['lead_v']); brc,brci=max((x,i) for i,x in enumerate(G['lead_v']) if x is not None and i>=fc+4);   # brace = largest load after the landing impact
rear,reari=mx(G['rear_v'])
# ball (a drawing): fixed at the finger tips of the hand skeleton until release, then a straight flight for 0.12 s at the measured speed. The force of the ball acts in the dynamics at a point extrapolated from the finger marker (make_dynamics_pitch.py);
# moving that point to the finger tips changes the elbow varus peak by 3-6 % (checked), so only the picture uses the finger tips.
_br=EVS['BR']; _v=PO['pitch_speed_mph']*0.44704; _H=np.array(M['bodies']['hand_r'],dtype=float)
def _tip(r,l=np.array([.070,-.150,.004])): x,y,z,w=r[:4]; u=np.array([x,y,z]); c=2*np.cross(u,l); return l+w*c+np.cross(u,c)+r[4:7]
_p=np.array([_tip(r) for r in _H]); _p0=np.array([np.interp(_br,mt,_p[:,k]) for k in range(3)]); _dir=np.array([np.cos(np.radians(2.0)),-np.sin(np.radians(2.0)),0.0])
M['ball']={'r':0.0366,'P':[([round(float(x),4) for x in p] if t<=_br else [round(float(x),4) for x in _p0+_dir*_v*(t-_br)] if t<_br+0.12 else None) for t,p in zip(mt,_p)]}
# measured head rotation relative to the trunk (pitch/head_motion.py): viewer v14 turns the neck vertebrae and the skull
_hd=json.load(open(HOME/f'pitch/{trial}_head.json')); assert len(_hd['q'])==len(mt); M['head']={k:_hd[k] for k in ('q','fr','piv','lb','ls')}
ROLE='구간 평균 근전도(DiGiovine 1992, 이 투수 측정 아님)'
PHD={'WU':'한 발로 서서 앞다리를 들어 올립니다. 두 손이 떨어지면 끝납니다. 어깨와 팔 근육은 거의 쉬고, 뒷다리가 몸을 받칩니다.',
 'EC':f'두 손이 떨어지고 앞발을 크게 내딛습니다(키의 {PO["stride_length"]*100:.0f}%). 뒷다리가 땅을 밀어 몸을 포수 쪽으로 보냅니다. 팔은 옆으로 올라갑니다.',
 'LC':f'앞발이 닿을 때 골반이 몸통보다 먼저 돌아가 있고, 이어서 둘이 함께 빠르게 돕니다. 팔은 뒤에 남아 바깥으로 크게 젖혀집니다(어깨 외회전 최대 {PO["max_shoulder_external_rotation"]:.0f}°). 팔꿈치 안쪽에 가장 큰 부담이 걸리는 때입니다.',
 'AC':f'젖혀진 팔이 앞으로 풀리며 공을 놓을 때까지 {ph[3]["dur_ms"]} ms입니다. 어깨는 초당 {PO["max_shoulder_internal_rotational_velo"]:.0f}°로 안쪽으로 돌고 팔꿈치는 초당 {PO["max_elbow_extension_velo"]:.0f}°로 펴집니다.',
 'DC':'공을 놓은 직후 빠른 팔을 멈춥니다. 소원근과 승모근 하부처럼 어깨 뒤쪽 근육이 늘어나면서 브레이크를 겁니다.',
 'FT':'팔이 몸을 가로질러 내려가고 뒷발이 땅에서 떨어집니다. 몸 전체로 남은 속도를 흡수합니다.'}
KM=[{'id':'knee','pct':round(E['knee_high'],1),'ko':'앞무릎 최고','group':'hipabd','view':'side','desc':'앞다리를 가장 높이 들었습니다. 뒷다리 하나로 서므로 엉덩이 옆 근육이 골반을 받칩니다. 다리 근육 색은 모델 계산값입니다.'},
 {'id':'push','pct':round(reari,1),'ko':'뒷발로 밀기','group':'hipext','view':'side','desc':f'뒷발이 체중의 {rear:.2f}배로 땅을 누르며({reari}%) 몸을 앞으로 보냅니다.'},
 {'id':'contact','pct':fc,'ko':'앞발 닿기','group':'arm','view':'side','desc':f'앞발이 땅에 닿았습니다. 골반이 몸통보다 {PO["rotation_hip_shoulder_separation_fp"]:.0f}° 먼저 돌아가 있습니다. 팔꿈치는 {PO["elbow_flexion_fp"]:.0f}° 굽혀져 있습니다.'},
 {'id':'brace','pct':brci,'ko':'앞다리 버티기','group':'kneeext','view':'side','desc':f'앞발이 체중의 {brc:.2f}배를 받습니다({brci}%). '+('' if brci==leadi else f'앞발이 닿는 순간의 충격({leadi}%)이 지나간 뒤 다시 커진 힘입니다. ')+'앞무릎이 무너지지 않고 버텨야 몸통이 앞다리 위로 넘어갑니다.'},
 {'id':'mer','pct':mer,'ko':'팔 최대로 젖히기','group':'arm','view':'side','desc':f'어깨 외회전이 {PO["max_shoulder_external_rotation"]:.0f}°로 가장 큽니다. 이 순간 직전에 팔꿈치 내반 모멘트가 {PO["elbow_varus_moment"]:.0f} N·m로 최대입니다. 견갑하근(문헌 평균 {lm("subscap_up",2)}%)과 전거근이 크게 켜지는 구간입니다. 색은 문헌 평균입니다.'},
 {'id':'release','pct':TY.get('release_pct',br),'ko':'공 놓기','group':'arm','view':'front','desc':f'공이 손을 떠납니다(시속 {PO["pitch_speed_mph"]*1.609344:.0f} km). 몸통은 앞으로 {PO["torso_anterior_tilt_br"]:.0f}°, 글러브 쪽으로 {PO["torso_lateral_tilt_br"]:.0f}° 기울었습니다. 정면에서 본 팔 각도는 수평에서 {TY["arm_deg"]}°로, 공개된 {TY["short"]}의 팔 각도({TY["pub_deg"]})와 비슷합니다.'},
 {'id':'decel','pct':round(E['mir']+2,1),'ko':'팔 멈추기','group':'arm','view':'back','desc':f'공을 놓은 뒤 팔을 멈추는 구간입니다. 문헌에서 소원근({lm("teres_min",4)}%)과 승모근 하부({lm("trap_low",4)}%)가 가장 컸습니다. 색은 이 투수에게서 잰 값이 아닙니다.'},
 {'id':'finish','pct':TY['finish_pct'],'ko':'마무리','group':'trunk','view':'side','desc':TY['finish_desc']}]
GR={'hipext':{'desc':'앞다리에서는 넘어오는 몸을 받치고, 뒷다리에서는 몸을 포수 쪽으로 밀어 보내는 근육입니다. 색은 모델 계산값입니다.'},
 'hipflex':{'ko':'다리 들기 (장요근·대퇴직근)','short':'다리 들기','desc':'와인드업에서 앞다리를 들어 올리는 엉덩이 앞쪽 근육입니다.'},
 'hipabd':{'desc':'한 발로 서 있는 동안 골반을 받치고, 내딛을 때 뒷다리를 옆으로 미는 엉덩이 옆 근육입니다.'},
 'hipadd':{'desc':'벌어진 두 다리를 버티고, 골반이 도는 동안 뒷다리를 끌어오는 허벅지 안쪽 근육입니다.'},
 'kneeext':{'desc':f'앞발이 닿은 뒤 앞무릎이 꺾이지 않게 버티는 허벅지 앞 근육입니다. 앞발은 체중의 {lead:.2f}배를 받습니다.'},
 'kneeflex':{'ko':'허벅지 뒤 (햄스트링)','short':'허벅지 뒤','desc':'엉덩이를 펴는 일과 무릎을 붙잡는 일을 함께 돕는 허벅지 뒤 근육입니다.'},
 'pf':{'ko':'종아리 (비복근·가자미근)','short':'종아리','desc':'내딛는 동안 뒷발로 땅을 미는 종아리 근육입니다.'},
 'df':{'ko':'정강이 앞 (전경골근)','short':'정강이 앞','desc':'발목을 붙잡고 발끝을 드는 정강이 앞 근육입니다.'},
 'trunk':{'ko':'몸통 (허리·배) — 활성도는 모델 추정(SO)','desc':'몸통을 돌리고, 공을 놓은 뒤 앞으로 숙여지는 몸통을 붙잡는 근육입니다. 던지는 순간에는 계산값이 상한(1.0)에 닿으므로 크기는 믿지 말고 켜지는 순서만 보세요.'},
 'arm':{'ko':'던지는 팔·어깨 — 문헌 평균 패턴(측정 아님)','desc':'어깨를 붙잡고, 팔을 젖혔다가 앞으로 보내고, 다시 멈추는 근육들입니다. 색은 이 투수가 아니라 다른 투수들의 '+ROLE+'입니다.'}}
_r=C['simulation']; dur=C['source']['cycle']['duration_s']
M['meta']={'title':f'투구 3D 뷰어 ({TY["ko"]})','doc_title':f'투구 3D 뷰어 · {TY["ko"]} ({TY["short"]} 측정값 아님)','subline_prefix':f'{TY["ko"]} 팔 각도의 직구 (익명 대학 투수 · {TY["short"]} 선수의 측정값 아님) · 시속 {PO["pitch_speed_mph"]*1.609344:.0f} km · {dur:.2f} s','stride_m':1.65,
 'cycle_title':'투구 (오른손, 직구)','card_url':PITCH_CARD,'card_label':'투구 카드로','self_url':PITCH_VIEWER,'stance_frac':round(fc/100,3),'oneshot':True,'src0':'so','no_cmc':True,'speed0':0.1,'cam_y':0.62,'cam_r':1.5,'pct_word':'동작','loop_label':'투구 반복','km_title':'투구의 핵심 순간으로 이동 (일시정지, 해당 근육군 강조)',
 'rubber':TY['rubber'],'bar_spans':[{'start':0,'end':E['foot_contact'],'ko':'앞발 닿기 전'},{'start':E['foot_contact']+0.5,'end':100,'ko':'던지기 · 마무리'}],'group_order':['arm','trunk','hipext','hipflex','hipabd','hipadd','kneeext','kneeflex','pf','df','foot'],
 'status_text':f'구간 0.00–{dur:.2f} s · 앞발 닿기 {fc}% · 최대 외회전 {mer:.0f}% · 공 놓기 {br:.0f}% · 다리·몸통 활성도: OpenSim 4.6 정적 최적화(SO) · 던지는 팔: 문헌 구간 평균 EMG · 이 투수의 근전도 측정은 없음','phases':[{k:p[k] for k in ('abbr','ko','start','end')} for p in ph],'phd':PHD,'km':KM,'groups':GR,
 'foot_data':f'자료: OpenBiomechanics Project(Driveline Baseball, CC BY-NC-SA 4.0) 익명 대학 투수의 직구 1개({PEV["session_pitch"]})를 이 아카이브가 다시 계산함 · {TY["player"]} 선수의 측정값이 아니며 선수·구단과 관계없음 · 다리·몸통 근육 색은 정적 최적화 추정 · 던지는 팔·어깨 색은 DiGiovine 1992의 구간 평균 · 투수판과 공의 궤적은 그림 · 이 뷰어의 움직임 자료는 비영리로만 쓸 수 있음(CC BY-NC-SA 4.0) · 근육 모양 BodyParts3D © DBCLS (CC BY-SA 2.1 JP)'}
