# -*- coding: utf-8 -*-
"""v10: phone / small-screen layout, touch gestures, deferred data.
- Compact mode (body.m) when the window is <=760 px wide or <=520 px tall (the same query drives CSS and JS):
  the info panel folds to a one-line title with a '자세히' toggle, the patient panel folds to title + phase + 2-line
  description with a '더 보기' toggle, the right-hand numeric panel is hidden (optional bottom sheet via '수치 패널'),
  and the control bar collapses to play + timeline + a horizontally scrolling key-moment strip; everything else
  (views, muscle group, mode/picker/link, speed/loop, activation source, display toggles) moves into a '설정' drawer.
  Touch targets are >=40 px, the timeline thumb is 26 px, the bar honours the safe-area inset.
- The camera fits the model into the strip of screen left free by the panels (distance scale + look-at offset,
  recomputed on fold/unfold, rotation and mode change) so the whole body stays visible between the panels.
- Touch: one finger rotates, two fingers pinch-zoom and pan, a short tap shows the muscle name (tooltip), a long press
  (0.55 s) picks the muscle as a click does on desktop. touch-action:none on the canvas; wheel zoom unchanged.
- Deferred data on phones (not in offline bundles, where everything is inline): the viewer starts with scene + motion +
  leg muscle meshes (~8.8 MB) and fetches the trunk/arm meshes (5.4 MB) after the first frame; the knee collision grids
  (2.6 MB, per-frame SDF sampling) load only when '뼈 관통 방지' is ticked. Desktop loads everything up front as before.
- Pixel ratio capped at 1.5 and shadow map 1024 px in compact mode; the numeric side panel is not rebuilt per frame while hidden.
Backs up v9 to viewer/index_v9_backup.html. The other five viewers are regenerated with trunk/merge_motion.py <trial> --html-only."""
import pathlib,shutil
V=pathlib.Path('/home/user/gait-card/viewer'); P=V/'index.html'; B=V/'index_v9_backup.html'
if not B.exists(): shutil.copy(P,B)
h=B.read_text(encoding='utf-8')
def rep(old,new,n=1):
    global h
    c=h.count(old); assert c==n,(c,old[:100]); h=h.replace(old,new)
# ---------------- head / CSS
rep('<meta name="viewport" content="width=device-width, initial-scale=1">','<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">')
rep("@media (max-width:760px){#info{width:auto;right:12px}#side{display:none}#bar{bottom:8px}}\n","")
rep("@media (max-width:760px){#pick{right:12px;width:auto;max-height:44vh;bottom:120px}}\n","")
rep("@media (max-width:760px){#teach{width:auto;right:12px;font-size:14px;max-height:46vh;overflow:auto}#teach h2{font-size:19px}body.simple #kmbar{display:none}}\n</style>",
r"""/* v10: compact (phone / small window) layout — body.m is set from the same media query as the JS */
canvas{touch-action:none}
#info .tog,#teach .tog,#moreBtn,#drawer{display:none}
.tog{position:absolute;right:8px;top:6px;font-size:12px;padding:7px 11px;border-radius:999px;min-height:36px}
#drawer .drow{display:flex;flex-wrap:wrap;gap:6px;align-items:center;padding:6px 0 4px;border-top:1px solid var(--line)}
#drawer .dl{font-size:11px;color:var(--text2);width:100%;margin:0 0 -2px}
body.m #info .tog,body.m #teach .tog{display:inline-block}
body.m #info,body.m #teach{right:12px;width:auto}
body.m #info h1,body.m #teach h2{padding-right:76px}
body.m #info:not(.open) h1{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin:0;line-height:1.5}
body.m #info:not(.open)>:not(h1):not(.tog){display:none}
body.m #info.open{max-height:55vh;overflow:auto}
body.m #teach{font-size:14px;line-height:1.45}body.m #teach h2{font-size:18px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;line-height:1.45}
body.m #teach .ph{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin:0 0 3px}
body.m #teach:not(.open) #tDesc{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;height:2.9em;margin:2px 0 0}
body.m #teach:not(.open) #tMus,body.m #teach:not(.open) .foot{display:none}
body.m #teach.open{max-height:60vh;overflow:auto}
body.m #tKm{display:none}
body.m #side{display:none}body.m.showside:not(.simple) #side{display:block;top:auto;bottom:var(--barh,130px);left:12px;right:12px;width:auto;height:34vh;max-height:none}
body.m #bar{bottom:max(8px,env(safe-area-inset-bottom));padding:8px 10px;gap:6px}
body.m #bar.open{max-height:72vh;overflow:auto}
body.m .row{gap:6px}body.m #bar .r2 .sp{display:none}
body.m #bar button,body.m #bar select,body.m #pick button,body.m #pick select,body.m #teach .kmrow button{min-height:40px;padding:8px 12px;font-size:14px}
body.m #play{width:46px;min-height:44px}
body.m #tl{min-width:100px;height:44px}body.m #phases{top:4px}
body.m #slider{top:8px;height:36px;-webkit-appearance:none;appearance:none;background:transparent}
body.m #slider::-webkit-slider-runnable-track{height:6px;background:#c9d3de;border-radius:3px}
body.m #slider::-webkit-slider-thumb{-webkit-appearance:none;width:26px;height:26px;border-radius:50%;background:var(--accent);border:3px solid #fff;box-shadow:0 1px 4px rgba(0,0,0,.3);margin-top:-10px}
body.m #slider::-moz-range-track{height:6px;background:#c9d3de;border-radius:3px}
body.m #slider::-moz-range-thumb{width:26px;height:26px;border-radius:50%;background:var(--accent);border:3px solid #fff}
body.m #readout{font-size:11px;white-space:normal;line-height:1.25;max-width:34%}
body.m #kmbar{display:flex;flex-wrap:nowrap;overflow-x:auto;flex:1;min-width:0;gap:6px;padding-bottom:2px;scrollbar-width:none}
body.m #kmbar::-webkit-scrollbar{display:none}body.m #kmbar button{white-space:nowrap;flex:0 0 auto}
body.m #moreBtn{display:inline-block;flex:0 0 auto}
body.m #bar.open #drawer{display:block}
body.m #grp{max-width:100%;flex:1}body.m #drawer select{max-width:100%}
body.m label.ck{min-height:40px;padding:4px 6px;font-size:14px}body.m label.ck input[type=checkbox]{width:20px;height:20px}
body.m input[type=range].mini{width:110px;height:30px}
body.m #pick{top:12px;left:12px;right:12px;bottom:auto;width:auto;max-height:calc(100% - 160px);font-size:13px}
body.m #pick .chip{font-size:13px;padding:7px 11px;min-height:36px}
body.m #toast{bottom:calc(var(--barh,130px) + 6px);font-size:14px;max-width:calc(100vw - 24px)}
body.m #linkbox{top:40%}
@media (max-height:520px){body.m #info,body.m #teach{right:auto;width:min(44vw,360px)}body.m #pick{right:auto;width:min(56vw,440px)}
 body.m #bar{flex-direction:row;flex-wrap:wrap;align-items:center}body.m #bar .r1,body.m #bar .r2{display:contents}body.m #tl{flex:1 1 120px}body.m #kmbar{flex:2 1 170px}body.m #readout{max-width:120px}body.m #drawer{flex-basis:100%}}
</style>""")
# ---------------- HTML
rep('<span style="font-weight:400;color:var(--text2)">· Rajagopal 2016</span></h1>','<span style="font-weight:400;color:var(--text2)">· Rajagopal 2016</span></h1><button class="tog" id="infoTog" title="설명·범례 펼치기">자세히</button>')
rep(' <h2 id="tTitle">걷기 한 걸음</h2>\n',' <h2 id="tTitle">걷기 한 걸음</h2><button class="tog" id="teachTog" title="설명 전체 보기">더 보기</button>\n')
rep(' <div class="row">\n  <button id="play"',' <div class="row r1">\n  <button id="play"')
rep(' <div class="row">\n  <select id="grp"',' <div class="row r2">\n  <select id="grp"')
rep(' <div class="row tech">\n  <select id="src"',' <div class="row r3 tech">\n  <select id="src"')
rep('  <span style="flex:1"></span>','  <span class="sp" style="flex:1"></span>')
rep('근육 고르기·벗기기</button>\n </div>','근육 고르기·벗기기</button>\n  <button id="moreBtn" title="시점·근육군·표시 설정 펼치기">설정 ▾</button>\n </div>')
rep('카메라 따라가기</label>\n </div>\n</div>','카메라 따라가기</label>\n </div>\n <div id="drawer"></div>\n</div>')
# ---------------- JS: compact detection + deferred loading
rep("const [scene,motion,MM,MS,CO]=await Promise.all([ld('scene.json','d_scene',true),ld('motion.json','d_motion',true),ld('muscles_mesh.json','d_mm'),ld('muscles_skin.json','d_ms'),ld('collision.json','d_co')]);",
"const MQ=matchMedia('(max-width:760px),(max-height:520px)');let compact=MQ.matches;document.body.classList.toggle('m',compact);\n"
"const LAZY=compact&&!document.getElementById('d_ms')&&!document.getElementById('d_co'); // phones: trunk/arm meshes after the first frame, collision grids on demand (offline bundles have everything inline)\n"
"const [scene,motion,MM,MS0,CO0]=await Promise.all([ld('scene.json','d_scene',true),ld('motion.json','d_motion',true),ld('muscles_mesh.json','d_mm'),LAZY?null:ld('muscles_skin.json','d_ms'),LAZY?null:ld('collision.json','d_co')]);\n"
"let MS=MS0,CO=CO0;")
rep("renderer.setPixelRatio(Math.min(devicePixelRatio,2));","renderer.setPixelRatio(Math.min(devicePixelRatio,compact?1.5:2));")
rep("dl.shadow.mapSize.set(2048,2048)","dl.shadow.mapSize.set(compact?1024:2048,compact?1024:2048)")
rep("if(MS&&MS.bones){try{","function initBp3dBones(MS){if(!(MS&&MS.bones))return;try{")
rep(" bp3dBones=true;}catch(e){console.error('bp3d bones failed',e);}}"," bp3dBones=true;}catch(e){console.error('bp3d bones failed',e);}}\ninitBp3dBones(MS);")
rep("let COd=null;if(CO&&MMd&&CO.nV===MMd.nV){try{","let COd=null;function initCollision(CO){if(!(CO&&MMd&&CO.nV===MMd.nV))return;try{")
rep("on:true,pushed:0};}catch(e){console.error('collision load failed',e);}}","on:document.getElementById('ckCol').checked,pushed:0};}catch(e){console.error('collision load failed',e);}}\ninitCollision(CO);")
rep("if(MS&&MS.meshes&&MS.nV){try{","function initSkin(MS){if(!(MS&&MS.meshes&&MS.nV))return;try{")
rep("skinMesh=null;MSd=null;}}","skinMesh=null;MSd=null;}}\ninitSkin(MS);")
rep("if(MSd)for(const me of MSd.meshes){const b=baseName(me.name);regMus(me.name,b,me.side||'',me.ko||b,me.en||b,'skin');}",
"function regSkinMus(){if(MSd)for(const me of MSd.meshes){const b=baseName(me.name);regMus(me.name,b,me.side||'',me.ko||b,me.en||b,'skin');}}regSkinMus();")
# ---------------- JS: camera fit + touch gestures
rep("const target=new THREE.Vector3(0,0.85,0);let sph={r:3.6,theta:0.6,phi:1.25};\nfunction applyCam(){cam.position.set(target.x+sph.r*Math.sin(sph.phi)*Math.sin(sph.theta),target.y+sph.r*Math.cos(sph.phi),target.z+sph.r*Math.sin(sph.phi)*Math.cos(sph.theta));cam.lookAt(target);}",
"const target=new THREE.Vector3(0,0.85,0);let sph={r:3.6,theta:0.6,phi:1.25};const camFit={rs:1,dx:0,dy:0};let showSide=false,barH0=0;const _la=new THREE.Vector3();\n"
"// v10: camFit.rs scales the orbit radius and dx/dy shift the look-at point (fractions of the radius) so the model sits in the part of the screen the panels leave free\n"
"function applyCam(){const R=sph.r*camFit.rs;_la.set(target.x+camFit.dx*R*Math.cos(sph.theta),target.y+camFit.dy*R,target.z-camFit.dx*R*Math.sin(sph.theta));cam.position.set(_la.x+R*Math.sin(sph.phi)*Math.sin(sph.theta),_la.y+R*Math.cos(sph.phi),_la.z+R*Math.sin(sph.phi)*Math.cos(sph.theta));cam.lookAt(_la);}")
rep("canvas.addEventListener('pointerdown',e=>{drag={x:e.clientX,y:e.clientY,x0:e.clientX,y0:e.clientY,t0:performance.now(),b:e.button,sh:e.shiftKey};canvas.setPointerCapture(e.pointerId);});\n"
"canvas.addEventListener('pointerup',e=>{const d=drag;drag=null;if(d&&d.b===0&&!d.sh&&Math.hypot(e.clientX-d.x0,e.clientY-d.y0)<6&&performance.now()-d.t0<1500)clickPick(e);});canvas.addEventListener('contextmenu',e=>e.preventDefault());\n"
"canvas.addEventListener('pointermove',e=>{if(!drag){hover(e);return;}const dx=e.clientX-drag.x,dy=e.clientY-drag.y;drag.x=e.clientX;drag.y=e.clientY;\n"
" if(drag.b===2||drag.sh){const s=sph.r*0.0012;const right=new THREE.Vector3().setFromMatrixColumn(cam.matrix,0),up=new THREE.Vector3().setFromMatrixColumn(cam.matrix,1);followOff.addScaledVector(right,-dx*s).addScaledVector(up,dy*s);if(!follow)target.addScaledVector(right,-dx*s).addScaledVector(up,dy*s);}\n"
" else{sph.theta-=dx*0.006;sph.phi=Math.max(0.05,Math.min(Math.PI-0.05,sph.phi-dy*0.006));}applyCam();});",
"// v10: pointer handling — mouse/pen as before; touch adds two-finger pinch (zoom) + pan, tap = name, long press = pick\n"
"const ptrs=new Map();let pinch=null,pressT=null;\n"
"function ptrDist(){const a=[...ptrs.values()];return Math.hypot(a[0].x-a[1].x,a[0].y-a[1].y);}function ptrMid(){const a=[...ptrs.values()];return {x:(a[0].x+a[1].x)/2,y:(a[0].y+a[1].y)/2};}\n"
"function panBy(dx,dy){const s=sph.r*camFit.rs*0.0012;const right=new THREE.Vector3().setFromMatrixColumn(cam.matrix,0),up=new THREE.Vector3().setFromMatrixColumn(cam.matrix,1);followOff.addScaledVector(right,-dx*s).addScaledVector(up,dy*s);if(!follow)target.addScaledVector(right,-dx*s).addScaledVector(up,dy*s);}\n"
"canvas.addEventListener('pointerdown',e=>{canvas.setPointerCapture(e.pointerId);clearTimeout(pressT);\n"
" if(e.pointerType==='touch'){ptrs.set(e.pointerId,{x:e.clientX,y:e.clientY});if(ptrs.size===2){drag=null;const m=ptrMid();pinch={d0:ptrDist(),r0:sph.r,mx:m.x,my:m.y};return;}if(ptrs.size>2){pinch=null;drag=null;return;}}\n"
" drag={x:e.clientX,y:e.clientY,x0:e.clientX,y0:e.clientY,t0:performance.now(),b:e.button,sh:e.shiftKey,touch:e.pointerType==='touch',moved:false};\n"
" if(drag.touch&&compact){const d=drag;pressT=setTimeout(()=>{if(drag===d&&!d.moved){d.longed=true;clickPick({clientX:d.x0,clientY:d.y0});}},550);}});\n"
"function ptrEnd(e){clearTimeout(pressT);const d=drag;\n"
" if(e.pointerType==='touch'){ptrs.delete(e.pointerId);if(pinch){if(ptrs.size<2){pinch=null;if(ptrs.size===1){const p=[...ptrs.values()][0];drag={x:p.x,y:p.y,x0:p.x,y0:p.y,t0:0,b:0,sh:false,touch:true,moved:true};}else drag=null;}return;}if(ptrs.size){drag=null;return;}}\n"
" drag=null;if(d&&!d.longed&&d.b===0&&!d.sh&&Math.hypot(e.clientX-d.x0,e.clientY-d.y0)<6&&performance.now()-d.t0<1500){if(compact&&d.touch)tapInfo(e);else clickPick(e);}}\n"
"canvas.addEventListener('pointerup',ptrEnd);canvas.addEventListener('pointercancel',ptrEnd);canvas.addEventListener('contextmenu',e=>e.preventDefault());\n"
"canvas.addEventListener('pointermove',e=>{if(e.pointerType==='touch'&&ptrs.has(e.pointerId))ptrs.set(e.pointerId,{x:e.clientX,y:e.clientY});\n"
" if(pinch&&ptrs.size===2){const d=ptrDist(),m=ptrMid();if(d>0)sph.r=Math.max(0.5,Math.min(14,pinch.r0*pinch.d0/d));panBy(m.x-pinch.mx,m.y-pinch.my);pinch.mx=m.x;pinch.my=m.y;applyCam();return;}\n"
" if(!drag){hover(e);return;}const dx=e.clientX-drag.x,dy=e.clientY-drag.y;drag.x=e.clientX;drag.y=e.clientY;if(!drag.moved&&Math.hypot(e.clientX-drag.x0,e.clientY-drag.y0)>6){drag.moved=true;clearTimeout(pressT);}\n"
" if(drag.b===2||drag.sh)panBy(dx,dy);else{sph.theta-=dx*0.006;sph.phi=Math.max(0.05,Math.min(Math.PI-0.05,sph.phi-dy*0.006));}applyCam();});\n"
"let tipT=null;function tapInfo(e){hoverT=0;hover(e);if(tip.style.display==='block'){const w=tip.offsetWidth;tip.style.left=Math.max(6,Math.min(innerWidth-w-6,e.clientX-w/2))+'px';tip.style.top=Math.max(6,e.clientY-70)+'px';clearTimeout(tipT);tipT=setTimeout(()=>tip.style.display='none',2600);}}")
rep("function resize(){const w=innerWidth,h=innerHeight;renderer.setSize(w,h,false);cam.aspect=w/h;cam.updateProjectionMatrix();}",
"function resize(){const w=innerWidth,h=innerHeight;renderer.setSize(w,h,false);cam.aspect=w/h;cam.updateProjectionMatrix();layoutBand();}")
# ---------------- JS: per-frame text / side panel / mode
rep(" document.getElementById('readout').textContent=t.toFixed(3)+' s · 오른발 '+pct.toFixed(0)+'% · '+ph[0]+' '+ph[1];",
" document.getElementById('readout').textContent=compact?('오른발 '+pct.toFixed(0)+'% · '+ph[1]):(t.toFixed(3)+' s · 오른발 '+pct.toFixed(0)+'% · '+ph[0]+' '+ph[1]);")
rep("if(simple)updateTeach();else updateSide(t);}","if(simple)updateTeach();else if(!compact||showSide)updateSide(t);}")
rep("if(!simple)updateSide(tcur);}","if(!simple)updateSide(tcur);layoutBand();}")
rep("document.getElementById('ckCol').onchange=e=>{if(COd)COd.on=e.target.checked;setTime(tcur);};if(!COd)document.getElementById('ckCol').parentElement.style.display='none';",
"document.getElementById('ckCol').onchange=e=>{if(COd)COd.on=e.target.checked;else if(LAZY&&e.target.checked)loadCollision();setTime(tcur);};if(!COd&&!LAZY)document.getElementById('ckCol').parentElement.style.display='none';if(LAZY&&!COd)document.getElementById('ckCol').checked=false;")
rep("const pk=document.getElementById('pick');if(pk.style.display!=='block')pk.style.display='block';","const pk=document.getElementById('pick');if(pk.style.display!=='block'&&!compact)pk.style.display='block';")
# ---------------- JS: start-up
rep("document.getElementById('subline').innerHTML=`${META.subline_prefix||`자유 속도 보행 ${(stride/period).toFixed(2)} m/s`} · 근육 ${nM}개${MSd?` + 체간·상지·발 ${MSd.meshes.filter(m=>!m.tendon).length}개`:''} · 체중 ${motion.mass_kg.toFixed(0)} kg · <a href=\"${META.card_url||'https://claude.ai/artifact/Wivv31sHkRrzmZKoKXwM7v'}\">${META.card_label||'보행 카드로'}</a>`;",
"function setSubline(){document.getElementById('subline').innerHTML=`${META.subline_prefix||`자유 속도 보행 ${(stride/period).toFixed(2)} m/s`} · 근육 ${nM}개${MSd?` + 체간·상지·발 ${MSd.meshes.filter(m=>!m.tendon).length}개`:''} · 체중 ${motion.mass_kg.toFixed(0)} kg · <a href=\"${META.card_url||'https://claude.ai/artifact/Wivv31sHkRrzmZKoKXwM7v'}\">${META.card_label||'보행 카드로'}</a>`;}setSubline();")
rep("setRange('cycle');applyCam();setTime(range[0]);buildGroupUI();wireV6();buildPickUI();wireV9();applyState(parseState());document.getElementById('loading').remove();",
"setRange('cycle');applyCam();setTime(range[0]);buildGroupUI();wireV6();buildPickUI();wireV9();wireV10();applyState(parseState());document.getElementById('loading').remove();if(LAZY)setTimeout(loadSkin,400);")
rep("window.__viewer={setTime,setPlaying,","window.__viewer={get cam(){return {sph:{...sph},fit:{...camFit},off:[followOff.x,followOff.y,followOff.z]};},get compact(){return compact;},get lazy(){return LAZY;},layoutBand,setTime,setPlaying,")
rep("// ---------- start ----------",
r"""// ---------- v10: compact layout, drawer, camera band fit, deferred data ----------
function layoutBand(){const W=innerWidth||1,H=innerHeight||1;if(!compact){camFit.rs=1;camFit.dx=0;camFit.dy=0;applyCam();return;}
 const hdr=document.getElementById(simple?'teach':'info'),bar=document.getElementById('bar'),sideEl=document.getElementById('side');const land=H<=520&&W>H;
 let yT=12,xL=0;if(hdr&&getComputedStyle(hdr).display!=='none'){const r=hdr.getBoundingClientRect();if(land&&r.right<W*0.62)xL=r.right+8;else yT=Math.max(yT,r.bottom);}
 const br=bar.getBoundingClientRect();if(!bar.classList.contains('open'))barH0=br.height;let yB=bar.classList.contains('open')?br.bottom-barH0:br.top;
 if(!simple&&showSide&&sideEl&&getComputedStyle(sideEl).display!=='none')yB=Math.min(yB,sideEl.getBoundingClientRect().top);
 document.documentElement.style.setProperty('--barh',Math.round(H-(bar.classList.contains('open')?br.bottom-barH0:br.top)+8)+'px');
 const hb=Math.max(60,yB-yT),f=hb/H,t2=2*Math.tan(cam.fov*Math.PI/360),yc=(yT+yB)/2,xc=(xL+W)/2;
 camFit.rs=Math.max(1,(1.95/(t2*f))/3.6);camFit.dy=((yc-H/2)/H)*t2;camFit.dx=((W/2-xc)/W)*t2*(W/H);applyCam();}
const DRAWER_ROWS=[['시점',['[data-view=side]','[data-view=front]','[data-view=back]','[data-view=iso]']],['보기',['#modeBtn','#pickBtn','#linkBtn']],['근육군 강조',['#grp']],['재생',['#speed','#loop']],
 ['활성도·배색·근육 표시',['#src','#colorMode','#musStyle'],'tech'],['켜고 끄기',['#thick','#ckTrunk','#ckCol','#ckBone','#ckMk','#ckExp','#ckGrf','#ckUpper','#ckFollow'],'tech']];
const _moved=[];
function moveTo(n,dest){const ph=document.createComment('v10');n.parentNode.insertBefore(ph,n);dest.appendChild(n);_moved.push([n,ph]);}
function moveBack(){while(_moved.length){const [n,ph]=_moved.pop();if(ph.parentNode)ph.parentNode.replaceChild(n,ph);}}
function buildDrawer(){const dr=document.getElementById('drawer');if(!dr||dr.childElementCount)return;
 for(const [lab,sels,cls] of DRAWER_ROWS){const row=document.createElement('div');row.className='drow'+(cls?' '+cls:'');row.innerHTML=`<span class="dl">${lab}</span>`;
  for(const s of sels){let n=document.querySelector(s);if(!n)continue;if(n.tagName==='INPUT')n=n.closest('label')||n;moveTo(n,row);}dr.appendChild(row);}
 const l=document.createElement('label');l.className='ck tech';l.title='EMG 대 CMC 막대, 활성도 상위 근육, 관절각을 아래쪽 패널로 보여 줍니다(분석 모드)';l.innerHTML='<input type="checkbox" id="ckSide">수치 패널 (EMG·관절각)';dr.lastElementChild.appendChild(l);
 l.firstChild.onchange=e=>{showSide=e.target.checked;document.body.classList.toggle('showside',showSide);if(showSide)updateSide(tcur);requestAnimationFrame(layoutBand);};}
function setCompact(on){compact=on;document.body.classList.toggle('m',on);
 if(on)buildDrawer();else{moveBack();const dr=document.getElementById('drawer');if(dr)dr.innerHTML='';document.getElementById('bar').classList.remove('open');document.getElementById('moreBtn').textContent='설정 ▾';showSide=false;document.body.classList.remove('showside');}
 setTime(tcur);requestAnimationFrame(layoutBand);}
function wireV10(){const mb=document.getElementById('moreBtn'),bar=document.getElementById('bar');mb.onclick=()=>{const o=bar.classList.toggle('open');mb.textContent=o?'설정 ▴':'설정 ▾';};
 const it=document.getElementById('infoTog'),inf=document.getElementById('info');it.onclick=()=>{const o=inf.classList.toggle('open');it.textContent=o?'접기':'자세히';requestAnimationFrame(layoutBand);};
 const tt=document.getElementById('teachTog'),te=document.getElementById('teach');tt.onclick=()=>{const o=te.classList.toggle('open');tt.textContent=o?'접기':'더 보기';requestAnimationFrame(layoutBand);};
 document.addEventListener('gesturestart',e=>e.preventDefault());
 const onMQ=e=>{if(e.matches!==compact)setCompact(e.matches);};if(MQ.addEventListener)MQ.addEventListener('change',onMQ);else if(MQ.addListener)MQ.addListener(onMQ);
 const pf=document.querySelector('#pick .pkfoot');if(pf&&compact)pf.textContent=pf.textContent.replace('3D 화면에서 근육을 클릭해도 고를 수 있습니다(드래그는 회전).','3D 화면을 짧게 누르면 근육 이름이 뜨고, 길게 누르면 그 근육이 골라집니다(한 손가락 드래그 회전, 두 손가락 확대·이동).');
 if(compact)setCompact(true);else requestAnimationFrame(layoutBand);}
let _skinLoading=false,_coLoading=false;
function afterSkin(){regSkinMus();buildPickUI();document.getElementById('ckTrunk').parentElement.style.display='';document.getElementById('attrib').style.display='';document.getElementById('trunkNote').style.display='';document.getElementById('trunkNote').textContent=trunkNoteText();setSubline();applyStyle();applyVis();setGroup(curGroup);setTime(tcur);toast('몸통·팔·발 근육을 불러왔습니다');}
function loadSkin(){if(MSd||_skinLoading)return;_skinLoading=true;optJ('muscles_skin.json').then(ms=>{_skinLoading=false;if(!ms)return;MS=ms;initBp3dBones(MS);initSkin(MS);if(MSd)afterSkin();});}
function loadCollision(){if(COd||_coLoading)return;_coLoading=true;toast('무릎 뼈 관통 방지 데이터를 불러오는 중…');optJ('collision.json').then(co=>{_coLoading=false;if(!co){toast('불러오지 못했습니다');return;}CO=co;initCollision(CO);if(COd){COd.on=document.getElementById('ckCol').checked;setTime(tcur);}});}
// ---------- start ----------""")
P.write_text(h,encoding='utf-8'); print('v10 written',len(h),'bytes')
