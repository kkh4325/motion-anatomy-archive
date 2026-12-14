"""Read MATLAB 'table' objects saved in v7 MAT files (MCOS opaque) without MATLAB.
read_table(path) -> dict(varnames=[...], columns={name: ndarray}, props=...)"""
import io, numpy as np, scipy.io as sio
from scipy.io.matlab._mio5 import MatFile5Reader

def _subsystem_cells(path):
    d=sio.loadmat(path, struct_as_record=True, squeeze_me=False)
    ws=d['__function_workspace__'].tobytes()
    r=MatFile5Reader(io.BytesIO(ws), struct_as_record=True, squeeze_me=False)
    r.byte_order='<'; r.mat_stream.seek(8); r.initialize_read()
    hdr,_=r.read_var_header(); v=r.read_var_array(hdr,True)
    op=v['MCOS'][0,0][0]
    return d, op['_ObjectMetadata']

def _parse_meta(blob):
    b=blob.tobytes(); ints=np.frombuffer(b[:40],dtype='<i4')
    version,n_names=int(ints[0]),int(ints[1]); offs=[int(x) for x in ints[2:8]]
    names=b[40:offs[0]].split(b'\x00'); names=[n.decode() for n in names if n]
    # segment 3 (offs[2]..offs[3]): per object: [count, (name_idx, flag, value_idx)*count]
    seg=np.frombuffer(b[offs[3]:offs[4]],dtype="<i4")
    objs=[]; i=0
    while i<len(seg):
        cnt=int(seg[i]); i+=1
        if cnt<=0: 
            if cnt==0 and i<len(seg): continue
            break
        props=[]
        for k in range(cnt):
            if i+2>=len(seg)+1: break
            ni,flag,vi=int(seg[i]),int(seg[i+1]),int(seg[i+2]); i+=3
            props.append((names[ni-1] if 0<ni<=len(names) else ni, flag, vi))
        objs.append(props)
        # objects are padded to 8-byte boundary
        if i%2==1: i+=1
    return names, objs

def read_table(path, obj_index=0):
    d, cells=_subsystem_cells(path)
    names, objs=_parse_meta(cells[0,0])
    if not objs: raise ValueError('no object property map found in '+path)
    props=objs[obj_index]
    def val(vi): return cells[vi+2,0]
    P={name:val(vi) for name,flag,vi in props}
    varnames=[str(np.atleast_1d(x)[0]) if np.asarray(x).size else '' for x in np.asarray(P['varnames']).ravel()]
    data=np.asarray(P['data']).ravel()
    cols={}
    for n,c in zip(varnames,data):
        c=np.asarray(c)
        if c.dtype==object:  # cellstr -> list of str
            cols[n]=np.array([ (str(np.atleast_1d(x)[0]) if np.asarray(x).size else '') for x in c.ravel()],dtype=object)
        else:
            cols[n]=np.squeeze(c) if c.ndim==2 and 1 in c.shape else c
    out={'varnames':varnames,'columns':cols,'nrows':int(np.asarray(P.get('nrows',[[len(next(iter(cols.values())))]])).ravel()[0]) if cols else 0,'plain':{k:v for k,v in d.items() if not k.startswith('__') and not hasattr(v,'dtype') or (hasattr(v,'dtype') and v.dtype!=object and k[:2]!='__')}}
    return out

if __name__=='__main__':
    import sys
    for f in sys.argv[1:]:
        t=read_table(f); c=t['columns']
        print('=====',f.split('/')[-2], f.split('/')[-1], 'rows',t['nrows'],'vars',len(t['varnames']))
        print('  vars:',t['varnames'][:60])
        h=c.get('Header'); 
        if h is not None and len(h)>1: print('  Header',float(h[0]),'..',float(h[-1]),'dt',round(float(np.median(np.diff(h))),5))
        for k in t['varnames'][1:4]:
            v=c[k]; print('  ',k, v.dtype, v.shape, v[:3] if v.dtype!=object else list(v[:3]))
        pl=t['plain']
        for k,v in pl.items():
            if k in ('labels','data'): continue
            print('  plain',k,v if not hasattr(v,'shape') or v.size<10 else v.shape)
