# -*- coding: utf-8 -*-
"""Inject trunk static-optimization activation (skin_act per BodyParts3D mesh), leg SO activation and viewer meta into motion.json.
usage: python3 trunk/merge_motion.py walk|run|stairs|stairs2|stairsup|stairsup2|sts|sit|pitch|pitch2
pitch, pitch2: OpenBiomechanics pitch (one-shot; no CMC and no EMG: static optimization for legs and trunk, literature layer for the throwing arm; meta in pitch/viewer_meta_pitch.py)
sit: Gait120 stand-to-sit (one-shot, like sts; meta in sit/viewer_meta_sit.py)
sts: Gait120 sit-to-stand (one-shot movement): viewer v12 meta (oneshot, stool, fixed camera x, bar_spans), seat force arrow from motion.grf.s, SOL channel = mean of the two soleus channels.
stairsup2: Lencioni 2019 step-ASCENT trial of the stairs2 subject (measured trunk/arms): trunk SO painted, staircase meta with dir=-1, no synthetic upper body.
stairsup: Camargo stair ASCENT (same subject/trial as stairs): handled like stairs (leg SO only, synthetic upper body), staircase meta with dir=-1 (steps rise toward +x).
stairs2: Lencioni 2019 trial with measured trunk/arms: trunk SO painted (skin_act), staircase meta, no synthetic upper body.
stairs: leg SO activations only (the torso was locked to the pelvis for lack of torso markers, so trunk SO is reported on the card with caveats
but not painted in the viewer); staircase geometry and camera meta for viewer v8."""
import json,sys,numpy as np,pathlib,shutil,re
trial=sys.argv[1]; HOME=pathlib.Path('/home/user/gait-card'); HTML_ONLY='--html-only' in sys.argv   # --html-only: only re-derive viewer_<trial>/index.html from the template (viewer/index.html)
VD=HOME/{'walk':'viewer','run':'viewer_run','stairs':'viewer_stairs','stairs2':'viewer_stairs2','stairsup':'viewer_stairsup','stairsup2':'viewer_stairsup2','sts':'viewer_sts','sit':'viewer_sit','pitch':'viewer_pitch','pitch2':'viewer_pitch2','stoop':'viewer_lift','squat':'viewer_lift'}[trial]; mp=VD/('motion_squat.json' if trial=='squat' else 'motion.json')
bk=VD/(mp.stem+'_pre_so.json')
def write_viewer_html():
    """viewer_<trial>/index.html = the walking template with the title strings swapped (all viewers share one template)."""
    if trial not in ('run','stairs','stairs2','stairsup','stairsup2','sts','sit','pitch','pitch2','stoop','squat'): return
    TT={'run':('달리기 3D 뷰어','달리기 한 주기'),'stairs':('계단 내려가기 3D 뷰어','계단 내려가기 한 주기'),'stairs2':('계단 내려가기 3D 뷰어 II','계단 내려가기 한 주기'),'stairsup':('계단 오르기 3D 뷰어','계단 오르기 한 주기'),'stairsup2':('계단 오르기 3D 뷰어 II','계단 오르기 한 주기'),'sts':('일어서기 3D 뷰어','의자에서 일어서기'),'sit':('앉기 3D 뷰어','의자에 앉기'),'pitch':('투구 3D 뷰어 (오타니형)','투구 (오른손, 직구)'),'pitch2':('투구 3D 뷰어 (야마모토형)','투구 (오른손, 직구)'),**{k:('들어올리기 3D 뷰어','바닥의 물건 들어올리기') for k in ('stoop','squat')}}[trial]
    src=(HOME/'viewer/index.html').read_text(encoding='utf-8')
    assert src.count('<title>보행 3D 뷰어 · Rajagopal 2016 + EMG</title>')==1 and src.count('<span id="h1t">보행 3D 뷰어</span>')==1 and src.count('<h2 id="tTitle">걷기 한 걸음</h2>')==1
    src=src.replace('<title>보행 3D 뷰어 · Rajagopal 2016 + EMG</title>',f'<title>{TT[0]} · Rajagopal 2016 + EMG</title>').replace('<span id="h1t">보행 3D 뷰어</span>',f'<span id="h1t">{TT[0]}</span>').replace('<h2 id="tTitle">걷기 한 걸음</h2>',f'<h2 id="tTitle">{TT[1]}</h2>')
    if trial.startswith('pitch'):
        who={'pitch':'오타니 쇼헤이의 공개 수치와 비슷한 투수를 골랐으며 오타니','pitch2':'야마모토 요시노부의 공개 수치와 비슷한 투수를 골랐으며 야마모토'}[trial]
        src=re.sub(r'(<meta name="claude:search" content=")[^"]*"',r'\1'+f'야구 투구 동작 한 번을 OpenBiomechanics 공개 자료의 익명 대학 투수 측정값으로 재현해 3D로 재생하는 뷰어. 팔 각도가 {who} 선수의 측정값은 아니다. 다리·몸통 근육은 정적 최적화 추정, 던지는 팔·어깨는 문헌 구간 평균 근전도(DiGiovine 1992). baseball pitching 3D viewer."',src,count=1)
    if trial in ('stoop','squat'):
        src=re.sub(r'(<meta name="claude:search" content=")[^"]*"',r'\1바닥에 놓인 2 kg 물건을 허리 굽혀 들기와 쪼그려 앉아 들기로 든 두 동작을 실제 측정 데이터로 OpenSim 근골격 모델에 재현해 버튼 하나로 바꿔 가며 비교하는 3D 뷰어. 발의 지면반력, 근육 색(정적 최적화 추정·근전도 측정), 핵심 순간 버튼, 근육 고르기, 쉬운 말로 된 환자 설명 모드가 있다. stoop lift vs squat lift 3D viewer."',src,count=1)
    if trial=='sit':
        src=re.sub(r'(<meta name="claude:search" content=")[^"]*"',r'\1서 있다가 의자에 앉는 한 번의 동작을 실제 측정 데이터로 OpenSim 근골격 모델에 재현해 3D로 재생하는 뷰어. 의자, 발의 지면반력, 재구성한 의자 반력 화살표가 나오고, 근육 색을 CMC 추정·EMG 측정값(%MVC)·정적 최적화로 바꿀 수 있다. 재생·속도·시점, 핵심 순간 버튼, 근육 고르기, 쉬운 말로 된 환자 설명 모드가 있다. stand-to-sit 3D viewer, sitting down."',src,count=1)
    if trial=='sts':
        import re as _re
        src=_re.sub(r'(<meta name="claude:search" content=")[^"]*"',r'\1의자에서 일어서는 한 번의 동작을 실제 측정 데이터로 OpenSim 근골격 모델에 재현해 3D로 재생하는 뷰어. 의자, 발의 지면반력, 재구성한 의자 반력 화살표가 나오고, 근육 색을 CMC 추정·EMG 측정값(%MVC)·정적 최적화로 바꿀 수 있다. 재생·속도·시점, 핵심 순간 버튼, 근육 고르기, 쉬운 말로 된 환자 설명 모드가 있다. sit-to-stand 3D viewer, chair rise."',src,count=1)
    (VD/'index.html').write_text(src,encoding='utf-8'); print(VD.name+'/index.html written',len(src))
if HTML_ONLY:
    write_viewer_html(); sys.exit(0)
if not bk.exists(): shutil.copy(mp,bk)
M=json.load(open(bk)); UB=M.get('upper_body',{'arm_flex_deg':[0,0],'elbow_deg':[0,0],'lean_deg':0}); S=json.load(open(HOME/f'trunk/so_{trial}.json')); C=json.load(open(HOME/f'card_data_{trial}.json'))
mt=np.array(M['time']); ts=np.array(S['time'])
def onto(a): a=np.array([np.nan if x is None else x for x in a],float); return [round(float(x),3) for x in np.interp(mt,ts,a)]
M['activation_so']={name:onto(d['act_t']) for name,d in S['legs'].items()}
SKIN={'iliocost_lum':'erector_il','longissimus':'erector_lt','spinalis':'erector_lt','multifidus':'multifidus','quad_lumb':'quad_lumb','rect_abd':'rect_abd','ext_obl':'ext_obl','int_obl':'int_obl','trans_abd':'trans_abd'}
if trial not in ('stairs','stairsup'):
    M['skin_act']={f'{base}_{side}':onto(S['trunk'][g][side]['act_t']) for base,g in SKIN.items() if g in S['trunk'] for side in ('r','l')}   # the lifts have no transversus abdominis
    M['skin_act_note']={'spinalis_r':'극근은 모델에 없어 최장근 값으로 대체','spinalis_l':'극근은 모델에 없어 최장근 값으로 대체'}
else:
    M.pop('skin_act',None); M.pop('skin_act_note',None)
M['so_method']=S['method']
WALK_CARD='https://claude.ai/artifact/Wivv31sHkRrzmZKoKXwM7v'; WALK_VIEWER='https://claude.ai/artifact/7dYTJuGimxFX9G12V25d79'
RUN_CARD='https://claude.ai/artifact/8U1ypF7WFp1K2dwNe6sdyD'; RUN_VIEWER='https://claude.ai/artifact/M6C5z5aELKrnYLwPdwiXxK'
STAIRS_CARD='https://claude.ai/artifact/8hm7Zcvw3durz32NVDRvig'; STAIRS_VIEWER='https://claude.ai/artifact/NxaYZW9XSUbiQKsayhcPnf'
_AU=json.load(open(HOME/'stairs_lencioni/artifact_urls.json')) if (HOME/'stairs_lencioni/artifact_urls.json').exists() else {'viewer':'STAIRS2_VIEWER_URL','card':'STAIRS2_CARD_URL'}
STAIRS2_CARD=_AU['card']; STAIRS2_VIEWER=_AU['viewer']
STAIRSUP_CARD='https://kkh4325.github.io/motion-anatomy-archive/stairsup/index.html'; STAIRSUP_VIEWER='https://kkh4325.github.io/motion-anatomy-archive/stairsup/viewer/index.html'
STAIRSUP2_CARD='https://kkh4325.github.io/motion-anatomy-archive/stairsup2/index.html'; STAIRSUP2_VIEWER='https://kkh4325.github.io/motion-anatomy-archive/stairsup2/viewer/index.html'
STS_CARD='https://kkh4325.github.io/motion-anatomy-archive/sts/index.html'; STS_VIEWER='https://kkh4325.github.io/motion-anatomy-archive/sts/viewer/index.html'
SIT_CARD='https://kkh4325.github.io/motion-anatomy-archive/sit/index.html'; SIT_VIEWER='https://kkh4325.github.io/motion-anatomy-archive/sit/viewer/index.html'
PITCH_CARD=f'https://kkh4325.github.io/motion-anatomy-archive/{trial}/index.html'; PITCH_VIEWER=f'https://kkh4325.github.io/motion-anatomy-archive/{trial}/viewer/index.html'
LIFT_CARD='https://kkh4325.github.io/motion-anatomy-archive/lift/index.html'; LIFT_VIEWER='https://kkh4325.github.io/motion-anatomy-archive/lift/viewer/index.html'
if trial in ('stoop','squat'): exec(open(HOME/'lift/viewer_meta_lift.py',encoding='utf-8').read())
elif trial.startswith('pitch'): exec(open(HOME/'pitch/viewer_meta_pitch.py',encoding='utf-8').read())
elif trial=='sit': exec(open(HOME/'sit/viewer_meta_sit.py',encoding='utf-8').read())
elif trial=='sts': exec(open(HOME/'sts/viewer_meta_sts.py',encoding='utf-8').read())
elif trial=='walk':
    M['meta']={'title':'보행 3D 뷰어','doc_title':'보행 3D 뷰어 · Rajagopal 2016 + EMG','card_url':WALK_CARD,'card_label':'보행 카드로','self_url':WALK_VIEWER,
      'foot_data':'자료: Rajagopal 2016 모델 + 피험자 1명의 측정 보행 · 다리 근육 색은 CMC(같은 시행 EMG 10채널로 타이밍 검증), 허리·배 근육 색은 정적 최적화 추정(측정 아님) · 근육 모양 BodyParts3D © DBCLS (CC BY-SA 2.1 JP)'}
elif trial=='stairs':
    ph=C['phases']; st=C['source']['cycle']['stance_pct']; EV=json.load(open(HOME/'stairs/stairs_events.json')); SIMU=C['simulation']
    A=C['angles']; G=C['grf_BW']['vertical']; Mo=C['moments_Nm_per_kg']
    gmax=max(x for x in G if x is not None); gi=G.index(gmax); kmax=max(x for x in Mo['knee_extension_moment'] if x is not None); ki=Mo['knee_extension_moment'].index(kmax)
    pfm=min(x for x in Mo['ankle_dorsiflexion_moment'] if x is not None); pfi=Mo['ankle_dorsiflexion_moment'].index(pfm)
    kf=[x if x is not None else -1 for x in A['knee_flexion']]; kfmax=max(kf); kfi=kf.index(kfmax); hf=[x if x is not None else -1 for x in A['hip_flexion']]; hfmax=max(hf); hfi=hf.index(hfmax)
    pb={p['abbr']:(p['start'],p['end']) for p in ph}; lhs=round((C['source']['cycle']['contralateral_HS'][0]-C['source']['cycle']['HS'])/C['source']['cycle']['duration_s']*100)
    PHD={'WA':f'발끝이 아래 단에 닿고 체중이 이 다리로 넘어옵니다. 체중의 {gmax:.1f}배가 짧게 들어오고, 종아리와 허벅지 앞 근육이 늘어나면서 충격을 받아 냅니다. 반대 발이 위 단에서 떠날 때까지({pb["WA"][1]}%)입니다.',
         'FCN':'한 다리로 서서 몸을 앞으로 옮깁니다. 골반 높이는 거의 그대로이고, 반대 다리는 공중에서 아래 단을 향해 갑니다. 골반이 옆으로 처지지 않게 엉덩이 옆 근육이 잡아 줍니다.',
         'CL':f'무릎을 굽혀 몸을 다음 단으로 천천히 내립니다. 허벅지 앞 근육이 늘어나면서 브레이크를 걸고, 이때 무릎에 걸리는 힘이 한 주기에서 가장 큽니다(걷기의 약 3배). 반대 발이 아래 단에 닿은 뒤({lhs}%) 이 발이 떠납니다({round(st)}%).',
         'LP':f'발이 떠난 뒤 무릎을 많이 접어({kfmax:.0f}°) 다리를 당겨 앞으로 넘깁니다. 발끝이 단 모서리에 걸리지 않게 정강이 앞 근육이 발끝을 들어 올립니다.',
         'FP':'다리가 반대 발을 지나 앞으로 나가면 무릎을 펴고 발목을 아래로 세워(저측굴곡) 발끝으로 다음 단을 찾아 놓습니다. 종아리 근육이 미리 켜져 닿을 준비를 합니다.'}
    KM=[{'id':'land','pct':3,'ko':'발끝으로 닿기','group':'pf','view':'side','desc':f'발이 아래 단에 발끝부터 닿습니다(발목 저측굴곡 {-A["ankle_dorsiflexion"][0]:.0f}°). 종아리 근육이 늘어나면서 발뒤꿈치가 내려오는 속도를 줄입니다(발목 모멘트 최대 {-pfm:.2f} N·m/kg, {pfi}%). 측정 근전도에서 가자미근은 이때({pfi}% 부근) 가장 컸습니다.'},
        {'id':'accept','pct':gi,'ko':'체중 받기','group':'shock','view':'side','desc':f'체중의 {gmax:.2f}배가 다리로 들어옵니다({gi}%). 허벅지 앞 근육이 늘어나면서 무릎을 붙잡고(무릎 신전 모멘트 {Mo["knee_extension_moment"][gi]:.2f} N·m/kg), 중둔근이 골반을 잡습니다(측정 EMG 중둔근은 접지 직후 최대). 시뮬레이션(CMC)은 이 일을 대퇴직근에 몰아주어 광근 색이 약하게 보입니다 — EMG 모드를 참고.'},
        {'id':'balance','pct':round((pb["FCN"][0]+pb["FCN"][1])/2),'ko':'한 다리로 서서 옮기기','group':'hipabd','view':'front','desc':'반대 다리가 공중에서 아래 단으로 가는 동안 한 다리로 섭니다. 골반이 옆으로 처지지 않게 중둔근과 대퇴근막장근이 잡아 줍니다. 계단에서 비틀거리지 않게 하는 핵심 근육입니다.'},
        {'id':'lower','pct':ki,'ko':'천천히 내리기','group':'kneeext','view':'side','desc':f'무릎이 {A["knee_flexion"][pb["CL"][0]]:.0f}°에서 {A["knee_flexion"][round(st)]:.0f}°로 굽혀지며 몸을 다음 단으로 내립니다. 무릎 신전 모멘트가 한 주기 최대 {kmax:.2f} N·m/kg({ki}%)로 걷기의 약 3배 — 허벅지 앞 근육이 늘어나면서 브레이크를 겁니다. 측정 근전도의 내·외측광근도 이때 최대입니다(43~44%). 무릎 앞이 아픈 사람이 내려가기를 더 힘들어하는 이유입니다.'},
        {'id':'handoff','pct':round((lhs+st)/2),'ko':'발 바꾸기','group':'kneeflex','view':'side','desc':f'반대 발이 아래 단에 닿고({lhs}%) 이 발이 떠나기({round(st)}%)까지 두 발이 함께 땅에 있는 짧은 구간입니다. 허벅지 뒤 근육(햄스트링·박근)이 켜져 무릎을 접어 발을 떼기 시작합니다(측정 EMG 대퇴이두근 최대 50%). 오른쪽 외복사근 근전도도 이 무렵(55%) 최대 — 몸통 균형.'},
        {'id':'pull','pct':round((kfi+hfi)/2),'ko':'다리 당겨 넘기기','group':'swing','view':'side','desc':f'발끝이 떠난 뒤 무릎을 {kfmax:.0f}°까지 접고({kfi}%) 엉덩이를 {hfmax:.0f}°까지 굽혀({hfi}%) 다리를 앞으로 넘깁니다. 정강이 앞 근육이 발끝을 들어 단 모서리에 걸리지 않게 합니다(CMC 전경골근 최대, 측정 EMG도 55~60%에 최대).'},
        {'id':'place','pct':92,'ko':'발 놓기','group':'pf','view':'side','desc':f'무릎을 거의 펴고({A["knee_flexion"][92]:.0f}°) 발목을 아래로 세워(저측굴곡 {-A["ankle_dorsiflexion"][95]:.0f}°) 발끝으로 아래 단을 찾아 놓습니다. 종아리 근육이 미리 켜져 닿는 순간을 준비합니다(측정 비복근 EMG는 닿기 전부터 높음).'}]
    GR={'hipext':{'desc':'내려갈 때 엉덩이 뒤 근육은 걷기보다 덜 일합니다. 체중을 받을 때 몸이 앞으로 꺾이지 않게 잡는 정도입니다.'},
        'hipflex':{'desc':'발을 뗀 뒤 다리를 접어 앞으로 당겨 넘기는 엉덩이 앞쪽 근육입니다.'},
        'hipabd':{'desc':'한 다리로 서서 반대 다리를 아래 단으로 보낼 때 골반이 옆으로 처지지 않게 잡아 주는 근육(중둔근·대퇴근막장근)입니다. 계단에서 비틀거림을 막는 핵심입니다.'},
        'hipadd':{'desc':'다리를 몸 가운데로 모아 발을 다음 단의 가운데에 놓도록 돕는 안쪽 허벅지 근육입니다.'},
        'kneeext':{'desc':f'계단 내려가기의 주역입니다. 몸을 다음 단으로 천천히 내릴 때 늘어나면서 브레이크를 겁니다(원심성). 무릎 신전 모멘트 최대 {kmax:.2f} N·m/kg는 걷기의 약 3배입니다. 시뮬레이션(CMC)은 대퇴직근을 과하게, 광근을 적게 쓰므로 색은 경향으로만 보세요.'},
        'kneeflex':{'desc':'발을 뗀 직후 무릎을 접어 다리를 당기고(측정 EMG 48~74%), 발을 놓기 전 다리 속도를 줄이는 허벅지 뒤 근육입니다.'},
        'pf':{'desc':'발끝부터 닿을 때 발뒤꿈치가 내려오는 속도를 늘어나면서 줄이고(원심성), 발을 놓기 전 미리 켜져 발끝으로 디딜 준비를 하는 종아리 근육입니다.'},
        'df':{'desc':'발을 뗀 뒤 발끝이 단 모서리에 걸리지 않게 들어 올리는 정강이 앞 근육입니다. 뗀 직후 가장 세게 일합니다.'},
        'shock':{'desc':f'발끝이 닿고 체중의 {gmax:.1f}배를 받는 순간 종아리(발목)와 허벅지 앞(무릎) 근육이 늘어나면서 받아 내는 근육들입니다.'},
        'swing':{'desc':'발을 뗀 뒤 다리를 접어 앞으로 넘기고 발끝을 들어 단 모서리를 넘는 근육들입니다.'},
        'trunk':{'ko':'몸통 (허리·배) — 이 시행은 측정 자료 없음','desc':f'이 데이터셋에는 몸통 마커가 없어 역학 계산은 몸통과 팔을 골반에 고정한 채 했습니다. 그래서 허리·배 근육 색은 바뀌지 않습니다. 화면의 몸통·팔 움직임은 측정이 아니라 보기 위한 합성 동작입니다(몸통은 앞으로 {UB["lean_deg"]:.0f}° 기울인 채 골반 기울기를 상쇄해 세움, "팔·몸통 합성 동작" 체크를 끄면 계산에 쓴 고정 자세로 돌아갑니다). 측정한 오른쪽 외복사근 근전도는 왼발이 아래 단에 닿은 직후(주기 55%)에 가장 컸습니다(카드의 체간 절 참고).'},
        'arm':{'desc':f'팔은 측정 자료가 없습니다. 화면의 팔 흔들기(앞뒤 약 {UB["arm_flex_deg"][0]:.0f}~{UB["arm_flex_deg"][1]:.0f}°, 다리와 반대 위상, 팔꿈치 {UB["elbow_deg"][0]:.0f}~{UB["elbow_deg"][1]:.0f}°)는 보기 위해 넣은 합성 동작이고 어떤 계산에도 쓰이지 않았습니다. "팔·몸통 합성 동작" 체크를 끄면 계산에 쓴 고정 자세(차렷, 팔꿈치 20°)로 돌아갑니다.'}}
    SG=EV['stairs']
    M['meta']={'title':'계단 내려가기 3D 뷰어','doc_title':'계단 내려가기 3D 뷰어 · Rajagopal 2016 + EMG','subline_prefix':f'계단 내려가기 (단 높이 {SG["riser_m"]*100:.0f} cm) · 한 주기 {C["source"]["cycle"]["duration_s"]:.2f} s','stride_m':SIMU['cycle_advance_m'],'stride_label':f'한 주기 전진 {SIMU["cycle_advance_m"]:.2f} m · 두 단 내려감 {SIMU["cycle_descent_m"]:.2f} m',
      'cycle_title':'계단 내려가기 한 주기 (오른발 기준)','card_url':STAIRS_CARD,'card_label':'계단 카드로','self_url':STAIRS_VIEWER,'stance_frac':round(st/100,3),
      'phases':[{'abbr':p['abbr'],'ko':p['ko'],'start':p['start'],'end':p['end']} for p in ph],'phd':PHD,'km':KM,'groups':GR,
      'stairs':{'riser_m':SG['riser_m'],'tread_m':SG['tread_m'],'n_steps':SG['n_steps'],'levels_y':SG['levels_y'],'nosing_x':SG['nosing_x'],'platform_x':SG['platform_x'],'width_z':SG['width_z']},
      'foot_data':'자료: Camargo 등 2021 공개 데이터셋(Mendeley Data, CC BY 4.0) 피험자 AB25의 계단 내려가기 1시행 + Rajagopal 2016 모델 · 다리 근육 색은 CMC(같은 시행 EMG 10채널로 타이밍 대조 — 일치도 낮음, 대퇴직근 과대·광근 과소) · 몸통·팔은 마커가 없어 계산은 골반에 고정, 화면의 몸통·팔 움직임은 합성(측정 아님·활성도 없음, 끌 수 있음) · 2단·4단은 측정판이 없어 왼발 반력은 같은 피험자의 다른 시행에서 가져와 재구성 · 근육 모양 BodyParts3D © DBCLS (CC BY-SA 2.1 JP)'}
elif trial=='stairsup':
    ph=C['phases']; st=C['source']['cycle']['stance_pct']; EV=json.load(open(HOME/'stairs_up/stairsup_events.json')); SIMU=C['simulation']
    A=C['angles']; G=C['grf_BW']['vertical']; Mo=C['moments_Nm_per_kg']; EC=C['emg']['channels']; TC=C['stairs']['toe_clearance_cm']; LA=TC['intermediate_step']-1; LM=TC['intermediate_step']; LB=TC['landing_step']
    toP=round(st); gv=[x if x is not None else -1 for x in G]; g1i=int(np.argmax(gv[:toP//2+1])); g1=gv[g1i]; g2i=toP//2+int(np.argmax(gv[toP//2:toP+1])); g2=gv[g2i]
    kem=max(x for x in Mo['knee_extension_moment'] if x is not None); kei=Mo['knee_extension_moment'].index(kem)
    pfm=min(x for x in Mo['ankle_dorsiflexion_moment'] if x is not None); pfi=Mo['ankle_dorsiflexion_moment'].index(pfm)
    hem=min(x for x in Mo['hip_flexion_moment'] if x is not None); hei=Mo['hip_flexion_moment'].index(hem)      # largest hip extension moment
    kf=[x if x is not None else -1 for x in A['knee_flexion']]; kfmax=max(kf[toP:]); kfi=toP+kf[toP:].index(kfmax); hf=[x if x is not None else -1 for x in A['hip_flexion']]; hfmax=max(hf); hfi=hf.index(hfmax)
    kmin_st=min(x for x in kf[:toP+1] if x>=0)
    pb={p['abbr']:(p['start'],p['end']) for p in ph}; lhs=round((C['source']['cycle']['contralateral_HS'][0]-C['source']['cycle']['HS'])/C['source']['cycle']['duration_s']*100); lto=pb['WA'][1]
    def epk(c): return int(max((x if x is not None else -1,i) for i,x in enumerate(EC[c]['cycle_emg']))[1])
    rise=SIMU.get('cycle_rise_m') or EV['pelvis_rise_m']
    PHD={'WA':f'발이 위 단에 놓이고 체중이 이 다리로 넘어옵니다. 무릎 {A["knee_flexion"][0]:.0f}°, 엉덩이 {A["hip_flexion"][0]:.0f}°로 굽힌 채 받기 때문에 내려갈 때 같은 쿵 하는 충격은 없고, 체중의 {g1:.1f}배가 천천히 들어옵니다. 반대 발이 아래에서 떠날 때까지({lto}%)입니다.',
         'PU':f'계단 오르기의 핵심 구간입니다. 허벅지 앞 근육과 엉덩이 뒤 근육이 짧아지면서(구심성) 굽힌 무릎과 엉덩이를 펴 몸을 두 단 위로 끌어올립니다. 무릎에 걸리는 힘이 한 주기에서 가장 크고({kem:.2f} N·m/kg, {kei}%), 골반이 가장 빠르게 올라갑니다. 무릎이 거의 다 펴지면({pb["PU"][1]}%) 끝납니다.',
         'FCN':f'한 다리로 서서 몸을 앞·위로 옮깁니다. 반대 다리는 공중에서 두 단 위로 올라가고, 종아리 근육이 발목을 펴 마지막으로 밀어 줍니다(발목 모멘트 최대 {-pfm:.2f} N·m/kg, {pfi}%). 엉덩이 옆 근육이 골반이 처지지 않게 잡습니다. 반대 발이 위 단에 닿은 뒤({lhs}%) 이 발이 떠납니다({toP}%).',
         'FCL':f'발이 떠난 뒤 무릎을 {kfmax:.0f}°까지 접고 엉덩이를 굽혀 다리를 들어 올립니다. 정강이 앞 근육이 발끝을 들어 중간 단({LM}단) 모서리를 넘깁니다 — 발끝과 모서리 사이는 약 {TC["intermediate_cm"]:.0f} cm입니다. 계단에서 발끝이 걸리는 사고가 나는 구간입니다.',
         'FP':f'다리가 다음 단({LB}단) 위로 나가면 무릎을 굽힌 채({A["knee_flexion"][92]:.0f}°) 발을 단 위에 내려놓습니다. 허벅지 뒤 근육이 앞으로 나간 다리를 멈추고, 정강이 앞 근육은 닿을 때까지 발끝을 든 채로 둡니다({LB}단 모서리 위 약 {TC["landing_cm"]:.0f} cm).'}
    KM=[{'id':'land','pct':3,'ko':'발 디디기','group':'shock','view':'side','desc':f'발이 위 단({LA}단)에 놓입니다. 무릎 {A["knee_flexion"][0]:.0f}°, 엉덩이 {A["hip_flexion"][0]:.0f}° 굽힘, 발목은 거의 중립({A["ankle_dorsiflexion"][0]:.0f}°). 내려갈 때와 달리 발끝이 아니라 발 전체로 디딥니다.'},
        {'id':'accept','pct':lto,'ko':'체중 받기','group':'shock','view':'side','desc':f'반대 발이 아래 단에서 떠나({lto}%) 체중이 모두 이 다리로 넘어옵니다. 내려갈 때 같은 충격 없이 체중의 {g1:.2f}배가 천천히 들어오고({g1i}%에 최대), 허벅지 앞 근육과 엉덩이 뒤 근육이 굽힌 무릎·엉덩이를 붙잡으며 중둔근이 골반을 잡습니다(측정 EMG 중둔근 최대 {epk("GMED")}%).'},
        {'id':'pullup','pct':kei,'ko':'몸 끌어올리기','group':'kneeext','view':'side','desc':f'무릎 신전 모멘트가 한 주기 최대 {kem:.2f} N·m/kg({kei}%) — 허벅지 앞 근육(광근)이 짧아지면서 무릎을 {A["knee_flexion"][pb["PU"][0]]:.0f}°에서 {kmin_st:.0f}°로 펴고, 엉덩이 뒤 근육이 엉덩이를 펴 몸을 두 단({rise*100:.0f} cm) 위로 끌어올립니다. 측정 EMG 내·외측광근 최대 {epk("VM")}·{epk("VL")}%. 무릎 앞 통증·사두근 약화에서 오르기가 힘든 이유가 이 구간입니다.'},
        {'id':'balance','pct':round((pb["FCN"][0]+pb["FCN"][1])/2),'ko':'한 다리로 서서 옮기기','group':'hipabd','view':'front','desc':'반대 다리가 공중에서 두 단 위로 가는 동안 한 다리로 섭니다. 골반이 옆으로 처지지 않게 중둔근과 대퇴근막장근이 잡아 줍니다. 계단에서 비틀거리지 않게 하는 핵심 근육입니다.'},
        {'id':'push','pct':pfi,'ko':'발끝으로 밀기','group':'pf','view':'side','desc':f'발목 저측굴곡 모멘트가 최대 {-pfm:.2f} N·m/kg({pfi}%) — 종아리 근육(비복근·가자미근)이 발목을 펴 몸을 앞·위로 밀어 올립니다(측정 EMG 가자미근 최대 {epk("SOL")}%, 내측 비복근 {epk("GASMED")}%). 반대 발이 위 단에 닿은 뒤({lhs}%) 이 발이 떠납니다({toP}%).'},
        {'id':'clear','pct':round((toP+pb["FCL"][1])/2),'ko':'발 들어 넘기기','group':'swing','view':'side','desc':f'발끝이 떠난 뒤 무릎을 {kfmax:.0f}°까지 접고({kfi}%) 엉덩이를 {hfmax:.0f}°까지 굽혀({hfi}%) 다리를 두 단 위로 들어 올립니다. 정강이 앞 근육이 발끝을 들어 {LM}단 모서리를 약 {TC["intermediate_cm"]:.0f} cm 차이로 넘깁니다(측정 EMG 전경골근 최대 {epk("TA")}%).'},
        {'id':'place','pct':92,'ko':'발 놓기','group':'kneeflex','view':'side','desc':f'무릎을 {A["knee_flexion"][92]:.0f}° 굽힌 채 엉덩이를 조금 펴면서 발을 {LB}단 위에 내려놓습니다. 허벅지 뒤 근육이 앞으로 나간 다리를 멈추고(측정 EMG 반건양근 최대 {epk("ST")}%), 정강이 앞 근육은 닿을 때까지 발끝을 들어 둡니다.'}]
    GR={'hipext':{'desc':f'계단 오르기의 주역 중 하나입니다. 발이 닿은 뒤 굽힌 엉덩이를 펴 몸을 위로 끌어올립니다(구심성, 고관절 신전 모멘트 최대 {-hem:.2f} N·m/kg, {hei}%). 걷기보다 훨씬 많이 일합니다.'},
        'hipflex':{'desc':'발을 뗀 뒤 다리를 접어 두 단 위로 들어 올리는 엉덩이 앞쪽 근육입니다.'},
        'hipabd':{'desc':'한 다리로 서서 반대 다리를 위 단으로 보낼 때 골반이 옆으로 처지지 않게 잡아 주는 근육(중둔근·대퇴근막장근)입니다. 계단에서 비틀거림을 막는 핵심입니다.'},
        'hipadd':{'desc':'다리를 몸 가운데로 모아 발을 다음 단의 가운데에 놓도록 돕는 안쪽 허벅지 근육입니다.'},
        'kneeext':{'desc':f'계단 오르기의 주역입니다. 체중을 받고 몸을 끌어올릴 때 짧아지면서 무릎을 펴 몸을 두 단 위로 들어 올립니다(구심성). 무릎 신전 모멘트 최대 {kem:.2f} N·m/kg({kei}%)는 걷기(0.74)의 약 {kem/0.74:.0f}배입니다. 시뮬레이션(CMC)의 광근·대퇴직근 배분은 EMG와 다를 수 있으니 색은 경향으로만 보세요.'},
        'kneeflex':{'desc':'발을 놓기 전 앞으로 나간 다리를 멈추고, 접지 뒤에는 엉덩이 펴기를 도와 몸을 끌어올리는 허벅지 뒤 근육입니다.'},
        'pf':{'desc':f'입각기 후반에 발목을 펴 몸을 앞·위로 밀어 올리는 종아리 근육입니다(발목 모멘트 최대 {-pfm:.2f} N·m/kg, {pfi}%). 발을 놓기 전에도 미리 켜져 디딜 준비를 합니다.'},
        'df':{'desc':'발을 뗀 뒤 발끝을 들어 단 모서리에 걸리지 않게 하고, 발을 놓을 때까지 발끝을 든 채로 두는 정강이 앞 근육입니다.'},
        'shock':{'desc':f'발이 위 단에 놓이고 체중의 {g1:.1f}배가 들어올 때 굽힌 무릎·엉덩이를 붙잡는 근육들입니다. 내려갈 때보다 충격은 작습니다.'},
        'swing':{'desc':'발을 뗀 뒤 다리를 접어 두 단 위로 들어 올리고 발끝을 들어 단 모서리를 넘는 근육들입니다.'},
        'trunk':{'ko':'몸통 (허리·배) — 이 시행은 측정 자료 없음','desc':f'이 데이터셋에는 몸통 마커가 없어 역학 계산은 몸통과 팔을 골반에 고정한 채 했습니다. 그래서 허리·배 근육 색은 바뀌지 않습니다. 화면의 몸통·팔 움직임은 측정이 아니라 보기 위한 합성 동작입니다(몸통은 앞으로 {UB["lean_deg"]:.0f}° 기울인 채 골반 기울기를 상쇄해 세움, "팔·몸통 합성 동작" 체크를 끄면 계산에 쓴 고정 자세로 돌아갑니다). 측정한 오른쪽 외복사근 근전도는 왼발이 아래 단에 닿은 직후(주기 55%)에 가장 컸습니다(카드의 체간 절 참고).'},
        'arm':{'desc':f'팔은 측정 자료가 없습니다. 화면의 팔 흔들기(앞뒤 약 {UB["arm_flex_deg"][0]:.0f}~{UB["arm_flex_deg"][1]:.0f}°, 다리와 반대 위상, 팔꿈치 {UB["elbow_deg"][0]:.0f}~{UB["elbow_deg"][1]:.0f}°)는 보기 위해 넣은 합성 동작이고 어떤 계산에도 쓰이지 않았습니다. "팔·몸통 합성 동작" 체크를 끄면 계산에 쓴 고정 자세(차렷, 팔꿈치 20°)로 돌아갑니다.'}}
    SG=EV['stairs']
    M['meta']={'title':'계단 오르기 3D 뷰어','doc_title':'계단 오르기 3D 뷰어 · Rajagopal 2016 + EMG','subline_prefix':f'계단 오르기 (단 높이 {SG["riser_m"]*100:.0f} cm) · 한 주기 {C["source"]["cycle"]["duration_s"]:.2f} s','stride_m':SIMU['cycle_advance_m'],'stride_label':f'한 주기 전진 {SIMU["cycle_advance_m"]:.2f} m · 두 단 올라감 {rise:.2f} m',
      'cycle_title':'계단 오르기 한 주기 (오른발 기준)','card_url':STAIRSUP_CARD,'card_label':'계단 오르기 카드로','self_url':STAIRSUP_VIEWER,'stance_frac':round(st/100,3),
      'phases':[{'abbr':p['abbr'],'ko':p['ko'],'start':p['start'],'end':p['end']} for p in ph],'phd':PHD,'km':KM,'groups':GR,
      'stairs':{'riser_m':SG['riser_m'],'tread_m':SG['tread_m'],'n_steps':SG['n_steps'],'levels_y':SG['levels_y'],'nosing_x':SG['nosing_x'],'platform_x':SG['platform_x'],'width_z':SG['width_z'],'dir':-1},
      'foot_data':f'자료: Camargo 등 2021 공개 데이터셋(Mendeley Data, CC BY 4.0) 피험자 AB25의 계단 오르기(계단 내려가기 I와 같은 시행의 오르기 구간) + Rajagopal 2016 모델 · 다리 근육 색은 CMC(같은 시행 EMG 10채널로 타이밍 대조, r 평균 {C["emg"]["summary"]["r_mean"]:.2f}) · 몸통·팔은 마커가 없어 계산은 골반에 고정, 화면의 몸통·팔 움직임은 합성(측정 아님, 끌 수 있음) · 근육 모양 BodyParts3D © DBCLS (CC BY-SA 2.1 JP)'}
elif trial=='stairs2':
    ph=C['phases']; st=C['source']['cycle']['stance_pct']; EV=json.load(open(HOME/'stairs_lencioni/stairs2_events.json')); SIMU=C['simulation']; SK=json.load(open(HOME/'stairs_lencioni/scale_ik_summary_stairs2.json'))
    A=C['angles']; G=C['grf_BW']['vertical']; Mo=C['moments_Nm_per_kg']; EC=C['emg']['channels']
    def epk(ch): v=EC[ch]['cycle_emg']; return int(max((x if x is not None else -1,i) for i,x in enumerate(v))[1])
    gmax=max(x for x in G if x is not None); gi=G.index(gmax); kmax=max(x for x in Mo['knee_extension_moment'] if x is not None); ki=Mo['knee_extension_moment'].index(kmax)
    pfm=min(x for x in Mo['ankle_dorsiflexion_moment'] if x is not None); pfi=Mo['ankle_dorsiflexion_moment'].index(pfm)
    kf=[x if x is not None else -1 for x in A['knee_flexion']]; kfmax=max(kf); kfi=kf.index(kfmax); hf=[x if x is not None else -1 for x in A['hip_flexion']]; hfmax=max(hf); hfi=hf.index(hfmax)
    pb={p['abbr']:(p['start'],p['end']) for p in ph}; lhs=round((C['source']['cycle']['contralateral_HS'][0]-C['source']['cycle']['HS'])/C['source']['cycle']['duration_s']*100)
    a0=A['ankle_dorsiflexion'][0]; land_txt=(f'발끝부터 닿습니다(발목 저측굴곡 {-a0:.0f}°)' if a0<-3 else f'발 앞부분이 거의 평평하게 닿습니다(발목 {a0:.0f}°)')
    LR=SK['angle_ranges_deg']; lum=LR['lumbar_extension']; afr=LR['arm_flex_r']; afl=LR['arm_flex_l']; elr=LR['elbow_flex_r']; ell=LR['elbow_flex_l']
    TR=S['trunk']; er_r=TR['erector_lt']['r']; er_l=TR['erector_lt']['l']; ab=max(((TR[g][sd]['peak'],g,sd) for g in ('rect_abd','int_obl','ext_obl','trans_abd') for sd in ('r','l')))
    GKO2={'erector_lt':'최장근','rect_abd':'복직근','int_obl':'내복사근','ext_obl':'외복사근','trans_abd':'복횡근'}
    PHD={'WA':f'발이 아래 단(반력판)에 닿고 체중이 이 다리로 넘어옵니다. 체중의 {gmax:.1f}배가 들어오고, 종아리와 허벅지 앞 근육이 늘어나면서 충격을 받아 냅니다. 반대 발이 위 단에서 떠날 때까지({pb["WA"][1]}%)입니다.',
         'FCN':'한 다리로 서서 몸을 앞으로 옮깁니다. 골반 높이는 거의 그대로이고, 반대 다리는 공중에서 바닥을 향해 갑니다. 골반이 옆으로 처지지 않게 엉덩이 옆 근육이 잡아 줍니다.',
         'CL':f'무릎을 굽혀 몸을 바닥으로 천천히 내립니다. 허벅지 앞 근육이 늘어나면서 브레이크를 걸고, 이때 무릎에 걸리는 힘이 한 주기에서 가장 큽니다(걷기 0.74 N·m/kg의 약 {kmax/0.74:.1f}배). 반대 발이 바닥에 닿은 뒤({lhs}%) 이 발이 떠납니다({round(st)}%).',
         'LP':f'발이 떠난 뒤 무릎을 접어({kfmax:.0f}°) 다리를 당겨 앞으로 넘깁니다. 발끝이 단 모서리에 걸리지 않게 정강이 앞 근육이 발끝을 들어 올립니다.',
         'FP':'다리가 반대 발을 지나 앞으로 나가면 무릎을 펴고 발을 내려 바닥을 찾아 놓습니다. 종아리 근육이 미리 켜져 닿을 준비를 합니다.'}
    KM=[{'id':'land','pct':3,'ko':'아래 단에 닿기','group':'pf','view':'side','desc':f'발이 아래 단에 {land_txt}. 종아리 근육이 늘어나면서 내려오는 속도를 줄입니다(발목 저측굴곡 모멘트 최대 {-pfm:.2f} N·m/kg, {pfi}%). 측정 근전도에서 내측 비복근은 {epk("GASMED")}%, 가자미근은 {epk("SOL")}%에 가장 컸습니다.'},
        {'id':'accept','pct':gi,'ko':'체중 받기','group':'shock','view':'side','desc':f'체중의 {gmax:.2f}배가 다리로 들어옵니다({gi}%). 허벅지 앞 근육이 늘어나면서 무릎을 붙잡습니다(무릎 신전 모멘트 {Mo["knee_extension_moment"][gi]:.2f} N·m/kg). 측정 EMG의 내측광근은 {epk("VM")}%, 대퇴직근은 {epk("RF")}%에 최대였습니다. 시뮬레이션(CMC)과 측정의 차이는 카드의 EMG 절을 참고하세요.'},
        {'id':'balance','pct':round((pb["FCN"][0]+pb["FCN"][1])/2),'ko':'한 다리로 서서 옮기기','group':'hipabd','view':'front','desc':'반대 다리가 공중에서 바닥으로 가는 동안 한 다리로 섭니다. 골반이 옆으로 처지지 않게 중둔근과 대퇴근막장근이 잡아 줍니다. 이 시행에서는 몸통도 측정값으로 움직여, 골반 위에서 몸통이 어떻게 균형을 잡는지 볼 수 있습니다.'},
        {'id':'lower','pct':ki,'ko':'천천히 내리기','group':'kneeext','view':'side','desc':f'무릎이 {A["knee_flexion"][pb["CL"][0]]:.0f}°에서 {A["knee_flexion"][round(st)]:.0f}°로 굽혀지며 몸을 바닥으로 내립니다. 무릎 신전 모멘트가 한 주기 최대 {kmax:.2f} N·m/kg({ki}%)로 걷기의 약 {kmax/0.74:.1f}배 — 허벅지 앞 근육이 늘어나면서 브레이크를 겁니다(측정 내측광근 EMG 최대 {epk("VM")}%). 무릎 앞이 아픈 사람이 내려가기를 더 힘들어하는 이유입니다.'},
        {'id':'handoff','pct':round((lhs+st)/2),'ko':'발 바꾸기','group':'kneeflex','view':'side','desc':f'반대 발이 바닥에 닿고({lhs}%) 이 발이 떠나기({round(st)}%)까지 두 발이 함께 땅에 있는 짧은 구간입니다. 허벅지 뒤 근육이 켜져 무릎을 접어 발을 떼기 시작합니다(측정 EMG 대퇴이두근 최대 {epk("BF")}%).'},
        {'id':'pull','pct':round((kfi+hfi)/2),'ko':'다리 당겨 넘기기','group':'swing','view':'side','desc':f'발끝이 떠난 뒤 무릎을 {kfmax:.0f}°까지 접고({kfi}%) 엉덩이를 {hfmax:.0f}°까지 굽혀({hfi}%) 다리를 앞으로 넘깁니다. 정강이 앞 근육이 발끝을 들어 단 모서리에 걸리지 않게 합니다(측정 EMG 전경골근 최대 {epk("TA")}%).'},
        {'id':'place','pct':92,'ko':'발 놓기','group':'pf','view':'side','desc':f'무릎을 거의 펴고({A["knee_flexion"][92]:.0f}°) 발을 내려(발목 {A["ankle_dorsiflexion"][95]:.0f}°) 바닥을 찾아 놓습니다. 종아리 근육이 미리 켜져 닿는 순간을 준비합니다(장비골근 EMG 최대 {epk("PL")}%).'},
        {'id':'trunk','pct':int(er_r['peak_pct']),'ko':'몸통 세우기','group':'trunk','view':'back','desc':f'이 시행은 머리·목·어깨·팔 마커가 있어 몸통과 팔이 측정값대로 움직입니다. 몸통은 골반 기준 {-lum[1]:.0f}~{-lum[0]:.0f}° 앞으로 굽힌 채 내려가고, 허리 근육(최장근) 추정 활성도는 오른쪽 {er_r["peak"]:.2f}({er_r["peak_pct"]}%) · 왼쪽 {er_l["peak"]:.2f}({er_l["peak_pct"]}%)에 최대입니다. 허리·배 근육 색은 측정이 아니라 정적 최적화 추정값입니다.'}]
    GR={'hipext':{'desc':'내려갈 때 엉덩이 뒤 근육은 걷기보다 덜 일합니다. 체중을 받을 때 몸이 앞으로 꺾이지 않게 잡는 정도입니다(측정 대둔근 EMG도 작음).'},
        'hipflex':{'desc':'발을 뗀 뒤 다리를 접어 앞으로 당겨 넘기는 엉덩이 앞쪽 근육입니다.'},
        'hipabd':{'desc':'한 다리로 서서 반대 다리를 바닥으로 보낼 때 골반이 옆으로 처지지 않게 잡아 주는 근육(중둔근·대퇴근막장근)입니다. 계단에서 비틀거림을 막는 핵심입니다(이 데이터셋에는 중둔근 EMG가 없어 모델 추정만).'},
        'hipadd':{'desc':'다리를 몸 가운데로 모아 발을 다음 단의 가운데에 놓도록 돕는 안쪽 허벅지 근육입니다.'},
        'kneeext':{'desc':f'계단 내려가기의 주역입니다. 몸을 아래로 천천히 내릴 때 늘어나면서 브레이크를 겁니다(원심성). 무릎 신전 모멘트 최대 {kmax:.2f} N·m/kg는 걷기(0.74)의 약 {kmax/0.74:.1f}배입니다. 색은 CMC 추정값이며 측정 EMG(내측광근·대퇴직근)와의 일치도는 카드에 있습니다.'},
        'kneeflex':{'desc':f'발을 뗀 직후 무릎을 접어 다리를 당기고(측정 대퇴이두근 EMG 최대 {epk("BF")}%), 발을 놓기 전 다리 속도를 줄이는 허벅지 뒤 근육입니다.'},
        'pf':{'desc':f'아래 단에 닿을 때 내려오는 속도를 늘어나면서 줄이고(원심성), 발을 놓기 전 미리 켜져 디딜 준비를 하는 종아리 근육입니다(측정 EMG: 내측 비복근 {epk("GASMED")}%, 가자미근 {epk("SOL")}%, 장비골근 {epk("PL")}%에 최대).'},
        'df':{'desc':f'발을 뗀 뒤 발끝이 단 모서리에 걸리지 않게 들어 올리는 정강이 앞 근육입니다(측정 전경골근 EMG 최대 {epk("TA")}%).'},
        'shock':{'desc':f'발이 닿고 체중의 {gmax:.1f}배를 받는 순간 종아리(발목)와 허벅지 앞(무릎) 근육이 늘어나면서 받아 내는 근육들입니다.'},
        'swing':{'desc':'발을 뗀 뒤 다리를 접어 앞으로 넘기고 발끝을 들어 단 모서리를 넘는 근육들입니다.'},
        'trunk':{'ko':'몸통 (허리·배) — 움직임은 측정 · 근활성은 모델 추정(SO)','desc':f'이 시행은 뺨·C7·등·어깨·팔꿈치·손목 마커 11개가 있어 몸통과 팔의 움직임을 측정값으로 계산했습니다(몸통은 골반 기준 {-lum[1]:.0f}~{-lum[0]:.0f}° 앞 굽힘, 옆 굽힘 {LR["lumbar_bending"][0]:.0f}~{LR["lumbar_bending"][1]:.0f}°, 회전 {LR["lumbar_rotation"][0]:.0f}~{LR["lumbar_rotation"][1]:.0f}°). 허리·배 근육 색은 측정값이 아니라 정적 최적화(SO) 추정값입니다(이 데이터셋에 체간 EMG 없음). 가장 큰 복근은 {GKO2[ab[1]]} {"오른쪽" if ab[2]=="r" else "왼쪽"} {ab[0]:.2f}.'},
        'arm':{'desc':f'팔은 어깨·팔꿈치·손목 마커로 측정한 움직임 그대로입니다(오른팔 앞뒤 {afr[0]:.0f}~{afr[1]:.0f}°, 왼팔 {afl[0]:.0f}~{afl[1]:.0f}°, 팔꿈치 {min(elr[0],ell[0]):.0f}~{max(elr[1],ell[1]):.0f}°; 손목은 마커가 없어 고정). 팔 근육의 색은 없습니다.'}}
    SG=EV['stairs']
    M['meta']={'title':'계단 내려가기 3D 뷰어 II','doc_title':'계단 내려가기 3D 뷰어 II · Rajagopal 2016 + EMG · 몸통·팔 측정','subline_prefix':f'두 단 계단 내려가기 (단 높이 {SG["riser_m"]*100:.0f} cm) · 한 주기 {C["source"]["cycle"]["duration_s"]:.2f} s','stride_m':SIMU['cycle_advance_m'],'stride_label':f'한 주기 전진 {SIMU["cycle_advance_m"]:.2f} m · 내려감 {SIMU["cycle_descent_m"]*100:.0f} cm',
      'cycle_title':'계단 내려가기 한 주기 (오른발 기준)','card_url':STAIRS2_CARD,'card_label':'계단 II 카드로','self_url':STAIRS2_VIEWER,'stance_frac':round(st/100,3),
      'phases':[{'abbr':p['abbr'],'ko':p['ko'],'start':p['start'],'end':p['end']} for p in ph],'phd':PHD,'km':KM,'groups':GR,
      'stairs':{'riser_m':SG['riser_m'],'tread_m':SG['tread_m'],'n_steps':SG['n_steps'],'levels_y':SG['levels_y'],'nosing_x':SG['nosing_x'],'platform_x':SG['platform_x'],'width_z':SG['width_z']},
      'foot_data':'자료: Lencioni 등 2019 공개 데이터셋(Sci Data, figshare, CC BY 4.0) 피험자 Subject22의 두 단 계단 내려가기 1걸음 + Rajagopal 2016 모델 · 다리 근육 색은 CMC(같은 시행 EMG 8채널로 타이밍 대조) · 몸통·팔 움직임은 마커 측정값, 허리·배 근육 색은 정적 최적화 추정(측정 아님) · 왼발 반력은 질량중심 가속도로 재구성 · 근육 모양 BodyParts3D © DBCLS (CC BY-SA 2.1 JP)'}
elif trial=='stairsup2':
    ph=C['phases']; st=C['source']['cycle']['stance_pct']; EV=json.load(open(HOME/'stairs_lencioni/stairsup2_events.json')); SIMU=C['simulation']; SK=json.load(open(HOME/'stairs_lencioni/scale_ik_summary_stairsup2.json'))
    A=C['angles']; G=C['grf_BW']['vertical']; Mo=C['moments_Nm_per_kg']; EC=C['emg']['channels']; TC=C['stairs']['toe_clearance_cm']; LB=TC['landing_step']
    def epk(ch): v=EC[ch]['cycle_emg']; return int(max((x if x is not None else -1,i) for i,x in enumerate(v))[1])
    toP=round(st); gv=[x if x is not None else -1 for x in G]; g1i=int(np.argmax(gv[:toP//2+1])); g1=gv[g1i]; g2i=toP//2+int(np.argmax(gv[toP//2:toP+1])); g2=gv[g2i]; gmax=max(gv); gi=gv.index(gmax)
    kem=max(x for x in Mo['knee_extension_moment'] if x is not None); kei=Mo['knee_extension_moment'].index(kem)
    pfm=min(x for x in Mo['ankle_dorsiflexion_moment'] if x is not None); pfi=Mo['ankle_dorsiflexion_moment'].index(pfm)
    hem=min(x for x in Mo['hip_flexion_moment'] if x is not None); hei=Mo['hip_flexion_moment'].index(hem)      # largest hip extension moment
    kf=[x if x is not None else -1 for x in A['knee_flexion']]; kfmax=max(kf[toP:]); kfi=toP+kf[toP:].index(kfmax); hf=[x if x is not None else -1 for x in A['hip_flexion']]; hfmax=max(hf); hfi=hf.index(hfmax)
    kmin_st=min(x for x in kf[:toP+1] if x>=0)
    pb={p['abbr']:(p['start'],p['end']) for p in ph}; lhs=round((C['source']['cycle']['contralateral_HS'][0]-C['source']['cycle']['HS'])/C['source']['cycle']['duration_s']*100); lto=pb['WA'][1]
    rise=SIMU.get('cycle_rise_m') or EV['pelvis_rise_m']
    LR=SK['angle_ranges_deg']; lum=LR['lumbar_extension']; afr=LR['arm_flex_r']; afl=LR['arm_flex_l']; elr=LR['elbow_flex_r']; ell=LR['elbow_flex_l']
    TR=S['trunk']; er_r=TR['erector_lt']['r']; er_l=TR['erector_lt']['l']; ab=max(((TR[g][sd]['peak'],g,sd) for g in ('rect_abd','int_obl','ext_obl','trans_abd') for sd in ('r','l')))
    GKO2={'erector_lt':'최장근','rect_abd':'복직근','int_obl':'내복사근','ext_obl':'외복사근','trans_abd':'복횡근'}
    PHD={'WA':f'발이 첫 단(반력판)에 놓이고 체중이 이 다리로 넘어옵니다. 무릎 {A["knee_flexion"][0]:.0f}°, 엉덩이 {A["hip_flexion"][0]:.0f}°로 굽힌 채 받기 때문에 내려갈 때 같은 쿵 하는 충격은 없고, 반대 발이 바닥에서 밀어 주는 동안 체중이 천천히 들어옵니다. 반대 발이 바닥에서 떠날 때까지({lto}%)입니다.',
         'PU':f'계단 오르기의 핵심 구간입니다. 허벅지 앞 근육과 엉덩이 뒤 근육이 짧아지면서(구심성) 굽힌 무릎과 엉덩이를 펴 몸을 들어 올립니다 — 이 한 걸음에 몸은 바닥 높이에서 두 단({rise*100:.0f} cm) 위까지 올라갑니다. 무릎에 걸리는 힘이 한 주기에서 가장 크고({kem:.2f} N·m/kg, {kei}%), 골반이 가장 빠르게 올라갑니다. 무릎이 거의 다 펴지면({pb["PU"][1]}%) 끝납니다.',
         'FCN':f'한 다리로 서서 몸을 앞·위로 옮깁니다. 반대 다리는 공중에서 바닥에서 윗단까지 두 단을 올라가고, 종아리 근육이 발목을 펴 마지막으로 밀어 줍니다(발목 모멘트 최대 {-pfm:.2f} N·m/kg, {pfi}%). 엉덩이 옆 근육이 골반이 처지지 않게 잡습니다. 반대 발이 윗단에 닿은 뒤({lhs}%) 이 발이 떠납니다({toP}%).',
         'FCL':f'발이 떠난 뒤 무릎을 {kfmax:.0f}°까지 접고 엉덩이를 굽혀 다리를 들어 올립니다. 정강이 앞 근육이 발끝을 들어 윗단 모서리를 넘깁니다 — 발끝과 모서리 사이는 약 {TC["landing_cm"]:.0f} cm입니다. 계단에서 발끝이 걸리는 사고가 나는 구간입니다.',
         'FP':f'다리가 윗단 위로 나가면 무릎을 굽힌 채({A["knee_flexion"][92]:.0f}°) 발을 단 위에 내려놓습니다. 허벅지 뒤 근육이 앞으로 나간 다리를 멈추고, 정강이 앞 근육은 닿을 때까지 발끝을 든 채로 둡니다.'}
    KM=[{'id':'land','pct':3,'ko':'발 디디기','group':'shock','view':'side','desc':f'발이 첫 단(반력판)에 놓입니다. 무릎 {A["knee_flexion"][0]:.0f}°, 엉덩이 {A["hip_flexion"][0]:.0f}° 굽힘, 발목 {A["ankle_dorsiflexion"][0]:.0f}°(발 전체로 디딤). 반대 발은 아직 바닥에 있어 체중의 대부분을 받치고 있습니다.'},
        {'id':'accept','pct':lto,'ko':'체중 받기','group':'shock','view':'side','desc':f'반대 발이 바닥에서 떠나({lto}%) 체중이 모두 이 다리로 넘어옵니다. 내려갈 때 같은 충격 없이 들어오고, 허벅지 앞 근육과 엉덩이 뒤 근육이 굽힌 무릎·엉덩이를 붙잡습니다(측정 EMG 내측광근 최대 {epk("VM")}%, 대둔근 {epk("GMAX")}%).'},
        {'id':'pullup','pct':kei,'ko':'몸 끌어올리기','group':'kneeext','view':'side','desc':f'무릎 신전 모멘트가 한 주기 최대 {kem:.2f} N·m/kg({kei}%) — 허벅지 앞 근육(광근)이 짧아지면서 무릎을 {A["knee_flexion"][pb["PU"][0]]:.0f}°에서 {kmin_st:.0f}°로 펴고, 엉덩이 뒤 근육이 엉덩이를 펴 몸을 두 단({rise*100:.0f} cm) 위로 끌어올립니다. 측정 EMG 내측광근 최대 {epk("VM")}%, 대퇴직근 {epk("RF")}%. 무릎 앞 통증·사두근 약화에서 오르기가 힘든 이유가 이 구간입니다.'},
        {'id':'balance','pct':round((pb["FCN"][0]+pb["FCN"][1])/2),'ko':'한 다리로 서서 옮기기','group':'hipabd','view':'front','desc':'반대 다리가 공중에서 바닥부터 윗단까지 올라가는 동안 한 다리로 섭니다. 골반이 옆으로 처지지 않게 중둔근과 대퇴근막장근이 잡아 줍니다(이 데이터셋에는 중둔근 EMG가 없어 모델 추정만). 이 시행에서는 몸통도 측정값으로 움직여, 골반 위에서 몸통이 어떻게 균형을 잡는지 볼 수 있습니다.'},
        {'id':'push','pct':pfi,'ko':'발끝으로 밀기','group':'pf','view':'side','desc':f'발목 저측굴곡 모멘트가 최대 {-pfm:.2f} N·m/kg({pfi}%) — 종아리 근육(비복근·가자미근)이 발목을 펴 몸을 앞·위로 밀어 올립니다(측정 EMG 가자미근 최대 {epk("SOL")}%, 내측 비복근 {epk("GASMED")}%, 장비골근 {epk("PL")}%). 반대 발이 윗단에 닿은 뒤({lhs}%) 이 발이 떠납니다({toP}%).'},
        {'id':'clear','pct':round((toP+pb["FCL"][1])/2),'ko':'발 들어 넘기기','group':'swing','view':'side','desc':f'발끝이 떠난 뒤 무릎을 {kfmax:.0f}°까지 접고({kfi}%) 엉덩이를 {hfmax:.0f}°까지 굽혀({hfi}%) 다리를 윗단 위로 들어 올립니다. 정강이 앞 근육이 발끝을 들어 윗단 모서리를 약 {TC["landing_cm"]:.0f} cm 차이로 넘깁니다(측정 EMG 전경골근 최대 {epk("TA")}%).'},
        {'id':'place','pct':92,'ko':'발 놓기','group':'kneeflex','view':'side','desc':f'무릎을 {A["knee_flexion"][92]:.0f}° 굽힌 채 발을 윗단 위에 내려놓습니다. 허벅지 뒤 근육이 앞으로 나간 다리를 멈추고(측정 EMG 대퇴이두근 최대 {epk("BF")}%), 정강이 앞 근육은 닿을 때까지 발끝을 들어 둡니다.'},
        {'id':'trunk','pct':int(er_r['peak_pct']),'ko':'몸통 세우기','group':'trunk','view':'back','desc':f'이 시행은 머리·목·어깨·팔 마커가 있어 몸통과 팔이 측정값대로 움직입니다. 몸통은 골반 기준 {-lum[1]:.0f}~{-lum[0]:.0f}° 앞으로 굽힌 채 올라가고, 허리 근육(최장근) 추정 활성도는 오른쪽 {er_r["peak"]:.2f}({er_r["peak_pct"]}%) · 왼쪽 {er_l["peak"]:.2f}({er_l["peak_pct"]}%)에 최대입니다. 허리·배 근육 색은 측정이 아니라 정적 최적화 추정값입니다.'}]
    GR={'hipext':{'desc':f'계단 오르기의 주역 중 하나입니다. 발이 닿은 뒤 굽힌 엉덩이를 펴 몸을 위로 끌어올립니다(구심성, 고관절 신전 모멘트 최대 {-hem:.2f} N·m/kg, {hei}%). 측정 대둔근 EMG는 {epk("GMAX")}%에 최대였습니다.'},
        'hipflex':{'desc':'발을 뗀 뒤 다리를 접어 윗단으로 들어 올리는 엉덩이 앞쪽 근육입니다.'},
        'hipabd':{'desc':'한 다리로 서서 반대 다리를 윗단으로 보낼 때 골반이 옆으로 처지지 않게 잡아 주는 근육(중둔근·대퇴근막장근)입니다. 계단에서 비틀거림을 막는 핵심입니다(이 데이터셋에는 중둔근 EMG가 없어 모델 추정만).'},
        'hipadd':{'desc':'다리를 몸 가운데로 모아 발을 다음 단의 가운데에 놓도록 돕는 안쪽 허벅지 근육입니다.'},
        'kneeext':{'desc':f'계단 오르기의 주역입니다. 체중을 받고 몸을 끌어올릴 때 짧아지면서 무릎을 펴 몸을 들어 올립니다(구심성). 무릎 신전 모멘트 최대 {kem:.2f} N·m/kg({kei}%)는 걷기(0.74)의 약 {kem/0.74:.1f}배입니다. 색은 CMC 추정값이며 측정 EMG(내측광근·대퇴직근)와의 일치도는 카드에 있습니다.'},
        'kneeflex':{'desc':f'발을 놓기 전 앞으로 나간 다리를 멈추고, 접지 뒤에는 엉덩이 펴기를 도와 몸을 끌어올리는 허벅지 뒤 근육입니다(측정 대퇴이두근 EMG 최대 {epk("BF")}%).'},
        'pf':{'desc':f'입각기 후반에 발목을 펴 몸을 앞·위로 밀어 올리는 종아리 근육입니다(발목 모멘트 최대 {-pfm:.2f} N·m/kg, {pfi}%; 측정 EMG 가자미근 {epk("SOL")}%, 내측 비복근 {epk("GASMED")}%, 장비골근 {epk("PL")}%에 최대). 발을 놓기 전에도 미리 켜져 디딜 준비를 합니다.'},
        'df':{'desc':f'발을 뗀 뒤 발끝을 들어 단 모서리에 걸리지 않게 하고, 발을 놓을 때까지 발끝을 든 채로 두는 정강이 앞 근육입니다(측정 전경골근 EMG 최대 {epk("TA")}%).'},
        'shock':{'desc':f'발이 첫 단에 놓이고 체중이 넘어올 때 굽힌 무릎·엉덩이를 붙잡는 근육들입니다. 반대 발이 바닥에서 밀어 주므로 내려갈 때보다 충격은 작습니다.'},
        'swing':{'desc':'발을 뗀 뒤 다리를 접어 윗단으로 들어 올리고 발끝을 들어 단 모서리를 넘는 근육들입니다.'},
        'trunk':{'ko':'몸통 (허리·배) — 움직임은 측정 · 근활성은 모델 추정(SO)','desc':f'이 시행은 뺨·C7·등·어깨·팔꿈치·손목 마커 11개가 있어 몸통과 팔의 움직임을 측정값으로 계산했습니다(몸통은 골반 기준 {-lum[1]:.0f}~{-lum[0]:.0f}° 앞 굽힘, 옆 굽힘 {LR["lumbar_bending"][0]:.0f}~{LR["lumbar_bending"][1]:.0f}°, 회전 {LR["lumbar_rotation"][0]:.0f}~{LR["lumbar_rotation"][1]:.0f}°). 허리·배 근육 색은 측정값이 아니라 정적 최적화(SO) 추정값입니다(이 데이터셋에 체간 EMG 없음). 가장 큰 복근 추정은 {GKO2[ab[1]]}({"오른쪽" if ab[2]=="r" else "왼쪽"}) {ab[0]:.2f}입니다.'},
        'arm':{'desc':f'팔은 어깨·팔꿈치·손목 마커로 측정한 움직임 그대로입니다(오른팔 앞뒤 {afr[0]:.0f}~{afr[1]:.0f}°, 왼팔 {afl[0]:.0f}~{afl[1]:.0f}°, 팔꿈치 {min(elr[0],ell[0]):.0f}~{max(elr[1],ell[1]):.0f}°; 손목은 마커가 없어 고정). 팔 근육의 색은 없습니다.'}}
    SG=EV['stairs']
    M['meta']={'title':'계단 오르기 3D 뷰어 II','doc_title':'계단 오르기 3D 뷰어 II · Rajagopal 2016 + EMG · 몸통·팔 측정','subline_prefix':f'두 단 계단 오르기 (단 높이 {SG["riser_m"]*100:.0f} cm) · 한 주기 {C["source"]["cycle"]["duration_s"]:.2f} s','stride_m':SIMU['cycle_advance_m'],'stride_label':f'한 주기 전진 {SIMU["cycle_advance_m"]:.2f} m · 올라감 {rise*100:.0f} cm (바닥 → 윗단)',
      'cycle_title':'계단 오르기 한 주기 (오른발 기준)','card_url':STAIRSUP2_CARD,'card_label':'계단 오르기 II 카드로','self_url':STAIRSUP2_VIEWER,'stance_frac':round(st/100,3),
      'phases':[{'abbr':p['abbr'],'ko':p['ko'],'start':p['start'],'end':p['end']} for p in ph],'phd':PHD,'km':KM,'groups':GR,
      'stairs':{'riser_m':SG['riser_m'],'tread_m':SG['tread_m'],'n_steps':SG['n_steps'],'levels_y':SG['levels_y'],'nosing_x':SG['nosing_x'],'platform_x':SG['platform_x'],'width_z':SG['width_z'],'dir':-1},
      'foot_data':f'자료: Lencioni 등 2019 공개 데이터셋(Sci Data, figshare, CC BY 4.0) 피험자 Subject22의 두 단 계단 오르기 1걸음(계단 내려가기 II와 같은 사람·같은 계단) + Rajagopal 2016 모델 · 다리 근육 색은 CMC(같은 시행 EMG 8채널로 타이밍 대조, r 평균 {C["emg"]["summary"]["r_mean"]:.2f}) · 몸통·팔 움직임은 마커 측정값, 허리·배 근육 색은 정적 최적화 추정(측정 아님) · 왼발 반력은 질량중심 가속도로 재구성(왼발이 바닥을 미는 0~20% 구간의 왼다리 근육 색은 그 탓에 과대·포화될 수 있어 참고만) · 근육 모양 BodyParts3D © DBCLS (CC BY-SA 2.1 JP)'}
else:
    ph=C['phases']; st=C['source']['cycle']['stance_pct']
    PHD={'IC':'발이 땅에 닿습니다. 달리기에서는 발 전체나 발 중간이 먼저 닿는 사람이 많고, 체중의 두 배가 넘는 힘을 순간적으로 받습니다.',
         'Abs':'체중을 받아 냅니다. 무릎과 발목이 굽혀지며 충격을 흡수하고, 허벅지 앞·종아리·엉덩이 근육이 버팁니다. 땅을 딛는 시간은 한 주기의 3분의 1 정도입니다.',
         'Prop':'몸을 앞으로 밀어 날립니다. 종아리와 엉덩이 근육이 가장 세게 일하며 발끝이 땅에서 떠납니다.',
         'F1':'두 발이 모두 공중에 있습니다(첫 공중기). 이 다리는 뒤로 뻗어 있고, 이제 앞으로 접어 당기기 시작합니다.',
         'MSw':'반대 발이 땅을 딛는 동안 이 다리는 공중에서 앞으로 나갑니다. 무릎이 가장 많이 굽혀지고 엉덩이 앞 근육이 다리를 당깁니다.',
         'F2':'다시 두 발이 공중에 있습니다(둘째 공중기). 앞으로 뻗은 다리를 햄스트링이 붙잡아 속도를 줄이고, 발이 땅에 닿을 준비를 합니다.'}
    KM=[{'id':'land','pct':3,'ko':'발 닿기','group':'shock','view':'side','desc':'발이 땅에 닿고 체중의 약 2.7배(이 피험자)가 다리로 들어옵니다. 허벅지 앞 근육과 엉덩이 근육이 무릎과 몸을 붙잡고, 정강이 앞 근육이 발을 잡습니다.'},
        {'id':'absorb','pct':12,'ko':'충격 흡수','group':'kneeext','view':'side','desc':'무릎이 굽혀지며 충격을 받아 냅니다. 허벅지 앞 근육(대퇴사두근)이 늘어나면서 버티는 순간으로, 지면반력이 가장 큰 지점(16%) 직전입니다.'},
        {'id':'push','pct':24,'ko':'발끝으로 밀어 날기','group':'pf','view':'side','desc':'종아리 근육이 가장 세게 일하며 몸을 앞·위로 밀어냅니다. 이 피험자의 발목 저측굴곡 모멘트는 주기 21%에서 최대였습니다.'},
        {'id':'float','pct':43,'ko':'공중기','group':'swing','view':'side','desc':'두 발이 모두 땅에서 떨어진 순간입니다. 뒤로 뻗은 다리를 엉덩이 앞 근육이 앞으로 당기기 시작합니다.'},
        {'id':'swing','pct':69,'ko':'다리 접어 당기기','group':'hipflex','view':'side','desc':'무릎이 가장 많이 굽혀지고(112°) 엉덩이 앞 근육(장요근)이 다리를 앞으로 당깁니다. 다리를 접으면 더 빨리 돌릴 수 있습니다.'},
        {'id':'brake','pct':90,'ko':'착지 준비','group':'kneeflex','view':'side','desc':'앞으로 뻗은 다리의 속도를 허벅지 뒤 근육(햄스트링)이 브레이크처럼 줄입니다. 이 피험자의 햄스트링 근전도가 최대인 지점입니다. (시뮬레이션 CMC는 이 근육의 타이밍을 근전도와 다르게 배분하므로, 색보다 EMG 모드를 참고.)'},
        {'id':'trunk','pct':15,'ko':'몸통 세우기','group':'trunk','view':'back','desc':'발이 닿은 직후 허리와 배 근육이 함께 켜져 몸통이 꺾이거나 돌아가지 않게 잡습니다. 모델 추정에서는 양쪽 발 접지 뒤(15%와 62%)에 봉우리가 있고 걷기보다 3~5배 큽니다. 색은 측정값이 아닌 모델 추정입니다.'}]
    GR={'hipext':{'desc':'발이 닿은 뒤 몸을 앞으로 밀고, 상체가 앞으로 꺾이지 않게 엉덩이를 펴는 근육입니다. 달리기에서는 걷기보다 훨씬 세게 일합니다.'},
        'hipflex':{'desc':'공중에서 다리를 접어 앞으로 빠르게 당기는 엉덩이 앞쪽 근육입니다.'},
        'hipabd':{'desc':'한 다리로 땅을 딛는 짧은 순간 골반이 반대쪽으로 처지지 않게 옆에서 잡아 주는 근육입니다.'},
        'kneeext':{'desc':'발이 닿을 때 무릎이 꺾이지 않게 늘어나면서 버티고(충격 흡수), 밀어낼 때 무릎을 펴는 허벅지 앞 근육입니다.'},
        'kneeflex':{'desc':'앞으로 뻗는 다리의 속도를 줄여 착지를 준비하고, 땅을 밀 때 엉덩이 펴기를 돕는 허벅지 뒤 근육입니다. 달리기 부상이 잦은 근육입니다.'},
        'pf':{'desc':'발뒤꿈치를 들고 몸을 앞·위로 밀어내는 종아리 근육입니다. 달리기 추진력의 대부분이 여기서 나옵니다.'},
        'df':{'desc':'발끝이 바닥에 걸리지 않게 들어 올리고, 발이 닿을 때 발을 잡아 주는 정강이 앞 근육입니다.'},
        'shock':{'desc':'발이 닿을 때 체중의 2~3배를 받아 내는 근육들입니다. 허벅지 앞 근육은 무릎을, 엉덩이 근육은 상체를, 정강이 앞 근육은 발을 붙잡습니다.'},
        'swing':{'desc':'발이 땅에서 떠난 뒤 다리를 접어 앞으로 당기고 발끝을 들어 다음 착지를 준비하는 근육들입니다.'},
        'trunk':{'ko':'몸통 세우기 (척추기립근·복근) — 모델 추정(SO)','desc':'달리는 동안 몸통이 앞뒤·옆으로 꺾이거나 돌아가지 않게 잡아 주는 허리·배 근육입니다. 이 뷰어의 몸통 근육 색은 측정값이 아니라 정적 최적화(SO)로 추정한 값입니다.'},
        'arm':{'desc':'달리는 리듬에 맞춰 팔을 흔들어 다리의 회전을 상쇄하는 근육입니다. 이 뷰어에는 측정 자료가 없어 모양만 뼈를 따라 움직입니다.'}}
    M['meta']={'title':'달리기 3D 뷰어','doc_title':'달리기 3D 뷰어 · Rajagopal 2016 + EMG','subline_prefix':'트레드밀 달리기 약 3.8 m/s','stride_m':2.61,'speed_m_s':3.82,
      'cycle_title':'달리기 한 주기 (오른발 기준)','card_url':RUN_CARD,'card_label':'달리기 카드로','self_url':RUN_VIEWER,'stance_frac':round(st/100,3),
      'phases':[{'abbr':p['abbr'],'ko':p['ko'],'start':p['start'],'end':p['end']} for p in ph],'phd':PHD,'km':KM,'groups':GR,
      'foot_data':'자료: Rajagopal 2016 모델 + 피험자 1명의 측정 달리기(트레드밀 약 3.8 m/s) · 다리 근육 색은 CMC(같은 시행 EMG 11채널로 타이밍 검증 — 보행보다 일치도 낮음), 허리·배 근육 색은 정적 최적화 추정(측정 아님) · 근육 모양 BodyParts3D © DBCLS (CC BY-SA 2.1 JP)'}
json.dump(M,open(mp,'w'),ensure_ascii=False,separators=(',',':'))
print(trial,'motion.json',mp.stat().st_size,'bytes; skin_act',len(M.get('skin_act',{})),'activation_so',len(M['activation_so']),'frames',len(mt),'meta keys',list(M['meta'].keys()))
write_viewer_html()
