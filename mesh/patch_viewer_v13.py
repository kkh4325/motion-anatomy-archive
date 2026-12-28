# -*- coding: utf-8 -*-
"""v13: support for the pitching trial. Everything is switched on by meta / literature keys, so the other viewers behave exactly as in v12.1.
- literature_foot.json with oneshot:true, side:'r', edges_pct and phase_means: phase means of one side only, over the whole movement (throwing arm and shoulder).
- meta.src0: activity source shown first; meta.no_cmc: the trial has no CMC solution, the option is removed.
- meta.speed0: playback speed at the start; 0.05x is offered when it is set.
- meta.rubber {x,z,w,d}: pitching rubber (drawing); motion.ball {P:[[x,y,z]|null per frame], r}: the ball.
Backs up v12.1 to viewer/index_v12_backup.html. The other viewers are regenerated with trunk/merge_motion.py <trial> --html-only."""
import pathlib,shutil
V=pathlib.Path('/home/user/gait-card/viewer'); P=V/'index.html'; B=V/'index_v12_backup.html'
if not B.exists(): shutil.copy(P,B)
h=B.read_text(encoding='utf-8')
def rep(old,new,n=1):
    global h
    c=h.count(old); assert c==n,(c,old[:120]); h=h.replace(old,new)
# ---- literature layer for one side of a one-shot movement
rep("function litEntry(me){if(!LIT||!litOn||!me)return null;","const LITARM=!!(LIT&&LIT.oneshot); // v13: arm and shoulder phase means (pitching)\nfunction litEntry(me){if(!LIT||!litOn||!me||(LIT.side&&me.side!==LIT.side))return null;")
rep("function litRaw(e,t,side){","function litRaw(e,t,side){if(LITARM){const p=gaitPct(t),E=LIT.edges_pct,m=e.phase_means;for(let k=m.length-1;k>=0;k--)if(p>=E[k]-1e-6)return m[k];return m[0];}")
rep("if(LIT){GROUPS.foot.noact=false;","if(LITARM){GROUPS.arm.noact=false;GROUPS.arm.lit=true;GROUPS.arm.ko='던지는 팔·어깨 — 문헌 평균 패턴(측정 아님)';GROUPS.arm.desc=LIT.group_desc||GROUPS.arm.desc;}\nif(LIT&&!LITARM){GROUPS.foot.noact=false;")
rep("((LIT&&litOn&&src!=='none')?' · 발은 문헌':'')","((LIT&&litOn&&src!=='none')?(LITARM?' · 던지는 팔은 문헌':' · 발은 문헌'):'')")
rep("function trunkNoteText(){let s=trunkNoteText0();","function trunkNoteText(){let s=trunkNoteText0();if(LITARM){if(litOn&&src!=='none')s=s.replace('팔·발 근육은','왼팔·발 근육은')+' · 던지는 팔·어깨 색 = 문헌 구간 평균('+(LIT.short||'')+', 이 투수 측정 아님)';return s;}")
rep("if(LIT){document.getElementById('attrib').textContent+=' · 발 안쪽","if(LITARM){document.getElementById('attrib').textContent+=' · 던지는 팔·어깨 근육 색: 문헌의 구간별 평균 근전도('+(LIT.short||'')+', 다른 투수들) — 이 투수 측정 아님';document.getElementById('footTrunk').textContent='몸통(허리·배)과 다리 근육 색은 모델 계산(정적 최적화) 추정값입니다. '+(LIT.disclaimer||'');}\nif(LIT&&!LITARM){document.getElementById('attrib').textContent+=' · 발 안쪽")
rep("if(LIT)document.getElementById('ckLitWrap').style.display='';","if(LIT)document.getElementById('ckLitWrap').style.display='';if(LITARM){const w=document.getElementById('ckLitWrap');w.title='던지는 팔과 어깨 근육의 색을 논문에 실린 다른 투수들의 구간별 평균 근전도로 표시(이 투수 측정값 아님)';w.lastChild.textContent='팔 문헌 패턴';}")
# ---- rubber and ball
rep("// ---------- bones ----------\n","""// ---------- v13: pitching rubber and ball (drawings; the ball sits in the hand until release)
const RUB=META.rubber||null,BALL=motion.ball||null;let ballM=null;
if(RUB){const r=new THREE.Mesh(new THREE.BoxGeometry(RUB.d,0.012,RUB.w),new THREE.MeshStandardMaterial({color:0xf4f6f8,roughness:0.8,metalness:0}));r.position.set(RUB.x,0.006,RUB.z);r.receiveShadow=true;sc.add(r);const e=new THREE.LineSegments(new THREE.EdgesGeometry(r.geometry),new THREE.LineBasicMaterial({color:0x7c8894}));e.position.copy(r.position);sc.add(e);}
if(BALL){ballM=new THREE.Mesh(new THREE.SphereGeometry(BALL.r,24,16),new THREE.MeshStandardMaterial({color:0xffffff,roughness:0.6,metalness:0}));ballM.castShadow=true;sc.add(ballM);}
function updateBall(fi,u){if(!ballM)return;const a=BALL.P[fi],b=BALL.P[fi+1];ballM.visible=!!a;if(!a)return;const c=b||a;ballM.position.set(a[0]+(c[0]-a[0])*u,a[1]+(c[1]-a[1])*u,a[2]+(c[2]-a[2])*u);}
// ---------- bones ----------
""")
rep("const u=Math.max(0,Math.min(1,f-fi));\n for(const b of bodyNames)","const u=Math.max(0,Math.min(1,f-fi));updateBall(fi,u);\n for(const b of bodyNames)")
# ---- source and speed at the start
rep("wireV10();applyState(parseState());","wireV10();if(META.no_cmc){const o=document.querySelector('#src [value=cmc]');if(o)o.remove();const g=document.getElementById('emgN');if(g&&g.parentNode.firstChild.nodeType===3)g.parentNode.firstChild.nodeValue='근육 활성도 (추정) ';}if(META.src0){const e=document.getElementById('src');e.value=META.src0;e.onchange({target:e});}if(META.speed0){const e=document.getElementById('speed'),o=document.createElement('option');o.value='0.05';o.textContent='0.05×';e.insertBefore(o,e.firstChild);e.value=String(META.speed0);speed=META.speed0;}applyState(parseState());")
rep("if([0.1,0.25,0.5,1].includes(v))","if((META.speed0?[0.05,0.1,0.25,0.5,1]:[0.1,0.25,0.5,1]).includes(v))")
P.write_text(h,encoding='utf-8'); print('v13 written',len(h))
