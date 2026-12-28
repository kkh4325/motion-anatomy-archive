# -*- coding: utf-8 -*-
"""Literature layer of the pitching viewer: mean EMG per phase (percent of maximal manual muscle test) of 29 upper-limb muscles from DiGiovine 1992 (Table I),
laid over this trial's own phase times. These are other people's means, not a measurement of the pitcher shown. Values are phase means, so the curve is a step function.
Also writes pitch/digiovine1992.json for the card. usage: python3 pitch/build_literature_pitch.py"""
import os; K=os.environ.get('GC_PK','pitch')   # key of the pitching trial: pitch (Card 07), pitch2 (Card 08)
import json,pathlib
HOME=pathlib.Path('/home/user/gait-card'); EV=json.load(open(HOME/f'pitch/{K}_events.json')); PH=EV['phases_s']; t0,t1=PH['start'],PH['end']
ORDER=['WU','EC','LC','AC','DC','FT']; B=[PH['start'],PH['hands_apart'],PH['foot_contact'],PH['mer'],PH['release'],PH['decel_end'],PH['end']]
# key: (Korean, English, n, means, SDs, viewer meshes, layer)
T={
'trap_up':('승모근 상부','upper trapezius',11,[18,64,37,69,53,14],[16,53,29,31,22,12]),'trap_mid':('승모근 중부','middle trapezius',11,[7,43,51,71,35,15],[5,22,24,32,17,14]),'trap_low':('승모근 하부','lower trapezius',13,[13,39,38,76,78,25],[12,30,29,55,33,15]),
'serr6':('전거근 (6번 갈비뼈)','serratus anterior, 6th rib',11,[14,44,69,60,51,32],[13,35,32,53,30,18]),'serr4':('전거근 (4번 갈비뼈)','serratus anterior, 4th rib',10,[20,40,106,50,34,41],[20,22,56,46,7,24]),'rhomb':('능형근','rhomboids',11,[7,35,41,71,45,14],[8,24,26,35,28,20]),'lev_scap':('견갑거근','levator scapulae',11,[6,35,72,77,33,14],[5,14,54,28,16,13]),
'delt_ant':('삼각근 앞','anterior deltoid',16,[15,40,28,27,47,21],[12,20,30,19,34,16]),'delt_mid':('삼각근 가운데','middle deltoid',14,[9,44,12,36,59,16],[8,19,17,22,19,13]),'delt_post':('삼각근 뒤','posterior deltoid',18,[6,42,28,68,60,13],[5,26,27,66,28,11]),
'supraspin':('극상근','supraspinatus',16,[13,60,49,51,39,10],[12,31,29,46,43,9]),'infraspin':('극하근','infraspinatus',16,[11,30,74,31,37,20],[9,18,34,28,20,16]),'teres_min':('소원근','teres minor',12,[5,23,71,54,84,25],[6,15,42,50,52,21]),'subscap_low':('견갑하근 아래 1/3','subscapularis, lower third',11,[7,26,62,56,41,25],[9,22,19,31,23,18]),'subscap_up':('견갑하근 위 1/3','subscapularis, upper third',11,[7,37,99,115,60,16],[8,26,55,82,36,15]),
'pec_maj':('대흉근','pectoralis major',14,[6,11,56,54,29,31],[6,13,27,24,18,21]),'lat_dorsi':('광배근','latissimus dorsi',13,[12,33,50,88,59,24],[10,33,37,53,35,18]),'triceps':('상완삼두근','triceps brachii',13,[4,17,37,89,54,22],[6,17,32,40,23,18]),'biceps':('상완이두근','biceps brachii',18,[8,22,26,20,44,16],[9,14,20,16,32,14]),'brachialis':('상완근','brachialis',13,[8,17,18,20,49,13],[5,13,26,22,29,17]),
'brachiorad':('상완요골근','brachioradialis',13,[5,35,31,16,46,22],[5,20,24,12,24,29]),'pron_teres':('원회내근','pronator teres',14,[14,18,39,85,51,21],[16,15,28,39,21,21]),'supinator':('회외근','supinator',13,[9,38,54,55,59,22],[7,20,38,31,31,19]),'ecrl':('장요측수근신근','extensor carpi radialis longus',13,[11,53,72,30,43,22],[8,24,37,20,24,14]),'ecrb':('단요측수근신근','extensor carpi radialis brevis',15,[17,47,75,55,43,24],[17,26,41,35,28,19]),'ed':('총지신근','extensor digitorum communis',14,[21,37,59,35,47,24],[17,25,27,35,25,18]),
'fcr':('요측수근굴근','flexor carpi radialis',12,[13,24,47,120,79,35],[9,35,33,66,36,16]),'fds':('천지굴근','flexor digitorum superficialis',11,[16,20,47,80,71,21],[6,23,52,66,32,11]),'fcu':('척측수근굴근','flexor carpi ulnaris',10,[8,27,41,112,77,24],[5,18,25,60,42,18])}
MESH={'trap_up':['trap_up'],'trap_mid':['trap_mid'],'trap_low':['trap_low'],'rhomb':['rhomb_maj','rhomb_min'],'lev_scap':['lev_scap'],'delt_ant':['delt_ant'],'delt_mid':['delt_mid'],'delt_post':['delt_post'],'supraspin':['supraspin'],'infraspin':['infraspin'],'teres_min':['teres_min'],'pec_maj':['pec_maj_clav','pec_maj_stern','pec_maj_abd'],'lat_dorsi':['lat_dorsi'],'triceps':['triceps_long','triceps_lat','triceps_med'],'biceps':['biceps_long','biceps_short'],'brachialis':['brachialis'],'brachiorad':['brachiorad'],'supinator':['supinator'],'ecrl':['ecrl'],'ecrb':['ecrb'],'ed':['ed'],'fcr':['fcr']}
json.dump({'source':'DiGiovine NM, Jobe FW, Pink M, Perry J. J Shoulder Elbow Surg 1992;1(1):15-25. doi:10.1016/S1058-2746(09)80011-6, Table I','unit':'percent of maximal manual muscle test, mean and SD; fine-wire EMG, fastball','phases':ORDER,'muscles':{k:{'ko':v[0],'en':v[1],'n':v[2],'mean':v[3],'sd':v[4]} for k,v in T.items()}},open(HOME/'pitch/digiovine1992.json','w'),ensure_ascii=False,indent=1)
def curve(m):
    out=[]
    for i in range(101):
        t=t0+(t1-t0)*i/100; k=max(j for j in range(6) if t>=B[j]-1e-9) if t<t1 else 5; out.append(m[k])
    return out
cond='투구 직구 · 구간 평균'; mus={}
def put(mesh,m,note=None): mus[mesh]={'src':'digiovine1992','cond':cond,'unit':'최대 도수근력검사 대비 %','full':100,'phase_means':m,'stance':curve(m),'peak':max(m),'peak_at':ORDER[m.index(max(m))]}; note and mus[mesh].update(note=note)
for k,ms in MESH.items():
    for x in ms: put(x,T[k][3])
avg=lambda a,b:[round((x+y)/2,1) for x,y in zip(T[a][3],T[b][3])]
put('subscap',avg('subscap_up','subscap_low'),'위 1/3과 아래 1/3의 평균'); put('serr_ant',avg('serr6','serr4'),'4번과 6번 갈비뼈 전극의 평균')
out={'schema':1,'motion':K,'oneshot':True,'side':'r','edges_pct':[round((x-t0)/(t1-t0)*100,3) for x in B],'title':'투구 — 문헌 평균 패턴 (DiGiovine 1992 투수 56명, 구간별 평균)','short':'DiGiovine 1992','sources':{'digiovine1992':{'short':'DiGiovine 1992','n':'10~18','doi':'10.1016/S1058-2746(09)80011-6','cite':'DiGiovine NM, Jobe FW, Pink M, Perry J. An electromyographic analysis of the upper extremity in pitching. J Shoulder Elbow Surg 1992;1(1):15-25.','what':'대학·프로 투수 56명, 침전극, 직구'}},
 'disclaimer':'던지는 팔과 어깨의 근육 색은 이 투수에게서 잰 값이 아닙니다. 논문에 실린 다른 투수들의 구간별 평균을 이 투수의 구간 길이에 맞춰 칠한 것입니다.','group_desc':'','muscles':mus,'fascia':{}}
json.dump(out,open(HOME/f'viewer_{K}/literature_foot.json','w'),ensure_ascii=False,separators=(',',':')); print('meshes',len(mus),'edges %',out['edges_pct'])
