# -*- coding: utf-8 -*-
"""Text, camera and close-up settings of the ankle-sprain viewer; written into the four viewer_ankle/motion*.json, and viewer_ankle/index.html from the shared template.
The meshes are those of viewer_run (same model) and are copied, not kept in git.   usage: python3 ankle/viewer_meta_ankle.py   (after make_motion.py, make_motion_cut.py, make_motion_sprain.py, make_emg.py and make_ligaments.py)"""
import json,pathlib,re,shutil,math
H=pathlib.Path(__file__).resolve().parent.parent; O=H/'viewer_ankle'; SITE='https://kkh4325.github.io/motion-anatomy-archive/'
for f in ('scene.json','muscles_mesh.json','muscles_skin.json','collision.json','three.min.js'): shutil.copy(H/'viewer_run'/f,O/f)
PAPER='발목 각도와 바닥 힘은 Kristianslund 등 2011(doi 10.1016/j.jbiomech.2011.07.014)의 그림에서 읽은 값(핸드볼 선수가 실험실에서 옆으로 방향을 바꾸다 우연히 접질린 1회%s)'
CUT='방향을 바꾸는 몸은 Nitschke 등 2022 공개 자료(doi 10.5281/zenodo.6949012, CC BY 4.0)의 참가자 한 명이 오른발을 딛고 왼쪽으로 꺾은 1회(디딤 335 ms를 290 ms로 빠르게 재생)'
RUN='몸은 OpenSim 공개 예제의 달리는 사람(다른 사람, 앞으로 곧게 달림)'; SHAPE=' · 근육과 뼈 모양 BodyParts3D © DBCLS (CC BY-SA 2.1 JP) · 인대는 부착 자리에 맞춰 그린 것'; LIG=' · 인대 색은 이 그림에서 늘어난 정도이며 계산한 힘이 아님'
ASM=' · 몸이 가라앉고 팔을 벌리고 반대 발로 받치는 모습은 가정'
pct=lambda ms:ms/4.0
PH=[dict(abbr='IC',ko='발 닿기',start=0,end=pct(50)),dict(abbr='BK',ko='잠깐 돌아옴',start=pct(50),end=pct(90)),dict(abbr='RL',ko='꺾여 들어감',start=pct(90),end=pct(190)),dict(abbr='RT',ko='되돌아옴',start=pct(190),end=pct(240)),dict(abbr='OFF',ko='발을 뗌 (가정)',start=pct(240),end=100)]
G={'shock':dict(ko='무릎·엉덩이로 버티기',short='무릎·엉덩이로 버티기'),
   'pf':dict(ko='발을 바깥으로 젖히기 (비골근)',short='비골근',leg=['perlong','perbrev'],skin=[],desc='종아리 바깥쪽의 장비골근과 단비골근입니다. 발이 안쪽으로 꺾일 때 반대로 당겨 버티는 근육입니다.')}
E1='이때 장비골근과 전경골근은 오히려 약해져 40~44 ms에 가장 낮았습니다(실제로 접질린 다른 선수의 근전도).'; E2='두 근육은 108 ms쯤 한 번 더 세게 켜지지만, 그 뒤 장비골근은 다시 약해집니다(다른 선수의 근전도).'
C=dict(sprain=dict(ko='삐끗한 디딤',phd={
  'IC':'발이 닿습니다. 50 ms 안에 발바닥이 안쪽을 보며 15°쯤 꺾입니다. 문제없던 디딤에서는 5° 안팎이었습니다. '+E1,'BK':'꺾임이 6°까지 잠깐 줄어듭니다. 실제로 접질린 다른 선수는 이 무렵(62~74 ms)에야 전경골근과 장비골근이 세게 켜졌습니다.',
  'RL':'발이 다시 꺾여 들어갑니다. 꺾는 힘은 138 ms에, 꺾임은 176~190 ms에 가장 큽니다. 발목은 안쪽으로도 50° 넘게 돌아갑니다. '+E2,'RT':'꺾임이 줄고 바닥을 누르는 힘도 줄어듭니다.','OFF':'240 ms 뒤에는 바닥 힘이 거의 없습니다. 이 뒤의 자세는 측정이 아니라, 다친 발을 떼고 반대 발로 받친다고 가정해 그렸습니다.'},
 km=[dict(id='touch',ms=2,ko='발 닿기',group='',view='back',desc='삐끗하기 직전입니다. 이때까지는 문제없던 디딤과 거의 같습니다.'),
     dict(id='first',ms=45,ko='첫 번째 꺾임',group='',view='closeback',desc='발이 닿고 0.05초도 안 되어 15°까지 꺾입니다. 버텨 줄 장비골근은 이때 활동이 가장 낮습니다(실제로 접질린 다른 선수의 근전도).'),
     dict(id='burst',ms=75,ko='근육이 켜짐',group='',view='iso',desc='장비골근이 74 ms에 세게 켜집니다. 발이 닿은 뒤 약 0.07초로, 첫 번째 꺾임이 이미 지나간 뒤입니다.'),
     dict(id='load',ms=138,ko='꺾는 힘 최대',group='',view='closeback',desc='발목을 안쪽으로 꺾는 힘이 가장 큰 때입니다(약 79 N·m).'),
     dict(id='peak',ms=180,ko='가장 많이 꺾임',group='',view='closelat',desc='33°까지 꺾이고 50°쯤 안쪽으로 돌아간 때입니다. 바깥쪽 인대 가운데 앞쪽의 전거비인대가 이 그림에서 가장 많이 늘어납니다.'),
     dict(id='catch',ms=345,ko='반대 발로 받치기',group='',view='iso',desc='다친 발을 떼고 왼발로 받치는 모습입니다. 이 부분은 측정이 아니라 가정입니다.')]),
 ok=dict(ko='문제없는 디딤',phd={
  'IC':'발이 닿습니다. 안쪽 꺾임은 5° 안팎에 그칩니다.','BK':'발바닥이 바닥에 붙고 꺾임이 0° 가까이로 돌아옵니다.','RL':'체중이 가장 크게 실리지만 발목은 옆으로 꺾이지 않습니다(−3° 안팎).','RT':'뒤꿈치를 들고 바닥을 밀어냅니다.','OFF':'발을 떼고 다음 걸음으로 넘어갑니다.'},
 km=[dict(id='touch',ms=2,ko='발 닿기',group='',view='back',desc='발이 바닥에 닿습니다.'),dict(id='first',ms=45,ko='처음 50 ms',group='',view='closeback',desc='같은 시간에 문제없는 디딤은 5° 안팎만 꺾였다가 돌아옵니다.'),
     dict(id='load',ms=138,ko='체중이 실림',group='',view='closeback',desc='체중이 실려 있어도 발바닥이 바닥에 평평하게 붙어 있습니다.'),dict(id='peak',ms=180,ko='밀어내기',group='',view='closelat',desc='뒤꿈치가 들리며 앞으로 나갑니다. 바깥쪽 인대는 거의 늘어나지 않습니다.'),
     dict(id='catch',ms=345,ko='다음 걸음',group='',view='iso',desc='반대 발이 다음 걸음을 딛습니다.')]))
PHC=[dict(abbr='P1',ko='첫 번째 꺾임',start=0,end=pct(60)),dict(abbr='P2',ko='잠깐 돌아옴',start=pct(60),end=pct(105)),dict(abbr='P3',ko='다시 꺾임',start=pct(105),end=pct(160)),dict(abbr='RT',ko='반대 발로 받침',start=pct(160),end=pct(300)),dict(abbr='UP',ko='일어섬 (가정)',start=pct(300),end=pct(700))]
C['cut']=dict(ko='급히 돌다 삐끗',phd={
  'P1':'달려오던 몸을 멈추고 왼쪽으로 돌려고 오른발을 뻗어 딛습니다. 뒤꿈치가 닿자마자 발이 바깥쪽 가장자리로 넘어가며 0.06초 안에 44°까지 꺾입니다. 이 선수는 평소에도 이때 23~40°쯤 꺾였으니, 평소 범위를 막 넘긴 정도입니다. 장비골근과 전경골근은 이때(40~44 ms) 오히려 활동이 떨어집니다.',
  'P2':'꺾임이 37°까지 조금 줄어듭니다. 전경골근(62 ms)과 장비골근(74 ms)이 이제야 세게 켜집니다.',
  'P3':'앞발만 바닥에 걸린 채 발이 안쪽으로 더 돌아갑니다. 꺾임은 다시 42°(평소 18~34°), 안쪽 돌아감은 24°(평소 10° 이하)까지 늘고, 꺾는 힘도 171 N·m로 가장 큽니다. 저자들은 이때 다쳤을 것으로 봅니다. 무릎은 평소보다 덜 굽혀져 있습니다.',
  'RT':'왼발이 바닥에 닿아 체중을 나눠 받고, 발목 꺾임이 빠르게 풀립니다. 왼다리와 팔의 모양은 가정입니다.','UP':'여기부터는 측정이 없습니다. 왼발로 일어서며 다친 발을 바닥에서 떼는 모습으로 그렸습니다.'},
 km=[dict(id='touch',ms=2,ko='발 닿기',group='',view='iso',desc='몸을 급히 멈추려고 오른발을 멀리 뻗어 뒤꿈치부터 딛습니다. 무릎은 거의 펴져 있습니다.'),
     dict(id='first',ms=55,ko='첫 번째 꺾임',group='',view='closeback',desc='0.055초 만에 44°까지 꺾였습니다. 뒤꿈치가 들리고 바깥쪽 가장자리로 서 있습니다. 버텨 줄 근육은 아직 세게 켜지기 전입니다.'),
     dict(id='burst',ms=75,ko='근육이 켜짐',group='',view='iso',desc='장비골근이 74 ms에 세게 켜집니다. 첫 번째 꺾임은 이미 끝난 뒤입니다.'),
     dict(id='peak',ms=150,ko='두 번째 꺾임',group='',view='closelat',desc='앞발이 바닥에 걸린 채 발목이 다시 꺾이고 안쪽으로 24° 돌아갔습니다. 꺾는 힘이 171 N·m로 가장 큰 때이며, 저자들이 다쳤을 것으로 보는 구간(105~160 ms)입니다.'),
     dict(id='catch',ms=180,ko='반대 발로 받치기',group='',view='front',desc='왼발이 닿습니다. 논문에서도 175 ms쯤 반대 발이 바닥에 닿았다고 적었습니다.'),
     dict(id='up',ms=640,ko='다친 발 떼기',group='',view='iso',desc='다친 발에 체중을 싣지 않고 왼발로 섭니다. 이 부분은 측정이 아니라 가정입니다.')])
C['cutok']=dict(ko='방향 바꾸기, 문제없음',phd={'IC':'오른발을 딛고 왼쪽으로 꺾기 시작합니다. 안쪽 꺾임은 거의 없습니다(1° 안팎).','BK':'발바닥이 바닥에 붙고 무릎을 굽히며 달려온 속도를 줄입니다.','RL':'가장 낮은 자세에서 바닥을 옆으로 밀기 시작합니다. 발목은 옆으로 꺾이지 않습니다(−4° 안팎).','RT':'다리를 펴며 왼쪽으로 몸을 밀어냅니다.','OFF':'290 ms쯤 오른발이 떨어지고 왼발로 새 방향의 첫 걸음을 딛습니다.'},
 km=[dict(id='touch',ms=2,ko='발 닿기',group='',view='back',desc='왼쪽으로 꺾으려고 오른발을 딛습니다. 몸은 이미 왼쪽으로 기울어 있습니다.'),dict(id='first',ms=45,ko='처음 50 ms',group='',view='closeback',desc='같은 시간에 이 디딤은 거의 꺾이지 않습니다.'),dict(id='load',ms=138,ko='옆으로 밀기',group='',view='closeback',desc='체중의 2.5배가 실려도 발바닥이 바닥에 붙어 있습니다.'),dict(id='peak',ms=180,ko='밀어내기',group='',view='closelat',desc='뒤꿈치가 들리며 왼쪽으로 나갑니다. 바깥쪽 인대는 이 그림에서 10% 안팎만 늘어납니다.'),dict(id='catch',ms=380,ko='새 방향 첫 걸음',group='',view='iso',desc='왼발이 새 방향의 첫 걸음을 딛습니다.')])
C['sprain']['ko']='달리다 삐끗'; C['ok']['ko']='달리기, 문제없음'
GEH='근전도는 Gehring 등 2013(doi 10.1016/j.jbiomech.2012.09.016)의 그림에서 읽은 값(축구 선수가 180° 돌다 우연히 접질린 1회, 위 두 사람과 다른 사람)'
CEM='근전도는 방향 바꾸기를 잰 세 연구의 평균 모양: Scherpereel 등 2023 공개 자료(doi 10.35090/gatech/70296, CC BY 4.0, 9명, 근육 8개), Maniar 등 2019(doi 10.1016/j.jbiomech.2018.10.021, 8명, 장비골근·가자미근·외측 비복근·내측광근·안쪽 햄스트링), Oliveira 등 2013(doi 10.1016/j.neuroscience.2012.10.027, 22명, 몸통과 대퇴근막장근, 근육 묶음에서 되살린 값)'
REM='근전도는 이 달리는 사람에게서 직접 잰 값(OpenSim 공개 예제)'
LS=[dict(ch='TA',ko='전경골근'),dict(ch='PL',ko='장비골근'),dict(ch='SOL',ko='가자미근'),dict(ch='GASLAT',ko='외측 비복근'),dict(ch='VL',ko='외측광근'),dict(ch='BF',ko='대퇴이두근')]
LIGT='발목 확대에서 파란 인대는 평소 길이, 빨간 인대는 이 그림에서 많이 늘어난 상태입니다.'; GREY='회갈색 근육은 쉬는 것이 아니라 잰 자료가 없는 것입니다. '
SPR='삐끗한 화면의 발목·발·골반·무릎 각도와 근전도는 모두 한 선수의 같은 한 번에서 나온 값(Gehring 등 2013, doi 10.1016/j.jbiomech.2012.09.016의 그림 1·2·3에서 읽음. 23세 남자 축구 선수, 초속 5 m로 달려와 180° 도는 동작, 왼발목이라 좌우를 바꿔 오른발로 그림, 발이 닿기 0.2초 전부터 0.3초 뒤까지)'
INJ=dict(emg_title='(실제로 접질린 1회)',emg_sub='막대: 접질린 순간 · 회색: 같은 선수가 문제없이 돈 16회의 범위 · 100 = 그 16회의 평균 크기',emg_max=1.6,emg_list=LS,tip_note='실제로 접질린 다른 선수의 근전도',emg_note='근전도: 실제로 접질린 다른 선수(Gehring 2013) · 회갈색은 자료 없음',emg_foot='파랑은 약하게, 빨강은 세게 일하는 근육입니다. 근육 색은 실제로 접질린 다른 선수의 근전도입니다. 오른다리 근육 6개만 쟀습니다. '+GREY+LIGT)
CTO=dict(emg_title='(문제없는 방향 바꾸기)',emg_sub='100 = 이 동작에서 그 근육이 가장 셀 때 · 접질린 화면과는 기준이 달라 숫자를 서로 견줄 수 없음',emg_max=1.,emg_list=LS,tip_note='다른 사람들의 평균 근전도',emg_note='근전도: 방향 바꾸기를 잰 세 연구의 평균 모양 · 회갈색은 자료 없음',emg_foot='파랑은 약하게, 빨강은 세게 일하는 근육입니다. 근육 색은 다른 사람들이 방향을 바꿀 때 잰 근전도의 평균 모양이고, 근육마다 가장 셀 때가 100입니다. 디딘 다리와 오른쪽 몸통만 있습니다. '+GREY+LIGT)
INC={**INJ,'tip_note':'이 선수가 접질린 순간의 근전도','emg_note':'근전도: 접질린 바로 그 선수의 값(Gehring 2013) · 회갈색은 자료 없음','emg_foot':'파랑은 약하게, 빨강은 세게 일하는 근육입니다. 근육 색은 접질린 바로 그 선수의 근전도입니다. 다친 다리 근육 6개만 쟀습니다. '+GREY+LIGT}
RNO=dict(emg_title='(곧게 달리기)',emg_sub='100 = 이 달리기에서 그 근육이 가장 셀 때 · 접질린 화면과는 기준이 달라 숫자를 서로 견줄 수 없음',emg_max=1.,emg_list=[q if q['ch']!='PL' else dict(ch='GASMED',ko='내측 비복근') for q in LS],tip_note='이 달리는 사람의 근전도',emg_note='근전도: 이 달리는 사람에게서 잰 오른다리 근육 11개 · 회갈색은 자료 없음',emg_foot='파랑은 약하게, 빨강은 세게 일하는 근육입니다. 근육 색은 이 달리는 사람에게서 직접 잰 오른다리 근전도이고, 근육마다 가장 셀 때가 100입니다. 장비골근은 재지 않았습니다. '+GREY+LIGT)
EM=dict(cut=INC,sprain=INJ,cutok=CTO,ok=RNO)
A='발목 각도와 바닥 힘: 논문 값(240 ms까지) · 몸: '
SET=dict(cut=('motion.json','달려와 멈추며 왼쪽으로 도는 0.9초','접질린 한 선수의 실제 한 번: 발목·발·골반·무릎 각도와 근전도(300 ms까지) · 몸통·머리·팔·왼다리와 300 ms 뒤: 가정',SPR+' · 골반의 위치는 발이 바닥을 구르며 몇 cm만 밀린다고 보고 발에서부터 쌓아 올려 구함. 이렇게 얻은 엉덩관절 굽힘은 논문이 따로 잰 곡선과 모양이 비슷함 · 바닥 힘은 논문에 없어 화살표를 그리지 않음 · 몸통·머리·팔·왼다리는 가정, 왼발이 닿는 때(175 ms)는 논문의 설명'+SHAPE+LIG,.66),
 cutok=('motion_cut_ok.json','달려와 왼쪽으로 꺾는 0.65초','몸·발목·바닥 힘: 한 사람이 방향을 바꾼 측정 자료(시간만 1.15배 빠르게)',CUT+' · '+CEM+SHAPE+LIG,.66),
 sprain=('motion_run.json','곧게 달리며 오른발을 디디는 0.65초',A+'다른 사람의 달리기 자료 · 나머지 자세와 240 ms 뒤: 가정',PAPER%''+' · '+RUN+' · '+GEH+SHAPE+ASM+LIG,0.),
 ok=('motion_run_ok.json','곧게 달리며 오른발을 디디는 0.65초','안쪽 꺾임과 바닥 힘: 논문의 문제없던 2회 평균 · 몸: 다른 사람의 달리기 자료',PAPER%'와 문제없던 2회 가운데, 문제없던 2회의 평균'+' · '+RUN+' · '+REM+SHAPE+LIG,0.))
for key,(fn,sub,stat,foot,yaw) in SET.items():
    M=json.load(open(O/fn)); c=C[key]; km=[{**{k:v for k,v in q.items() if k!='ms'},'pct':round(pct(q['ms']),2)} for q in c['km']]
    M['meta']=dict(title='발목을 삐끗하는 순간 3D 뷰어',doc_title='발목을 삐끗하는 순간 3D 뷰어',subline_prefix=sub,close_yaw=yaw,view0='front',stride_m=1.2,cycle_title='발목을 삐끗하는 순간 (오른발)',card_url=SITE+'ankle/index.html',card_label='발목 카드로',self_url=SITE+'ankle/viewer/index.html',
        stance_frac=.6,oneshot=True,hold=1.4,stop_at=.15 if key=='cut' else .185,stop_s=1.6,speed0=.05,src0='emg',color0='osim',fit_bar=True,no_cmc=True,**EM[key],cam_y=.66,cam_r=1.08,compact_r=1.04,full_range=True,pct_word='디딤',loop_label='디딤 반복',km_title='핵심 순간으로 이동합니다',phases=PHC if key=='cut' else PH,phd=c['phd'],km=km,groups=G,group_order=['pf','df','hipabd','hipadd','hipext','kneeext','trunk','arm'],
        bar_spans=[dict(start=pct(-200),end=0,ko='달려옴'),dict(start=0,end=pct(300),ko='측정한 구간'),dict(start=pct(300),end=pct(700),ko='가정')] if key=='cut' else [dict(start=pct(-200),end=0,ko='달려옴'),dict(start=0,end=pct(240),ko='발이 바닥에'),dict(start=pct(240),end=pct(450),ko='발을 뗌'+('' if key.endswith('ok') else ' (가정)'))],lift=key,alt=[dict(key=k,file=v[0],ko=C[k]['ko']) for k,v in SET.items()],
        hud=[dict(key='inv',ko='안쪽 꺾임'),dict(key='ir',ko='안쪽 돌아감')]+([dict(key='knee',ko='무릎 굽힘')] if key=='cut' else []),close=dict(body='talus_r',show=['femur_r','tibia_r','talus_r','calcn_r','toes_r'],off=[0,.0,0],first='back',full=.3,title='발목을 크게 보고 바깥쪽 인대를 표시합니다',views=dict(back=dict(ko='발목 뒤',theta=-math.pi/2+.12,phi=1.42,r=.56),lat=dict(ko='발목 바깥',theta=.35,phi=1.30,r=.56))),
        status_text=stat,foot_data=foot)
    json.dump(M,open(O/fn,'w'),separators=(',',':'),ensure_ascii=False)
h=(H/'viewer/index.html').read_text(encoding='utf-8'); T='발목을 삐끗하는 순간 3D 뷰어'
for a,b in (('<title>보행 3D 뷰어 · Rajagopal 2016 + EMG</title>',f'<title>{T}</title>'),('<span id="h1t">보행 3D 뷰어</span>',f'<span id="h1t">{T}</span>'),('<h2 id="tTitle">걷기 한 걸음</h2>','<h2 id="tTitle">발목을 삐끗하는 순간</h2>')): assert h.count(a)==1,a; h=h.replace(a,b)
h=re.sub(r'(<meta name="claude:search" content=")[^"]*"',r'\1방향을 바꾸거나 달리다가 발목을 삐끗하는 순간을 전신 3D로 보여 주는 뷰어. 발목을 확대해 바깥쪽 인대가 늘어나는 모습과 문제없는 디딤을 견준다."',h)
(O/'index.html').write_text(h,encoding='utf-8'); print('viewer_ankle/index.html',len(h))
