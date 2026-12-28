# -*- coding: utf-8 -*-
"""Bundle a viewer (index.html + three.min.js + all JSON data) into one self-contained HTML (offline / USB / tablet use).
usage: python3 mesh/build_offline.py [viewer_dir] [out_file] [title]   (defaults: viewer dist/gait_viewer_offline.html)"""
import pathlib,sys
V=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else 'viewer'); out=pathlib.Path(sys.argv[2] if len(sys.argv)>2 else 'dist/gait_viewer_offline.html'); out.parent.mkdir(exist_ok=True,parents=True)
h=V.joinpath('index.html').read_text(encoding='utf-8')
three=V.joinpath('three.min.js').read_text(encoding='utf-8')
assert h.count('<script src="three.min.js"></script>')==1
h=h.replace('<script src="three.min.js"></script>','<script>'+three.replace('</script','<\\/script')+'</script>')
def tag(i,f):
    p=V.joinpath(f)
    if not p.exists(): return ''   # optional files (literature_foot.json, the second movement of the lifting viewer)
    s=p.read_text(encoding='utf-8').replace('</','<\\/')
    return f'<script type="application/json" id="{i}">{s}</script>\n'
inj=''.join(tag(i,f) for i,f in [('d_scene','scene.json'),('d_motion','motion.json'),('d_motion_squat','motion_squat.json'),('d_mm','muscles_mesh.json'),('d_ms','muscles_skin.json'),('d_co','collision.json'),('d_lit','literature_foot.json')])
marker='<script>\n(async function(){'
assert h.count(marker)==1
h=h.replace(marker,inj+marker)
import re
t=re.search(r'<title>(.*?)</title>',h).group(1); h=h.replace(f'<title>{t}</title>',f'<title>{sys.argv[3] if len(sys.argv)>3 else t+" (오프라인 묶음)"}</title>')
out.write_text(h,encoding='utf-8'); print(out, out.stat().st_size)
