# -*- coding: utf-8 -*-
"""Viewer v11: literature activation patterns for the intrinsic foot muscles and the plantar fascia band.
Reads mesh/literature_src/foot_literature_digitized.json (curves read off published figures; provenance and read-off
method in mesh/literature_src/README.md) and writes <viewer dir>/literature_foot.json for the six viewers.

Why: none of the six subjects has intrinsic foot EMG (it needs fine-wire electrodes) and the Rajagopal model has no
intrinsic foot muscles or plantar fascia, so the viewer colours the BodyParts3D foot meshes and the synthetic plantar
fascia band from GROUP MEANS OF OTHER PEOPLE published in the papers, mapped onto this subject's stance / swing phases.
The viewer labels every such value as a literature pattern, not a measurement of this subject.

Phase arrays: 101 samples over stance (foot strike -> toe-off) and, where the paper covers it, 101 over swing.
`full` is the value the viewer paints as colour 1.0 (Kelly: 100 % of max; Riddick: 1.0 = each subject's maximum across
step types; McDonald: 2.0 % strain; Caravaggi: 1.6 body weights).
usage: python3 mesh/build_literature_foot.py"""
import json, pathlib
HOME=pathlib.Path('/home/user/gait-card'); SRC=json.load(open(HOME/'mesh/literature_src/foot_literature_digitized.json',encoding='utf-8'))
r2=lambda a:[None if v is None else round(float(v),2) for v in a]
def peak(st,sw):
    best=(-1e9,'')
    for arr,ko in ((st,'입각기'),(sw,'유각기')):
        if not arr: continue
        i=max(range(len(arr)),key=lambda k:arr[k] if arr[k] is not None else -1e9)
        if arr[i] is not None and arr[i]>best[0]: best=(arr[i],f'{ko} {i} %')
    return round(best[0],2),best[1]
SOURCES={
 'kelly2015':{'short':'Kelly 2015','n':9,'doi':SRC['kelly2015']['doi'],'cite':SRC['kelly2015']['cite'],'what':'미세 와이어(근육 속 전극) EMG · 맨발 트레드밀 걷기 1.25, 달리기 2.78·3.89 m/s · 각 근육의 전체 시행 최대값 대비 %','fig':'Fig. 4'},
 'zelik2015':{'short':'Zelik 2015','n':7,'doi':SRC['zelik2015']['doi'],'cite':SRC['zelik2015']['cite'],'what':'표면 EMG · 트레드밀 걷기 4 km/h · 최대 수축(MC) 대비 % · 기준선은 곡선 최저점','fig':'Fig. 1'},
 'riddick2019':{'short':'Riddick 2019','n':10,'doi':SRC['riddick2019']['doi'],'cite':SRC['riddick2019']['cite'],'what':'미세 와이어 EMG · 26 cm 한 단 올라서기/내려서기(제자리 디딤 포함 세 조건) · 입각기만 · 피험자별 세 조건 최대값 대비 비율','fig':'Fig. 2'},
 'mcdonald2016':{'short':'McDonald 2016','n':18,'doi':SRC['mcdonald2016']['doi'],'cite':SRC['mcdonald2016']['cite'],'what':'달리기 2.7 m/s 트레드밀 · 발 운동학으로 계산한 족저근막 변형률(%): 아치 압박 + 발가락 관절 신전 · 신발 착용, 앞발 착지(FFS)·뒤꿈치 착지(RFS) 두 집단 평균','fig':'Fig. 4 (Table 1)'},
 'caravaggi2009':{'short':'Caravaggi 2009','n':3,'doi':SRC['caravaggi2009']['doi'],'cite':SRC['caravaggi2009']['cite'],'what':'걷기 · 윈들러스(발가락 신전→족저근막 당김) 운동학 모델로 계산한 족저근막 전체 장력(체중 배수) · 측정 EMG 아님','fig':'Fig. 8'},
}
ATTR='문헌 곡선: 각 논문 그림을 디지털화(읽어 냄)한 집단 평균 — 이 뷰어 피험자의 측정값이 아님. 출처·DOI는 sources 항목. 족저근막 띠 메시: BodyParts3D(© DBCLS, CC BY-SA 2.1 JP) 발뼈 치수로 만든 합성(schematic) 메시.'
DISC='발 안쪽 작은 근육과 족저근막의 색은 이 사람에게서 잰 값이 아닙니다. 논문에 실린 다른 사람들의 평균 패턴을 이 사람의 입각기·유각기 길이에 맞춰 펼친 것입니다.'
def ent(src,cond,unit,full,st,sw,approx=False,note=None):
    p,where=peak(st,sw); d={'src':src,'cond':cond,'unit':unit,'full':full,'stance':r2(st) if st else None,'swing':r2(sw) if sw else None,'peak':p,'peak_at':where}
    if approx: d['approx']=True
    if note: d['note']=note
    return d
K=SRC['kelly2015']['conditions']; Z=SRC['zelik2015']['muscles']; R=SRC['riddick2019']['muscles']; MC=SRC['mcdonald2016']; CV=SRC['caravaggi2009']
zero=[0.0]*101
OUT={}
# ---------------- walking (Card 01): Kelly 2015 walk 1.25 m/s; EHB / EDB from Zelik 2015 scaled to Kelly's FDB peak
kf=max(K['walk']['FDB']['stance']+K['walk']['FDB']['swing']); zf=max(Z['FDB']['stance']+Z['FDB']['swing']); fac=kf/zf
scl=lambda a:[v*fac for v in a]
OUT['walk']={'motion':'walk','title':'걷기 — 문헌 평균 패턴 (Kelly 2015 걷기 1.25 m/s 9명 · 발등 근육은 Zelik 2015 4 km/h 7명)','short':'Kelly 2015·Zelik 2015',
 'muscles':{'abd_hal':ent('kelly2015','걷기 1.25 m/s 맨발','최대 EMG 대비 %',100,K['walk']['AH']['stance'],K['walk']['AH']['swing']),
            'fdb':ent('kelly2015','걷기 1.25 m/s 맨발','최대 EMG 대비 %',100,K['walk']['FDB']['stance'],K['walk']['FDB']['swing']),
            'ehb':ent('zelik2015','걷기 4 km/h','최대 EMG 대비 % (Kelly 척도로 환산)',100,scl(Z['EHB']['stance']),scl(Z['EHB']['swing']),approx=True,note=f'Zelik 2015의 % MC 값을 두 논문에 함께 있는 단지굴근(FDB) 최대값 비율({fac:.2f})로 Kelly 2015 척도에 맞춘 근사값'),
            'edb':ent('zelik2015','걷기 4 km/h','최대 EMG 대비 % (Kelly 척도로 환산)',100,scl(Z['EDB']['stance']),scl(Z['EDB']['swing']),approx=True,note=f'Zelik 2015의 % MC 값을 FDB 최대값 비율({fac:.2f})로 Kelly 2015 척도에 맞춘 근사값'),
            'quad_plantae':dict(ent('kelly2015','걷기 1.25 m/s 맨발','최대 EMG 대비 %',100,K['walk']['QP']['stance'],K['walk']['QP']['swing']),nomesh=True,note='족저방형근: BodyParts3D에 메시가 없어 뷰어에는 표시되지 않음(기록용)')},
 'fascia':ent('caravaggi2009','걷기 · 윈들러스 모델 계산값','장력 (체중 배수, BW)',1.6,CV['total'],zero,note='유각기는 하중이 없어 0으로 둠. Erdemir 2004(생체 내 케이블 모델)는 최대 약 0.96 BW를 보고.'),
 'variants':{'zelik2015_raw_pct_MC':{'FDB':Z['FDB'],'FDHL':Z['FDHL'],'EHB':Z['EHB'],'EDB':Z['EDB']},'zelik_to_kelly_factor':round(fac,3)}}
# ---------------- running (Card 02): Kelly 2015 run 3.89 m/s (viewer subject runs 3.82 m/s); fascia McDonald 2016 Fig. 4 mean of FFS and RFS
mean=lambda a,b:[(x+y)/2 for x,y in zip(a,b)]
OUT['run']={'motion':'run','title':'달리기 — 문헌 평균 패턴 (Kelly 2015 달리기 3.89 m/s 맨발 트레드밀 9명)','short':'Kelly 2015',
 'muscles':{'abd_hal':ent('kelly2015','달리기 3.89 m/s 맨발','최대 EMG 대비 %',100,K['run389']['AH']['stance'],K['run389']['AH']['swing']),
            'fdb':ent('kelly2015','달리기 3.89 m/s 맨발','최대 EMG 대비 %',100,K['run389']['FDB']['stance'],K['run389']['FDB']['swing']),
            'quad_plantae':dict(ent('kelly2015','달리기 3.89 m/s 맨발','최대 EMG 대비 %',100,K['run389']['QP']['stance'],K['run389']['QP']['swing']),nomesh=True,note='족저방형근: BodyParts3D에 메시가 없어 뷰어에는 표시되지 않음(기록용)')},
 'fascia':ent('mcdonald2016','달리기 2.7 m/s 신발 착용 · FFS·RFS 평균 · 운동학 모델 계산값','변형률 % (늘어난 길이 비율)',2.0,mean(MC['fig4']['FFS'],MC['fig4']['RFS']),zero,note='유각기는 하중이 없어 0으로 둠. 최대값: 맨발 2.1 %, 신발 1.9 %, 아치 깔창 0.6 % (McDonald 2016 Table 1). 이 뷰어의 주자는 중족 착지라 FFS·RFS 평균을 씀.'),
 'variants':{'kelly2015_run278':{'AH':K['run278']['AH'],'FDB':K['run278']['FDB'],'QP':K['run278']['QP']},'kelly2016_389_shod':{k:SRC['kelly2016']['conditions']['shod'][k] for k in ['FDB','AH']},'kelly2016_389_barefoot':{k:SRC['kelly2016']['conditions']['barefoot'][k] for k in ['FDB','AH']},
             'kelly2018_28_habitual_rfs':{k:SRC['kelly2018']['conditions']['habitual_rfs'][k] for k in ['FDB','AH']},'mcdonald2016_fig4':MC['fig4'],'mcdonald2016_fig3_combined':{k:MC['fig3_combined'][k] for k in ['barefoot','shod','insert']}}}
# ---------------- stairs (Cards 03/03b down, 04/04b up): Riddick 2019 single 26 cm step, stance only; no plantar fascia data
for key,cond,ko in (('stairs_down','down','한 단(26 cm) 내려서기'),('stairs_up','up','한 단(26 cm) 올라서기')):
    OUT[key]={'motion':key,'title':f'계단 — 문헌 평균 패턴 (Riddick 2019 {ko} 10명 · 입각기만)','short':'Riddick 2019',
     'muscles':{'abd_hal':ent('riddick2019',ko+' 맨발','피험자별 최대 대비 비율',1.0,R['AH'][cond],None,note='유각기 자료 없음. 계단 한 단 디딤이라 연속 계단 보행과는 다를 수 있음.'),
                'fdb':ent('riddick2019',ko+' 맨발','피험자별 최대 대비 비율',1.0,R['FDB'][cond],None,note='유각기 자료 없음. 계단 한 단 디딤이라 연속 계단 보행과는 다를 수 있음.')},
     'fascia':{'src':None,'note':'계단 오르내리기 중 족저근막 장력·변형률을 보고한 논문을 아직 찾지 못함 — 색 없음'},
     'variants':{'riddick2019_level':{'AH':R['AH']['level'],'FDB':R['FDB']['level']},'riddick2019_SOL':R['SOL']}}
for key in OUT:
    used=sorted({e['src'] for e in OUT[key]['muscles'].values()}|({OUT[key]['fascia']['src']} if OUT[key]['fascia'].get('src') else set()))
    OUT[key].update({'schema':1,'sources':{s:SOURCES[s] for s in used},'disclaimer':DISC,'attribution':ATTR,'group_desc':'발바닥 아치를 받치는 작은 근육들과 족저근막입니다. 색은 이 사람에게서 잰 값이 아니라 논문에 실린 다른 사람들의 평균 패턴('+OUT[key]['short']+')입니다.'})
VIEWERS={'viewer':'walk','viewer_run':'run','viewer_stairs':'stairs_down','viewer_stairs2':'stairs_down','viewer_stairsup':'stairs_up','viewer_stairsup2':'stairs_up'}
for vd,key in VIEWERS.items():
    p=HOME/vd/'literature_foot.json'; p.write_text(json.dumps(OUT[key],ensure_ascii=False,separators=(',',':')),encoding='utf-8'); print(f'{p.relative_to(HOME)} {p.stat().st_size} B  muscles {list(OUT[key]["muscles"])}  fascia {OUT[key]["fascia"].get("src")}')
for key,o in OUT.items():
    print(key,{m:(e['peak'],e['peak_at']) for m,e in o['muscles'].items()},'| fascia',(o['fascia'].get('peak'),o['fascia'].get('peak_at')))
