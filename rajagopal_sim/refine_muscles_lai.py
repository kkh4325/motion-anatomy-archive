"""Port the muscle refinements of Lai 2017 / Uhlrich 2022 (RajagopalLaiUhlrich2023.osim, github.com/opensim-org/opensim-models, Models/Rajagopal) to a scaled
Rajagopal 2016 subject model. Needed for movements with deep hip and knee flexion (sit-to-stand): the 2016 muscles produce excessive passive force there and CMC
then co-activates antagonists (Lai AKM, Arnold AS, Wakeling JM. Ann Biomed Eng 2017;45:2762, doi 10.1007/s10439-017-1920-7).
Per muscle: optimal fibre length and tendon slack length are multiplied by the generic 2023/2016 ratio, passive strain is copied, changed path points and wrapping
surfaces are copied from the 2023 generic model and multiplied by the subject's segment scale factors. Max isometric force, vmax and all bodies/joints/masses stay.
usage: python3 refine_muscles_lai.py <generic_2016.osim> <RajagopalLaiUhlrich2023.osim> <scale summary json> <subject in.osim> <subject out.osim>"""
import re,sys,json
G,R,SC,I,O=sys.argv[1:6]; rd=lambda p: open(p,encoding='utf-8',errors='replace').read()
g,r,s=rd(G),rd(R),rd(I); scales=json.load(open(SC))['scales']; MT='Millard2012EquilibriumMuscle'
def blocks(x,tag): return {m.group(1):m for m in re.finditer(rf'<{tag} name="([^"]+)">(.*?)</{tag}>',x,re.S)}
def val(b,k): return float(re.search(rf'<{k}>\s*([^<]+?)\s*</{k}>',b).group(1))
def setv(b,k,v): b2,n=re.subn(rf'(<{k}>)[^<]*(</{k}>)',lambda m:f'{m.group(1)}{v:.12g}{m.group(2)}',b,count=1); assert n==1,k; return b2
nums=lambda t:[float(x) for x in t.split()]
mg,mr,ms=blocks(g,MT),blocks(r,MT),blocks(s,MT); PT=r'(<(?:PathPoint|ConditionalPathPoint) name="[^"]+">.*?</(?:PathPoint|ConditionalPathPoint)>)'
def body_of(p):
    b=re.search(r'<(?:socket_parent_frame|socket_parent_frame_connectee_name|body)>\s*([^<]+?)\s*</',p).group(1); return b.split('/')[-1]
log=[]; out=s
for n,m in ms.items():
    if n not in mg or n not in mr: continue
    a,b,c=mg[n].group(2),mr[n].group(2),m.group(2); new=c; ch=[]
    for k in ('optimal_fiber_length','tendon_slack_length'):
        f=val(b,k)/val(a,k)
        if abs(f-1)>1e-4: new=setv(new,k,val(c,k)*f); ch.append(f'{k[:3]} x{f:.3f}')
    fr=re.search(r'<FiberForceLengthCurve.*?</FiberForceLengthCurve>',b,re.S).group(0)
    for k in ('strain_at_zero_force','strain_at_one_norm_force','stiffness_at_low_force','stiffness_at_one_norm_force','curviness'):
        f0=val(fr,k)
        if f'<{k}>' in new:
            i=new.index('<FiberForceLengthCurve'); j=new.index('</FiberForceLengthCurve>'); 
            if abs(val(new[i:j],k)-f0)>1e-3: ch.append(f'{k} {f0:.2f}')
            new=new[:i]+setv(new[i:j],k,f0)+new[j:]
    pa,pb,pc=re.findall(PT,a,re.S),re.findall(PT,b,re.S),re.findall(PT,new,re.S); assert len(pa)==len(pb)==len(pc),(n,len(pa),len(pb),len(pc))
    for x,y,z in zip(pa,pb,pc):
        lx,ly=[nums(re.search(r'<location>([^<]+)',q).group(1)) for q in (x,y)]
        if max(abs(u-v) for u,v in zip(lx,ly))>1e-4:
            bd=body_of(z); q=[v*k for v,k in zip(ly,scales[bd])]; new=new.replace(z,re.sub(r'<location>[^<]+',f'<location>{q[0]:.10g} {q[1]:.10g} {q[2]:.10g}',z)); ch.append(f'point {bd} moved {1000*max(abs(u-v) for u,v in zip(lx,ly)):.0f} mm')
    wa,wb=[re.findall(r'<wrap_object>([^<]+)<',q) for q in (a,b)]
    for u,v in zip(wa,wb):
        if u!=v: assert new.count(f'<wrap_object>{u}<')==1; new=new.replace(f'<wrap_object>{u}<',f'<wrap_object>{v}<'); ch.append(f'wrap {u}->{v}')
    if ch: out=out.replace(m.group(0),m.group(0).replace(c,new)); log.append((n,ch))
# wrapping cylinders: changed or new ones, scaled like the ScaleTool does (translation by axis; radius and length by the mean factor: segments are scaled uniformly here except the pelvis)
wg,wr,wsb=blocks(g,'WrapCylinder'),blocks(r,'WrapCylinder'),blocks(out,'WrapCylinder'); key=lambda b:[round(x,4) for t in ('xyz_body_rotation','translation','radius','length') for x in nums(re.search(rf'<{t}>([^<]+)',b).group(1))]
def scaled(b,bd):
    k=scales[bd]; f=sum(k)/3; t=[v*q for v,q in zip(nums(re.search(r'<translation>([^<]+)',b).group(1)),k)]
    b=re.sub(r'<translation>[^<]+',f'<translation>{t[0]:.10g} {t[1]:.10g} {t[2]:.10g}',b); b=setv(b,'radius',val(b,'radius')*f); return setv(b,'length',val(b,'length')*f)
def owner(x,pos): return re.findall(r'<Body name="([^"]+)">',x[:pos])[-1]
for n,m in wr.items():
    bd=owner(r,m.start())
    if n in wg:
        if n in wsb and key(wg[n].group(2))!=key(m.group(2)): out=out.replace(wsb[n].group(0),scaled(m.group(0),bd)); log.append((n,[f'wrap changed ({bd})']))
    else:
        i=out.index(f'<Body name="{bd}">'); j=out.index('<objects>',out.index('<WrapObjectSet',i)); assert j<out.index('</Body>',i); out=out[:j+9]+'\n'+scaled(m.group(0),bd)+out[j+9:]; log.append((n,[f'wrap added ({bd})']))
out=out.replace('<Mesh name','<Mesh name'); open(O,'w',encoding='utf-8').write(out)
for n,c in log:
    if not n.endswith('_l'): print(f'{n:22s}',', '.join(c))
json.dump({'source':'RajagopalLaiUhlrich2023.osim (opensim-org/opensim-models)','changes':{n:c for n,c in log}},open(O.replace('.osim','_lai_changes.json'),'w'),indent=1)
