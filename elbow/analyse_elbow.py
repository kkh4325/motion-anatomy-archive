"""Elbow varus moment of 100 pitchers (OpenBiomechanics Project, Driveline Baseball, CC BY-NC-SA 4.0) -> elbow/elbow_100.json.
usage: python3 -I elbow/analyse_elbow.py <full_sig dir> <poi dir>   (raw files are not in this repository)
Only group results are written. One value (or curve) per pitcher first, then the group."""
import csv,sys,json,collections,math
import numpy as np
SIG,POI=sys.argv[1:3]
P={r['session_pitch']:r for r in csv.DictReader(open(POI+'/poi_metrics.csv'))}
M={r['session_pitch']:r for r in csv.DictReader(open(POI+'/metadata.csv'))}
def load(f,cols):
    r=csv.reader(open(f'{SIG}/{f}')); h=next(r); ix=[h.index(c) for c in cols]; d=collections.defaultdict(list)
    for x in r: d[x[0]].append([float(x[i]) if x[i] not in('','NA') else np.nan for i in ix])
    return {k:np.array(v) for k,v in d.items()}
EV=['fp_10_time','fp_100_time','MER_time','BR_time','MIR_time']
F=load('forces_moments.csv',['time','elbow_moment_y'])
A=load('joint_angles.csv',['time','elbow_angle_x','shoulder_angle_z','shoulder_angle_y']+EV)
T=np.arange(-150,61,5)                       # ms from maximal external rotation (MER)
Q=collections.defaultdict(list); skip=collections.Counter()
for k in P:
    f,a=F[k],A[k]; fc,mer,br=a[0,5:8]
    if np.isnan(a[0,5:8]).any(): skip['no foot-contact time']+=1; continue
    if not 0.05<mer-fc<0.25: skip['foot contact not 50-250 ms before MER']+=1; continue
    w=(f[:,0]>=fc)&(f[:,0]<=br); i=np.where(w)[0][np.nanargmax(f[w,1])]
    if abs(f[i,1]-float(P[k]['elbow_varus_moment']))>1: skip['peak differs from the provider value']+=1; continue
    at=lambda s,c,t: float(np.interp(t,s[:,0],s[:,c]))
    tp=f[i,0]; g=np.linspace(fc,br,400); v=np.interp(g,f[:,0],f[:,1])
    m,h=float(M[k]['session_mass_kg']),float(M[k]['session_height_m'])
    x=dict(peak=f[i,1],mass=m,height=h,mh=m*h,speed=float(P[k]['pitch_speed_mph'])*.44704*3.6,norm=f[i,1]/(m*9.81*h)*100,perkg=f[i,1]/m,
      t_peak_mer=(tp-mer)*1e3,t_peak_br=(br-tp)*1e3,fc_mer=(mer-fc)*1e3,mer_br=(br-mer)*1e3,fc_peak=(tp-fc)*1e3,
      at_fc=at(f,1,fc),at_mer=at(f,1,mer),at_br=at(f,1,br),mean_lc=float(v[g<=mer].mean()),mean_ac=float(v[g>mer].mean()),above50=float((v>50).mean()*(br-fc)*1e3),above80=float((v>.8*f[i,1]).mean()*(br-fc)*1e3),
      flex_peak=at(a,1,tp),er_peak=at(a,2,tp),abd_peak=at(a,3,tp),flex_fc=at(a,1,fc),flex_br=at(a,1,br))
    for c in('max_shoulder_external_rotation','elbow_flexion_fp','shoulder_external_rotation_fp','shoulder_abduction_fp','torso_lateral_tilt_br','lead_knee_extension_angular_velo_max','max_elbow_extension_velo','elbow_flexion_mer','max_torso_rotational_velo'):
        x[c]=float(P[k][c]) if P[k][c] not in('','NA') else np.nan
    cv=lambda s,c: np.interp(mer+T/1e3,s[:,0],s[:,c],right=np.nan)
    x['_c']=np.array([cv(f,1),cv(a,1),cv(a,2)]); Q[M[k]['user']].append(x)
U=sorted(Q); K=[c for c in Q[U[0]][0] if c!='_c']
B={c:np.array([np.nanmean([x[c] for x in Q[u]]) for u in U]) for c in K}
C=np.array([np.nanmean([x['_c'] for x in Q[u]],0) for u in U])
n=len(U); npit=sum(map(len,Q.values()))
r=lambda a,b:(lambda o:float(np.corrcoef(a[o],b[o])[0,1]))(~np.isnan(a)&~np.isnan(b))
def ci(a,b,seed=1):
    g=np.random.default_rng(seed); s=[r(a[i],b[i]) for i in g.integers(0,len(a),(4000,len(a)))]; return [round(float(q),2) for q in np.percentile(s,[2.5,97.5])]
S=lambda c:dict(mean=round(float(np.nanmean(B[c])),2),sd=round(float(np.nanstd(B[c],ddof=1)),2),min=round(float(np.nanmin(B[c])),1),max=round(float(np.nanmax(B[c])),1),median=round(float(np.nanmedian(B[c])),1))
between={c:dict(r=round(r(B[c],B['peak']),2),ci=ci(B[c],B['peak'])) for c in('speed','mass','height','mh')}
form={c:dict(r=round(r(B[c],B['norm']),2),ci=ci(B[c],B['norm'])) for c in K if c in('speed','max_shoulder_external_rotation','elbow_flexion_fp','shoulder_external_rotation_fp','shoulder_abduction_fp','torso_lateral_tilt_br','lead_knee_extension_angular_velo_max','max_elbow_extension_velo','elbow_flexion_mer','max_torso_rotational_velo')}
# same pitcher: deviations from the pitcher's own mean, >=3 pitches
ds=[];dp=[];rng=[];spread=[];sl=[]
for u in U:
    if len(Q[u])<3: continue
    s=np.array([x['speed'] for x in Q[u]]);p=np.array([x['peak'] for x in Q[u]]); ds+=list(s-s.mean());dp+=list(p-p.mean());rng.append(np.ptp(s));spread.append(np.ptp(p)/p.mean()*100)
ds,dp=np.array(ds),np.array(dp); within=dict(pitchers=len(rng),pitches=len(ds),r=round(float(np.corrcoef(ds,dp)[0,1]),2),slope_Nm_per_kmh=round(float((ds@dp)/(ds@ds)),2),speed_range_kmh_median=round(float(np.median(rng)),1),peak_range_pct_median=round(float(np.median(spread)),1))
b=np.polyfit(B['speed'],B['peak'],1)
o=np.argsort(B['speed']); X=np.c_[B['speed'],B['mh'],np.ones(n)]; co,_,_,_=np.linalg.lstsq(X,B['peak'],rcond=None); R2=1-((B['peak']-X@co)**2).sum()/((B['peak']-B['peak'].mean())**2).sum()
lev=collections.Counter(M[k]['playing_level'] for k in {M[k]['user']:k for k in P if M[k]['user'] in Q}.values())
rd=lambda a,d=1:[None if np.isnan(z) else round(float(z),d) for z in a]
out=dict(source='OpenBiomechanics Project, Driveline Baseball, CC BY-NC-SA 4.0',pitchers=n,pitches=npit,skipped=dict(skip),levels=dict(lev),
 summary={c:S(c) for c in K},peak_before_mer=int((B['t_peak_mer']<0).sum()),peak_over_cadaver_37=int((B['peak']>36.9).sum()),
 between=between,between_slope_Nm_per_kmh=round(float(b[0]),2),model_speed_size_R2=round(float(R2),2),form_vs_normalised=form,within=within,
 t_ms=T.tolist(),curve={nm:dict(mean=rd(np.nanmean(C[:,j],0)),sd=rd(np.nanstd(C[:,j],0,ddof=1))) for j,nm in enumerate(('varus_Nm','elbow_flexion','shoulder_er'))},
 # binned scatter only: pitchers in speed quintiles (no single pitcher is listed)
 speed_fifths=[dict(n=len(q),speed=round(float(B['speed'][q].mean()),1),peak=round(float(B['peak'][q].mean()),1),lo=round(float(B['peak'][q].min()),1),hi=round(float(B['peak'][q].max()),1),sd=round(float(B['peak'][q].std(ddof=1)),1)) for q in np.array_split(o,5)])
json.dump(out,open(__file__.rsplit('/',1)[0]+'/elbow_100.json','w'),ensure_ascii=False,indent=1)
for k,v in out.items():
    if k not in('curve','summary'): print(k,v)
for c,v in out['summary'].items(): print(c,v)
print(out['curve']['varus_Nm']['mean'])
# joint centres of one pitch for the moving figure (the pitch already shown on card 07), 5-ms steps, metres
r_=csv.reader(open(SIG+'/landmarks.csv')); h=next(r_); d=np.array([[float(z) if z else np.nan for z in a[1:]] for a in r_ if a[0]=='2859_2']); h=h[1:]
mer=d[0,h.index('MER_time')]; J=['shoulder_jc','elbow_jc','wrist_jc','hand_jc','glove_shoulder_jc','glove_elbow_jc','glove_wrist_jc','rear_hip','rear_knee_jc','rear_ankle_jc','lead_hip','lead_knee_jc','lead_ankle_jc','thorax_prox']
fr=[[[round(float(np.interp(mer+t/1e3,d[:,0],d[:,h.index(f'{j}_{c}')])),2) for c in 'xyz'] for j in J] for t in T]
json.dump(dict(source='OpenBiomechanics Project pitch 2859_2 (college pitcher), CC BY-NC-SA 4.0; resampled',t_ms=T.tolist(),joints=J,fc_ms=round((d[0,h.index('fp_100_time')]-mer)*1e3),br_ms=round((d[0,h.index('BR_time')]-mer)*1e3),frames=fr),open(__file__.rsplit('/',1)[0]+'/figure_pitch.json','w'),separators=(',',':'))
