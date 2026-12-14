"""Minimal OpenSim 4.x model parser + forward kinematics (CustomJoint/PinJoint/WeldJoint),
SimmSpline (FMM cubic), conditional/moving path points, markers, meshes."""
import numpy as np, xml.etree.ElementTree as ET, re, os

TINY=1e-12
class SimmSpline:
    def __init__(self,x,y):
        self.x=np.asarray(x,float); self.y=np.asarray(y,float); self._coef()
    def _coef(self):
        x,y=self.x,self.y; n=len(x); b=np.zeros(n); c=np.zeros(n); d=np.zeros(n)
        if n==2:
            t=max(TINY,x[1]-x[0]); b[:]=(y[1]-y[0])/t; self.b,self.c,self.d=b,c,d; return
        nm1=n-1; nm2=n-2
        d[0]=max(TINY,x[1]-x[0]); c[1]=(y[1]-y[0])/d[0]
        for i in range(1,nm1):
            d[i]=max(TINY,x[i+1]-x[i]); b[i]=2.0*(d[i-1]+d[i]); c[i+1]=(y[i+1]-y[i])/d[i]; c[i]=c[i+1]-c[i]
        b[0]=-d[0]; b[nm1]=-d[nm2]; c[0]=0.0; c[nm1]=0.0
        if n>3:
            d31=x[3]-x[1]; d20=x[2]-x[0]; d1=x[nm1]-x[n-4]; d2=x[nm2]-x[n-4]; d30=x[3]-x[0]
            c[0]=c[2]/d31-c[1]/d20; c[nm1]=c[nm2]/d1-c[n-3]/d2
            c[0]=c[0]*d[0]*d[0]/d30; c[nm1]=-c[nm1]*d[nm2]*d[nm2]/d1
        for i in range(1,n):
            t=d[i-1]/b[i-1]; b[i]-=t*d[i-1]; c[i]-=t*c[i-1]
        c[nm1]/=b[nm1]
        for j in range(nm1):
            i=nm2-j; c[i]=(c[i]-d[i]*c[i+1])/b[i]
        b[nm1]=(y[nm1]-y[nm2])/d[nm2]+d[nm2]*(c[nm2]+2.0*c[nm1])
        for i in range(nm1):
            b[i]=(y[i+1]-y[i])/d[i]-d[i]*(c[i+1]+2.0*c[i]); d[i]=(c[i+1]-c[i])/d[i]; c[i]*=3.0
        c[nm1]*=3.0; d[nm1]=d[nm2]
        self.b,self.c,self.d=b,c,d
    def __call__(self,v):
        x,y=self.x,self.y; n=len(x)
        if v<x[0]: return y[0]+(v-x[0])*self.b[0]
        if v>x[-1]: return y[-1]+(v-x[-1])*self.b[-1]
        k=int(np.searchsorted(x,v,side='right')-1); k=min(max(k,0),n-1)
        dx=v-x[k]; return y[k]+dx*(self.b[k]+dx*(self.c[k]+dx*self.d[k]))

def parse_function(el):
    """el: the function element (Constant, LinearFunction, SimmSpline, MultiplierFunction, PiecewiseLinearFunction). returns (callable, spec)"""
    tag=el.tag
    if tag=='Constant':
        v=float(el.find('value').text); return (lambda q,v=v:v),{'type':'const','v':v}
    if tag=='LinearFunction':
        a,b=[float(s) for s in el.find('coefficients').text.split()]; return (lambda q,a=a,b=b:a*q+b),{'type':'lin','a':a,'b':b}
    if tag=='SimmSpline' or tag=='NaturalCubicSpline':
        x=[float(s) for s in el.find('x').text.split()]; y=[float(s) for s in el.find('y').text.split()]
        s=SimmSpline(x,y); return s,{'type':'spline','x':x,'y':y}
    if tag=='PiecewiseLinearFunction':
        x=np.array([float(s) for s in el.find('x').text.split()]); y=np.array([float(s) for s in el.find('y').text.split()])
        return (lambda q,x=x,y=y:float(np.interp(q,x,y))),{'type':'pwl','x':x.tolist(),'y':y.tolist()}
    if tag=='MultiplierFunction':
        inner=[c for c in el.find('function') if c.tag!='function'][0]
        f,spec=parse_function(inner); sc=float(el.find('scale').text)
        return (lambda q,f=f,sc=sc:sc*f(q)),{'type':'mult','scale':sc,'f':spec}
    raise ValueError('unsupported function '+tag)

def find_function_child(el):
    for c in el:
        if c.tag in ('Constant','LinearFunction','SimmSpline','NaturalCubicSpline','PiecewiseLinearFunction','MultiplierFunction'): return c
    return None

def vec(txt): return np.array([float(s) for s in txt.split()])
def Rx(a): c,s=np.cos(a),np.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def Ry(a): c,s=np.cos(a),np.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def Rz(a): c,s=np.cos(a),np.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def Raxis(axis,a):
    u=np.asarray(axis,float); u=u/np.linalg.norm(u); c,s=np.cos(a),np.sin(a); x,y,z=u
    return np.array([[c+x*x*(1-c),x*y*(1-c)-z*s,x*z*(1-c)+y*s],[y*x*(1-c)+z*s,c+y*y*(1-c),y*z*(1-c)-x*s],[z*x*(1-c)-y*s,z*y*(1-c)+x*s,c+z*z*(1-c)]])
def T(R,p): M=np.eye(4); M[:3,:3]=R; M[:3,3]=p; return M
def euler_xyz(o): return Rx(o[0])@Ry(o[1])@Rz(o[2])   # OpenSim body-fixed x-y-z

class Model:
    def __init__(self,path,rot_mode='body'):
        self.path=path; self.rot_mode=rot_mode
        root=ET.parse(path).getroot(); self.model=root.find('Model'); m=self.model
        self.name=m.get('name')
        self.bodies={'ground':{'name':'ground','meshes':[]}}
        self.body_order=['ground']
        g=m.find('Ground'); self.bodies['ground']['meshes']=self._meshes(g)
        for b in m.find('BodySet').find('objects'):
            if b.tag!='Body': continue
            self.bodies[b.get('name')]={'name':b.get('name'),'meshes':self._meshes(b),'mass':float(b.find('mass').text)}
            self.body_order.append(b.get('name'))
        self.joints=[]; self.coords={}  # name -> {joint, motion:'rot'|'trans', default}
        for j in m.find('JointSet').find('objects'):
            self.joints.append(self._joint(j))
        self.coord_names=list(self.coords.keys())
        self.markers=[]
        ms=m.find('MarkerSet')
        if ms is not None:
            for mk in ms.find('objects'):
                self.markers.append({'name':mk.get('name'),'body':self._frame_body(mk.find('socket_parent_frame').text),'loc':vec(mk.find('location').text)})
        self.muscles=[]
        fs=m.find('ForceSet')
        if fs is not None:
            for f in fs.find('objects'):
                if not f.tag.endswith('Muscle'): continue
                self.muscles.append(self._muscle(f))
    def _frame_body(self,txt):
        txt=txt.strip()
        if txt in ('/ground','ground','/'): return 'ground'
        return txt.split('/')[-1]
    def _meshes(self,b):
        out=[]; ag=b.find('attached_geometry')
        if ag is None: return out
        for me in ag:
            if me.tag!='Mesh': continue
            app=me.find('Appearance'); color=vec(app.find('color').text) if app is not None and app.find('color') is not None else np.ones(3)
            op=float(app.find('opacity').text) if app is not None and app.find('opacity') is not None else 1.0
            out.append({'file':me.find('mesh_file').text.strip(),'scale':vec(me.find('scale_factors').text) if me.find('scale_factors') is not None else np.ones(3),'color':color.tolist(),'opacity':op})
        return out
    def _joint(self,j):
        J={'type':j.tag,'name':j.get('name')}
        frames={}
        fr=j.find('frames')
        if fr is not None:
            for pf in fr:
                frames[pf.get('name')]={'body':self._frame_body(pf.find('socket_parent').text),'T':T(euler_xyz(vec(pf.find('orientation').text)),vec(pf.find('translation').text))}
        def resolve(txt):
            txt=txt.strip()
            if txt in frames: return frames[txt]['body'],frames[txt]['T']
            if txt.startswith('/') or txt=='ground': return self._frame_body(txt),np.eye(4)
            # could be '../bodyset/x' relative
            return self._frame_body(txt),np.eye(4)
        J['parent'],J['X_PF']=resolve(j.find('socket_parent_frame').text)
        J['child'],J['X_CM']=resolve(j.find('socket_child_frame').text)
        J['coords']=[]
        cs=j.find('coordinates')
        if cs is not None:
            for c in cs:
                if c.tag!='Coordinate': continue
                self.coords[c.get('name')]={'joint':J['name'],'motion':None,'default':float(c.find('default_value').text)}
                J['coords'].append(c.get('name'))
        if j.tag=='CustomJoint':
            st=j.find('SpatialTransform'); axes=[]
            for ta in st:
                if ta.tag!='TransformAxis': continue
                cn=ta.find('coordinates').text; cn=cn.split() if cn else []
                fel=find_function_child(ta); f,spec=parse_function(fel)
                axes.append({'name':ta.get('name'),'coords':cn,'axis':vec(ta.find('axis').text),'f':f,'spec':spec})
                for c in cn:
                    mt='rot' if ta.get('name').startswith('rotation') else 'trans'
                    if self.coords[c]['motion']!='rot': self.coords[c]['motion']=mt
            J['axes']=axes
        elif j.tag=='PinJoint':
            for c in J['coords']: self.coords[c]['motion']='rot'
        elif j.tag=='WeldJoint': pass
        else: raise ValueError('unsupported joint '+j.tag)
        return J
    def _muscle(self,f):
        M={'name':f.get('name'),'points':[]}
        for tag,key in (('max_isometric_force','Fmax'),('optimal_fiber_length','Lopt'),('tendon_slack_length','Lts'),('pennation_angle_at_optimal','penn')):
            el=f.find(tag); M[key]=float(el.text) if el is not None else None
        gp=f.find('GeometryPath'); pps=gp.find('PathPointSet').find('objects')
        for p in pps:
            P={'type':p.tag,'name':p.get('name'),'body':self._frame_body(p.find('socket_parent_frame').text)}
            if p.tag=='PathPoint': P['loc']=vec(p.find('location').text)
            elif p.tag=='ConditionalPathPoint':
                P['loc']=vec(p.find('location').text); P['coord']=p.find('socket_coordinate').text.strip().split('/')[-1]; P['range']=vec(p.find('range').text)
            elif p.tag=='MovingPathPoint':
                P['fx']=[]; P['xc']=[]
                for ax in 'xyz':
                    cel=p.find('socket_%s_coordinate'%ax); P['xc'].append(cel.text.strip().split('/')[-1] if cel is not None and cel.text else None)
                    lel=p.find('%s_location'%ax); fel=find_function_child(lel); fn,spec=parse_function(fel); P['fx'].append((fn,spec))
            else: raise ValueError('unsupported path point '+p.tag)
            M['points'].append(P)
        pw=gp.find('PathWrapSet')
        M['has_wrap']=pw is not None and pw.find('objects') is not None and len(list(pw.find('objects')))>0
        return M
    # ---- kinematics
    def joint_X_FM(self,J,q):
        if J['type']=='WeldJoint': return np.eye(4)
        if J['type']=='PinJoint': return T(Rz(q[J['coords'][0]]),np.zeros(3))
        R=np.eye(3); p=np.zeros(3); rots=[]
        for ax in J['axes']:
            val=ax['f'](q[ax['coords'][0]]) if ax['coords'] else ax['f'](0.0)
            if ax['name'].startswith('rotation'): rots.append((ax['axis'],val))
            else: p=p+val*ax['axis']
        if self.rot_mode=='body':
            for a,v in rots: R=R@Raxis(a,v)
        else:
            for a,v in rots: R=Raxis(a,v)@R
        return T(R,p)
    def fk(self,q):
        """q: dict coord->value (rad / m). returns dict body->4x4 ground transform"""
        X={'ground':np.eye(4)}; pending=list(self.joints)
        while pending:
            rest=[]
            for J in pending:
                if J['parent'] in X:
                    X[J['child']]=X[J['parent']]@J['X_PF']@self.joint_X_FM(J,q)@np.linalg.inv(J['X_CM'])
                else: rest.append(J)
            if len(rest)==len(pending): raise RuntimeError('disconnected joints')
            pending=rest
        return X
    def muscle_points(self,M,q,X):
        pts=[]
        for P in M['points']:
            if P['type']=='ConditionalPathPoint':
                v=q[P['coord']]
                if not (P['range'][0]<=v<=P['range'][1]): continue
                loc=P['loc']
            elif P['type']=='MovingPathPoint':
                loc=np.array([P['fx'][i][0](q[P['xc'][i]] if P['xc'][i] else 0.0) for i in range(3)])
            else: loc=P['loc']
            pts.append((X[P['body']]@np.append(loc,1.0))[:3])
        return np.array(pts)
    def marker_positions(self,X):
        return {m['name']:(X[m['body']]@np.append(m['loc'],1.0))[:3] for m in self.markers}

def read_sto(p):
    lines=open(p).readlines(); i=[k for k,l in enumerate(lines) if l.strip()=='endheader'][0]
    hdr=lines[i+1].strip().split('\t'); data=np.array([[float(x) for x in l.split()] for l in lines[i+2:] if l.strip()])
    indeg=any(l.strip().lower()=='indegrees=yes' for l in lines[:i])
    return hdr,data,indeg

def read_trc(p):
    lines=open(p).readlines()
    names=[n for n in lines[3].rstrip('\n').split('\t')[2:] if n]
    units=lines[2].split('\t')[4].strip()
    rows=[]
    for l in lines[5:]:
        if not l.strip(): continue
        rows.append([float(x) if x.strip() else np.nan for x in l.rstrip('\n').split('\t')])
    rows=np.array(rows); scale=0.001 if units=='mm' else 1.0
    t=rows[:,1]; data={n:rows[:,2+3*i:5+3*i]*scale for i,n in enumerate(names)}
    return t,data

def parse_vtp(path):
    """ASCII VTK PolyData -> (points Nx3 float32, triangles Mx3 int)"""
    root=ET.parse(path).getroot(); piece=root.find('PolyData').find('Piece')
    pts=None
    for da in piece.find('Points'):
        if da.tag=='DataArray': pts=np.array(da.text.split(),dtype=np.float32).reshape(-1,3)
    conn=offs=None
    for da in piece.find('Polys'):
        if da.get('Name')=='connectivity': conn=np.array(da.text.split(),dtype=np.int64)
        if da.get('Name')=='offsets': offs=np.array(da.text.split(),dtype=np.int64)
    tris=[]; start=0
    for o in offs:
        poly=conn[start:o]; start=o
        for k in range(1,len(poly)-1): tris.append((poly[0],poly[k],poly[k+1]))
    return pts,np.array(tris,dtype=np.int64)
