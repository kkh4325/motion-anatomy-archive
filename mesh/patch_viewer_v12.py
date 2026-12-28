# -*- coding: utf-8 -*-
"""v12: support for one-shot (non-cyclic) movements such as sit-to-stand. Everything is switched on by meta keys written by
trunk/merge_motion.py, so the walking / running / stair viewers behave exactly as in v11.
- meta.oneshot: percentages are clamped to 0-100 instead of wrapping, the movement plays once and holds its last frame for 0.9 s before it
  starts again, the left-side EMG colour is the right-side EMG at the same instant (assumed symmetry) instead of half a cycle later.
- meta.stool {x,z,w,d,h}: draws the seat; meta.cam_x: camera follows nothing in x (the stool stays put on screen).
- motion.grf.s: third force arrow (reconstructed seat force), amber so that it is not read as a measured force plate vector.
- meta.pct_word, meta.bar_spans, meta.group_order, meta.loop_label, meta.km_title, meta.status_text: wording that is not about steps.
- EMG channels PL / PB colour the peronei when the data set has peroneus brevis as well (Gait120).
Backs up v11 to viewer/index_v11_backup.html. The other viewers are regenerated with trunk/merge_motion.py <trial> --html-only."""
import pathlib,shutil
V=pathlib.Path('/home/user/gait-card/viewer'); P=V/'index.html'; B=V/'index_v11_backup.html'
if not B.exists(): shutil.copy(P,B)
h=B.read_text(encoding='utf-8')
def rep(old,new,n=1):
    global h
    c=h.count(old); assert c==n,(c,old[:120]); h=h.replace(old,new)
# ---------------- meta
rep("const STF=(META.stance_frac!=null)","const ONESHOT=!!META.oneshot,PW_=META.pct_word||'오른발'; // v12: one-shot movement (not cyclic), wording of the percentage\nconst STF=(META.stance_frac!=null)")
# ---------------- stool
rep("// ---------- bones ----------\n","""// ---------- v12: stool (sit-to-stand)
const STOOL=META.stool||null;
if(STOOL){const g=new THREE.Group(),seatM=new THREE.MeshStandardMaterial({color:0xcfd6dd,roughness:0.9,metalness:0,transparent:true,opacity:0.62,depthWrite:false}),legM=new THREE.MeshStandardMaterial({color:0x7c8894,roughness:0.8,metalness:0.1});const T=0.03;
 const seat=new THREE.Mesh(new THREE.BoxGeometry(STOOL.d,T,STOOL.w),seatM);seat.position.set(STOOL.x,STOOL.h-T/2,STOOL.z);seat.receiveShadow=true;seat.castShadow=true;seat.renderOrder=3;g.add(seat);
 const edge=new THREE.LineSegments(new THREE.EdgesGeometry(seat.geometry),new THREE.LineBasicMaterial({color:0x7c8894}));edge.position.copy(seat.position);g.add(edge);
 for(const sx of [-1,1])for(const sz of [-1,1]){const l=new THREE.Mesh(new THREE.CylinderGeometry(0.011,0.011,STOOL.h-T,10),legM);l.position.set(STOOL.x+sx*(STOOL.d/2-0.03),(STOOL.h-T)/2,STOOL.z+sz*(STOOL.w/2-0.03));l.castShadow=true;g.add(l);}
 sc.add(g);}
// ---------- bones ----------
""")
# ---------------- seat arrow
rep("sc.add(grfR,grfL);","sc.add(grfR,grfL);const grfS=motion.grf&&motion.grf.s?new THREE.ArrowHelper(new THREE.Vector3(0,1,0),new THREE.Vector3(),0.3,0xd98a12,0.05,0.03):null;if(grfS)sc.add(grfS); // v12: reconstructed seat force")
rep("for(const [side,arrow] of [['r',grfR],['l',grfL]])","for(const [side,arrow] of (grfS?[['r',grfR],['l',grfL],['s',grfS]]:[['r',grfR],['l',grfL]]))")
rep("arrow.position.set(P[0],STAIRS?P[1]:0,P[2]);","arrow.position.set(P[0],(STAIRS||side==='s')?P[1]:0,P[2]);")
# ---------------- EMG
rep("if(C.GRAC)EMGMAP.grac='GRAC';","if(C.GRAC)EMGMAP.grac='GRAC';if(C.PB){EMGMAP.perbrev='PB';if(C.PL)EMGMAP.perlong='PL';}")
rep("if(mo.side==='l'){tt=t-period/2;","if(mo.side==='l'&&!ONESHOT){tt=t-period/2;")
rep("'· EMG 없는 근육은 회갈색 · 왼쪽은 반주기 이동'","(ONESHOT?'· EMG 없는 근육은 회갈색 · 왼쪽은 오른쪽 값을 그대로(대칭 가정)':'· EMG 없는 근육은 회갈색 · 왼쪽은 반주기 이동')")
rep("(mo.side==='l'?' (오른쪽 EMG 반주기 이동)':'')","(mo.side==='l'?(ONESHOT?' (오른쪽 EMG 값, 대칭 가정)':' (오른쪽 EMG 반주기 이동)'):'')")
# ---------------- time <-> percent
rep("function gaitPct(t){let p=","function gaitPct(t){if(ONESHOT)return Math.max(0,Math.min(100,(t-RFS1)/period*100));let p=")
rep("function timeAtPct(p){let t=RFS1+p/100*period;","function timeAtPct(p){let t=RFS1+p/100*period;if(ONESHOT)return Math.max(range[0],Math.min(range[1],t));")
rep("let d=Math.abs(pct-curKm.pct);d=Math.min(d,100-d);","let d=Math.abs(pct-curKm.pct);if(!ONESHOT)d=Math.min(d,100-d);")
rep("if(playing){let t=tcur+el*speed;if(t>range[1])t=range[0]+(t-range[1])%(range[1]-range[0]);setTime(t);}","if(playing){let t=tcur+el*speed;if(ONESHOT&&t>range[1]){holdT+=el;if(holdT<0.9)t=range[1];else{holdT=0;t=range[0];}}else if(t>range[1])t=range[0]+(t-range[1])%(range[1]-range[0]);setTime(t);}")
rep("function frame(ts){","let holdT=0;function frame(ts){")
rep("target.set(bodyGroups.pelvis.position.x,STAIRS?","target.set(META.cam_x!=null?META.cam_x:bodyGroups.pelvis.position.x,STAIRS?")
# ---------------- wording
rep("compact?('오른발 '+pct.toFixed(0)","compact?(PW_+' '+pct.toFixed(0)"); rep("' s · 오른발 '+pct","' s · '+PW_+' '+pct")
rep("· 오른발 주기 ${pct.toFixed(0)}%`","· ${ONESHOT?PW_:'오른발 주기'} ${pct.toFixed(0)}%`")
rep("function buildPhases(){const el=document.getElementById('phases');el.innerHTML='';const span=range[1]-range[0];","""function buildPhases(){const el=document.getElementById('phases');el.innerHTML='';const span=range[1]-range[0];
 if(META.bar_spans){for(const b of META.bar_spans){const a=Math.max(range[0],RFS1+b.start/100*period),e=Math.min(range[1],RFS1+b.end/100*period);if(e<=a)continue;const d=document.createElement('div');d.style.left=((a-range[0])/span*100)+'%';d.style.width=((e-a)/span*100)+'%';el.appendChild(d);const s=document.createElement('span');s.textContent=b.ko;s.style.left=((a-range[0])/span*100)+'%';el.appendChild(s);}return;}
 """)
rep("const GORDER=['hipext','hipflex','hipabd','hipadd','kneeext','kneeflex','pf','df','shock','swing','trunk','arm','foot'];","const GORDER=META.group_order||['hipext','hipflex','hipabd','hipadd','kneeext','kneeflex','pf','df','shock','swing','trunk','arm','foot'];")
rep("document.getElementById('status').textContent=`구간","if(META.loop_label)document.getElementById('loop').options[0].textContent=META.loop_label;if(META.km_title)document.getElementById('kmbar').title=META.km_title;if(grfS)document.getElementById('attrib').textContent+=' · 초록 화살표 = 발의 지면반력, 주황 화살표 = 의자가 엉덩이를 받치는 힘(측정이 아니라 재구성)';\ndocument.getElementById('status').textContent=META.status_text?META.status_text:`구간")
rep("if(hasEMG){const n=Object.keys(emg.channels).length;","if(hasEMG){const n=META.emg_n||Object.keys(emg.channels).length;")
# ---------------- camera height/distance per motion, seat arrow drawn on top
rep("function applyCam(){const R=sph.r*camFit.rs;","function applyCam(){const R=sph.r*camFit.rs*(META.cam_r||1);")
rep("STAIRS?bodyGroups.pelvis.position.y-0.12:0.85,","STAIRS?bodyGroups.pelvis.position.y-0.12:(META.cam_y!=null?META.cam_y:0.85),")
rep("if(grfS)sc.add(grfS); // v12","if(grfS){sc.add(grfS);for(const q of [grfS.line,grfS.cone]){q.material.depthTest=false;q.material.transparent=true;q.renderOrder=50;}} // v12: drawn on top (the arrow starts under the pelvis)")
# ---------------- EMG in %MVC when the data set has MVC trials (meta.emg_full_mvc = %MVC shown as full colour; channels are scaled in merge_motion)
rep("src==='emg'?'EMG 포락선':","src==='emg'?(META.emg_full_mvc?`EMG (1 = ${META.emg_full_mvc} %MVC)`:'EMG 포락선'):")
rep("'EMG 상위 근육 (정규화)'","(META.emg_full_mvc?`EMG 상위 근육 (1 = ${META.emg_full_mvc} %MVC)`:'EMG 상위 근육 (정규화)')")
rep("<br>EMG 포락선 ${mo.emg.toFixed(2)}`","<br>EMG ${META.emg_full_mvc?(mo.emg*META.emg_full_mvc).toFixed(0)+' %MVC':'포락선 '+mo.emg.toFixed(2)}`")
# ---------------- v12.1: long notes wrap inside the info panel, and on a PC no panel runs under the control bar (it scrolls instead)
rep("margin-top:6px;flex-wrap:wrap;white-space:nowrap}","margin-top:6px;flex-wrap:wrap}")
rep("/* v10: compact (phone / small window) layout","/* v12.1: PC panels end above the control bar; --barp is its height plus margins, kept by the ResizeObserver below */\nbody:not(.m) #info,body:not(.m) #teach,body:not(.m) #side{max-height:calc(100% - 12px - var(--barp,210px));overflow:auto}\n/* v10: compact (phone / small window) layout")
rep("addEventListener('resize',resize);resize();","addEventListener('resize',resize);resize();\n{const b=document.getElementById('bar'),f=()=>document.documentElement.style.setProperty('--barp',Math.round(innerHeight-b.getBoundingClientRect().top+8)+'px');new ResizeObserver(f).observe(b);addEventListener('resize',f);f();} // v12.1")
rep("body.m #info.open{max-height:55vh;overflow:auto}","body.m #info.open{max-height:55vh;overflow:auto}body.m #info.open .sub{margin-top:9px}")
P.write_text(h,encoding='utf-8'); print('viewer/index.html v12 written',len(h))
