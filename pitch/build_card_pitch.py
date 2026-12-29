# -*- coding: utf-8 -*-
"""Pitching cards (OpenBiomechanics, anonymous college pitchers): Card 07 (GC_PK=pitch, Ohtani type) and Card 08 (GC_PK=pitch2, Yamamoto type). Writes card_<key>/index.html.
Stands on its own (not part of build_cards.py): style and the line chart are taken from card_sit/index.html, everything else is here.
Wording per pitcher: pitch/pitcher_types.py. Card 08 also sets the two pitchers side by side.
usage: GC_PK=pitch|pitch2 python3 pitch/build_card_pitch.py"""
import json,re,pathlib,html,os,sys
import numpy as np
K=os.environ.get('GC_PK','pitch'); sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent)); from pitcher_types import TYPES; TY=TYPES[K]; WHO=TY['short']; DEG=TY['arm_deg']
HOME=pathlib.Path(__file__).resolve().parent.parent; D=json.load(open(HOME/f'card_data_{K}.json')); SITE='https://kkh4325.github.io/motion-anatomy-archive/'
base=(HOME/'card_sit/index.html').read_text(encoding='utf-8'); css=re.search(r'<style>.*?</style>',base,re.S).group(0).replace('</style>','td.num{white-space:nowrap}td:last-child>a{white-space:nowrap}</style>'); js0=base[base.index('<script>\nconst D='):]
LC=js0[js0.index('function lineChart('):js0.index('function phaseAt(')]; old="${STS?'엉덩이 뗌 '+SO.toFixed(0):SIT?'의자 닿음 '+SO.toFixed(0):'TO '+st}%"; assert LC.count(old)==1; LC=LC.replace(old,"앞발 닿기 ${SO.toFixed(0)}%")
HDC=json.load(open(HOME/f'pitch/{K}_head.json'))['check']; VIEWER=SITE+f'{K}/viewer/index.html'; KM=json.load(open(HOME/f'viewer_{K}/motion.json'))['meta']['km']
P=D['poi']; E=D['events_pct']; PH=D['phases']; G=D['grf_BW']; M=D['moments_Nm_per_kg']; S=D['simulation']; R=S['rra_residuals']; LR=D['leg_reserve_Nm']; SAT=D['so_saturation']; VP=D['velocity_peaks']; VC=D['varus_check']; AT=D['at_events']; TR=D['trunk_so']; LIT=D['literature_arm']; IK=S['ik']; SPID=D['source']['session_pitch']; dur=D['source']['cycle']['duration_s']
mx=lambda a: max((x,i) for i,x in enumerate(a) if x is not None); mn=lambda a: min((x,i) for i,x in enumerate(a) if x is not None)
kmh=lambda mph: mph*1.609344
lead,li=mx(G['lead_v']); rear,ri=mx(G['rear_v']); push,pi=mx(G['rear_ap']); brake,bi=mn(G['lead_ap'])
rh=max(v['max'] for k,v in LR.items() if k.startswith('hip')); rk=max((v['max'],k) for k,v in LR.items())[1]; rlow=max(v['max'] for k,v in LR.items() if not k.startswith('hip')); satm=max((x,i) for i,x in enumerate(SAT['pct_of_muscles'])); lumr=max(v['max'] for v in TR['lumbar_reserve_Nm'].values())
_f=round(E['foot_contact']); fcs=max((SAT['pct_of_muscles'][i],i) for i in range(_f-8,_f+5)); KR={'hip_flexion':'고관절 굽힘·폄','hip_adduction':'고관절 모음·벌림','hip_rotation':'고관절 회전'}; rkko=('앞다리 ' if rk.endswith('_l') else '뒷다리 ')+KR[rk[:-2]]
GK={'hipabd':'중둔근 · 소둔근 (뒷다리)','hipext':'대둔근 · 햄스트링','kneeext':'대퇴사두근 (앞다리)','arm':'어깨 · 팔 (문헌 평균)','trunk':'척추기립근 · 복근 (모델 추정)'}
km_rows=''.join(f'<tr><td><b>{k["ko"]}</b></td><td class="num">{k["pct"]:.0f}%</td><td>{GK.get(k["group"],k["group"])}</td><td>{k["desc"]}</td><td><a href="{VIEWER}#simple-km{k["id"]}">열기</a></td></tr>\n' for k in KM)
def heat(v): a=min(1,v/120); return f'background:color-mix(in srgb,var(--s2) {a*78:.0f}%,transparent)'
GR=[('견갑골을 움직이는 근육',['trap_up','trap_mid','trap_low','serr6','serr4','rhomb','lev_scap']),('어깨 근육',['delt_ant','delt_mid','delt_post','supraspin','infraspin','teres_min','subscap_low','subscap_up','pec_maj','lat_dorsi']),('팔꿈치·아래팔 근육',['triceps','biceps','brachialis','brachiorad','pron_teres','supinator','ecrl','ecrb','ed','fcr','fds','fcu'])]
assert sum(len(x) for _,x in GR)==len(LIT['muscles'])
def lit_rows():
    o=''
    for t,ks in GR:
        o+=f'<tr><td colspan="8" class="muted"><b>{t}</b></td></tr>'
        for k in ks:
            m=LIT['muscles'][k]; top=max(m['mean']); o+=f'<tr><td>{m["ko"]}</td><td class="num">{m["n"]}</td>'+''.join(f'<td class="num" style="{heat(v)}">{"<b>" if v==top else ""}{v}{"</b>" if v==top else ""} <span class="muted" style="font-size:10px">±{s}</span></td>' for v,s in zip(m['mean'],m['sd']))+'</tr>\n'
    return o
lt=lambda k,i: LIT['muscles'][k]['mean'][i]
TO=['erector_lt','erector_il','multifidus','quad_lumb','rect_abd','ext_obl','int_obl','trans_abd','psoas_lumbar']
tr_rows=''.join(f'<tr><td><b>{TR["groups_ko"][g]}</b></td>'+''.join(f'<td class="num">{TR["groups"][g][s]["peak"]:.2f} ({TR["groups"][g][s]["peak_pct"]}%)</td>' for s in 'rl')+'</tr>\n' for g in TO)
EV3=[('fc','앞발 닿기',E['foot_contact']),('mer','최대 외회전',E['mer']),('br','공 놓기',E['release'])]
seq=[('pelvis','골반 회전'),('torso','몸통 회전'),('elbow_ext','팔꿈치 폄'),('shoulder_ir','어깨 내회전')]; seq.sort(key=lambda x: VP[x[0]]['s']); LAG=round((VP['torso']['s']-VP['pelvis']['s'])*1000); assert abs(LAG)<8 and [k for k,_ in seq[2:]]==['elbow_ext','shoulder_ir']
ms=lambda v: f'공 놓기 {v} ms 전' if v>0 else (f'공 놓은 뒤 {-v} ms' if v<0 else '공 놓는 순간')
seq_rows=''.join(f'<tr><td><b>{n}</b></td><td class="num">{VP[k]["deg_s"]:,}</td><td class="num">{VP[k]["pct"]:.1f}%</td><td>{ms(VP[k]["ms_before_release"])}</td></tr>\n' for k,n in seq)
OV={'arm':'약 54° (수직에서 36 ± 5°)','v':'135 ± 6 km/h','h':'1.89 ± 0.05 m','m':'94 ± 10 kg','varus':'97 ± 11 N·m','er':'163 ± 12°','ef':'103 ± 15°','eb':'25 ± 4°','ab':'94 ± 8°','tf':'36 ± 9°','tl':'32 ± 7°','kn':'44 ± 11° → 39 ± 13°','st':'81 ± 5 %','vp':'541 ± 68 °/s','vt':'1110 ± 82 °/s','ve':'2626 ± 284 °/s','vs':'6607 ± 1033 °/s','kh':'58 ± 7 %'}
TQ={'arm':'약 35° (수직에서 55 ± 3°)','v':'136 ± 6 km/h','h':'1.89 ± 0.05 m','m':'94 ± 10 kg','varus':'94 ± 16 N·m','er':'162 ± 11°','ef':'93 ± 15°','eb':'25 ± 4°','ab':'88 ± 7°','tf':'33 ± 7°','tl':'21 ± 6°','kn':'43 ± 8° → 35 ± 14°','st':'81 ± 5 %','vp':'562 ± 72 °/s','vt':'1116 ± 94 °/s','ve':'2660 ± 327 °/s','vs':'6774 ± 1045 °/s','kh':'60 ± 7 %'}   # Escamilla 2018, Tables 1-4: overhand n 30, three-quarter n 156
def own(d,t):
    p,a,ik=d['poi'],d['at_events'],d['simulation']['ik']
    return {'arm':f'{t["arm_deg"]}°','v':f'{kmh(p["pitch_speed_mph"]):.0f} km/h ({p["pitch_speed_mph"]:.1f} mph)','h':f'{ik["height_m"]:.2f} m','m':f'{ik["mass_kg"]:.0f} kg','varus':f'{p["elbow_varus_moment"]:.0f} N·m','er':f'{p["max_shoulder_external_rotation"]:.0f}°','ef':f'{p["elbow_flexion_fp"]:.0f}°','eb':f'{a["br"]["elbow_flexion"]:.0f}°','ab':f'{a["br"]["shoulder_abduction"]:.0f}°','tf':f'{p["torso_anterior_tilt_br"]:.0f}°','tl':f'{p["torso_lateral_tilt_br"]:.0f}°','kn':f'{a["fc"]["lead_knee_flexion"]:.0f}° → {a["br"]["lead_knee_flexion"]:.0f}°','st':f'{p["stride_length"]*100:.0f} %','vp':f'{p["max_pelvis_rotational_velo"]:.0f} °/s','vt':f'{p["max_torso_rotational_velo"]:.0f} °/s','ve':f'{p["max_elbow_extension_velo"]:.0f} °/s','vs':f'{p["max_shoulder_internal_rotational_velo"]:.0f} °/s'}
PUB={'arm':TY['pub_deg'],'v':f'{kmh(TY["pub_mph"]):.0f} km/h ({TY["pub_mph"]} mph, {TY["pub_mph_note"]})','h':TY['pub_height'],'m':TY['pub_mass']}
ITEM=[('arm','팔 각도','수평에서'),('v','직구 속도',''),('h','키',''),('m','체중',''),('varus','팔꿈치 내반 모멘트 최대',''),('er','어깨 외회전 최대',''),('ef','앞발 닿을 때 팔꿈치 굽힘',''),('eb','공 놓을 때 팔꿈치 굽힘',''),('ab','공 놓을 때 어깨 벌림',''),('tf','공 놓을 때 몸통 앞숙임',''),('tl','공 놓을 때 몸통 옆기울임',''),('kn','앞무릎 굽힘','닿을 때 → 놓을 때'),('st','내딛는 거리','키 대비'),('vp','골반 회전 속도 최대',''),('vt','몸통 회전 속도 최대',''),('ve','팔꿈치 폄 속도 최대',''),('vs','어깨 내회전 속도 최대','')]
COLS=[(f'이 투수 ({SPID})',own(D,TY)),(f'{WHO} (공개 수치)',PUB)]
if K=='pitch2': D7=json.load(open(HOME/'card_data_pitch.json')); T7=TYPES['pitch']; O7=own(D7,T7); COLS+=[('프로 오버핸드 30명',OV)]
COLS+=[('프로 쓰리쿼터 156명',TQ)]
cmp_rows='<tr><th>항목</th>'+''.join(f'<th class="num">{c}</th>' for c,_ in COLS)+'</tr>\n'+''.join(f'<tr><td><b>{n}</b>{f" ({x})" if x else ""}</td>'+''.join(f'<td class="num">{d.get(k,"찾지 못함")}</td>' for _,d in COLS)+'</tr>\n' for k,n,x in ITEM)
he,hei=mn(M['hip_flexion_l']); ke,kei=mx(M['knee_extension_l']); pf,pfi=mn(M['ankle_dorsiflexion_r']); hr,hri=mn(M['hip_flexion_r'])
D['neg']={'hip_ext_r':[None if x is None else round(-x,3) for x in M['hip_flexion_r']],'hip_ext_l':[None if x is None else round(-x,3) for x in M['hip_flexion_l']],'pf_r':[None if x is None else round(-x,3) for x in M['ankle_dorsiflexion_r']],'pf_l':[None if x is None else round(-x,3) for x in M['ankle_dorsiflexion_l']]}
D['trunk_curves']={f'{g}_{s}':TR['groups'][g][s]['cycle'] for g in ('erector_lt','int_obl','rect_abd') for s in 'rl'}
D['license']='CC BY-NC-SA 4.0: derived from the OpenBiomechanics Project (Driveline Baseball), changed (own OpenSim simulation, resampled). Not data of '+{'pitch':'Shohei Ohtani','pitch2':'Yoshinobu Yamamoto'}[K]+'.'
CARDS=[('pitch2','야마모토형 투구 카드') if K=='pitch' else ('pitch','오타니형 투구 카드'),('elbow','팔꿈치 부담 카드'),('sit','앉기 카드'),('sts','일어서기 카드'),('stairsup2','계단 오르기 II 카드')]
JS='''<script>
const D=JSON.parse(document.getElementById('data').textContent),SO=D.events_pct.foot_contact,ONE=true,st=SO;
const S=['var(--s1)','var(--s2)','var(--s3)','var(--s4)'],tip=document.getElementById('tip'),f2=x=>x==null?'–':Math.abs(x)>=100?x.toFixed(0):x.toFixed(2);
'''+LC+'''function phaseAt(p){const ph=D.phases.find(q=>p>=q.start&&p<=q.end)||D.phases[D.phases.length-1];return ph.ko}
{const el=document.getElementById('phases');el.style.setProperty('--cols',D.phases.map(p=>Math.max(9,p.end-p.start)+'fr').join(' '));
 el.innerHTML=D.phases.map(p=>`<div class="ph ${p.start>=SO-0.6?'sw':''}"><b>${p.abbr}</b>${p.ko}<br><span>${p.start}–${p.end}%</span></div>`).join('');}
const put=(id,o)=>{const d=document.createElement('div');d.className='chart';document.getElementById(id).appendChild(d);lineChart(d,Object.assign({mark:D.events_pct.release,markLabel:'공 놓기'},o))};
const A=D.arm,L=D.angles,G=D.grf_BW,M=D.moments_Nm_per_kg,N=D.neg,X=D.activation,T=D.trunk_curves,s=(n,v)=>({name:n,v});
put('c_arm',{title:'어깨 외회전',desc:'팔을 뒤로 젖힌 각도 (자료 제공자 계산)',unit:'°',series:[s('외회전',A.shoulder_er)]});
put('c_arm',{title:'어깨 벌림 · 팔꿈치 굽힘',desc:'자료 제공자 계산',unit:'°',series:[s('어깨',A.shoulder_abduction),s('팔꿈치',A.elbow_flexion)]});
put('c_arm',{title:'골반과 몸통의 회전 속도',desc:'자료 제공자 계산',unit:'°/s',series:[s('골반',A.pelvis_velo),s('몸통',A.torso_velo)]});
put('c_arm',{title:'팔꿈치 폄 · 어깨 내회전 속도',desc:'자료 제공자 계산',unit:'°/s',series:[s('팔꿈치',A.elbow_ext_velo),s('어깨',A.shoulder_ir_velo)]});
put('c_arm',{title:'팔꿈치 내반 모멘트',desc:'팔꿈치 안쪽이 벌어지지 않게 버티는 힘',unit:'N·m',series:[s('제공자',A.elbow_varus_Nm),s('검산',A.elbow_varus_check_Nm)]});
put('c_leg',{title:'무릎 굽힘',desc:'IK·RRA 결과',unit:'°',series:[s('뒷다리',L.knee_flexion_r),s('앞다리',L.knee_flexion_l)]});
put('c_leg',{title:'고관절 굽힘',desc:'IK·RRA 결과',unit:'°',series:[s('뒷다리',L.hip_flexion_r),s('앞다리',L.hip_flexion_l)]});
put('c_leg',{title:'땅을 누르는 힘 (위아래)',desc:'반력판 측정',unit:'× 체중',series:[s('뒷발',G.rear_v),s('앞발',G.lead_v)]});
put('c_leg',{title:'땅을 미는 힘 (앞뒤)',desc:'+ 는 포수 쪽으로 몸을 보냄, − 는 브레이크',unit:'× 체중',series:[s('뒷발',G.rear_ap),s('앞발',G.lead_ap)]});
put('c_leg',{title:'고관절 폄 모멘트',desc:'+ 는 엉덩이를 펴는 쪽',unit:'N·m/kg',series:[s('뒷다리',N.hip_ext_r),s('앞다리',N.hip_ext_l)]});
put('c_leg',{title:'무릎 폄 모멘트',desc:'+ 는 무릎을 펴는 쪽',unit:'N·m/kg',series:[s('뒷다리',M.knee_extension_r),s('앞다리',M.knee_extension_l)]});
const a={ymin:0,ymax:1,unit:'활성도 0–1'};
put('c_act',{...a,title:'뒷다리: 엉덩이·종아리',desc:'정적 최적화 추정',series:[s('대둔근',X.glut_max_r),s('중둔근',X.glut_med_r),s('가자미근',X.soleus_r)]});
put('c_act',{...a,title:'뒷다리: 허벅지',desc:'정적 최적화 추정',series:[s('광근',X.vasti_r),s('햄스트링',X.hamstrings_r),s('대내전근',X.add_mag_r)]});
put('c_act',{...a,title:'앞다리: 엉덩이',desc:'정적 최적화 추정',series:[s('대둔근',X.glut_max_l),s('중둔근',X.glut_med_l),s('장요근',X.iliopsoas_l)]});
put('c_act',{...a,title:'앞다리: 허벅지',desc:'정적 최적화 추정',series:[s('광근',X.vasti_l),s('햄스트링',X.hamstrings_l),s('대내전근',X.add_mag_l)]});
put('c_act',{...a,title:'허리: 최장근',desc:'정적 최적화 추정',series:[s('오른쪽',T.erector_lt_r),s('왼쪽',T.erector_lt_l)]});
put('c_act',{...a,title:'배: 내복사근',desc:'정적 최적화 추정',series:[s('오른쪽',T.int_obl_r),s('왼쪽',T.int_obl_l)]});
put('c_act',{title:'상한(0.99 이상)에 닿은 근육의 비율',desc:'높을수록 활성도 크기를 믿을 수 없는 구간',ymin:0,ymax:40,unit:'%',series:[s('비율',D.so_saturation.pct_of_muscles)]});
document.getElementById('themeBtn').onclick=()=>{const r=document.documentElement;const dark=r.dataset.theme==='dark'||(!r.dataset.theme&&matchMedia('(prefers-color-scheme: dark)').matches);r.dataset.theme=dark?'light':'dark'};
document.getElementById('copyBtn').onclick=e=>{navigator.clipboard.writeText(JSON.stringify(D)).then(()=>{e.target.textContent='복사됨';setTimeout(()=>e.target.textContent='JSON 복사',1500)}).catch(()=>{e.target.textContent='복사 불가'})};
</script>'''
side=''
if K=='pitch2':
    # the other pitcher's curves on this pitcher's percent axis: start, hands apart, foot contact, maximal external rotation and release are lined up, after release real time is kept
    ev=lambda d,k: [d['source']['cycle']['start_s'],*[json.load(open(HOME/f'pitch/{k}_events.json'))['phases_s'][x] for x in ('hands_apart','foot_contact','mer','release')]]
    a2,a1=ev(D,'pitch2'),ev(D7,'pitch'); c2,c1=D['source']['cycle'],D7['source']['cycle']; t2=np.linspace(c2['start_s'],c2['end_s'],101); t1=np.where(t2<=a2[-1],np.interp(t2,a2,a1),a1[-1]+t2-a2[-1]); tg1=np.linspace(c1['start_s'],c1['end_s'],101)
    reg=lambda v,q=1: [round(float(x)*q,3) for x in np.interp(t1,tg1,np.array([np.nan if x is None else x for x in v],float))]
    P7=D7['poi']; m2,m1=IK['mass_kg'],D7['simulation']['ik']['mass_kg']; L7=mx(D7['grf_BW']['lead_v'])[0]; R7=mx(D7['grf_BW']['rear_v'])[0]
    D['side']={'er':[D['arm']['shoulder_er'],reg(D7['arm']['shoulder_er'])],'ef':[D['arm']['elbow_flexion'],reg(D7['arm']['elbow_flexion'])],'varus':[[None if x is None else round(x/m2,3) for x in D['arm']['elbow_varus_Nm']],reg(D7['arm']['elbow_varus_Nm'],1/m1)],'torso':[D['arm']['torso_velo'],reg(D7['arm']['torso_velo'])],'lead':[G['lead_v'],reg(D7['grf_BW']['lead_v'])],'knee':[D['angles']['knee_flexion_l'],reg(D7['angles']['knee_flexion_l'])]}
    fcbr=lambda d: d['phases'][2]['dur_ms']+d['phases'][3]['dur_ms']
    SR=[('팔 각도 (수평에서)',f'{DEG}°',f'{T7["arm_deg"]}°'),('공 속도',f'{kmh(P["pitch_speed_mph"]):.0f} km/h',f'{kmh(P7["pitch_speed_mph"]):.0f} km/h'),('체중',f'{m2:.0f} kg',f'{m1:.0f} kg'),('몸이 앞으로 나가는 속도 최대',f'{P["max_cog_velo_x"]:.2f} m/s',f'{P7["max_cog_velo_x"]:.2f} m/s'),
     ('공 놓을 때 몸통 옆기울임',f'{P["torso_lateral_tilt_br"]:.0f}°',f'{P7["torso_lateral_tilt_br"]:.0f}°'),('공 놓을 때 몸통 앞숙임',f'{P["torso_anterior_tilt_br"]:.0f}°',f'{P7["torso_anterior_tilt_br"]:.0f}°'),('공 놓을 때 어깨 벌림',f'{AT["br"]["shoulder_abduction"]:.0f}°',f'{D7["at_events"]["br"]["shoulder_abduction"]:.0f}°'),
     ('앞발 닿을 때 팔꿈치 굽힘',f'{P["elbow_flexion_fp"]:.0f}°',f'{P7["elbow_flexion_fp"]:.0f}°'),('어깨 외회전 최대',f'{P["max_shoulder_external_rotation"]:.0f}°',f'{P7["max_shoulder_external_rotation"]:.0f}°'),
     ('팔꿈치 내반 모멘트 최대',f'{P["elbow_varus_moment"]:.0f} N·m',f'{P7["elbow_varus_moment"]:.0f} N·m'),('팔꿈치 내반 모멘트 (체중으로 나눔)',f'{P["elbow_varus_moment"]/m2:.2f} N·m/kg',f'{P7["elbow_varus_moment"]/m1:.2f} N·m/kg'),
     ('앞발로 누르는 힘 최대',f'{lead:.2f} × 체중',f'{L7:.2f} × 체중'),('뒷발로 누르는 힘 최대',f'{rear:.2f} × 체중',f'{R7:.2f} × 체중'),('앞발 닿기 → 공 놓기 동안 앞무릎이 펴진 각도',f'{P["lead_knee_extension_from_fp_to_br"]:.0f}°',f'{P7["lead_knee_extension_from_fp_to_br"]:.0f}°'),('앞발 닿기 → 공 놓기',f'{fcbr(D)} ms',f'{fcbr(D7)} ms')]
    print('side',SR)
    side=f'''<h2>오타니형 투수와 나란히 보기 <span class="tag">Card 07과 비교</span></h2>
<p class="sub">야마모토형 투수는 팔이 더 높고({DEG}°, {T7["arm_deg"]}°) 공은 {kmh(P7["pitch_speed_mph"])-kmh(P["pitch_speed_mph"]):.0f} km/h 느리다. 상체를 숙이고 기울인 정도는 비슷하지만, 야마모토형 투수는 앞발이 닿은 뒤 앞무릎을 {P["lead_knee_extension_from_fp_to_br"]:.0f}° 펴면서 던지고 오타니형 투수는 거의 펴지 않는다({P7["lead_knee_extension_from_fp_to_br"]:.0f}°). 팔꿈치 내반 모멘트는 야마모토형 투수가 {P["elbow_varus_moment"]/P7["elbow_varus_moment"]*100-100:.0f}% 더 크고, 체중으로 나누면 {P["elbow_varus_moment"]/m2/(P7["elbow_varus_moment"]/m1)*100-100:.0f}% 더 크다. <b>각각 한 사람의 공 한 개</b>이므로 차이를 팔 각도 때문이라고 말할 수는 없다.</p>
<div class="tablewrap"><table><tr><th>항목</th><th class="num">야마모토형 투수 ({SPID})</th><th class="num">오타니형 투수 ({D7["source"]["session_pitch"]})</th></tr>
{"".join(f'<tr><td><b>{a}</b></td><td class="num">{b}</td><td class="num">{c}</td></tr>' for a,b,c in SR)}</table></div>
<p class="muted" style="font-size:12px">프로 투수에서도 팔이 높은 그룹이 몸통을 더 기울였다(오버핸드 32 ± 7°, 쓰리쿼터 21 ± 6°, Escamilla 2018). 같은 논문에서 팔꿈치 내반 토크는 팔 높이 그룹 사이에 차이가 없었다(97 ± 11, 94 ± 16 N·m).
아래 그래프는 오타니형 투수의 곡선을 이 투수의 시간에 맞춘 것이다. 두 손 떨어짐, 앞발 닿기, 최대 외회전, 공 놓기가 같은 자리에 오도록 늘이거나 줄였고, 공을 놓은 뒤는 실제 시간 그대로다.</p>
<div class="grid2" id="c_side"></div>'''
    JS=JS.replace("const a={ymin:0,ymax:1,unit:'활성도 0–1'};","""{const C=D.side,p=k=>[s('야마모토형',C[k][0]),s('오타니형',C[k][1])];
put('c_side',{title:'어깨 외회전',desc:'자료 제공자 계산',unit:'°',series:p('er')});
put('c_side',{title:'팔꿈치 굽힘',desc:'자료 제공자 계산',unit:'°',series:p('ef')});
put('c_side',{title:'팔꿈치 내반 모멘트 (체중으로 나눔)',desc:'자료 제공자 계산',unit:'N·m/kg',series:p('varus')});
put('c_side',{title:'몸통 회전 속도',desc:'자료 제공자 계산',unit:'°/s',series:p('torso')});
put('c_side',{title:'앞발이 땅을 누르는 힘',desc:'반력판 측정',unit:'× 체중',series:p('lead')});
put('c_side',{title:'앞무릎 굽힘',desc:'IK·RRA 결과',unit:'°',series:p('knee')});}
const a={ymin:0,ymax:1,unit:'활성도 0–1'};""")
tile=lambda l,v,u: f'<div class="tile"><div class="l">{l}</div><div class="v">{v}<span class="u">{u}</span></div></div>'
tiles=''.join(tile(*x) for x in [('공 속도',f'{kmh(P["pitch_speed_mph"]):.0f}','km/h'),('팔 각도 (수평에서)',f'{DEG}','°'),('어깨 외회전 최대',f'{P["max_shoulder_external_rotation"]:.0f}','°'),('팔꿈치 내반 모멘트 최대',f'{P["elbow_varus_moment"]:.0f}','N·m'),('젖힘 끝 → 공 놓기',f'{PH[3]["dur_ms"]}','ms'),('뒷발로 누르는 힘 최대',f'{rear:.2f}','× 체중'),('앞발로 누르는 힘 최대',f'{lead:.2f}','× 체중'),('내딛는 거리',f'{P["stride_length"]*100:.0f}','% 키')])
HTML=f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>야구 투구 카드 ({TY["ko"]}) · Motion EMG Archive</title>
<meta name="claude:search" content="야구 투구(baseball pitching)를 OpenSim 모델과 OpenBiomechanics 공개 자료(익명 대학 투수 {SPID})로 정리한 동작 해부학 카드 {TY["no"]}. 팔 각도가 {TY["player"]}의 공개 수치와 비슷한 투수를 골랐으며 {WHO} 선수의 측정값이 아님. 투구 6단계, 어깨 외회전, 팔꿈치 내반 모멘트, 지면반력, 정적 최적화 근활성, DiGiovine 1992 팔·어깨 근전도 표, 프로 투수 평균과 비교, 3D 뷰어 링크.">
{css}
</head>
<body>
<div class="wrap">
<header>
 <div>
  <div class="kicker">Motion EMG Archive · Card {TY["no"]}</div>
  <h1>야구 투구 · {TY["ko"]} (Baseball pitch)</h1>
  <p class="sub"><b>{TY["player"]} 선수의 측정값이 아닙니다.</b> 팔 각도가 공개된 수치와 비슷한 <b>익명 대학 투수</b>의 직구 한 개를 공개 자료로 재현했습니다 · 다리·몸통 근육은 모델 계산값 · 던지는 팔 근육은 <b>다른 투수들의 근전도 평균</b>(문헌)</p>
 </div>
 <div style="display:flex;gap:8px;flex-wrap:wrap"><a class="btn" href="{VIEWER}" style="text-decoration:none">3D 뷰어 열기</a>{''.join(f'<a class="btn" href="{SITE}{k}/index.html" style="text-decoration:none">{n}</a>' for k,n in CARDS)}<button class="btn" id="themeBtn">다크/라이트</button><button class="btn" id="copyBtn">JSON 복사</button></div>
</header>

<div class="src">
 <b>재료</b> · 동작 데이터: <b><a href="https://openbiomechanics.org">OpenBiomechanics Project</a></b>(Driveline Baseball, <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/deed.ko">CC BY-NC-SA 4.0</a>) 투구 <b>{SPID}</b>(오른손 대학 투수, 키 {IK["height_m"]:.2f} m, 체중 {IK["mass_kg"]:.0f} kg, 직구 {P["pitch_speed_mph"]} mph) · 마커 45개 360 Hz, 반력판 3개 · 팔 각도·속도·팔꿈치 모멘트는 <b>자료 제공자가 계산한 값</b> ·
 해부학 모델: <b>Rajagopal 2016</b>에 빗장뼈·견갑골 움직임을 더함, 근육 값 Lai 2017 · OpenSim 4.6으로 IK(마커 RMS {IK["ik_rms_cm_mean"]:.1f} cm, 머리 마커 포함) → RRA ×2 → 정적 최적화(SO) · 구간 {dur:.2f} s, 앞발 닿기 {E["foot_contact"]:.0f} %, 공 놓기 {E["release"]:.0f} % · 단계 구분: DiGiovine 1992
</div>

<h2>읽기 전에 <span class="tag">꼭 확인</span></h2>
<ul style="font-size:14px">
 <li><b>왜 {WHO} 본인이 아닌가</b>: 유명 선수의 몸 전체 움직임을 잰 공개 자료는 찾지 못했다. 공개된 것은 팔 각도와 공 속도 같은 몇 가지 수치뿐이다. 그래서 공개 투구 자료에서 {TY["why"]} 투수를 골랐다. 이 카드의 관절각·힘·근활성을 {WHO} 선수의 값으로 읽으면 안 된다. 선수·구단과 관계없는 교육 자료다.</li>
 {TY["form"]}<li><b>머리와 시선</b>: 뷰어의 머리는 머리띠 마커로 잰 방향을 따른다. 앞발이 닿을 때 얼굴은 포수 쪽에서 {abs(HDC["foot_contact"]["gaze_yaw_deg"]):.0f}° 돌아가 있고, 공을 놓을 때는 {abs(HDC["release"]["gaze_yaw_deg"]):.0f}°다. 서 있을 때 정면을 똑바로 봤다고 가정한 값이며, 목뼈 마디마다 나눈 각도는 그림이다. 힘 계산에서는 머리와 몸통을 한 덩어리로 다뤘다.</li>\n <li><b>이 투수의 근전도는 없다</b>: OpenBiomechanics에는 근전도가 들어 있지 않다. 이 카드의 근육 정보는 두 가지이며 성격이 다르다. 다리·몸통은 움직임과 힘에서 거꾸로 계산한 <b>모델 추정</b>이고, 던지는 팔·어깨는 1992년 논문의 투수 56명에서 나온 <b>다른 사람들의 구간 평균</b>이다.</li>
 <li><b>다리·몸통 활성도는 순서만 볼 것</b>: 필요한 힘이 모델 근육의 한계를 넘는 순간이 있다. 앞발이 닿을 무렵({fcs[1]}%)에는 다리·몸통 근육 {SAT["n_muscles"]}개 중 {fcs[0]:.0f}%가, 공을 놓은 뒤({satm[1]}%)에는 {satm[0]:.0f}%가 상한에 닿았다. 근육이 다 만들지 못한 힘(보조 토크)은 고관절에서 최대 {rh:.0f} N·m({rkko}), 허리에서 최대 {lumr:.0f} N·m였다.{TY.get("lumbar_note","")} {'무릎과 발목은 보조 토크 없이 풀렸다.' if rlow<5 else f'앞다리의 무릎과 발목에도 공을 놓은 뒤 최대 {rlow:.0f} N·m가 필요했다.'} 그래서 언제 켜지는지는 참고할 수 있지만 <b>얼마나 켜지는지는 믿지 말 것</b>. {'다른 카드에서 쓴 CMC 계산은 앞다리를 가장 높이 든 자세에서 풀리지 않아 이 카드에는 없다.' if K=='pitch' else '다른 카드에서 쓴 CMC 계산은 하지 않았다. 오타니형 카드(Card 07)에서 풀리지 않아, 두 투수를 같은 방법으로 비교하려고 정적 최적화만 썼다.'}</li>
 <li><b>계산의 오차</b>: 움직임과 측정한 힘이 맞지 않아 남은 힘(잔차)은 RMS {R["FX"]["rms"]:.0f} / {R["FY"]["rms"]:.0f} / {R["FZ"]["rms"]:.0f} N, 모멘트는 {R["MX"]["rms"]:.0f} / {R["MY"]["rms"]:.0f} / {R["MZ"]["rms"]:.0f} N·m(최대 {max(R[k]["max"] for k in ("MX","MY","MZ")):.0f})로 걷기 카드보다 훨씬 크다. 빠른 팔 동작 때문이다.</li>
 <li><b>팔꿈치 모멘트 검산</b>: 같은 마커로 따로 계산하니 최대 {VC["own_peak_Nm"]:.0f} N·m로 제공자 값 {VC["authors_peak_Nm"]:.0f} N·m보다 {(VC["own_peak_Nm"]/VC["authors_peak_Nm"]-1)*100:.0f} % 컸다. 최대가 되는 시각은 {'같았고' if abs(VC['own_peak_s']-VC['authors_peak_s'])<0.004 else f'{abs(VC["own_peak_s"]-VC["authors_peak_s"])*1000:.0f} ms 달랐고'}, 앞발 닿기부터 최대 외회전까지의 곡선은 상관계수 r {VC["r_cocking"]:.2f}로 비슷했다. 카드 본문에는 제공자 값을 쓴다.</li>
 <li><b>어깨 외회전 {P["max_shoulder_external_rotation"]:.0f}°의 뜻</b>: 몸통에 대한 위팔의 회전이다. 어깨관절 하나의 각도가 아니라 견갑골이 뒤로 기우는 움직임과 흉추가 펴지는 움직임이 함께 들어 있다. 진료실에서 잰 외회전 각도와 직접 견주지 말 것.</li>
 <li><b>대학 투수 1명의 공 1개</b>다. 규준치가 아니다.</li>
</ul>

<h2>동작 요약</h2>
<div class="tiles">{tiles}</div>
<div class="phbar"><span>앞발 닿기 전 {E["foot_contact"]:.0f}%</span><span>던지기와 마무리 {100-E["foot_contact"]:.0f}%</span></div>
<div class="phases" id="phases"></div>
<div class="tablewrap"><table>
<tr><th>단계</th><th class="num">구간</th><th class="num">시간</th><th>무슨 일이 일어나나</th></tr>
{''.join(f'<tr><td><b>{p["ko"]}</b></td><td class="num">{p["start"]:.0f}–{p["end"]:.0f}%</td><td class="num">{p["dur_ms"]} ms</td><td>{t}</td></tr>' for p,t in zip(PH,[
 '앞다리를 들어 올리고 뒷다리로 선다. 두 손이 떨어지면 끝난다.',
 f'앞발을 내딛는다. 뒷발이 체중의 {rear:.2f}배로 누르고({ri}%) 앞쪽으로 체중의 {push:.2f}배를 민다({pi}%).',
 f'앞발이 닿을 때 골반이 몸통보다 {P["rotation_hip_shoulder_separation_fp"]:.0f}° 먼저 돌아가 있고, 이어서 둘이 함께 빠르게 돈다. 팔은 뒤에 남아 {P["max_shoulder_external_rotation"]:.0f}°까지 젖혀진다. 팔꿈치 안쪽 부담이 이 구간 끝에서 가장 크다.',
 '젖혀진 팔이 풀리며 공을 놓는다. 투구에서 가장 짧은 단계다.',
 '빠른 팔을 멈춘다. 어깨 뒤쪽 근육이 늘어나면서 버틴다. '+TY['dc_note'],
 TY['ft_table']]))}
</table></div>

<h2>핵심 순간과 근육군 <span class="tag">설명용 · 3D 뷰어 연동</span></h2>
<p class="sub">링크를 누르면 3D 뷰어가 <b>환자 설명 모드</b>로 열리고, 그 순간에서 멈춰 해당 근육군만 색이 남습니다.</p>
<div class="tablewrap"><table>
<tr><th>순간</th><th class="num">동작</th><th>강조 근육군</th><th>쉬운 설명</th><th>뷰어</th></tr>
{km_rows}</table></div>

<h2>{WHO}의 공개 수치 · 프로 투수 평균과 비교</h2>
<div class="tablewrap"><table>
{cmp_rows}
</table></div>
<p class="muted" style="font-size:12px">{TY["pub_src"]} 프로 평균은 Escamilla 2018의 {'오버핸드와 쓰리쿼터 그룹' if K=='pitch2' else '쓰리쿼터 그룹'}(평균 ± 표준편차)이다. 이 논문은 팔 각도를 수직에서 재므로 수평 기준으로 바꿔 적었다.{' 이 투수의 팔은 수직에서 '+str(90-DEG)+'°로 두 그룹의 사이에 있다.' if K=='pitch2' else ''}
<b>각도와 속도를 정의하고 신호를 다듬은 방법이 두 자료에서 다를 수 있다.</b> 특히 어깨 내회전 속도의 큰 차이를 이 투수의 특징으로 읽지 말 것. {WHO}는 이 투수보다 약 {kmh(TY["pub_mph"])-kmh(P["pitch_speed_mph"]):.0f} km/h 빠른 공을 던지므로 몸이 내는 힘과 속도도 다를 것이다.</p>
{side}
<h2>힘이 전달되는 순서</h2>
<p class="sub">몸통이 가장 빠르게 돈 다음 팔꿈치가 펴지고, 마지막에 어깨가 안쪽으로 돈다. 보통은 골반이 몸통보다 먼저 최고 속도에 이르지만(Escamilla 2018: 앞발 닿기~공 놓기 구간의 22%와 46%), <b>이 투수는 두 속도가 {'같은 때' if LAG==0 else f'거의 같은 때({"골반" if LAG>0 else "몸통"}이 {abs(LAG)} ms 먼저)'} 최고였다</b>.{' 골반은 앞발이 닿기 전에도 한 번 빨라졌다가 다시 빨라진다.' if K=='pitch' else ''}</p>
<div class="tablewrap"><table>
<tr><th>부위</th><th class="num">최고 속도 (°/s)</th><th class="num">동작</th><th>공 놓기 기준</th></tr>
{seq_rows}</table></div>

<h2>던지는 팔 <span class="tag">자료 제공자 계산값</span></h2>
<div class="grid2" id="c_arm"></div>

<h2>다리 · 땅을 미는 힘 <span class="tag">반력 측정 · 관절은 OpenSim 계산</span></h2>
<p class="sub">뒷다리는 던지는 팔 쪽(오른쪽), 앞다리는 내딛는 쪽(왼쪽)이다. 앞다리 고관절 폄 모멘트는 최대 {-he:.1f} N·m/kg({hei}%), 앞무릎 폄 모멘트는 {ke:.1f} N·m/kg({kei}%), 뒷다리 발목 저측굴곡 모멘트는 {-pf:.1f} N·m/kg({pfi}%)였다. 공을 놓은 뒤의 고관절 값은 잔차가 커서 크기를 믿기 어렵다.</p>
<div class="grid2" id="c_leg"></div>

<h2>다리·몸통 근활성 추정 <span class="tag">정적 최적화(SO) · 모델 추정 · 측정 근전도 없음</span></h2>
<p class="sub">마지막 그래프가 높은 구간(앞발 닿기 무렵과 공을 놓은 뒤)에서는 활성도의 크기를 읽지 말고 켜지는 때만 볼 것.</p>
<div class="grid2" id="c_act"></div>
<div class="tablewrap"><table>
<tr><th>허리·배 근육</th><th class="num">오른쪽 최대 (시점)</th><th class="num">왼쪽 최대 (시점)</th></tr>
{tr_rows}</table></div>

<h2>던지는 팔·어깨 근전도 <span class="tag">DiGiovine 1992 · 다른 투수들의 평균 · 이 투수의 측정 아님</span></h2>
<p class="sub">부상이 없는 대학·프로 투수 56명에게서 가는 바늘 전극으로 잰 직구 근전도다. 숫자는 맨손 근력검사 최대값에 대한 %(평균 ± 표준편차), 굵은 숫자는 그 근육이 가장 크게 켜진 단계다. 근육마다 잰 사람 수(n)가 다르고 편차가 크다.</p>
<div class="tablewrap"><table>
<tr><th>근육</th><th class="num">n</th>{''.join(f'<th class="num">{p["ko"].split(" (")[0]}</th>' for p in PH)}</tr>
{lit_rows()}</table></div>

<h2>임상 해석 메모</h2>
<ul style="font-size:14px">
 <li><b>팔꿈치 안쪽 부담은 젖힘 끝에서 가장 크다</b>: 내반 모멘트가 {VC["authors_peak_s"]-(D["source"]["cycle"]["start_s"]):.2f}초({(VC["authors_peak_s"]-D["source"]["cycle"]["start_s"])/dur*100:.0f}%), 곧 최대 외회전 직전에 최대였다. 이 힘은 척측측부인대와 안쪽 근육·뼈가 나눠 받으므로 {VC["authors_peak_Nm"]:.0f} N·m 전부가 인대에 걸리는 것은 아니다. Escamilla 2018은 큰 내반 토크의 반복이 척측측부인대 손상으로 이어질 수 있다고 적었다.</li>
 <li><b>가속은 견갑하근·광배근, 감속은 소원근·승모근 하부</b>: 가속 단계에서 견갑하근 위쪽 {lt("subscap_up",3)}%, 광배근 {lt("lat_dorsi",3)}%, 상완삼두근 {lt("triceps",3)}%였고, 감속 단계에서 소원근 {lt("teres_min",4)}%, 승모근 하부 {lt("trap_low",4)}%가 가장 컸다. Escamilla 2009는 소원근이 투수가 자주 아파하는 곳이라고 적었다.</li>
 <li><b>견갑골 근육은 젖힐 때 이미 크게 일한다</b>: 후기 코킹에서 전거근(4번 갈비뼈)이 {lt("serr4",2)}%로 가장 컸다. 전거근 활성이 줄면 견갑골이 제자리를 잡지 못해 충돌과 회전근개 문제가 늘 수 있다(Escamilla 2009).</li>
 <li><b>아래팔 굽힘근이 공 놓을 때 크게 켜진다</b>: 가속 단계에서 요측수근굴근 {lt("fcr",3)}%, 척측수근굴근 {lt("fcu",3)}%였다. 팔꿈치 안쪽을 지나는 근육들이다.</li>
 <li><b>프로와 아마추어의 차이</b>: Gowan 1987에서 프로 투수(7명)는 가속 때 견갑하근과 광배근을 크게 쓰고 극상근·상완이두근은 덜 썼다. 아마추어(6명)는 반대로 극상근·상완이두근을 더 크게 썼다. 인원이 적은 연구다.</li>
 <li><b>다리와 몸통도 함께 볼 것</b>: Escamilla 2009는 다리 힘이 약하거나 지치면 어깨에 걸리는 부담이 늘 수 있다고 보았지만, 더 연구가 필요하다고 덧붙였다. 실제 다리 근전도는 Campbell 2010이 투수 11명에서 쟀고 뒷다리 38~172 %MVIC, 앞다리 23~170 %MVIC로 컸다(초록 기준).</li>
 <li>교육용 자료이며 진단이나 투구 교정의 기준으로 쓰지 말 것.</li>
</ul>

<h2>참고문헌</h2>
<ol style="font-size:13px">
 <li>Driveline Baseball Research and Development, Boddy K. The OpenBiomechanics Project (OBP) [dataset]. <a href="https://openbiomechanics.org">openbiomechanics.org</a> · <a href="https://github.com/drivelineresearch/openbiomechanics">GitHub</a> · CC BY-NC-SA 4.0 — 이 카드의 동작·반력·팔 자료.</li>
 <li>DiGiovine NM, Jobe FW, Pink M, Perry J. An electromyographic analysis of the upper extremity in pitching. <i>J Shoulder Elbow Surg</i>. 1992;1(1):15-25. <a href="https://doi.org/10.1016/S1058-2746%2809%2980011-6">doi:10.1016/S1058-2746(09)80011-6</a> — 팔·어깨 근전도 표와 6단계 구분.</li>
 <li>Escamilla RF, Slowik JS, Diffendaffer AZ, Fleisig GS. Differences Among Overhand, 3-Quarter, and Sidearm Pitching Biomechanics in Professional Baseball Players. <i>J Appl Biomech</i>. 2018;34(5):377-385. <a href="https://doi.org/10.1123/jab.2017-0211">doi:10.1123/jab.2017-0211</a> — 프로 쓰리쿼터 투수 평균.</li>
 <li>Escamilla RF, Andrews JR. Shoulder muscle recruitment patterns and related biomechanics during upper extremity sports. <i>Sports Med</i>. 2009;39(7):569-90. <a href="https://doi.org/10.2165/00007256-200939070-00004">doi:10.2165/00007256-200939070-00004</a></li>
 <li>Gowan ID, Jobe FW, Tibone JE, Perry J, Moynes DR. A comparative electromyographic analysis of the shoulder during pitching. Professional versus amateur pitchers. <i>Am J Sports Med</i>. 1987;15(6):586-90. <a href="https://doi.org/10.1177/036354658701500611">doi:10.1177/036354658701500611</a></li>
 <li>Campbell BM, Stodden DF, Nixon MK. Lower extremity muscle activation during baseball pitching. <i>J Strength Cond Res</i>. 2010;24(4):964-71. <a href="https://doi.org/10.1519/JSC.0b013e3181cb241b">doi:10.1519/JSC.0b013e3181cb241b</a> — 초록만 확인.</li>
 <li>Rajagopal A, Dembia CL, DeMers MS, Delp DD, Hicks JL, Delp SL. Full-Body Musculoskeletal Model for Muscle-Driven Simulation of Human Gait. <i>IEEE Trans Biomed Eng</i>. 2016;63(10):2068-79. <a href="https://doi.org/10.1109/TBME.2016.2586891">doi:10.1109/TBME.2016.2586891</a></li>
 <li>Lai AKM, Arnold AS, Wakeling JM. Why are Antagonist Muscles Co-activated in My Simulation? <i>Ann Biomed Eng</i>. 2017;45(12):2762-74. <a href="https://doi.org/10.1007/s10439-017-1920-7">doi:10.1007/s10439-017-1920-7</a></li>
 {re.sub(r"— .*?(?=</li>)","— 체간 근육 다발.",re.search(r"<li>Bruno AG.*?</li>",base,re.S).group(0)) if re.search(r"<li>Bruno AG",base) else ""}
 <li>BodyParts3D, The Database Center for Life Science (DBCLS). <a href="https://lifesciencedb.jp/bp3d/">lifesciencedb.jp/bp3d</a> · CC BY-SA 2.1 JP — 3D 뷰어의 근육·뼈 모양.</li>
</ol>

<h2>이 카드를 다시 만들려면</h2>
<p style="font-size:14px">저장소의 <b>pitch/README.md</b>에 순서가 있다. 원자료는 저장소에 넣지 않았으므로 OpenBiomechanics에서 직접 받아야 한다.</p>

<footer><b>라이선스</b> · 이 카드의 투구 자료(표·그래프 수치·뷰어의 움직임)는 OpenBiomechanics Project의 자료를 바꿔 만든 것이라 <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/deed.ko">CC BY-NC-SA 4.0</a>을 따른다: 출처를 밝히고, <b>비영리로만</b>, 같은 조건으로 나눌 수 있다. 원자료의 안내에 따르면 비영리 조건은 <b>이윤을 목적으로 하는 개인사업자</b>에게도 적용되므로, 유료 진료·레슨·강의에 쓰려면 먼저 자료 제공자에게 확인할 것. 프로 스포츠 구단이나 금융 분석 회사에 속한 사람은 별도 허가 없이 어떤 용도로도 쓸 수 없다. 사이트의 다른 카드와 조건이 다르다. 근육·뼈 모양은 BodyParts3D의 CC BY-SA 2.1 JP를 따른다. {TY["player"]} 선수와 소속 구단은 이 자료와 관계가 없다.</footer>
</div>
<div class="tip" id="tip"></div>
<script id="data" type="application/json">{json.dumps(D,ensure_ascii=False).replace('</','<'+chr(92)+'/')}</script>
{JS}
</body>
</html>
'''
(HOME/f'card_{K}').mkdir(exist_ok=True); (HOME/f'card_{K}/index.html').write_text(HTML,encoding='utf-8'); print('pitch card',len(HTML)); print('sequence',seq_rows); print('reserve',rh,rkko,'sat',satm,'lumbar',lumr,'low',rlow)
