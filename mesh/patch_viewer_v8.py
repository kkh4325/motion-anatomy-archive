# -*- coding: utf-8 -*-
"""v8: staircase support driven by motion.json meta (META.stairs: levels_y, nosing_x, n_steps, platform_x, width_z), follow camera at
pelvis height, GRF arrows at the measured COP height, EMG channel map generalized (ST/GRAC/GASMED-only sets, prune channels not measured),
status line label override (META.stride_label). Backs up v7 to viewer/index_v7_backup.html. Walking/running viewers are unaffected
(no META.stairs) and need not be republished."""
import pathlib,shutil
V=pathlib.Path('/home/user/gait-card/viewer'); P=V/'index.html'; B=V/'index_v7_backup.html'
if not B.exists(): shutil.copy(P,B)
h=B.read_text(encoding='utf-8')
def rep(old,new,n=1):
    global h
    c=h.count(old); assert c==n,(c,old[:90]); h=h.replace(old,new)
# 1. staircase geometry after the grid
rep("grid.position.y=0.001;grid.material.opacity=0.55;grid.material.transparent=true;sc.add(grid);",
    "grid.position.y=0.001;grid.material.opacity=0.55;grid.material.transparent=true;sc.add(grid);\n"
    "// ---------- v8: staircase from meta (world x = progression, y up; nosing_x[k] = front edge of step k, levels_y[k] = its top; k=n+1 is the upper platform, k=0 the floor)\n"
    "const STAIRS=META.stairs||null;\n"
    "if(STAIRS){grid.visible=false;const L=STAIRS.levels_y,X=STAIRS.nosing_x,n=STAIRS.n_steps,z0=STAIRS.width_z[0],z1=STAIRS.width_z[1],zc=(z0+z1)/2,w=z1-z0;\n"
    " const treadMat=new THREE.MeshStandardMaterial({color:0xd6dce2,roughness:0.95,metalness:0}),noseMat=new THREE.MeshStandardMaterial({color:0x6f7a86,roughness:0.9,metalness:0});const stairG=new THREE.Group();\n"
    " const box=(x0,x1,y0,y1,mat)=>{const m=new THREE.Mesh(new THREE.BoxGeometry(x1-x0,y1-y0,w),mat);m.position.set((x0+x1)/2,(y0+y1)/2,zc);m.receiveShadow=true;m.castShadow=true;stairG.add(m);return m;};\n"
    " box(STAIRS.platform_x[0],X[n+1],-0.02,L[n+1],treadMat);box(X[n+1]-0.03,X[n+1],L[n+1]-0.025,L[n+1]+0.003,noseMat);\n"
    " for(let k=n;k>=1;k--){box(X[k+1],X[k],-0.02,L[k],treadMat);box(X[k]-0.03,X[k],L[k]-0.025,L[k]+0.003,noseMat);}\n"
    " box(X[1],X[1]+4,-0.02,-0.001,treadMat);sc.add(stairG);}")
# 2. GRF arrows at the COP height (step level) when stairs
rep("arrow.position.set(P[0],0,P[2]);","arrow.position.set(P[0],STAIRS?P[1]:0,P[2]);")
# 3. follow camera: target at pelvis height when stairs
rep("if(follow&&bodyGroups.pelvis){target.set(bodyGroups.pelvis.position.x,0.85,bodyGroups.pelvis.position.z).add(followOff);applyCam();}",
    "if(follow&&bodyGroups.pelvis){target.set(bodyGroups.pelvis.position.x,STAIRS?bodyGroups.pelvis.position.y-0.12:0.85,bodyGroups.pelvis.position.z).add(followOff);applyCam();}")
# 4. EMG map generalization
rep("if(hasEMG&&emg.channels&&emg.channels.GASLAT){EMGMAP.gaslat='GASLAT';EMGMAP.gasmed='GASMED';}",
    "if(hasEMG&&emg.channels&&emg.channels.GASLAT){EMGMAP.gaslat='GASLAT';EMGMAP.gasmed='GASMED';}\n"
    "if(hasEMG&&emg.channels){const C=emg.channels;if(!C.GAS){if(C.GASMED)EMGMAP.gasmed='GASMED';if(C.GASLAT)EMGMAP.gaslat='GASLAT';}if(!C.MH){if(C.ST)EMGMAP.semiten='ST';delete EMGMAP.semimem;}if(C.GRAC)EMGMAP.grac='GRAC';\n"
    " for(const b of Object.keys(EMGMAP)){const ch=EMGMAP[b];if(ch==='VL+VM'){if(!(C.VL&&C.VM))delete EMGMAP[b];}else if(!C[ch])delete EMGMAP[b];}}")
# 5. status line label
rep("(주기 ${period.toFixed(3)} s) · 보폭 ${stride.toFixed(2)} m`","(주기 ${period.toFixed(3)} s)`+(META.stride_label?` · ${META.stride_label}`:` · 보폭 ${stride.toFixed(2)} m`)")
# 6. SO option label when no trunk SO layer is present
rep("if(!SOA){const o=document.querySelector('#src [value=so]');if(o)o.remove();}","if(!SOA){const o=document.querySelector('#src [value=so]');if(o)o.remove();}else if(!SKA){const o=document.querySelector('#src [value=so]');if(o)o.textContent='활성도: 정적 최적화 SO (다리, 모델 추정)';}")
# 7. synthetic upper-body toggle (motion.bodies_fixed = transforms of the pose used in the computation; motion.upper_body.synthetic flags it)
rep('<label class="ck"><input type="checkbox" id="ckGrf" checked>지면반력</label>',
    '<label class="ck"><input type="checkbox" id="ckGrf" checked>지면반력</label>\n'
    '  <label class="ck" id="lblUpper" style="display:none" title="이 시행에는 몸통·팔 마커가 없어 화면의 몸통·팔 움직임은 보기 위해 만든 합성 동작입니다(측정 아님, 어떤 계산에도 쓰이지 않음). 끄면 계산에 쓴 고정 자세로 돌아갑니다."><input type="checkbox" id="ckUpper" checked>팔·몸통 합성 동작</label>')
rep("const _qa=new THREE.Quaternion(),_qb=new THREE.Quaternion();",
    "// ---------- v8: synthetic upper body toggle\nconst BF=motion.bodies_fixed||null;let useSynth=true;function bodySrc(b){return (!useSynth&&BF&&BF[b])?BF[b]:motion.bodies[b];}\n"
    "const _qa=new THREE.Quaternion(),_qb=new THREE.Quaternion();")
rep("const A=motion.bodies[b][fi],B=motion.bodies[b][fi+1];","const SB=bodySrc(b),A=SB[fi],B=SB[fi+1];")
rep("document.getElementById('ckGrf').onchange=()=>setTime(tcur);",
    "document.getElementById('ckGrf').onchange=()=>setTime(tcur);if(BF){const lu=document.getElementById('lblUpper'),cu=document.getElementById('ckUpper');lu.style.display='';cu.onchange=()=>{useSynth=cu.checked;setTime(tcur);};}")
rep("(META.stride_label?` · ${META.stride_label}`:` · 보폭 ${stride.toFixed(2)} m`)",
    "(META.stride_label?` · ${META.stride_label}`:` · 보폭 ${stride.toFixed(2)} m`)+(motion.upper_body&&motion.upper_body.synthetic?` · 몸통·팔 동작은 합성(측정 아님)`:``)")
P.write_text(h,encoding='utf-8'); print('viewer/index.html v8 written',len(h),'bytes; v7 backup',B.exists())
