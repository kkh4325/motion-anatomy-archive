# -*- coding: utf-8 -*-
"""v16: staircases go on above and below the measured steps, a camera that does not copy every bob of the pelvis (META.cam_path) or stands still, a pause at the end of
movements that do not repeat (META.hold), a joint close-up with ligaments (META.close, ligaments.json) and a small read-out (META.hud).
Viewers without these fields behave exactly as in v15. Backs up v15 to viewer/index_v15_backup.html. Other viewers: trunk/merge_motion.py <trial> --html-only."""
import pathlib,shutil
V=pathlib.Path('/home/user/gait-card/viewer'); P=V/'index.html'; B=V/'index_v15_backup.html'
if not B.exists(): shutil.copy(P,B)
h=B.read_text(encoding='utf-8')
def rep(old,new,n=1):
    global h
    c=h.count(old); assert c==n,(c,old[:120]); h=h.replace(old,new)
# stairs: more steps drawn at both ends
rep("if(STAIRS){grid.visible=false;const L=STAIRS.levels_y,","if(STAIRS&&STAIRS.extra&&!STAIRS._x){STAIRS._x=1;const [up,dn]=STAIRS.extra,r=STAIRS.riser_m,w=STAIRS.tread_m;let L=STAIRS.levels_y.slice(),X=STAIRS.nosing_x.slice();for(let k=0;k<dn;k++){L.unshift(L[0]-r);X.unshift(X[0]+w);}for(let k=0;k<up;k++){L.push(L[L.length-1]+r);X.push(X[X.length-1]-w);}STAIRS.levels_y=L;STAIRS.nosing_x=X;STAIRS.n_steps+=up+dn;STAIRS.platform_x=[X[X.length-1]-1.6,X[X.length-1]];}\nif(STAIRS){grid.visible=false;const L=STAIRS.levels_y,")
for a in ("-0.02,L[n+1],treadMat)","-0.02,L[k],treadMat)"): rep(a,a.replace("-0.02","L[0]-0.02"))
rep("box(X[1],X[1]+4*d,-0.02,-0.001,treadMat)","box(X[1],X[1]+4*d,L[0]-0.02,L[0]-0.001,treadMat);if(L[0]<-0.01)floor.position.y=L[0]")
# camera
rep("if(follow&&bodyGroups.pelvis){target.set(META.cam_x!=null?META.cam_x:bodyGroups.pelvis.position.x,STAIRS?bodyGroups.pelvis.position.y-0.12:(META.cam_y!=null?META.cam_y:0.85),bodyGroups.pelvis.position.z)",
    "if(follow&&closeOn){const g=bodyGroups[CLOSE.body],o=CLOSE.off||[0,0,0];target.set(g.position.x+o[0],g.position.y+o[1],g.position.z+o[2]).add(followOff);applyCam();}else if(follow&&bodyGroups.pelvis){const cp=META.cam_path,cu=cp?(t-RFS1)/period:0;target.set(cp?cp.x0+cp.dx*cu:META.cam_x!=null?META.cam_x:bodyGroups.pelvis.position.x,cp?cp.y0+cp.dy*cu:STAIRS?(META.cam_y!=null?META.cam_y:bodyGroups.pelvis.position.y-0.12):(META.cam_y!=null?META.cam_y:0.85),META.cam_z!=null?META.cam_z:bodyGroups.pelvis.position.z)")
rep("if(!F||F[1]<15){arrow.visible=false;continue;}","if(!F||F[1]<15||closeOn){arrow.visible=false;continue;}")
# movements that do not repeat: stop for a moment at the end
rep("if(ONESHOT&&t>range[1]){","if((ONESHOT||META.hold)&&t>range[1]){")
rep("if(holdT<0.9)t=range[1];","if(holdT<(META.hold||0.9))t=range[1];")
rep("let t=tcur+el*speed;","let t=tcur+el*speed;if(META.stop_at!=null&&tcur<META.stop_at&&t>=META.stop_at){stopT+=el;if(stopT<(META.stop_s||1.2)){t=tcur;}else stopT=0;}")
rep("let holdT=0;function frame","let holdT=0,stopT=0;function frame")
rep("let range=[T0,Math.min(T1,T0+period)]","let range=[T0,META.full_range?T1:Math.min(T1,T0+period)]"); rep("range=mode==='cycle'?","range=mode==='cycle'&&!META.full_range?")   # play the whole recording, also past one "cycle"
# close-up, ligaments, read-out
rep("const views={side:","const CLOSE=META.close||null;let closeOn=false,LG=null;\nconst views={side:")
rep("function setView(v){if(!views[v])return;","function setClose(on){if(!CLOSE)return;on=!!on;closeOn=on;document.body.classList.toggle('close',on);for(const [k,g] of Object.entries(bodyGroups))g.visible=!on||CLOSE.show.includes(k);if(LG){LG.show(on);}applyCloseSkin();}\nfunction setView(v){if(CLOSE){const cl=v.startsWith('close');setClose(cl);if(cl){const k=v==='close'?CLOSE.first:v.slice(5);Object.assign(sph,CLOSE.views[k]);sph.theta+=META.close_yaw||0;sph.r*=(compact?1.3:1)/(META.cam_r||1);followOff.set(0,0,0);setTime(tcur);applyCam();document.querySelectorAll('[data-view]').forEach(x=>x.classList.toggle('on',x.dataset.view==='close'+k));return;}}if(!views[v])return;")
rep("document.querySelectorAll('[data-view]').forEach(b=>b.onclick=()=>setView(b.dataset.view));","""if(CLOSE){const ref=document.querySelector('[data-view=side]');for(const [k,o] of Object.entries(CLOSE.views)){const b=document.createElement('button');b.dataset.view='close'+k;b.textContent=o.ko;b.title=CLOSE.title||'';ref.parentNode.insertBefore(b,ref);}
 const l=document.createElement('label');l.className='ck';l.title='확대 화면에서 종아리와 발의 근육을 다시 입힙니다';l.innerHTML='<input type="checkbox" id="ckCloseMus">확대에서 근육 보기';document.getElementById('ckFollow').parentElement.after(l);l.firstChild.onchange=()=>{applyCloseSkin();setTime(tcur);};
 const hd=document.createElement('div');hd.id='hud';document.getElementById('stage').appendChild(hd);}
document.querySelectorAll('[data-view]').forEach(b=>b.onclick=()=>{setView(b.dataset.view);if(CLOSE)setTime(tcur);});
function applyCloseSkin(){if(!CLOSE)return;const bare=closeOn&&!document.getElementById('ckCloseMus').checked;if(meshMesh)meshMesh.visible=!bare&&musStyle==='mesh';volMesh.visible=!bare&&(musStyle==='vol'||musStyle==='mesh');if(skinMesh)skinMesh.visible=!bare&&(musStyle==='vol'||musStyle==='mesh')&&document.getElementById('ckTrunk').checked;}
function hudText(t){if(!META.hud)return;const e=document.getElementById('hud');if(!e)return;const S=motion.ankle;const B=motion.ankle_band;e.classList.toggle('band',!!B);e.innerHTML=META.hud.map(q=>{const v=sample(S[q.key],t),r=B&&t<=B.until&&B[q.key]?B[q.key].map(a=>sample(a,t)):null;return `<span>${q.ko}</span><b${r&&v>r[1]+.5?' class="hi"':''}>${Math.round(v)}°</b>`+(B?`<i>${r?'평소 '+Math.round(r[0])+'~'+Math.round(r[1]):''}</i>`:'');}).join('');}
// ligaments: fibre bundles between two bones; colour and slack follow the length of each fibre in this drawing (not a computed force)
function initLig(D){const G=new THREE.Group();G.visible=false;sc.add(G);const f32=s=>new Float32Array(Uint8Array.from(atob(s),c=>c.charCodeAt(0)).buffer),u16=s=>new Uint16Array(Uint8Array.from(atob(s),c=>c.charCodeAt(0)).buffer);
 const seen={};for(const b of D.bones){const g=bodyGroups[b.body];if(!seen[b.body]){seen[b.body]=1;g.children.forEach(c=>{c.visible=false;});}const geo=new THREE.BufferGeometry();geo.setAttribute('position',new THREE.BufferAttribute(f32(b.v),3));geo.setIndex(new THREE.BufferAttribute(u16(b.i),1));geo.computeVertexNormals();const m=new THREE.Mesh(geo,boneMat);m.castShadow=m.receiveShadow=true;g.add(m);}
 const M=12,K=6,cold=new THREE.Color(0x6fa8d6).convertSRGBToLinear(),hot=new THREE.Color(0xd8260e).convertSRGBToLinear(),stage=document.getElementById('stage');
 const L=D.ligs.map(l=>{const n=l.rest.length,geo=new THREE.BufferGeometry(),ix=[];geo.setAttribute('position',new THREE.BufferAttribute(new Float32Array(n*(M+1)*K*3),3));for(let f=0;f<n;f++)for(let i=0;i<M;i++)for(let k=0;k<K;k++){const a=(f*(M+1)+i)*K+k,b=(f*(M+1)+i)*K+(k+1)%K;ix.push(a,b,a+K,b,b+K,a+K);}geo.setIndex(ix);
  const m=new THREE.Mesh(geo,new THREE.MeshStandardMaterial({color:0xffffff,roughness:0.45,side:THREE.DoubleSide}));m.frustumCulled=false;m.castShadow=true;G.add(m);const tag=document.createElement('div');tag.className='ligtag';tag.textContent=l.ko;stage.appendChild(tag);return {...l,n,m,tag,mid:new THREE.Vector3(),st:0};});
 const v=()=>new THREE.Vector3(),A=v(),B=v(),d=v(),o=v(),s1=v(),s2=v(),p=v(),c0=v();
 return {show(on){G.visible=on;for(const l of L)l.tag.style.display=on?'':'none';},strain:()=>Object.fromEntries(L.map(l=>[l.key,+l.st.toFixed(3)])),
  update(){if(!G.visible)return;c0.copy(bodyGroups[CLOSE.body].position);for(const l of L){const P=l.m.geometry.attributes.position,ga=bodyGroups[l.a.body],gb=bodyGroups[l.b.body];let j=0,sum=0;l.mid.set(0,0,0);
   for(let f=0;f<l.n;f++){A.fromArray(l.a.p[f]).applyQuaternion(ga.quaternion).add(ga.position);B.fromArray(l.b.p[f]).applyQuaternion(gb.quaternion).add(gb.position);d.subVectors(B,A);const len=d.length(),e=len/l.rest[f]-1;sum+=e;o.copy(A).add(B).multiplyScalar(0.5);l.mid.addScaledVector(o,1/l.n);o.sub(c0);o.addScaledVector(d,-o.dot(d)/d.lengthSq()).normalize();s1.crossVectors(d,o).normalize();s2.crossVectors(s1,d).normalize();
    const sag=Math.min(0.006,Math.sqrt(Math.max(0,-e))*len*0.35),w=0.00088/Math.sqrt(Math.max(0.8,1+e));for(let i=0;i<=M;i++){const u=i/M,b=4*u*(1-u);p.copy(A).addScaledVector(d,u).addScaledVector(o,0.0012+0.0018*Math.sqrt(b)+sag*b);for(let k=0;k<K;k++,j++){const a=k/K*Math.PI*2,c=Math.cos(a)*w,q=Math.sin(a)*w;P.setXYZ(j,p.x+s1.x*c+s2.x*q,p.y+s1.y*c+s2.y*q,p.z+s1.z*c+s2.z*q);}}}
   P.needsUpdate=true;l.m.geometry.computeVertexNormals();l.st=sum/l.n;const x=Math.max(0,Math.min(1,l.st/(CLOSE.full||0.25)));l.m.material.color.copy(cold).lerp(hot,x*x*(3-2*x));l.m.material.emissive.setRGB(0.25*x*x,0.02*x,0);}},
  tags(){if(!G.visible)return;const r=canvas.getBoundingClientRect(),q=stage.getBoundingClientRect(),up=v(),used=[];for(const l of L){p.copy(l.mid).project(cam);const x=(p.x+1)/2*r.width+r.left-q.left,y=(1-p.y)/2*r.height+r.top-q.top;const [ox,oy]=({atfl:[96,-74],cfl:[92,66],ptfl:[-96,-74]})[l.key]||[90,-60],n=Math.hypot(ox,oy);l.tag.style.left=x+ox+'px';l.tag.style.top=y+oy+'px';l.tag.style.setProperty('--w',n+'px');l.tag.style.setProperty('--a',Math.atan2(-oy,-ox)+'rad');}}};}
if(CLOSE)ld('ligaments.json','d_lig').then(D=>{if(!D)return;LG=initLig(D);LG.show(closeOn);setTime(tcur);});""")
rep("updateSkinMuscles();updateSkinAct(t);\n","updateSkinMuscles();updateSkinAct(t);if(LG)LG.update();if(META.hud)hudText(t);\n")
rep("renderer.render(sc,cam);requestAnimationFrame(frame);","renderer.render(sc,cam);if(LG)LG.tags();requestAnimationFrame(frame);")
i=h.index("function applyStyle(){"); j=h.index("\n",i); assert h[j-1]=="}"; h=h[:j-1]+"applyCloseSkin();}"+h[j:]
rep("|v(side|front|back|iso)$/".replace("|v","^v"),"^v([a-z]+)$/")
rep("r.style.display='';r.innerHTML=ALT.map","r.style.display='';r.classList.toggle('many',ALT.length>2);r.innerHTML=ALT.map")
rep("const KEEP=['bodies',","const KEEP=['ankle','bodies',")
# several movements in one viewer: the texts and the close-up follow the chosen one
rep("function swapMotion(M){const pct=","function swapMotion(M){const y0=META.close_yaw||0,pct=")
rep("Object.assign(META,M.meta);if(SKA)","Object.assign(META,M.meta);if(closeOn){sph.theta+=(META.close_yaw||0)-y0;applyCam();}if(CLOSE){document.getElementById('footData').textContent=META.foot_data;document.getElementById('status').textContent=META.status_text;setSubline();}if(SKA)")
rep("await switchLift(st.lift);applyState(st);}","await switchLift(st.lift);if(META.view0&&!st.view)setView(META.view0);applyState(st);}")
# plain colour when there is no activity data at all (META.plain)
rep("mo.disp=src==='cmc'?mo.act:src==='emg'?mo.emg:src==='so'?mo.so:null;","mo.disp=src==='cmc'?mo.act:src==='emg'?mo.emg:src==='so'?mo.so:null;if(META.plain)mo.disp=0.05;")
rep("'#ckUpper','#ckFollow'],'tech']];","'#ckUpper','#ckFollow',...(CLOSE?['#ckCloseMus']:[])],'tech']];")
rep(" · 체중 ${motion.mass_kg.toFixed(0)} kg"," ${META.plain||META.emg_list?'':`· 체중 ${motion.mass_kg.toFixed(0)} kg`}")
rep("const CLOSE=META.close||null;","const CLOSE=META.close||null;if(META.plain){document.body.classList.add('plain');document.querySelector('#teach .foot').firstChild.nodeValue=(META.plain_note||'')+' ';document.getElementById('footTrunk').style.display='none';}")
rep("</style>","""#altRow.many{flex-wrap:wrap}body.m #altRow.many button{flex:1 1 45%}body.plain #side,body.plain .legendbar,body.plain #src,body.plain #loop{display:none!important}body.m #hud{top:58px;font-size:13px;padding:6px 11px}body.m.simple #hud{top:128px}
#hud{position:absolute;left:50%;transform:translateX(-50%);top:14px;display:none;gap:4px 10px;grid-template-columns:auto auto;background:rgba(255,255,255,.88);color:#1b2530;border-radius:10px;padding:8px 14px;font-size:14px;pointer-events:none;box-shadow:0 1px 6px rgba(0,0,0,.12);z-index:3}body.close #hud{display:grid}#hud b{text-align:right;font-variant-numeric:tabular-nums}#hud.band{grid-template-columns:auto auto auto}#hud i{font-style:normal;font-size:.86em;color:#5b6b7a;white-space:nowrap}#hud b.hi{color:#c0261c}
.ligtag{position:absolute;transform:translate(-50%,-50%);background:rgba(255,255,255,.92);color:#1b2530;border-radius:7px;padding:3px 9px;font-size:13px;font-weight:600;pointer-events:none;white-space:nowrap;z-index:2}.ligtag:after{content:'';position:absolute;left:50%;top:50%;height:1.5px;width:var(--w);background:linear-gradient(90deg,transparent 30px,#1b2530 30px);opacity:.7;transform-origin:0 50%;transform:rotate(var(--a));z-index:-1}
</style>""")
# activity measured by others, given muscle by muscle (motion.emg.of), with a small live panel (META.emg_list) next to the range of uninjured trials (motion.emg.band)
rep("function emgFor(mo,t){const base=mo.name.replace(/_[rl]$/,'');","function emgFor(mo,t){const base=mo.name.replace(/_[rl]$/,'');if(emg&&emg.of){const c=mo.side==='l'?null:emg.of[base];return c?emgVal(c,t):null;}")
rep("function skinActOf(me){if(!SKA","function skinActOf(me){const es=src==='emg'&&motion.emg&&motion.emg.skin;if(es)return es[me.name]?sample(es[me.name],tcur):null;if(!SKA")
rep("function updateSkinAct(t){if(!MSd||!(SKA||LIT))return;","function updateSkinAct(t){const es=src==='emg'&&motion.emg&&motion.emg.skin;if(!MSd||!(SKA||LIT||(motion.emg&&motion.emg.skin)))return;")
rep("const arr=(show&&SKA)?SKA[me.name]:null;let v=arr?sample(arr,t):-1;","const arr=es?es[me.name]:(show&&SKA)?SKA[me.name]:null;let v=arr?sample(arr,t):-1;if(v==null)v=-1;")
rep("}% (모델 추정)`:'측정 자료 없음 · 모양만 따라 움직임'}</span>`:","}% (${META.tip_note||'모델 추정'})`:'측정 자료 없음 · 모양만 따라 움직임'}</span>`:")
rep("(mo.disp!=null?`<br>지금 힘 ${(Math.max(0,Math.min(1,mo.disp))*100).toFixed(0)}%`:'')","(mo.disp!=null?(META.tip_note?`<br>근육 활동 ${(mo.disp*100).toFixed(0)}% <span style=\"opacity:.7\">(${META.tip_note})</span>`:`<br>지금 힘 ${(Math.max(0,Math.min(1,mo.disp))*100).toFixed(0)}%`):META.tip_note?'<br><span style=\"opacity:.8\">측정 자료 없음 · 모양만 따라 움직임</span>':'')")
rep("function trunkNoteText0(){","function trunkNoteText0(){if(META.emg_note)return '· '+META.emg_note;")
rep("if(META.hud)hudText(t);\n","if(META.hud)hudText(t);if(META.emg_list)emgLive(t);\n")
rep("// ligaments: fibre bundles","""if(META.emg_list){const e=document.createElement('div');e.id='emgLive';document.getElementById('stage').appendChild(e);document.body.classList.add('noside');document.getElementById('footTrunk').style.display='none';}
function emgLive(t){const e=document.getElementById('emgLive'),E=motion.emg;if(!e||!E)return;const key=META.lift;if(e._k!==key){e._k=key;const L=META.emg_list,mx=META.emg_max||1;e.innerHTML=`<h5>근육 활동 <span>${META.emg_title}</span></h5>`+L.map(q=>`<div class="er" data-c="${q.ch}"><span>${q.ko}</span><i><em></em><u></u></i><b></b></div>`).join('')+(META.emg_sub?`<small>${META.emg_sub}</small>`:'');document.querySelector('#teach .foot').firstChild.nodeValue=(META.emg_foot||'')+' ';const tn=document.getElementById('trunkNote');if(tn)tn.textContent=trunkNoteText();document.getElementById('legendNote').textContent='';document.getElementById('srcName').textContent='근전도';}
 const mx=META.emg_max||1,w=v=>(Math.max(0,Math.min(1,v/mx))*100).toFixed(1)+'%';e.querySelectorAll('.er').forEach(r=>{const c=r.dataset.c,v=E.channels[c]?sample(E.channels[c],t):null,B=E.band&&E.band[c],em=r.querySelector('em'),u=r.querySelector('u'),b=r.querySelector('b');const lo=B?sample(B[0],t):null,hi=B?sample(B[1],t):null;em.style.display=lo==null?'none':'';if(lo!=null){em.style.left=w(lo);em.style.width=(Math.max(0,Math.min(mx,hi)-Math.min(mx,lo))/mx*100).toFixed(1)+'%';}u.style.width=v==null?'0':w(v);b.textContent=v==null?'–':Math.round(v*100);r.classList.toggle('hi',v!=null&&hi!=null&&v>hi*1.02);r.classList.toggle('lo',v!=null&&lo!=null&&v<lo*.98);});}
// ligaments: fibre bundles""")
rep("if(META.speed0){","if(META.emg_list){document.getElementById('emgLive')._k='';emgLive(tcur);}if(META.color0){const e=document.getElementById('colorMode');e.value=META.color0;e.onchange({target:e});}if(META.speed0){")
rep("const br=bar.getBoundingClientRect();if(!bar.classList","const ev=document.getElementById('emgLive');if(ev&&!land)yT=Math.max(yT,ev.getBoundingClientRect().bottom-10);const br=bar.getBoundingClientRect();if(!bar.classList")
rep("camFit.rs=Math.max(1,(1.95/(t2*f))/3.6);","camFit.rs=Math.max(1,(1.95/(t2*f))/3.6)*(META.compact_r||1);")
rep("</style>","""body.noside #side,body.noside #src,body.noside #loop{display:none!important}
#emgLive{position:absolute;right:14px;top:14px;width:262px;background:rgba(255,255,255,.9);color:#1b2530;border-radius:10px;padding:9px 13px 10px;font-size:13px;pointer-events:none;box-shadow:0 1px 6px rgba(0,0,0,.12);z-index:3}#emgLive h5{margin:0 0 6px;font-size:13px}#emgLive small{display:block;margin-top:6px;font-size:11px;line-height:1.4;color:#5b6673}
.er{display:grid;grid-template-columns:86px 1fr 30px;gap:8px;align-items:center;height:20px}.er i{position:relative;height:11px;background:#e6eaee;border-radius:4px;overflow:hidden}.er em{position:absolute;top:0;bottom:0;background:#b3bcc6}.er u{position:absolute;left:0;top:3px;height:5px;background:#8c2f1c;border-radius:0 3px 3px 0}.er b{text-align:right;font-variant-numeric:tabular-nums;font-weight:600}.er.hi b{color:#b3261e}.er.hi u{background:#e0561f}.er.lo b{color:#1f5fbf}
body.m #emgLive{left:10px;right:auto;top:58px;width:168px;padding:7px 9px;font-size:11.5px}body.m #emgLive h5{font-size:11.5px;margin-bottom:3px}body.m #emgLive h5 span{display:none}.er span{white-space:nowrap}body.m #emgLive small,body.m #emgLive .er:nth-of-type(n+4){display:none}body.m .er{grid-template-columns:64px 1fr 22px;gap:6px;height:17px}body.m.simple #emgLive{top:128px}body.m.noside #hud{left:auto;right:10px;transform:none}
</style>""")
P.write_text(h,encoding='utf-8'); print('v16 written',len(h))
