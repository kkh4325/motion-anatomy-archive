import numpy as np, pandas as pd, json, re, xml.etree.ElementTree as ET
base='/tmp/claude-0/s/229636618750/scratchpad/dl/opensim-models/'
def read_sto(p):
    lines=open(p).readlines()
    i=[k for k,l in enumerate(lines) if l.strip()=='endheader'][0]
    hdr=lines[i+1].strip().split('\t')
    data=np.array([[float(x) for x in l.split()] for l in lines[i+2:] if l.strip()])
    return pd.DataFrame(data,columns=hdr)
G='Pipelines/Gait2392_Simbody/'
grf=read_sto(base+G+'subject01_walk1_grf.mot')
ik=read_sto(base+G+'subject01_walk1_ik.mot')
idn=read_sto(base+G+'OutputReference/ResultsInverseDynamics/InverseDynamicsOutput.sto')
st=read_sto(base+G+'OutputReference/ResultsCMC/subject01_walk1_states.sto')
# subject mass
osim=open(base+'Models/Gait2392_Simbody/subject01_simbody_adjusted.osim').read()
mass=sum(float(m) for m in re.findall(r'<mass>([^<]+)</mass>',osim))
HS1,TO,HS2=0.607,1.423,1.840
cyc=HS2-HS1; stance_pct=round((TO-HS1)/cyc*100,1)
pct=np.arange(0,101)
tgrid=HS1+pct/100*cyc
def interp(df,col,tg=tgrid):
    t=df.time.values; v=df[col].values
    out=np.interp(tg,t,v,left=np.nan,right=np.nan)
    out[(tg<t.min())|(tg>t.max())]=np.nan
    return [None if np.isnan(x) else round(float(x),2) for x in out]
angles={ 'pelvis_tilt':interp(ik,'pelvis_tilt'),'hip_flexion':interp(ik,'hip_flexion_r'),
  'hip_adduction':interp(ik,'hip_adduction_r'),'knee_flexion':[None if x is None else round(-x,2) for x in interp(ik,'knee_angle_r')],
  'ankle_dorsiflexion':interp(ik,'ankle_angle_r'),'subtalar':interp(ik,'subtalar_angle_r')}
BW=mass*9.81
grfn={'vertical':[round(x/BW,3) if x is not None else None for x in interp(grf,'ground_force_vy')],
      'anteroposterior':[round(x/BW,3) if x is not None else None for x in interp(grf,'ground_force_vx')]}
# moments: ID sign conventions = generalized coordinate; knee_angle is negative for flexion so knee moment positive=extension? coordinate moment acts along +coordinate; +knee_angle = extension direction in gait2392 (knee_angle 0 extended, negative flexed) so +moment = extension moment. hip_flexion +=flexion moment; ankle +=dorsiflexion moment.
mom={'hip_flexion_moment':[None if x is None else round(x/mass,3) for x in interp(idn,'hip_flexion_r_moment')],
     'knee_extension_moment':[None if x is None else round(x/mass,3) for x in interp(idn,'knee_angle_r_moment')],
     'ankle_dorsiflexion_moment':[None if x is None else round(x/mass,3) for x in interp(idn,'ankle_angle_r_moment')]}
musc={'glut_max':['glut_max1_r','glut_max2_r','glut_max3_r'],'glut_med':['glut_med1_r','glut_med2_r','glut_med3_r'],
 'iliopsoas':['iliacus_r','psoas_r'],'rect_fem':['rect_fem_r'],'vasti':['vas_med_r','vas_int_r','vas_lat_r'],
 'hamstrings':['semimem_r','semiten_r','bifemlh_r'],'bifemsh':['bifemsh_r'],'gastroc':['med_gas_r','lat_gas_r'],'soleus':['soleus_r'],
 'tib_ant':['tib_ant_r'],'tib_post':['tib_post_r'],'peroneals':['per_long_r','per_brev_r'],'add_mag':['add_mag1_r','add_mag2_r','add_mag3_r'],'tfl':['tfl_r']}
act={}
for k,cols in musc.items():
    arr=np.mean([np.array([np.nan if x is None else x for x in interp(st,c+'.activation')]) for c in cols],axis=0)
    act[k]=[None if np.isnan(x) else round(float(x),3) for x in arr]
phases=[('IC','Initial contact',0,2),('LR','Loading response',2,12),('MSt','Mid stance',12,31),('TSt','Terminal stance',31,50),
        ('PSw','Pre-swing',50,62),('ISw','Initial swing',62,75),('MSw','Mid swing',75,87),('TSw','Terminal swing',87,100)]
phase_act={}
for ab,_,a,b in phases:
    phase_act[ab]={k:round(float(np.nanmean([x for x in v[a:b+1] if x is not None])),3) for k,v in act.items()}
# Rajagopal muscle params
root=ET.parse(base+'Models/Rajagopal/Rajagopal2016.osim').getroot()
params=[]
for m in root.iter('Millard2012EquilibriumMuscle'):
    n=m.get('name')
    if not n.endswith('_r'): continue
    g=lambda tag: float(m.find(tag).text)
    pts=[p for p in m.iter() if p.tag in ('PathPoint','ConditionalPathPoint','MovingPathPoint')]
    frames=[p.find('socket_parent_frame').text.split('/')[-1] for p in pts]
    params.append({'muscle':n[:-2],'Fmax_N':round(g('max_isometric_force'),1),'Lopt_m':round(g('optimal_fiber_length'),4),
      'Lts_m':round(g('tendon_slack_length'),4),'penn_deg':round(np.degrees(g('pennation_angle_at_optimal')),1),
      'origin':frames[0],'insertion':frames[-1],'n_points':len(pts)})
out={'source':{'model_anatomy':'Rajagopal2016.osim (opensim-models repo, OpenSim 4.5 format)',
  'gait_trial':'gait2392 example subject01_walk1 (OpenSim distribution), right leg cycle',
  'subject_mass_kg':round(mass,1),'cycle':{'HS':HS1,'TO':TO,'HS_next':HS2,'duration_s':round(cyc,3),'stance_pct':stance_pct},
  'id_coverage_pct':int(100*(idn.time.max()-HS1)/cyc)},
 'pct':pct.tolist(),'angles':angles,'grf_BW':grfn,'moments_Nm_per_kg':mom,'activation':act,'phase_activation':phase_act,
 'phases':[{'abbr':a,'name':n,'start':s,'end':e} for a,n,s,e in phases],'rajagopal_muscles':params}
json.dump(out,open('work/gait_card_data.json','w'),ensure_ascii=False)
print('mass',round(mass,1),'cycle',round(cyc,3),'stance%',stance_pct,'ID coverage',out['source']['id_coverage_pct'])
for k in ['hip_flexion','knee_flexion','ankle_dorsiflexion']:
    v=[x for x in angles[k] if x is not None]; print(k,'min',min(v),'max',max(v))
for k,v in mom.items():
    vv=[x for x in v if x is not None]; print(k,'min',min(vv),'max',max(vv),'n',len(vv))
print('grf peak',max(grfn['vertical']))
for ab in phase_act: print(ab,sorted(phase_act[ab].items(),key=lambda x:-x[1])[:4])
print(len(params),'muscles'); print([p for p in params if p['muscle'] in ('soleus','glmax1','vaslat','tibant')])
