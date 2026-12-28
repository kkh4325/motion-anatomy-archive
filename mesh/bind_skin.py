import os
"""Trunk / shoulder / arm muscles (BodyParts3D) bound to the Rajagopal bodies with 2-body linear blend skinning, plus
BodyParts3D display bones for the torso and arms (rigid, body-local). Writes viewer/muscles_skin.json.
Per muscle vertex: positions in body A and body B frames, normals in both frames, weight of A (uint8), body ids (uint8)."""
import numpy as np, trimesh, json, base64, time
from scipy.spatial import cKDTree
import fast_simplification
BP='/tmp/claude-0/s/229636618750/scratchpad/dl/bp3d/assets/BodyParts3D_data/stl/'
M=np.array([[0,-1,0],[0,0,1],[-1,0,0]],float)*0.001
rest=json.load(open(os.environ.get('GC_REST','/home/user/gait-card/rajagopal_sim/rest_pose.json')))
BT={k:np.array(v) for k,v in json.load(open(os.environ.get('GC_MESHDIR','/home/user/gait-card/mesh')+'/bone_transforms.json')).items() if not k.startswith('_')}
def load(f):
    m=trimesh.load(BP+(f'{f}.stl' if str(f).startswith('BP') else f'FMA{f}.stl'),force='mesh'); m.vertices=m.vertices@M.T; return m
def body_RT(name):
    b=rest['bodies'][name]; return np.array(b['R']),np.array(b['p'])
def mirror(v): v=v.copy(); v[:,2]*=-1; return v
def decimate(m,target):
    if len(m.faces)>target:
        pts,fcs=fast_simplification.simplify(m.vertices.astype(np.float64),m.faces.astype(np.int64),target_count=int(target))
        m=trimesh.Trimesh(pts,fcs,process=True)
    m.remove_unreferenced_vertices(); return m
SKULL=[52734,52788,52789,52735,52738,52739,52736,52748,53649,53650,52892,52893,53647,53648,52740,52749]
SPINE=[12519,12520,12521,12522,12523,12524,12525,9165,9187,9209,9248,9922,9945,9968,9991,10014,10037,10059,10081,13072,13073,13074,13075,13076]
RIBS_R=[7857,7882,7909,7957,8066,8175,8229,8283,8364,8445,8531,8533]; RIBS_L=[7987,8012,8039,8148,8093,8202,8256,8310,8391,8472,8532,8534]
STERNUM=[7486,7487,7488]; CART=['BP28','BP24']; SCAP=[13395,13396]; CLAV=[13322,13323]
HAND=[24435,24437,24439,24441,24443,23725,24446,24448,24464,24466,24468,24470,24472,24450,24451,24452,24453,24454,24455,24456,24457,24458,24459,24460,24461,24462,24463]
TOES=[43253,32634,32636,32638,32640,32642,32644,32646,230986,32650,32652,32654,32656,32658]
BONE_GROUPS={'pelvis':[16586,16202],'torso':SPINE+RIBS_R+RIBS_L+STERNUM+CART+SCAP+CLAV+SKULL,'humerus_r':[23130],'ulna_r':[23467],'radius_r':[23464],'hand_r':HAND,'femur_r':[24474],'tibia_r':[24477,24480],'calcn_r':[24497,24528,24500,24521,24507,24509,24511,24513,24515],'toes_r':TOES}
# GC_GIRDLE=1 (pitching): the model has collarbone + shoulder blade as a separate body per side (scapula_r/l). In the rest pose it coincides with the torso, so the
# torso registration is used for it; muscles that start or end on the girdle are skinned to it instead of the torso.
GIRDLE=os.environ.get('GC_GIRDLE')=='1'
if GIRDLE:
    BONE_GROUPS['torso']=[f for f in BONE_GROUPS['torso'] if f not in SCAP+CLAV]; BONE_GROUPS['scapula_r']=[13395,13322]; BT['scapula_r']=BT['torso']
t0=time.time()
bone_src={}
for g,ids in BONE_GROUPS.items():
    bone_src[g]=[load(f) for f in ids]
bone_trees={g:cKDTree(trimesh.util.concatenate(ms).sample(60000 if g=='torso' else 30000)) for g,ms in bone_src.items()}
print('bone trees built',round(time.time()-t0,1),'s',flush=True)
# ---------------- muscles ----------------

# ---------------- synthetic plantar aponeurosis (BodyParts3D has no plantar fascia mesh) ----------------
def synth_plantar_fascia():
    """Five slips from the plantar surface of the calcaneal tuberosity to the metatarsal heads and on to the proximal
    phalanx bases (right foot, BodyParts3D frame after M: x forward, y up, z lateral). Each slip is a 1.5 mm slab laid
    1.5 mm under the plantar envelope of the BodyParts3D foot bones and intrinsic muscles, so it hugs the sole like the real
    aponeurosis (superficial to flexor digitorum brevis) and stretches when the toes extend (windlass) because its distal
    part is skinned to the toes body. Dimensions follow the bones themselves; the geometry is schematic, not a scan."""
    bone_ids=[24497,24528,24500,24521,24507,24509,24511,24513,24515,43253,32634,32636,32638,32640]
    bones={k:load(k) for k in bone_ids}; soft=[load(k) for k in [37459,37461,37463,37471]]   # abd hal, FDB, abd dig min, FDMB
    allv=np.vstack([m.vertices for m in list(bones.values())+soft]); tree=cKDTree(allv[:,[0,2]])
    def env(x,z,r=0.006):
        idx=tree.query_ball_point([x,z],r); return float(allv[idx,1].min()) if idx else None
    cv=bones[24497].vertices; post=cv[cv[:,0]<cv[:,0].min()+0.030]; j=np.argmin(post[:,1])
    O=np.array([post[j,0]+0.004,post[j,1],0.073])                     # medial calcaneal tubercle, plantar surface
    heads=[]
    for k in [24507,24509,24511,24513,24515]:
        v=bones[k].vertices; h=v[v[:,0]>v[:,0].max()-0.012]; heads.append(h[np.argmin(h[:,1])])
    heads=np.array(heads)
    parts=[]; thk=0.0015; under=0.0015
    for k in range(5):
        zo0=O[2]-0.008+k*0.0032+0.0002; zo1=zo0+0.0028                 # contiguous 3.2 mm bands at the origin (0.4 mm gaps)
        H=heads[k]; D=H+np.array([0.013,0.0,0.0])                      # on to the proximal phalanx base
        rows=[]
        for u in np.linspace(0,1,13):
            c=(1-u)*O+u*H; w=(1-u)*0.0014+u*0.004; rows.append((c,w,zo0,zo1,u))
        for u in (0.5,1.0):
            c=(1-u)*H+u*D; w=0.004-u*0.001; rows.append((c,w,None,None,1+u))
        V=[]
        for c,w,za,zb,u in rows:
            if za is not None and u<=1: zl=(1-u)*zo0+u*(c[2]-w); zr=(1-u)*zo1+u*(c[2]+w)
            else: zl=c[2]-w; zr=c[2]+w
            for s in (0.0,0.5,1.0):
                z=zl+s*(zr-zl); x=c[0]; e=env(x,z); y=(e if e is not None else c[1])-under; V.append([x,y,z])
        V=np.array(V).reshape(len(rows),3,3)
        V[:,:,1]=np.array([np.convolve(np.pad(V[:,c,1],2,mode='edge'),np.ones(5)/5,mode='valid') for c in range(3)]).T   # smooth along the slip
        R,C=V.shape[:2]; top=V.reshape(-1,3); bot=top-np.array([0,thk,0]); P=np.vstack([top,bot]); n=R*C; F=[]
        q=lambda r,c:r*C+c
        for r in range(R-1):
            for c in range(C-1):
                a,b,d,e=q(r,c),q(r,c+1),q(r+1,c),q(r+1,c+1)
                F+=[[a,b,e],[a,e,d],[n+a,n+e,n+b],[n+a,n+d,n+e]]
        edge=[(q(0,c),q(0,c+1)) for c in range(C-1)]+[(q(r,C-1),q(r+1,C-1)) for r in range(R-1)]+[(q(R-1,c+1),q(R-1,c)) for c in range(C-1)]+[(q(r+1,0),q(r,0)) for r in range(R-1)]
        for a,b in edge: F+=[[a,n+b,b],[a,n+a,n+b]]
        m=trimesh.Trimesh(P,np.array(F),process=True); m.fix_normals(); parts.append(m)
    m=trimesh.util.concatenate(parts)
    print(f'plantar fascia synthesized: origin {np.round(O,3)} heads x {heads[:,0].min():.3f}-{heads[:,0].max():.3f} z {heads[:,2].min():.3f}-{heads[:,2].max():.3f} faces {len(m.faces)} verts {len(m.vertices)} y {m.vertices[:,1].min():.4f}..{m.vertices[:,1].max():.4f}',flush=True)
    return m

GROUPS=[
 ('iliocost_lum','장늑근(요부)','iliocostalis lumborum',[22740],['pelvis','torso']),
 ('longissimus','최장근','longissimus thoracis',[22751],['pelvis','torso']),
 ('spinalis','극근','spinalis thoracis',[22779],['torso']),
 ('semispinalis_th','반극근(흉부)','semispinalis thoracis',[22872],['torso']),
 ('multifidus','다열근','multifidus',[22878],['pelvis','torso']),
 ('quad_lumb','요방형근','quadratus lumborum',[22348],['pelvis','torso']),
 ('rect_abd','복직근','rectus abdominis',[13377],['pelvis','torso']),
 ('ext_obl','외복사근','external oblique',[13336],['pelvis','torso']),
 ('int_obl','내복사근','internal oblique',[13892],['pelvis','torso']),
 ('trans_abd','복횡근','transversus abdominis',[22344],['pelvis','torso']),
 ('lat_dorsi','광배근','latissimus dorsi',[13358],['pelvis','torso','humerus_r']),
 ('serr_ant','전거근','serratus anterior',[13398],['torso']),
 ('serr_post_inf','하후거근','serratus posterior inferior',[13405],['torso']),
 ('serr_post_sup','상후거근','serratus posterior superior',[13403],['torso']),
 ('rhomb_maj','대능형근','rhomboid major',[13381],['torso']),
 ('rhomb_min','소능형근','rhomboid minor',[13383],['torso']),
 ('lev_scap','견갑거근','levator scapulae',[32540],['torso']),
 ('scm','흉쇄유돌근','sternocleidomastoid',[13408],['torso']),
 ('splen_cap','두판상근','splenius capitis',[22728],['torso']),
 ('splen_cerv','경판상근','splenius cervicis',[22726],['torso']),
 ('trap_up','승모근(상부)','trapezius, descending part',[33586],['torso']),
 ('trap_mid','승모근(중부)','trapezius, transverse part',[33584],['torso']),
 ('trap_low','승모근(하부)','trapezius, ascending part',[33581],['torso']),
 ('delt_ant','삼각근(전부)','deltoid, clavicular part',[34680],['torso','humerus_r']),
 ('delt_mid','삼각근(중부)','deltoid, acromial part',[34682],['torso','humerus_r']),
 ('delt_post','삼각근(후부)','deltoid, spinal part',[34684],['torso','humerus_r']),
 ('pec_maj_clav','대흉근(쇄골부)','pectoralis major, clavicular part',[34690],['torso','humerus_r']),
 ('pec_maj_stern','대흉근(흉늑부)','pectoralis major, sternocostal part',[79979],['torso','humerus_r']),
 ('pec_maj_abd','대흉근(복부)','pectoralis major, abdominal part',[45874],['torso','humerus_r']),
 ('pec_min','소흉근','pectoralis minor',[13375],['torso']),
 ('supraspin','극상근','supraspinatus',[32544],['torso','humerus_r']),
 ('infraspin','극하근','infraspinatus',[32547],['torso','humerus_r']),
 ('teres_maj','대원근','teres major',[32551],['torso','humerus_r']),
 ('teres_min','소원근','teres minor',[32553],['torso','humerus_r']),
 ('subscap','견갑하근','subscapularis',[13414],['torso','humerus_r']),
 ('intercost_ext','외늑간근','external intercostals',[9756],['torso']),
 ('biceps_long','상완이두근(장두)','biceps brachii, long head',[37686],['torso','humerus_r','radius_r']),
 ('biceps_short','상완이두근(단두)','biceps brachii, short head',[37684],['torso','humerus_r','radius_r']),
 ('triceps_long','상완삼두근(장두)','triceps brachii, long head',[37699],['torso','humerus_r','ulna_r']),
 ('triceps_lat','상완삼두근(외측두)','triceps brachii, lateral head',[37697],['humerus_r','ulna_r']),
 ('triceps_med','상완삼두근(내측두)','triceps brachii, medial head',[37695],['humerus_r','ulna_r']),
 ('brachialis','상완근','brachialis',[37668],['humerus_r','ulna_r']),
 ('coracobr','오훼완근','coracobrachialis',[37665],['torso','humerus_r']),
 ('brachiorad','상완요골근','brachioradialis',[38486],['humerus_r','radius_r']),
 ('anconeus','주근','anconeus',[37705],['humerus_r','ulna_r']),
 ('supinator','회외근','supinator',[38513],['humerus_r','ulna_r','radius_r']),
 ('fcr','요측수근굴근','flexor carpi radialis',[38460],['humerus_r','radius_r','hand_r']),
 ('palm_long','장장근','palmaris longus',[38463],['humerus_r','radius_r','hand_r']),
 ('fdp','심지굴근','flexor digitorum profundus',[38479],['ulna_r','radius_r','hand_r']),
 ('fpl','장무지굴근','flexor pollicis longus',[38482],['ulna_r','radius_r','hand_r']),
 ('ecrl','장요측수근신근','extensor carpi radialis longus',[38495],['humerus_r','radius_r','hand_r']),
 ('ecrb','단요측수근신근','extensor carpi radialis brevis',[38498],['humerus_r','radius_r','hand_r']),
 ('ed','지신근','extensor digitorum',[38501],['humerus_r','ulna_r','radius_r','hand_r']),
 ('edm','소지신근','extensor digiti minimi',[38504],['humerus_r','ulna_r','radius_r','hand_r']),
 ('ei','시지신근','extensor indicis',[38525],['ulna_r','radius_r','hand_r']),
 ('apl','장무지외전근','abductor pollicis longus',[38516],['ulna_r','radius_r','hand_r']),
 ('epb','단무지신근','extensor pollicis brevis',[38519],['ulna_r','radius_r','hand_r']),
 ('epl','장무지신근','extensor pollicis longus',[38522],['ulna_r','radius_r','hand_r']),
 ('pron_quad','방형회내근','pronator quadratus',[38454],['ulna_r','radius_r']),
 # lower-limb structures the OpenSim model lacks (no activation): fill the knee / hip / foot
 ('pectineus','치골근','pectineus',[22450],['pelvis','femur_r']),
 ('quad_fem','대퇴방형근','quadratus femoris',[22338],['pelvis','femur_r']),
 ('popliteus','슬와근','popliteus',[22591],['femur_r','tibia_r']),
 ('plantaris','족척근','plantaris',[22560],['femur_r','tibia_r','calcn_r']),
 ('it_band','장경인대','iliotibial tract',[58776],['pelvis','femur_r','tibia_r'],{'tendon'}),
 ('ing_lig','서혜인대','inguinal ligament',[21964],['pelvis'],{'tendon'}),
 ('linea_alba','백선','linea alba',[11336],['pelvis','torso'],{'tendon','midline'}),
 ('abd_hal','무지외전근','abductor hallucis',[37459],['calcn_r','toes_r']),
 ('fdb','단지굴근','flexor digitorum brevis',[37461],['calcn_r','toes_r']),
 ('abd_dm_foot','소지외전근(발)','abductor digiti minimi (foot)',[37463],['calcn_r','toes_r']),
 ('edb','단지신근','extensor digitorum brevis',[51142],['calcn_r','toes_r']),
 ('ehb','단무지신근','extensor hallucis brevis',[51144],['calcn_r','toes_r']),
 ('fdmb_foot','단소지굴근(발)','flexor digiti minimi brevis (foot)',[37471],['calcn_r','toes_r']),
 ('dors_int_foot','배측골간근(발)','dorsal interossei (foot)',[74140],['calcn_r','toes_r']),
 ('plantar_fascia','족저근막','plantar aponeurosis (synthetic band)',['SYN:plantar_fascia'],['calcn_r','toes_r'],{'fascia'}),
]
if GIRDLE:
    G_ONLY={'delt_ant','delt_mid','delt_post','supraspin','infraspin','teres_maj','teres_min','subscap','biceps_long','biceps_short','triceps_long','coracobr'}          # girdle -> arm
    G_AND_T={'serr_ant','rhomb_maj','rhomb_min','lev_scap','trap_up','trap_mid','trap_low','pec_min','scm','pec_maj_clav'}                                             # trunk -> girdle
    GROUPS=[(g[0],g[1],g[2],g[3],(['scapula_r' if b=='torso' else b for b in g[4]] if g[0] in G_ONLY else ['torso','scapula_r']+[b for b in g[4] if b!='torso'] if g[0] in G_AND_T else g[4]))+tuple(g[5:]) for g in GROUPS]
BODY_LIST=['pelvis','torso','humerus_r','ulna_r','radius_r','hand_r','humerus_l','ulna_l','radius_l','hand_l','femur_r','tibia_r','calcn_r','toes_r','femur_l','tibia_l','calcn_l','toes_l']+(['scapula_r','scapula_l'] if GIRDLE else [])
def left(b): return b.replace('_r','_l') if b.endswith('_r') else b
PA=[];PB=[];NA_=[];NB_=[];WA=[];BA=[];BB=[];IDX=[];meshes=[];voff=0
def q8(n): return np.clip(np.round(n*127),-127,127).astype(np.int8)
for grp in GROUPS:
    gname,ko,en,fmas,bodies=grp[:5]; flags=grp[5] if len(grp)>5 else set()
    m=synth_plantar_fascia() if 'fascia' in flags else trimesh.util.concatenate([load(f) for f in fmas])
    if gname=='intercost_ext':  # bilateral mesh: keep the right half (OpenSim +z = right)
        keep=m.vertices[:,2]>0.0; fmask=keep[m.faces].all(1); m=trimesh.Trimesh(m.vertices,m.faces[fmask],process=True); m.remove_unreferenced_vertices()
    area=m.area; target=int(np.clip(area*22000,600,3200))
    if 'fascia' not in flags: m=decimate(m,target)
    V=m.vertices.copy(); nb=len(bodies)
    W=np.zeros((len(V),nb))
    for j,b in enumerate(bodies):
        d,_=bone_trees[b].query(V); W[:,j]=1.0/(d+0.01)**2
    W/=W.sum(1,keepdims=True)
    Vg=np.zeros_like(V)
    for j,b in enumerate(bodies):
        T=BT[b]; Vg+=W[:,[j]]*((V@T[:3,:3].T)+T[:3,3])
    order=np.argsort(-W,axis=1); a_i=order[:,0]; b_i=order[:,1] if nb>1 else order[:,0]
    wa=W[np.arange(len(V)),a_i]; wb=W[np.arange(len(V)),b_i] if nb>1 else np.zeros(len(V)); s=wa+wb; wa=wa/s
    for side in (['r'] if 'midline' in flags else ['r','l']):
        Vs=mirror(Vg) if side=='l' else Vg; faces=m.faces[:,::-1].copy() if side=='l' else m.faces.copy()
        ms=trimesh.Trimesh(Vs,faces,process=False); nrm=ms.vertex_normals.copy()
        bodA=[bodies[i] for i in a_i]; bodB=[bodies[i] for i in b_i]
        if side=='l': bodA=[left(b) for b in bodA]; bodB=[left(b) for b in bodB]
        pa=np.zeros_like(Vs); pb=np.zeros_like(Vs); na=np.zeros_like(Vs); nbv=np.zeros_like(Vs)
        for bname in set(bodA)|set(bodB):
            R,p=body_RT(bname); sel=np.array([x==bname for x in bodA]); 
            if sel.any(): pa[sel]=(Vs[sel]-p)@R; na[sel]=nrm[sel]@R
            sel=np.array([x==bname for x in bodB])
            if sel.any(): pb[sel]=(Vs[sel]-p)@R; nbv[sel]=nrm[sel]@R
        PA.append(pa.astype(np.float32)); PB.append(pb.astype(np.float32)); NA_.append(q8(na)); NB_.append(q8(nbv))
        WA.append(np.clip(np.round(wa*255),0,255).astype(np.uint8)); BA.append(np.array([BODY_LIST.index(b) for b in bodA],np.uint8)); BB.append(np.array([BODY_LIST.index(b) for b in bodB],np.uint8))
        IDX.append((faces+voff).astype(np.uint32))
        meshes.append({'name':gname+'_'+side,'ko':ko,'en':en,'side':'m' if 'midline' in flags else side,'tendon':'tendon' in flags,'fascia':'fascia' in flags,'bodies':[left(b) for b in bodies] if side=='l' else bodies,'vOff':voff,'nV':len(Vs),'iOff':int(sum(len(x) for x in IDX[:-1]))*3,'nI':int(len(faces))*3})
        voff+=len(Vs)
    print(f'{gname:16s} faces {len(m.faces):5d} verts {len(V):5d} bodies {bodies} wA mean {wa.mean():.2f}  bbox y {Vg[:,1].min():.2f}-{Vg[:,1].max():.2f}',flush=True)
PA=np.vstack(PA);PB=np.vstack(PB);NA_=np.vstack(NA_);NB_=np.vstack(NB_);WA=np.concatenate(WA);BA=np.concatenate(BA);BB=np.concatenate(BB);IDX=np.vstack(IDX).ravel()
# ---------------- display bones (BodyParts3D) for torso + arms ----------------
BONES=[('torso',SPINE+RIBS_R+RIBS_L+STERNUM+CART+SCAP+CLAV+SKULL,None),('humerus_r',[23130],'humerus_l'),('ulna_r',[23467],'ulna_l'),('radius_r',[23464],'radius_r'),('hand_r',HAND,'hand_l')]
BONES[3]=('radius_r',[23464],'radius_l')
if GIRDLE: BONES[0]=('torso',[f for f in BONES[0][1] if f not in SCAP+CLAV],None); BONES.append(('scapula_r',[13395,13322],'scapula_l'))
bP=[];bN=[];bI=[];bones=[];bvoff=0
for body,ids,lbody in BONES:
    T=BT[body]; parts=[]
    for f in ids:
        m=load(f); tgt=int(np.clip(m.area*30000,150,2500)); m=decimate(m,tgt); m.vertices=(m.vertices@T[:3,:3].T)+T[:3,3]; parts.append(m)
    mg=trimesh.util.concatenate(parts)
    for side_body,mirr in ([(body,False)]+([(lbody,True)] if lbody else [])):
        Vs=mirror(mg.vertices) if mirr else mg.vertices.copy(); faces=mg.faces[:,::-1].copy() if mirr else mg.faces.copy()
        ms=trimesh.Trimesh(Vs,faces,process=False); nrm=ms.vertex_normals.copy(); R,p=body_RT(side_body)
        bP.append(((Vs-p)@R).astype(np.float32)); bN.append(q8(nrm@R)); bI.append((faces+bvoff).astype(np.uint32))
        bones.append({'body':side_body,'vOff':bvoff,'nV':len(Vs),'iOff':int(sum(len(x) for x in bI[:-1]))*3,'nI':int(len(faces))*3}); bvoff+=len(Vs)
    print(f'bones {body:10s} faces {len(mg.faces)} verts {len(mg.vertices)}',flush=True)
bP=np.vstack(bP);bN=np.vstack(bN);bI=np.vstack(bI).ravel()
def pad4(b): return b+b'\0'*((-len(b))%4)
chunks=[('PA',PA),('PB',PB),('NA',NA_),('NB',NB_),('WA',WA),('BA',BA),('BB',BB),('IDX',IDX),('bP',bP),('bN',bN),('bI',bI)]
buf=b''; offs={}
for k,a in chunks: offs[k]=len(buf); buf+=pad4(a.tobytes())
out={'attribution':'Muscle and bone surface meshes: BodyParts3D, © The Database Center for Life Science, licensed under CC Attribution-Share Alike 2.1 Japan; registered to the Rajagopal 2016 model skeleton (per-bone similarity ICP) and skinned to the model bodies.',
 'nV':int(len(PA)),'nIdx':int(len(IDX)),'bodyNames':BODY_LIST,'offsets':offs,'meshes':meshes,'bones':bones,'bonesNV':int(len(bP)),'bonesNIdx':int(len(bI)),
 'restBodies':{k:{'R':v['R'],'p':v['p']} for k,v in rest['bodies'].items()},'bin_base64':base64.b64encode(buf).decode()}
json.dump(out,open(os.environ.get('GC_VIEWER','/home/user/gait-card/viewer')+'/muscles_skin.json','w'))
print('muscle verts',len(PA),'faces',len(IDX)//3,'| bone verts',len(bP),'faces',len(bI)//3,'| bin MB',round(len(buf)/1e6,2),'| total',round(time.time()-t0,1),'s')
