# -*- coding: utf-8 -*-
"""Literature layer of the lifting viewer: latissimus dorsi, which this data set neither measured nor modelled. Also writes lift/trunk_emg_literature.json for the card.
Vakos 1994 (Figures 4-7, read from the scanned graphs, about +-0.1 %MVIC; erector spinae about +-0.3): squat lift of a 157 N crate, 17 men, mean of each quarter of the lift, from the crate leaving
the floor to its highest point. The two back postures did not differ for latissimus, so their mean is used for the squat lift here.
Nobody reported quarters for a stoop lift. Frost 2009 (Figure 2, no-device condition) lifted 15 kg both ways: latissimus 260 stoop, 164 squat (%MVC x %lift), so the squat quarters are multiplied by 260/164
for the stoop lift. That ratio was not statistically clear without the device. The way down with empty hands has no source and stays without a value.
Other people's means, a load about eight times heavier: not a measurement of the person shown.   usage: python3 lift/build_literature_lift.py"""
import json,pathlib
HOME=pathlib.Path(__file__).resolve().parent.parent
L={'source':{'vakos1994':'doi 10.1097/00007632-199403001-00008','frost2009':'doi 10.1016/j.jelekin.2008.12.002','reimeir2023':'doi 10.1017/wtc.2023.5','schwartz2023':'doi 10.3390/ijerph20156468'},
 'vakos_quarters_pct_mvic':{ # lordotic, kyphotic back; quiet standing
  'erector':{'ko':'척추기립근 (허리)','lordosis':[26.8,21.0,13.3,10.1],'kyphosis':[21.1,17.9,15.8,13.9],'quiet':2.0},
  'lat_dorsi':{'ko':'광배근','lordosis':[4.3,3.4,2.5,2.1],'kyphosis':[4.0,3.2,2.4,2.1],'quiet':1.4},
  'obliques':{'ko':'복사근','lordosis':[2.4,2.0,1.6,1.6],'kyphosis':[2.3,1.9,1.7,1.5],'quiet':1.2},
  'rect_abd':{'ko':'복직근','lordosis':[2.0,1.8,1.5,1.4],'kyphosis':[2.0,1.8,1.5,1.5],'quiet':1.3}},
 # integrated over the whole cycle (down with empty hands, up with 15 kg), %MVC x %lift; divided by 100 = mean %MVC
 'frost_iemg_no_device':{'lat_dorsi':['광배근',260,164],'erector_t9':['척추기립근 (등, T9)',1392,1648],'erector_l4':['척추기립근 (허리, L4)',1856,1976],'rect_abd':['복직근',56,120],'ext_obl':['외복사근',149,246],'glut_max':['대둔근',347,322],'bifem':['대퇴이두근 (허벅지 뒤)',934,467],'rect_fem':['대퇴직근 (허벅지 앞)',111,859]},
 'lat_dorsi_studies':[ # mean %MVC over the movement
  {'who':'Frost 2009','how':'앉아 들기','kg':15,'n':'남 13명','pct':1.6,'note':'빈손으로 내려가는 동안 포함'},{'who':'Frost 2009','how':'굽혀 들기','kg':15,'n':'남 13명','pct':2.6,'note':'빈손으로 내려가는 동안 포함'},
  {'who':'Vakos 1994','how':'앉아 들기','kg':16,'n':'남 17명','pct':3.0,'note':'드는 동안. 처음 4분의 1은 4%'},{'who':'Reimeir 2023','how':'자세 지정 없음','kg':13,'n':'12명','pct':9.4,'note':'드는 동안. 순간 최대는 20%'},
  {'who':'Schwartz 2023','how':'굽혀 들기','kg':15,'n':'남 15 · 여 14명','pct':19.4,'note':'드는 동안. 사람 간 편차(SD) 12'}]}
json.dump(L,open(HOME/'lift/trunk_emg_literature.json','w'),ensure_ascii=False,indent=1)
V=L['vakos_quarters_pct_mvic']['lat_dorsi']; q=[(a+b)/2 for a,b in zip(V['lordosis'],V['kyphosis'])]; F=L['frost_iemg_no_device']['lat_dorsi']; k=F[1]/F[2]; edges={}
for key,f in (('stoop','motion.json'),('squat','motion_squat.json')):
    M=json.load(open(HOME/'viewer_lift'/f)); lo=json.load(open(HOME/f'card_data_{key}.json'))['liftoff_pct']; y=[p[1] for p in M['box']['P']]; top=y.index(max(y))/(len(y)-1)*100
    edges[key]=[0]+[round(lo+(top-lo)*i/4,2) for i in range(4)]
out={'schema':1,'motion':'lift','lift':True,'edges_pct':edges,'title':'들어올리기 — 광배근 문헌 평균 (Vakos 1994, 4구간)','short':'Vakos 1994','sources':{'vakos1994':{'short':'Vakos 1994','n':17,'doi':'10.1097/00007632-199403001-00008','cite':'Vakos JP, et al. Spine 1994;19:687-695.'}},
 'muscles':{'lat_dorsi':{'src':'vakos1994','unit':'최대 수축 대비 %','full':100,'stance':[1],'by':{'stoop':[None]+[round(x*k,1) for x in q],'squat':[None]+[round(x,1) for x in q]},
  'cond_by':{'squat':'약 16 kg 상자를 앉아 들기 · 4구간 평균','stoop':'약 16 kg 앉아 들기 값에 굽혀 들기/앉아 들기 비율 1.6(Frost 2009)을 곱한 환산값'}}},'fascia':{},
 'disclaimer':'광배근 색은 이 사람에게서 잰 값이 아닙니다. 약 16 kg을 든 다른 사람들의 평균(Vakos 1994)이고, 굽혀 들기는 Frost 2009의 자세별 비율로 환산했습니다. 2 kg에서는 더 작을 수 있습니다. 빈손으로 내려가는 동안은 자료가 없어 회갈색입니다.'}
json.dump(out,open(HOME/'viewer_lift/literature_foot.json','w'),ensure_ascii=False,separators=(',',':')); print(edges,out['muscles']['lat_dorsi']['by'])
