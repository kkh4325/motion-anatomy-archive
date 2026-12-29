# -*- coding: utf-8 -*-
"""Build the walking card (patch of index.html, template v0.3) and the running card (card_run/index.html) from card_data_*.json.
Both cards share one data-driven script (charts, tiles, phases, EMG validation, trunk SO section, phase table, muscle table).
usage: python3 build_cards.py [RUN_VIEWER_URL] [RUN_CARD_URL] [STAIRS_VIEWER_URL] [STAIRS_CARD_URL]"""
import json,re,pathlib,shutil,sys
HOME=pathlib.Path('/home/user/gait-card')
WALK_VIEWER='https://claude.ai/artifact/7dYTJuGimxFX9G12V25d79'; WALK_CARD='https://claude.ai/artifact/Wivv31sHkRrzmZKoKXwM7v'
RUN_VIEWER=sys.argv[1] if len(sys.argv)>1 else 'https://claude.ai/artifact/M6C5z5aELKrnYLwPdwiXxK'; RUN_CARD=sys.argv[2] if len(sys.argv)>2 else 'https://claude.ai/artifact/8U1ypF7WFp1K2dwNe6sdyD'
STAIRS_VIEWER=sys.argv[3] if len(sys.argv)>3 else 'https://claude.ai/artifact/NxaYZW9XSUbiQKsayhcPnf'; STAIRS_CARD=sys.argv[4] if len(sys.argv)>4 else 'https://claude.ai/artifact/8hm7Zcvw3durz32NVDRvig'
_AU=json.load(open(HOME/'stairs_lencioni/artifact_urls.json')) if (HOME/'stairs_lencioni/artifact_urls.json').exists() else {'viewer':'STAIRS2_VIEWER_URL','card':'STAIRS2_CARD_URL'}
STAIRS2_VIEWER=_AU['viewer']; STAIRS2_CARD=_AU['card']
STAIRSUP_CARD='https://kkh4325.github.io/motion-anatomy-archive/stairsup/index.html'; STAIRSUP_VIEWER='https://kkh4325.github.io/motion-anatomy-archive/stairsup/viewer/index.html'   # Card 04 (site only)
STAIRSUP2_CARD='https://kkh4325.github.io/motion-anatomy-archive/stairsup2/index.html'; STAIRSUP2_VIEWER='https://kkh4325.github.io/motion-anatomy-archive/stairsup2/viewer/index.html'   # Card 04b (site only)
BK=HOME/'index_v02_backup.html'
if not BK.exists(): shutil.copy(HOME/'index.html',BK)
src=BK.read_text(encoding='utf-8')
css=re.search(r'<style>.*?</style>',src,re.S).group(0)
css=css.replace('.phases{display:grid;grid-template-columns:minmax(64px,3fr) 10fr 19fr 19fr 12fr 13fr 12fr 13fr;','.phases{display:grid;grid-template-columns:var(--cols,minmax(64px,3fr) 10fr 19fr 19fr 12fr 13fr 12fr 13fr);')
assert 'var(--cols' in css
WD=json.load(open(HOME/'card_data_walk.json')); RD=json.load(open(HOME/'card_data_run.json')); SD=json.load(open(HOME/'card_data_stairs.json'))
# ------------------------------------------------------------------ shared script
JS=r'''<script>
const D=JSON.parse(document.getElementById('data').textContent);
const RUN=D.trial==='run',STAIRSUP=(D.trial==='stairsup'||D.trial==='stairsup2'),STAIRS=(D.trial==='stairs'||D.trial==='stairs2'||STAIRSUP),SIT=D.trial==='sit',STS=D.trial==='sts',ONE=STS||SIT,OS=D.sts||D.sit||null,SO=STS?D.sts.seat_off_pct:SIT?D.sit.seat_contact_pct:null;
const S=['var(--s1)','var(--s2)','var(--s3)','var(--s4)'];
const tip=document.getElementById('tip');
const f1=x=>x==null?'–':(Math.round(x*10)/10).toLocaleString();
const f2=x=>x==null?'–':x.toFixed(2);
const pk=(a)=>{let m=-1e9,i=0;a.forEach((v,k)=>{if(v!=null&&v>m){m=v;i=k}});return [m,i]};
const C=D.source.cycle,st=C.stance_pct;
// ---- tiles
const [maxKnee,maxKneeI]=pk(D.angles.knee_flexion);
const pf=D.moments_Nm_per_kg.ankle_dorsiflexion_moment.filter(v=>v!=null);const pfMax=Math.min(...pf);
const g=D.grf_BW.vertical;
let tiles;
if(RUN){const [gmax,gi]=pk(g);let flight=100-2*st;if(C.contralateral_HS&&C.contralateral_HS.length&&C.contralateral_TO&&C.contralateral_TO.length)flight=((C.contralateral_HS[0]-C.TO)+(C.HS_next-C.contralateral_TO[0]))/C.duration_s*100;
 tiles=[['달리기 주기',C.duration_s.toFixed(3),'s'],['입각기',st,'%'],['공중기 (두 번 합계)',flight.toFixed(1),'%'],['무릎 굴곡 최대',f1(maxKnee),'°'],['발목 저측굴곡 모멘트 최대',(-pfMax).toFixed(2),'N·m/kg'],['지면반력 최대',gmax.toFixed(2),'BW'],['근육 파라미터',D.rajagopal_muscles.length,'개']];}
else if(STAIRS){const [gmax,gi]=pk(g);const ke=D.moments_Nm_per_kg.knee_extension_moment.filter(v=>v!=null);const keMax=Math.max(...ke);let ds=null;if(C.contralateral_HS&&C.contralateral_HS.length&&C.contralateral_TO&&C.contralateral_TO.length)ds=((C.contralateral_TO[0]-C.HS)+(C.TO-C.contralateral_HS[0]))/C.duration_s*100;
 const hf=D.moments_Nm_per_kg.hip_flexion_moment.filter(v=>v!=null);const heMax=-Math.min(...hf);
 tiles=STAIRSUP?[['계단 오르기 주기',C.duration_s.toFixed(2),'s'],['입각기',st,'%'],['양발 지지 (두 번 합계)',ds==null?'–':ds.toFixed(1),'%'],['무릎 굴곡 최대 (유각)',f1(maxKnee),'°'],['무릎 신전 모멘트 최대',keMax.toFixed(2),'N·m/kg'],['고관절 신전 모멘트 최대',heMax.toFixed(2),'N·m/kg'],['발목 저측굴곡 모멘트 최대',(-pfMax).toFixed(2),'N·m/kg'],['지면반력 최대',gmax.toFixed(2),'BW'],['근육 파라미터',D.rajagopal_muscles.length,'개']]
 :[['계단 내리기 주기',C.duration_s.toFixed(2),'s'],['입각기',st,'%'],['양발 지지 (두 번 합계)',ds==null?'–':ds.toFixed(1),'%'],['무릎 굴곡 최대',f1(maxKnee),'°'],['무릎 신전 모멘트 최대',keMax.toFixed(2),'N·m/kg'],['발목 저측굴곡 모멘트 최대',(-pfMax).toFixed(2),'N·m/kg'],['지면반력 최대',gmax.toFixed(2),'BW'],['근육 파라미터',D.rajagopal_muscles.length,'개']];}
else if(SIT){const sc=Math.round(SO),K=OS.kinematics;const [ke]=pk(D.moments_Nm_per_kg.knee_extension_moment.slice(0,sc+1));const [ff]=pk(D.grf_BW.feet_vertical);const he=-Math.min(...D.moments_Nm_per_kg.hip_flexion_moment.slice(0,sc+1).filter(v=>v!=null));
 tiles=[['앉기 시간',C.duration_s.toFixed(2),'s'],['의자에 닿는 순간',SO.toFixed(0),'%'],['내려가는 속도 최대',(-K.pelvis_vy_min_m_s).toFixed(2),'m/s'],['몸통 숙임 최대',K.trunk_lean_max_deg.toFixed(0),'°'],['무릎 신전 모멘트 최대 (한 다리)',ke.toFixed(2),'N·m/kg'],['고관절 신전 모멘트 최대 (한 다리)',he.toFixed(2),'N·m/kg'],['지면반력 최대 (두 발 합)',ff.toFixed(2),'BW'],['근육 파라미터',D.rajagopal_muscles.length,'개']];}
else if(STS){const mn=a=>-Math.min(...a.filter(v=>v!=null));const [ke,kei]=pk(D.moments_Nm_per_kg.knee_extension_moment);const [ff]=pk(D.grf_BW.feet_vertical);const K=D.sts.kinematics;
 tiles=[['일어서기 시간',C.duration_s.toFixed(2),'s'],['엉덩이 떼는 순간',SO.toFixed(0),'%'],['몸통 숙임 최대',K.trunk_lean_max_deg.toFixed(0),'°'],['고관절 굴곡 최대',f1(pk(D.angles.hip_flexion)[0]),'°'],['무릎 신전 모멘트 최대 (한 다리)',ke.toFixed(2),'N·m/kg'],['고관절 신전 모멘트 최대 (한 다리)',mn(D.moments_Nm_per_kg.hip_flexion_moment.slice(Math.round(SO))).toFixed(2),'N·m/kg'],['지면반력 최대 (두 발 합)',ff.toFixed(2),'BW'],['근육 파라미터',D.rajagopal_muscles.length,'개']];}
else{const grf1=Math.max(...g.slice(0,30));const grf2=Math.max(...g.slice(30,67));
 tiles=[['보행주기',C.duration_s.toFixed(2),'s'],['입각기',st,'%'],['무릎 굴곡 최대',f1(maxKnee),'°'],['발목 저측굴곡 모멘트 최대',(-pfMax).toFixed(2),'N·m/kg'],['지면반력 1·2봉',grf1.toFixed(2)+' / '+grf2.toFixed(2),'BW'],['근육 파라미터',D.rajagopal_muscles.length,'개']];}
document.getElementById('tiles').innerHTML=tiles.map(t=>`<div class="tile"><div class="l">${t[0]}</div><div class="v">${t[1]}<span class="u">${t[2]}</span></div></div>`).join('');
const ko=Object.fromEntries(D.phases.map(p=>[p.abbr,p.ko]));
const swingStart=ONE?SO:(RUN||STAIRS)?st:62;
{const el=document.getElementById('phases');el.style.setProperty('--cols',D.phases.map((p,i)=>i===0&&!ONE?'minmax(64px,3fr)':Math.max(3,p.end-p.start)+'fr').join(' '));
 el.innerHTML=D.phases.map(p=>`<div class="ph ${p.start>=swingStart-0.5?'sw':''}"><b>${p.abbr}</b>${p.ko}<br><span>${p.start}–${p.end}%</span></div>`).join('');}
// ---- chart
function lineChart(el,{title,desc,series,unit,yLabel,ymin,ymax,pad,mark,markLabel}){
 const W=420,H=230,m={l:40,r:48,t:10,b:28};const iw=W-m.l-m.r,ih=H-m.t-m.b;
 const all=series.flatMap(s=>s.v.filter(v=>v!=null));
 let lo=ymin??Math.min(0,...all),hi=ymax??Math.max(...all);if(!(hi>lo)){hi=lo+1}if(pad){const r=(hi-lo)||1;lo-=r*.05;hi+=r*.05}
 if(ymin==null&&ymax==null){const step=niceStep((hi-lo)/4);lo=Math.floor(lo/step)*step;hi=Math.ceil(hi/step)*step}
 else if(ymax==null){const step=niceStep((hi-lo)/4);hi=Math.ceil(hi/step)*step;if(hi<=lo)hi=lo+step}
 const x=p=>m.l+p/100*iw,y=v=>m.t+(hi-v)/(hi-lo)*ih;
 const step=niceStep((hi-lo)/4);let ticks=[];for(let v=lo;v<=hi+1e-9;v+=step)ticks.push(+v.toFixed(6));
 let svg=`<svg viewBox="0 0 ${W} ${H}">`;
 svg+=`<rect x="${x(0)}" y="${m.t}" width="${x(ONE?SO:st)-x(0)}" height="${ih}" fill="var(--stance)"/>`;
 if(mark!=null&&mark>0)svg+=`<line x1="${x(mark)}" x2="${x(mark)}" y1="${m.t}" y2="${m.t+ih}" stroke="var(--text-2)" stroke-dasharray="3 3"/><text x="${x(mark)+3}" y="${m.t+ih-4}" font-size="9" fill="var(--text-2)">${markLabel||""}</text>`;
 ticks.forEach(v=>{svg+=`<line x1="${m.l}" x2="${W-m.r}" y1="${y(v)}" y2="${y(v)}" stroke="var(--grid)"/><text x="${m.l-6}" y="${y(v)+4}" font-size="10" text-anchor="end" fill="var(--text-2)">${+v.toFixed(3)}</text>`});
 if(lo<0&&hi>0)svg+=`<line x1="${m.l}" x2="${W-m.r}" y1="${y(0)}" y2="${y(0)}" stroke="var(--line)" stroke-width="1.5"/>`;
 [0,25,50,75,100].forEach(p=>svg+=`<text x="${x(p)}" y="${H-8}" font-size="10" text-anchor="middle" fill="var(--text-2)">${p}%</text>`);
 svg+=`<text x="${x(ONE?SO:st)}" y="${m.t+10}" font-size="9" text-anchor="end" fill="var(--text-2)">${STS?'엉덩이 뗌 '+SO.toFixed(0):SIT?'의자 닿음 '+SO.toFixed(0):'TO '+st}% </text>`;
 const ends=[];
 series.forEach((s,i)=>{let d='',pen=false;s.v.forEach((v,p)=>{if(v==null){pen=false;return}d+=(pen?'L':'M')+x(p).toFixed(1)+' '+y(v).toFixed(1);pen=true});
  svg+=`<path d="${d}" fill="none" stroke="${S[i]}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>`;
  let last=s.v.length-1;while(last>=0&&s.v[last]==null)last--;ends.push({i,name:s.name,yy:y(s.v[last]),xx:x(last)})});
 if(series.length>1){ends.sort((a,b)=>a.yy-b.yy);for(let k=1;k<ends.length;k++)if(ends[k].yy-ends[k-1].yy<11)ends[k].yy=ends[k-1].yy+11;
  ends.forEach(e=>svg+=`<line x1="${e.xx+2}" x2="${e.xx+8}" y1="${e.yy}" y2="${e.yy}" stroke="${S[e.i]}" stroke-width="1"/><text x="${e.xx+10}" y="${e.yy+3.5}" font-size="10" fill="var(--text-2)">${e.name}</text>`)}
 svg+=`<line id="cx" x1="0" x2="0" y1="${m.t}" y2="${m.t+ih}" stroke="var(--text-2)" stroke-width="1" style="display:none"/>`;
 series.forEach((s,i)=>svg+=`<circle class="dot" r="4" fill="${S[i]}" stroke="var(--surface)" stroke-width="2" style="display:none"/>`);
 svg+=`<rect class="hit" x="${m.l}" y="${m.t}" width="${iw}" height="${ih}" fill="transparent"/></svg>`;
 const legend=series.length>1?`<div class="legend">${series.map((s,i)=>`<span><i style="background:${S[i]}"></i>${s.name}</span>`).join('')}</div>`:'';
 const tbl=`<button class="toggle">표로 보기</button><div class="datatable"><table><tr><th>%</th>${series.map(s=>`<th class="num">${s.name}</th>`).join('')}</tr>${[0,10,20,30,40,50,60,70,80,90,100].map(p=>`<tr><td>${p}</td>${series.map(s=>`<td class="num">${f2(s.v[p])}</td>`).join('')}</tr>`).join('')}</table></div>`;
 el.innerHTML=`<p class="t">${title}</p><p class="d">${desc}${unit?' · '+unit:''}</p>${legend}${svg}${tbl}`;
 el.querySelector('.toggle').onclick=e=>{const d=el.querySelector('.datatable');d.classList.toggle('show');e.target.textContent=d.classList.contains('show')?'표 닫기':'표로 보기'};
 const sv=el.querySelector('svg'),hit=el.querySelector('.hit'),cx=el.querySelector('#cx'),dots=el.querySelectorAll('.dot');
 hit.addEventListener('mousemove',ev=>{const pt=sv.createSVGPoint();pt.x=ev.clientX;pt.y=ev.clientY;const q=pt.matrixTransform(sv.getScreenCTM().inverse());
  const p=Math.max(0,Math.min(100,Math.round((q.x-m.l)/iw*100)));cx.setAttribute('x1',x(p));cx.setAttribute('x2',x(p));cx.style.display='';
  let rows='';series.forEach((s,i)=>{const v=s.v[p];if(v==null){dots[i].style.display='none'}else{dots[i].style.display='';dots[i].setAttribute('cx',x(p));dots[i].setAttribute('cy',y(v))}
   rows+=`<div class="r"><span><i style="background:${S[i]}"></i>${s.name}</span><b>${f2(v)}</b></div>`});
  tip.innerHTML=`<div class="muted">${p}% · ${phaseAt(p)}</div>${rows}`;tip.style.display='block';
  const r=document.body.getBoundingClientRect();tip.style.left=(ev.clientX-r.left+14)+'px';tip.style.top=(ev.clientY-r.top-10)+'px'});
 hit.addEventListener('mouseleave',()=>{tip.style.display='none';cx.style.display='none';dots.forEach(d=>d.style.display='none')});
}
function niceStep(r){const p=Math.pow(10,Math.floor(Math.log10(r||1)));const n=r/p;return (n<=1?1:n<=2?2:n<=5?5:10)*p}
function phaseAt(p){const ph=D.phases.find(q=>p>=q.start&&p<=q.end)||D.phases[D.phases.length-1];return ph.abbr}
function card(parent){const d=document.createElement('div');d.className='chart';parent.appendChild(d);return d}
const A=D.angles,M=D.moments_Nm_per_kg,Ac=D.activation,stitch=ONE?null:D.simulation.id_stitch_pct||null,stitchC=ONE?null:D.simulation.cmc_stitch_pct||null;
const ac=document.getElementById('angleCharts');
lineChart(card(ac),{title:'고관절 굴곡',desc:'hip_flexion_r',unit:'도(°)',series:[{name:'hip',v:A.hip_flexion}]});
lineChart(card(ac),{title:'무릎 굴곡',desc:'knee_angle_r',unit:'도(°)',series:[{name:'knee',v:A.knee_flexion}]});
lineChart(card(ac),{title:'발목 배측굴곡',desc:'ankle_angle_r',unit:'도(°)',series:[{name:'ankle',v:A.ankle_dorsiflexion}]});
lineChart(card(ac),{title:'골반 경사',desc:'pelvis_tilt (모델 좌표 부호 그대로)',unit:'도(°)',series:[{name:'pelvis',v:A.pelvis_tilt}]});
lineChart(card(ac),{title:'고관절 내전',desc:'hip_adduction_r',unit:'도(°)',series:[{name:'hip add',v:A.hip_adduction}]});
const fc=document.getElementById('forceCharts');
if(ONE){lineChart(card(ac),{title:'몸통 기울기',desc:'수직 기준 앞으로 숙임(+) · 골반 경사 + 요추 각도',unit:'도(°)',series:[{name:'trunk',v:OS.kinematics.trunk_pitch_deg}]});
 lineChart(card(fc),{title:'수직 반력의 교대',desc:'두 발 합은 측정, 의자는 재구성',unit:'BW',series:[{name:'두 발',v:D.grf_BW.feet_vertical},{name:'의자',v:D.grf_BW.seat_vertical}]});
 lineChart(card(fc),{title:'좌우 발 수직 반력',desc:'반력판 1개를 압력중심으로 나눈 값(가정)',unit:'BW',series:[{name:'오른발',v:D.grf_BW.vertical},{name:'왼발',v:D.grf_BW.left_vertical}]});
 lineChart(card(fc),{title:'전후 반력',desc:'두 발 합 · 앞(+) / 뒤(−)',unit:'BW',series:[{name:'전후',v:D.grf_BW.feet_anteroposterior}]});}
else lineChart(card(fc),{title:'지면반력',desc:'오른발, 체중 정규화',unit:'BW',series:[{name:'수직',v:D.grf_BW.vertical},{name:'전후',v:D.grf_BW.anteroposterior}]});
lineChart(card(fc),{title:'고관절 모멘트',desc:'굴곡(+) / 신전(−)',unit:'N·m/kg',series:[{name:'hip',v:M.hip_flexion_moment}],mark:stitch,markLabel:'이음새'});
lineChart(card(fc),{title:'무릎 모멘트',desc:'신전(+) / 굴곡(−)',unit:'N·m/kg',series:[{name:'knee',v:M.knee_extension_moment}],mark:stitch,markLabel:'이음새'});
lineChart(card(fc),{title:'발목 모멘트',desc:'배측굴곡(+) / 저측굴곡(−)',unit:'N·m/kg',series:[{name:'ankle',v:M.ankle_dorsiflexion_moment}],mark:stitch,markLabel:'이음새'});
const xc=document.getElementById('actCharts');
lineChart(card(xc),{title:'고관절 신전근·외전근',desc:'CMC 활성도',series:[{name:'glut max',v:Ac.glut_max},{name:'glut med',v:Ac.glut_med},{name:'hamstrings',v:Ac.hamstrings},{name:'add mag',v:Ac.add_mag}],ymin:0,ymax:1,mark:stitchC,markLabel:'이음새'});
lineChart(card(xc),{title:'고관절 굴곡근',desc:'CMC 활성도',series:[{name:'iliopsoas',v:Ac.iliopsoas},{name:'rect fem',v:Ac.rect_fem},{name:'TFL',v:Ac.tfl}],ymin:0,ymax:1,mark:stitchC,markLabel:'이음새'});
lineChart(card(xc),{title:'무릎',desc:'CMC 활성도',series:[{name:'vasti',v:Ac.vasti},{name:'bifem SH',v:Ac.bifemsh},{name:'rect fem',v:Ac.rect_fem}],ymin:0,ymax:1,mark:stitchC,markLabel:'이음새'});
lineChart(card(xc),{title:'발목 저측굴곡근',desc:'CMC 활성도',series:[{name:'soleus',v:Ac.soleus},{name:'gastroc',v:Ac.gastroc},{name:'tib post',v:Ac.tib_post}],ymin:0,ymax:1,mark:stitchC,markLabel:'이음새'});
lineChart(card(xc),{title:'발목 배측굴곡근·외번근',desc:'CMC 활성도',series:[{name:'tib ant',v:Ac.tib_ant},{name:'peroneals',v:Ac.peroneals}],ymin:0,ymax:1,mark:stitchC,markLabel:'이음새'});
// ---- EMG vs CMC
if(D.emg){const E=D.emg,chs=Object.keys(E.channels);const norm=a=>{const mx=Math.max(...a.filter(v=>v!=null));return a.map(v=>v==null?null:+(v/mx).toFixed(3))};
 const flat=chs.filter(c=>ONE&&E.channels[c].cmc_peak<0.05),chj=chs.filter(c=>!flat.includes(c));const rs=chj.map(c=>E.channels[c].r);const lags=chs.map(c=>E.channels[c].lag_ms).sort((a,b)=>a-b);
 const et=[['EMG 채널',chs.length,'근육'],['상관 r 평균',E.summary.r_mean.toFixed(2),''],['r ≥ 0.6 (양호)',rs.filter(r=>r>=0.6).length,'근육'],['r < 0.3 (불일치)',rs.filter(r=>r<0.3).length,'근육'],['on/off 일치 평균',Math.round(E.summary.onoff_mean*100),'%'],['지연 중앙값',lags[Math.floor(lags.length/2)],'ms']];if(flat.length){et.pop();et.push(['CMC가 0.05 미만 (판단 불가)',flat.length,'근육']);}
 document.getElementById('emgTiles').innerHTML=et.map(t=>`<div class="tile"><div class="l">${t[0]}</div><div class="v">${t[1]}<span class="u">${t[2]}</span></div></div>`).join('');
 const ec=document.getElementById('emgCharts');
 chs.forEach(c=>{const d=E.channels[c];lineChart(card(ec),{title:`${c} · ${d.kor}`,desc:`r ${d.r.toFixed(2)} · 지연 ${d.lag_ms>0?'+':''}${d.lag_ms} ms · CMC 최대 ${d.cmc_peak.toFixed(2)}`,unit:'각 신호 최대=1',series:[{name:'EMG',v:norm(d.cycle_emg)},{name:'CMC',v:norm(d.cycle_cmc)}],ymin:0,ymax:1,mark:stitchC,markLabel:'이음새'})});
 if(ONE&&E.mvc){const mc=document.getElementById('mvcTable');if(mc){let q='<tr><th>EMG</th><th>근육</th><th class="num">최대 (%MVC)</th><th class="num">최대 지점</th><th class="num">'+(SIT?'가장 조용할 때':'앉아 쉴 때')+' (%MVC)</th></tr>';Object.keys(E.mvc).sort((a,b)=>E.mvc[b].peak_mvc_pct-E.mvc[a].peak_mvc_pct).forEach(c=>{const d=E.mvc[c];q+=`<tr><td><b>${c}</b></td><td>${(E.channels[c]||{}).kor||''}</td><td class="num">${d.peak_mvc_pct.toFixed(1)}</td><td class="num">${d.peak_pct}%</td><td class="num">${d.rest_mvc_pct.toFixed(1)}</td></tr>`});mc.innerHTML=q;}}
 const verdict=r=>r>=0.6?'<b>양호</b>':r>=0.3?'부분 일치':'<span style="color:var(--s3)">불일치</span>';
 let h='<tr><th>EMG</th><th>근육</th><th>모델 근육(평균)</th><th class="num">r</th><th class="num">지연 (ms)</th><th class="num">on/off 일치</th><th class="num">CMC 최대</th><th class="num">EMG 최대 (시행 대비)</th><th>판정</th></tr>';
 chs.slice().sort((a,b)=>E.channels[b].r-E.channels[a].r).forEach(c=>{const d=E.channels[c];h+=`<tr><td><b>${c}</b></td><td>${d.kor}</td><td class="muted">${d.muscles.map(m=>m.replace(/_r$/,'')).join(', ')}</td><td class="num">${d.r.toFixed(2)}</td><td class="num">${d.lag_ms>0?'+':''}${d.lag_ms}</td><td class="num">${Math.round(d.onoff_agree*100)}%</td><td class="num">${d.cmc_peak.toFixed(2)}</td><td class="num">${d.emg_peak_in_window.toFixed(2)}</td><td>${flat.includes(c)?'<span class="muted">판단 불가</span>':verdict(d.r)+(ONE&&d.r>=0.6&&d.cmc_peak>=0.5&&E.mvc[c].peak_mvc_pct<7?' (모양만, 크기 불일치)':'')}</td></tr>`});
 document.getElementById('emgTable').innerHTML=h;
 const good=chj.filter(c=>E.channels[c].r>=0.6),part=chj.filter(c=>E.channels[c].r>=0.3&&E.channels[c].r<0.6),poor=chj.filter(c=>E.channels[c].r<0.3);const kn=c=>`${E.channels[c].kor}(${E.channels[c].r.toFixed(2)})`;
 document.getElementById('emgNote').innerHTML=`<b>읽는 법</b> · 타이밍이 잘 맞는 근육: ${good.length?good.map(kn).join(', '):'없음'}. 부분적으로 맞는 근육: ${part.length?part.map(kn).join(', '):'없음'}. 맞지 않는 근육: ${poor.length?poor.map(kn).join(', '):'없음'}. ${flat.length?`<b>판단 불가</b>: ${flat.map(c=>E.channels[c].kor).join(', ')} — CMC 활성도가 최소값(0.02) 근처에서 거의 움직이지 않아 r이 높아도 낮아도 뜻이 없다. `:''}이 표는 시뮬레이션이 옳다는 증명이 아니라 <b>어느 근육의 CMC 값을 믿어도 되는지</b> 알려주는 신뢰도 표다. EMG 처리: ${E.processing}. EMG는 시행 최대값 기준이라 진폭은 CMC 활성도와 직접 비교하지 않는다. 3D 뷰어의 근육 색은 기본이 이 CMC 값이고, '활성도: EMG' 모드에서는 측정값 자체(오른쪽 ${chs.length}근육, 왼쪽은 ${ONE?'오른쪽과 같은 값을 그대로 — 대칭 가정':'반주기 이동'})를, '활성도: SO' 모드에서는 체간을 포함한 정적 최적화 추정값을 보여준다.`;}
// ---- trunk (static optimization with transplanted lumbar/abdominal fascicles)
if(D.trunk_so){const T=D.trunk_so,G=T.groups,TM=D.trunk_moments_Nm_per_kg;const sd=s=>s==='r'?'R':'L';
 const short={erector_lt:'최장근',erector_il:'장늑근',multifidus:'다열근',quad_lumb:'요방형근',rect_abd:'복직근',int_obl:'내복사근',ext_obl:'외복사근',trans_abd:'복횡근',psoas_lumbar:'대요근(요추부)'};
 const ser=(gk,s)=>({name:(short[gk]||gk)+' '+sd(s),v:G[gk][s].cycle});
 const tc=document.getElementById('trunkCharts');
 lineChart(card(tc),{title:'척추기립근 (최장근·장늑근)',desc:'SO 활성도 · 다발 Fmax 가중 평균 · 오른쪽/왼쪽',series:[ser('erector_lt','r'),ser('erector_lt','l'),ser('erector_il','r'),ser('erector_il','l')],ymin:0});
 lineChart(card(tc),{title:'다열근 · 요방형근',desc:'SO 활성도',series:[ser('multifidus','r'),ser('multifidus','l'),ser('quad_lumb','r'),ser('quad_lumb','l')],ymin:0});
 lineChart(card(tc),{title:'복근 (오른쪽)',desc:'SO 활성도',series:[ser('rect_abd','r'),ser('int_obl','r'),ser('ext_obl','r'),ser('trans_abd','r')],ymin:0});
 lineChart(card(tc),{title:'복근 (왼쪽)',desc:'SO 활성도',series:[ser('rect_abd','l'),ser('int_obl','l'),ser('ext_obl','l'),ser('trans_abd','l')],ymin:0});
 lineChart(card(tc),{title:'요추 각도 (IK)',desc:'골반–몸통 단일 요추 관절 · 모델 좌표 부호(신전 +)',unit:'도(°)',series:[{name:'신전',v:A.lumbar_extension},{name:'측굴',v:A.lumbar_bending},{name:'회전',v:A.lumbar_rotation}]});
 lineChart(card(tc),{title:'요추 모멘트 (ID)',desc:'내부 모멘트 · 신전 +',unit:'N·m/kg',series:[{name:'신전',v:TM.lumbar_extension_moment},{name:'측굴',v:TM.lumbar_bending_moment},{name:'회전',v:TM.lumbar_rotation_moment}],mark:stitch,markLabel:'이음새'});
 const rows=[];for(const gk of Object.keys(G))for(const s of ['r','l']){rows.push(Object.assign({gk,s},G[gk][s]));}
 rows.sort((a,b)=>b.peak-a.peak);
 const res=T.lumbar_reserve_Nm;const maxRes=Math.max(res.lumbar_ext.max,res.lumbar_bend.max,res.lumbar_rot.max);
 const rs=T.leg_so_vs_cmc.map(x=>x.r).filter(x=>x!=null).sort((a,b)=>a-b);const med=rs[Math.floor(rs.length/2)];
 const nf=rows.reduce((a,r)=>a+r.n_fascicles,0);const ab=rows.filter(r=>['rect_abd','int_obl','ext_obl','trans_abd'].includes(r.gk))[0];
 const tt=[['최장근 최대 (R / L)',G.erector_lt.r.peak.toFixed(2)+' / '+G.erector_lt.l.peak.toFixed(2),`${ONE?'동작':'주기'} ${G.erector_lt.r.peak_pct}% / ${G.erector_lt.l.peak_pct}%`],['가장 큰 복근',short[ab.gk]+' '+sd(ab.s)+' '+ab.peak.toFixed(2),`${ONE?'동작':'주기'} ${ab.peak_pct}%`],['요추 신전 모멘트 최대',pk(TM.lumbar_extension_moment)[0].toFixed(2),'N·m/kg'],['요추 예비 토크 최대 (SO)',maxRes.toFixed(1),'N·m'],['이식한 근육 다발',nf,'개'],['다리 근육 SO–CMC 상관 중앙값',med.toFixed(2),`n=${rs.length}`]];
 document.getElementById('trunkTiles').innerHTML=tt.map(t=>`<div class="tile"><div class="l">${t[0]}</div><div class="v">${t[1]}<span class="u">${t[2]}</span></div></div>`).join('');
 let h='<tr><th>근육군</th><th>쪽</th><th class="num">최대 활성도</th><th class="num">최대 지점</th><th class="num">다발 수</th><th class="num">Fmax 합 (N)</th></tr>';
 rows.forEach(r=>{h+=`<tr><td><b>${short[r.gk]||r.gk}</b> <span class="muted">${r.gk}</span></td><td>${sd(r.s)}</td><td class="num">${r.peak.toFixed(3)}</td><td class="num">${r.peak_pct}%</td><td class="num">${r.n_fascicles}</td><td class="num">${Math.round(r.sum_fmax).toLocaleString()}</td></tr>`});
 document.getElementById('trunkTable').innerHTML=h;}
// ---- phase table
const perry={IC:'tib ant, vasti, hamstrings, glut max',LR:'vasti, glut max, glut med, tib ant (원심성)',MSt:'glut med, soleus (원심성), vasti 종료',TSt:'soleus, gastroc, (glut med 종료)',
 PSw:'iliopsoas, rect fem, add longus, gastroc 종료',ISw:'iliopsoas, bifem SH, sartorius, gracilis, tib ant',MSw:'tib ant, hamstrings 시작',TSw:'hamstrings (원심성), vasti, tib ant, glut max 시작'};
const runref={IC:'hamstrings·glut max (접지 전부터 켜짐), tib ant, vasti 시작',Abs:'vasti (원심성), soleus·gastroc (원심성), glut med, glut max',Prop:'soleus·gastroc (구심성), vasti 종료, glut max 종료',F1:'iliopsoas·rect fem (유각 시작), bifem SH',MSw:'iliopsoas, rect fem, tib ant',F2:'hamstrings (원심성), glut max·vasti 시작, tib ant'};
const stairref={WA:'gastroc·soleus (원심성, 발끝 접지 뒤 뒤꿈치 내리기), vasti (원심성), glut med',FCN:'soleus·gastroc, glut med·TFL (골반 안정), vasti 낮음',CL:'vasti (원심성, 내려가기의 주된 에너지 흡수), rect fem, gastroc·soleus 감소',LP:'tib ant (발끝 들기), hamstrings·gracilis (무릎 굽힘), iliopsoas',FP:'rect fem·vasti (무릎 폄), gastroc·soleus 선행 활성(발끝 닿기 준비), hamstrings'};
const stairupref={WA:'vasti·glut max (굽힌 무릎·엉덩이로 체중 받기, 폄 시작), hamstrings (접지 전후), tib ant (접지 때 발 잡기)',PU:'vasti (구심성 — 오르기의 주된 에너지 생성), glut max·hamstrings (엉덩이 폄), soleus 시작',FCN:'soleus·gastroc (구심성, 밀어 올리기), glut med·TFL (골반 안정), vasti 종료',FCL:'tib ant (발끝 들기), iliopsoas·rect fem (다리 들기), hamstrings·bifem SH (무릎 굽힘)',FP:'hamstrings (다리 감속), tib ant (발끝 유지), glut max·vasti 시작 (접지 준비)'};
const stsref={FM:'erector spinae → rect fem → vastus medialis 순서로 켜지기 시작',MT:'biceps femoris → glut max → rectus abdominis 순서로 켜지기 시작',EX:'모델 연구: glut max가 몸 중심을 앞으로, soleus가 위·앞으로 가속하는 데 크게 기여',ST:'위 두 문헌에 단계별 요약 없음'};
const sitref={ST:'gastroc가 짧게 켜지고 erector spinae가 잠깐 꺼짐 (몸통 풀기) · 이어서 hamstrings·erector spinae',LO:'vastus medialis·tib ant가 의자에 닿을 때까지 점점 커짐 (원심성)',SL:'엉덩이가 최대로 굽혀지는 때와 의자에 닿는 때가 거의 같음 · vastus medialis 꺼짐',TU:'erector spinae가 더 켜져 몸통을 세움'};
const textbook=SIT?sitref:STS?stsref:RUN?runref:STAIRSUP?stairupref:STAIRS?stairref:perry;
const nm={glut_max:'glut max',glut_med:'glut med',iliopsoas:'iliopsoas',rect_fem:'rect fem',vasti:'vasti',hamstrings:'hamstrings',bifemsh:'bifem SH',gastroc:'gastroc',soleus:'soleus',tib_ant:'tib ant',tib_post:'tib post',peroneals:'peroneals',add_mag:'add mag',tfl:'TFL'};
let ph='<tr><th>위상</th><th>구간</th><th class="num">고관절</th><th class="num">무릎</th><th class="num">발목</th><th>CMC 상위 근육군 (활성도)</th><th>'+(RUN?'문헌 EMG 주동근 (Novacheck 1998 · Cappellini 2006 요약)':STAIRS?'문헌 EMG 주동근 (McFadyen & Winter 1988 요약)':SIT?'문헌 EMG (Hase 2004, 건강한 남성 12명 · 40 cm 의자)':STS?'문헌 (Millington 1992 EMG 켜지는 순서 · Caruthers 2016 모델)':'교과서 EMG 주동근 (Perry)')+'</th></tr>';
D.phases.forEach(p=>{const mid=Math.round((p.start+p.end)/2);const top=Object.entries(D.phase_activation[p.abbr]).sort((a,b)=>b[1]-a[1]).slice(0,3).map(([k,v])=>`${nm[k]} ${v.toFixed(2)}`).join(', ');
 ph+=`<tr><td><b>${p.abbr}</b><br><span class="muted">${p.ko}</span></td><td>${p.start}–${p.end}%</td><td class="num">${f1(A.hip_flexion[mid])}°</td><td class="num">${f1(A.knee_flexion[mid])}°</td><td class="num">${f1(A.ankle_dorsiflexion[mid])}°</td><td>${top}</td><td>${textbook[p.abbr]||''}</td></tr>`});
document.getElementById('phaseTable').innerHTML=ph;
// ---- muscle table
const groups={'고관절 신전':['glmax1','glmax2','glmax3','semimem','semiten','bflh','addmagIsch'],'고관절 굴곡':['iliacus','psoas','recfem','sart','tfl'],
 '고관절 외전/회전':['glmed1','glmed2','glmed3','glmin1','glmin2','glmin3','piri'],'고관절 내전':['addbrev','addlong','addmagDist','addmagMid','addmagProx','grac'],
 '무릎 신전':['vaslat','vasmed','vasint','recfem'],'무릎 굴곡':['bfsh','bflh','semimem','semiten','gaslat','gasmed','grac','sart'],
 '발목 저측굴곡':['soleus','gasmed','gaslat','tibpost','fdl','fhl','perlong','perbrev'],'발목 배측굴곡':['tibant','edl','ehl']};
const full={addbrev:'Adductor brevis',addlong:'Adductor longus',addmagDist:'Adductor magnus (distal)',addmagIsch:'Adductor magnus (ischial)',addmagMid:'Adductor magnus (middle)',addmagProx:'Adductor magnus (proximal)',bflh:'Biceps femoris LH',bfsh:'Biceps femoris SH',edl:'Extensor digitorum longus',ehl:'Extensor hallucis longus',fdl:'Flexor digitorum longus',fhl:'Flexor hallucis longus',gaslat:'Gastrocnemius lateralis',gasmed:'Gastrocnemius medialis',glmax1:'Gluteus maximus 1',glmax2:'Gluteus maximus 2',glmax3:'Gluteus maximus 3',glmed1:'Gluteus medius 1',glmed2:'Gluteus medius 2',glmed3:'Gluteus medius 3',glmin1:'Gluteus minimus 1',glmin2:'Gluteus minimus 2',glmin3:'Gluteus minimus 3',grac:'Gracilis',iliacus:'Iliacus',perbrev:'Peroneus brevis',perlong:'Peroneus longus',piri:'Piriformis',psoas:'Psoas',recfem:'Rectus femoris',sart:'Sartorius',semimem:'Semimembranosus',semiten:'Semitendinosus',soleus:'Soleus',tfl:'Tensor fasciae latae',tibant:'Tibialis anterior',tibpost:'Tibialis posterior',vasint:'Vastus intermedius',vaslat:'Vastus lateralis',vasmed:'Vastus medialis'};
let curG='전체',sortK='Fmax_N',sortD=-1;
const fl=document.getElementById('muscleFilters');
['전체',...Object.keys(groups)].forEach(gname=>{const b=document.createElement('button');b.className='chip'+(gname===curG?' on':'');b.textContent=gname;b.onclick=()=>{curG=gname;fl.querySelectorAll('.chip').forEach(c=>c.classList.toggle('on',c.textContent===gname));renderM()};fl.appendChild(b)});
const cols=[['muscle','근육',0],['Fmax_N','최대 등척성 힘 (N)',1],['Lopt_m','최적 근섬유 길이 (m)',1],['Lts_m','건 이완 길이 (m)',1],['penn_deg','우각 (°)',1],['origin','기시 분절',0],['insertion','정지 분절',0],['n_points','경로점',1]];
function renderM(){let rows=D.rajagopal_muscles.filter(r=>curG==='전체'||groups[curG].includes(r.muscle));
 rows=rows.slice().sort((a,b)=>{const x=a[sortK],y=b[sortK];return (typeof x==='number'?x-y:String(x).localeCompare(String(y)))*sortD});
 let h='<tr>'+cols.map(c=>`<th class="sort ${c[2]?'num':''}" data-k="${c[0]}">${c[1]}${sortK===c[0]?(sortD>0?' ↑':' ↓'):''}</th>`).join('')+'</tr>';
 rows.forEach(r=>{h+='<tr>'+cols.map(c=>{let v=r[c[0]];if(c[0]==='muscle')v=`<b>${v}</b><br><span class="muted">${full[v]||''}</span>`;else if(c[0]==='Fmax_N')v=Math.round(v).toLocaleString();else if(typeof v==='number'&&c[0]!=='n_points')v=v.toFixed(c[0]==='penn_deg'?1:3);else v=String(v).replace('_r','');return `<td class="${c[2]?'num':''}">${v}</td>`}).join('')+'</tr>'});
 const t=document.getElementById('muscleTable');t.innerHTML=h;t.querySelectorAll('th.sort').forEach(th=>th.onclick=()=>{const k=th.dataset.k;if(sortK===k)sortD*=-1;else{sortK=k;sortD=k==='muscle'||k==='origin'||k==='insertion'?1:-1}renderM()})}
renderM();
// ---- misc
document.getElementById('themeBtn').onclick=()=>{const r=document.documentElement;const dark=r.dataset.theme==='dark'||(!r.dataset.theme&&matchMedia('(prefers-color-scheme: dark)').matches);r.dataset.theme=dark?'light':'dark'};
document.getElementById('copyBtn').onclick=e=>{navigator.clipboard.writeText(JSON.stringify(D)).then(()=>{e.target.textContent='복사됨';setTimeout(()=>e.target.textContent='JSON 복사',1500)}).catch(()=>{e.target.textContent='복사 불가'})};
</script>'''
# ------------------------------------------------------------------ trunk section (shared markup, trial-specific notes)
TRUNK_SUB=('Rajagopal 모델에는 허리·배 근육이 없다. 그래서 Bruno 2015 흉요추 모델(Allaire 등 2020 갱신판, ross-wilkinson 전신 모델 저장소에 포함)의 요추·복부 근육 다발 166개'
 '(장늑근 24 · 최장근 34 · 다열근 38 · 내복사근 12 · 외복사근 6 · 복직근 2 · 복횡근 2 · 요방형근 26 · 대요근 요추부 22)를 골반–몸통 요추 관절을 건너는 것만 골라 이 피험자의 Scale 배율로 옮겨 심고, '
 'RRA 운동학과 측정 반력으로 <b>정적 최적화(SO, 활성도² 최소화)</b>를 돌렸다. 값은 0~1 활성도이고 다발은 최대등척력(Fmax) 가중 평균. 측정 EMG가 없으므로 <b>모델 추정값</b>이며, 3D 뷰어의 허리·배 근육 색이 이 값이다. '
 '같은 SO로 계산한 다리 근육과 CMC의 상관(아래 타일)은 두 방법이 대체로 같은 그림을 그린다는 뜻이지 EMG 검증이 아니다.')
TRUNK_NOTE={'walk':('<b>읽는 법</b> · 걷기에서 모델이 추정한 체간 활성도는 모두 0.1 미만이다(최장근 최대 R 0.08 at 0% / L 0.06 at 18%, 장늑근 0.05 / 0.04, 다열근 0.02~0.03, 내복사근 R 0.08 at 3%, 복횡근 R 0.08 at 27%, 복직근 ≤ 0.05). '
 '척추기립근은 오른발 접지(0%)에 오른쪽, 왼발 접지(50%) 앞뒤(18~50%)에 왼쪽이 커지는 양봉 패턴이고 복근은 낮다. 문헌의 표면·세침 EMG에서도 보행 중 척추기립근은 양쪽 접지 부근에서 짧게 켜지고(Saunders 2005, Cappellini 2006) 복근 활성은 낮아 경향은 맞지만, <b>진폭과 좌우 패턴은 EMG로 검증하지 않았다</b>. '
 '요추 모멘트는 신전 최대 0.40 N·m/kg(18%)로 작고, SO가 남긴 요추 예비 토크는 0.4 N·m 이하라 근육이 모멘트를 거의 다 설명한다. '
 '<b>한계</b> · ① 요추를 한 관절(골반–몸통)로 둔 모델이라 분절별 패턴은 없음 ② 근육 경로는 중립 자세에서 고정하고 배율만 맞춤(척추 굽힘에 따른 모멘트암 변화 없음) ③ SO는 활성도 제곱합을 최소화하므로 길항근 공동수축을 과소추정 — 실제 EMG는 복근과 기립근이 동시에 켜지는 구간이 더 많음 '
 '④ 광배근은 상완 부착이라 제외, 요방형근·복횡근은 일부 다발만 ⑤ 극근은 모델에 없어 뷰어에서 최장근 값으로 색칠 ⑥ 대요근은 Rajagopal의 psoas와 이식 다발이 중복 ⑦ 보행 SO의 전후 잔차 힘이 접지 순간 최대 113 N(RMS 11 N)까지 커서 그 구간 수치는 흔들림. '
 '측정 EMG(자료 요청 목록 1번)를 받으면 이 절에 검증 표를 붙인다.'),
 'stairs':"<b>읽는 법</b> · 이 시행은 몸통 마커가 없어 <b>몸통과 팔을 골반에 고정</b>(요추 각도 0°)한 채 계산했다(3D 뷰어에 보이는 몸통·팔 움직임은 보기 위한 합성 동작으로, 이 계산과 무관하다). 그래서 요추 모멘트(신전 최대 1.02 N·m/kg at 59%, 측굴 -1.26~1.68)는 골반이 기울고 흔들릴 때 고정된 몸통을 붙잡는 데 필요한 값이지 실제 척추가 받은 모멘트가 아니고, 그 위에서 돌린 정적 최적화의 체간 활성도(복직근 R 0.44 at 17% / L 0.31, 내복사근 R 0.28 at 15%, 최장근 L 0.15 at 4%, 다열근 ≤ 0.05)도 <b>참고용</b>이다. 측정한 오른쪽 <b>외복사근 EMG는 왼발이 아래 단에 닿은 직후(주기 55%)에 최대</b>인데, 모델 추정의 오른쪽 복근은 오른발 접지 직후(11~17%)에 최대라 타이밍이 맞지 않는다(걷기·달리기 SO에서 본 '접지 반대쪽 복근' 패턴과도 반대). 3D 뷰어에서는 이 때문에 허리·배 근육을 색칠하지 않았다. SO가 남긴 요추 예비 토크는 1.2 N·m 이하지만 골반 잔차 모멘트가 최대 135 N·m로 커서 수치 자체가 흔들린다. <b>한계</b> · 보행·달리기 카드의 한계(단일 요추 관절, 중립 자세 경로, 공동수축 과소추정, 광배근 제외, 극근 대체, 대요근 중복)에 더해 ① 몸통 고정 ② 왼발 2·4단 반력이 재구성값 ③ 잔차 큼. 몸통 마커가 있는 계단 데이터(자료 요청 목록)로 다시 계산해야 할 항목.",
 'run':('<b>읽는 법</b> · 달리기에서는 체간 활성도가 걷기의 4~6배다. 오른발 접지 직후(12~22%)에 <b>왼쪽</b> 최장근 0.34 · 장늑근 0.18 · 다열근 0.14 · 내복사근 0.46 · 복횡근 0.51이 켜지고, 왼발 접지 뒤(57~72%)에는 <b>오른쪽</b>이 켜지는 교대 패턴이다 — 땅을 딛는 다리의 반대쪽 허리·옆구리 근육이 더 크게 일한다(골반이 처지고 몸통이 돌아가는 것을 반대쪽에서 붙잡는 그림). 복직근은 공중기·말기 유각(57%, 93%)에 최대 0.50. '
 '요추 모멘트는 신전 1.34 N·m/kg(17%), 측굴 1.08(13%), 회전 0.55로 걷기(0.40 / 0.33 / 0.19)의 3배 안팎이고, SO가 남긴 요추 예비 토크는 최대 8.8 N·m(회전)로 모멘트의 10% 수준. '
 '문헌(Saunders 2005: 트레드밀 1~5 m/s, 세침+표면 EMG)에서도 속도가 빨라질수록 체간 근활성 진폭이 커지고 요추-골반 회전의 최대가 접지 전으로 당겨지며, Cappellini 2006에서 척추기립근은 걷기·달리기 모두 접지 부근에 봉우리를 둔다 — 크기 증가와 접지 타이밍은 일치하지만 <b>좌우 우세 패턴과 진폭은 EMG로 검증하지 않았다</b>. '
 '<b>한계</b> · 보행 카드와 같음(단일 요추 관절, 중립 자세 경로, 공동수축 과소추정, 광배근 제외, 극근은 최장근 값으로 대체, 대요근 중복) + 달리기 SO의 골반 잔차 모멘트 RMS 12~15 N·m(최대 45 N·m)가 체간 모멘트의 일부를 흡수했을 수 있음.')}
def trunk_section(trial):
    return ('<h2>체간(허리·배) 근활성 추정 <span class="tag">정적 최적화 SO · 모델 추정 · 측정 EMG 없음</span></h2>\n'
            f'<p class="sub">{TRUNK_SUB}</p>\n<div class="tiles" id="trunkTiles"></div>\n<div class="grid3" id="trunkCharts"></div>\n'
            '<div class="tablewrap"><table id="trunkTable"></table></div>\n'
            f'<div class="note">{TRUNK_NOTE[trial]}</div>\n\n')
REF_TRUNK=('<li>Bruno AG, Bouxsein ML, Anderson DE. Development and Validation of a Musculoskeletal Model of the Fully Articulated Thoracolumbar Spine and Rib Cage. <i>J Biomech Eng</i>. 2015;137(8):081003. <a href="https://doi.org/10.1115/1.4030408">doi:10.1115/1.4030408</a> — 체간 근육 다발(기시·정지·Fmax)의 출처. Allaire 등 2020 갱신판을 담은 ross-wilkinson/opensim-model-fullBodyMuscleActuated 저장소(MIT, <a href="https://github.com/ross-wilkinson/opensim-model-fullBodyMuscleActuated">github</a>)의 cyclistFullBodyMuscle.osim에서 요추·복부 다발을 추출.</li>\n'
 ' <li>Saunders SW, et al. Changes in three dimensional lumbo-pelvic kinematics and trunk muscle activity with speed and mode of locomotion. <i>Clin Biomech (Bristol)</i>. 2005. <a href="https://doi.org/10.1016/j.clinbiomech.2005.04.004">doi:10.1016/j.clinbiomech.2005.04.004</a> — 걷기 1~2 m/s·달리기 2~5 m/s의 체간 근전도(세침+표면)와 요추-골반 3차원 운동학.</li>\n'
 ' <li>Cappellini G, Ivanenko YP, Poppele RE, Lacquaniti F. Motor patterns in human walking and running. <i>J Neurophysiol</i>. 2006;95(6):3426-37. <a href="https://doi.org/10.1152/jn.00081.2006">doi:10.1152/jn.00081.2006</a> — 걷기·달리기 32근육(체간 포함) 근전도 패턴.</li>\n')
# ------------------------------------------------------------------ walking card (patch)
w=src
def rep(old,new,n=1):
    global w
    c=w.count(old); assert c==n,(c,old[:70]); w=w.replace(old,new)
rep('템플릿 v0.2 · 2026-12-09','체간 근활성은 모델 추정(SO) · 템플릿 v0.3 · 2026-12-11')
rep('<a class="btn" href="'+WALK_VIEWER+'" style="text-decoration:none">3D 뷰어 열기</a>','<a class="btn" href="'+WALK_VIEWER+'" style="text-decoration:none">3D 뷰어 열기</a><a class="btn" href="'+RUN_CARD+'" style="text-decoration:none">달리기 카드</a><a class="btn" href="'+STAIRS_CARD+'" style="text-decoration:none">계단 카드</a>')
rep('포함한다. Rajagopal 2016 하지 근육 파라미터 표','포함한다. 체간(허리·배) 근활성은 Bruno 2015 척추 모델의 근육 다발을 이식해 정적 최적화로 추정(모델 추정, 요추 각도·모멘트 포함). Rajagopal 2016 하지 근육 파라미터 표')
rep('체간·상지·발 근육과 몸통·팔 뼈도 BodyParts3D 메시(활성도 없음), 근육 색 = 아래 CMC 활성도 또는 EMG)','체간·상지·발 근육과 몸통·팔 뼈도 BodyParts3D 메시 — 허리·배 근육 색은 아래 체간 절의 정적 최적화(SO) 추정값, 팔·발 근육은 활성도 없음, 다리 근육 색 = 아래 CMC 활성도 또는 EMG)')
rep('몸통·팔 근육은 이 시행에 측정 자료가 없어 색이 변하지 않습니다.</p>','몸통(허리·배) 근육 색은 측정값이 아니라 모델 추정(정적 최적화)이고, 팔 근육은 자료가 없어 색이 변하지 않습니다.</p>')
rep('<td>척추기립근 · 다열근 · 복근 (측정 자료 없음)</td><td>반대 발이 닿는 순간. 근전도 문헌에서 척추기립근은 양쪽 발이 닿을 때마다 짧게 켜져 몸통 흔들림을 잡습니다.</td>',
    '<td>척추기립근 · 다열근 · 복근 (모델 추정 SO)</td><td>반대 발이 닿는 순간. 근전도 문헌에서 척추기립근은 양쪽 발이 닿을 때마다 짧게 켜져 몸통 흔들림을 잡습니다. 뷰어의 허리·배 근육 색은 아래 체간 절의 정적 최적화 추정값(걷기에서는 0.1 미만으로 어둡게 보임).</td>')
rep("<code>s25</code> 0.25배속 · <code>play</code>/<code>pause</code>.","<code>s25</code> 0.25배속 · <code>play</code>/<code>pause</code> · <code>srcso</code> 다리+체간 정적 최적화 활성도로 색칠 (<code>srcemg</code> EMG 측정값) · <code>L1</code>/<code>L2</code> 겉층/중간층까지 벗기기(깊은 근육 드러냄) · <code>ghost</code> 벗긴 근육을 반투명으로 남김 · <code>iso.soleus_r.soleus_l</code> 고른 근육만 보기(<code>hide.</code>는 고른 근육 숨기기 · 근육 키는 뷰어 '근육 고르기·벗기기' 패널에서 복사).")
rep('<h2>위상별 해부학 표</h2>',trunk_section('walk')+'<h2>위상별 해부학 표</h2>')
rep(' <li><b>모델·데이터 한계</b>: Rajagopal 2016 모델은',' <li><b>체간(모델 추정)</b>: 요추 신전 모멘트는 18%에 0.40 N·m/kg로 작고, 정적 최적화가 추정한 허리·배 근육 활성도는 모두 0.1 미만(최장근 R 0.08 at 0%, L 0.06 at 18%). 척추기립근은 양쪽 접지 부근에, 복근은 낮게 — 문헌 EMG 경향과 같지만 측정으로 검증한 값이 아니다. 위 \'체간 근활성 추정\' 절 참고.</li>\n <li><b>모델·데이터 한계</b>: Rajagopal 2016 모델은')
rep(' <li>BodyParts3D, The Database Center for Life Science (DBCLS).',' '+REF_TRUNK+' <li>BodyParts3D, The Database Center for Life Science (DBCLS).')
rep(' <li><b>EMG가 있으면</b>:',' <li><b>체간 근활성</b>: 모델에 허리·배 근육이 없으면 Bruno 2015 척추 모델의 요추·복부 다발을 이식(trunk/transplant_trunk.py)하고 정적 최적화(AnalyzeTool SO)로 추정한 뒤 trunk/so_summary.py로 요약 — 측정값이 아님을 카드와 뷰어에 명시.</li>\n <li><b>EMG가 있으면</b>:')
rep('생성: OpenSim 4.6 파이프라인(run_pipeline.py) → build_rajagopal.py → 이 페이지.','생성: OpenSim 4.6 파이프라인(run_pipeline.py) → build_card_data.py → build_cards.py → 이 페이지 (체간: trunk/transplant_trunk.py → SO → trunk/so_summary.py).')
rep('<p class="sub">마커 데이터 역운동학(Scale 후 IK, 마커 RMS 오차 1.95 cm) 결과. 모두 오른쪽 다리, 굴곡/배측굴곡 양(+). Rajagopal 모델은 무릎 굴곡이 양(+)이라 부호 반전 없음. 호버로 값 확인.</p>',
    '<p class="sub">마커 데이터 역운동학(Scale 후 IK, 마커 RMS 오차 1.95 cm) 결과. 모두 오른쪽 다리, 굴곡/배측굴곡 양(+). Rajagopal 모델은 무릎 굴곡이 양(+)이라 부호 반전 없음. 골반 경사는 모델 좌표 부호 그대로(절대 전방경사 각도가 아님). 요추 각도는 아래 체간 절에. 호버로 값 확인.</p>')
w=re.sub(r'<script id="data" type="application/json">.*?</script>','<script id="data" type="application/json">'+json.dumps(WD,ensure_ascii=False).replace('</','<\\/')+'</script>',w,flags=re.S)
w=re.sub(r'<script>\nconst D=JSON\.parse.*?</script>',lambda m:JS,w,flags=re.S)
w=w.replace(re.search(r'<style>.*?</style>',w,re.S).group(0),css)
assert w.count('<script>')==1 and 'trunkCharts' in w
w=w.replace('Motion Anatomy Archive','Motion EMG Archive')
(HOME/'index.html').write_text(w,encoding='utf-8'); print('walking card',len(w),'bytes')
# ------------------------------------------------------------------ running card
RS=RD['simulation']; RC=RD['source']['cycle']; RT=RD['trunk_so']
def km_rows(V):
    rows=[('발 닿기','3%','대퇴사두근 · 전경골근 · 대둔근 · 햄스트링 (충격 흡수)','발이 땅에 닿고 체중의 2.7배가 다리로 들어옵니다. 허벅지 앞 근육과 엉덩이 근육이 무릎과 몸을 붙잡습니다.','land'),
          ('충격 흡수','12%','대퇴사두근 (무릎 펴기·버티기)','무릎이 46°까지 굽혀지며 충격을 받아 냅니다. 허벅지 앞 근육이 늘어나면서 버티는 순간, 지면반력 최대(16%) 직전.','absorb'),
          ('발끝으로 밀어 날기','24%','비복근 · 가자미근 · 후경골근 · 비골근 (종아리)','종아리가 가장 세게 일하며 몸을 앞·위로 밀어냅니다. 발목 저측굴곡 모멘트 최대(21%, 3.5 N·m/kg) 지점.','push'),
          ('공중기','43%','장요근 · 대퇴직근 · 전경골근 (다리 보내기)','두 발이 모두 땅에서 떨어져 있습니다. 뒤로 뻗은 다리를 엉덩이 앞 근육이 당기기 시작합니다.','float'),
          ('다리 접어 당기기','69%','장골근 · 대요근 · 대퇴직근 (다리 앞으로 당기기)','무릎이 112°로 가장 많이 접히고 장요근 CMC가 최대(1.0)입니다. 다리를 접으면 더 빨리 돌릴 수 있습니다.','swing'),
          ('착지 준비','90%','햄스트링 · 박근 · 봉공근 (감속)','앞으로 뻗은 다리를 햄스트링이 브레이크처럼 붙잡습니다. 이 피험자의 햄스트링 EMG가 최대인 지점(CMC는 이 근육을 다르게 배분 — EMG 모드 참고).','brake'),
          ('몸통 세우기','15%','척추기립근 · 다열근 · 복근 (모델 추정 SO)','발이 닿은 직후 허리·배 근육이 함께 켜져 몸통이 꺾이거나 돌아가지 않게 잡습니다. 모델 추정값으로, 접지 반대쪽이 더 큽니다.','trunk')]
    return ''.join(f'<tr><td><b>{a}</b></td><td class="num">{b}</td><td>{c}</td><td>{d}</td><td><a href="{V}#simple-km{e}">열기</a></td></tr>\n' for a,b,c,d,e in rows)
def rra_line(q): return ', '.join(f'{k} {v["rms"]}' for k,v in q.items())
RUN_HTML=f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>달리기 카드 · Motion EMG Archive</title>
<meta name="claude:search" content="달리기(running) 한 주기를 OpenSim Rajagopal 2016 모델과 예제 피험자의 실측 데이터(마커·반력·표면 EMG 11채널, 트레드밀 약 3.8 m/s)로 정리한 동작 해부학 카드. OpenSim 4.6 Scale·IK·RRA·CMC·ID, 달리기 6위상(접지·흡수·추진·공중기·유각), 관절각·모멘트·지면반력·근활성 곡선, CMC-EMG 대조 신뢰도 표(달리기는 일치도 낮음), 체간(허리·배) 근활성 정적 최적화 추정, 3D 뷰어 링크. running card, EMG validation, trunk muscles, static optimization.">
{css}
</head>
<body>
<div class="wrap">
<header>
 <div>
  <div class="kicker">Motion EMG Archive · Card 02</div>
  <h1>달리기 (Running)</h1>
  <p class="sub">OpenSim 공개 모델 + 예제 피험자 실측 데이터로 만든 동작 해부학 카드 · 다리 근활성은 같은 시행의 EMG와 대조(달리기는 일치도 낮음) · 체간 근활성은 모델 추정(SO) · 템플릿 v0.3 · 2026-12-11</p>
 </div>
 <div style="display:flex;gap:8px"><a class="btn" href="{RUN_VIEWER}" style="text-decoration:none">3D 뷰어 열기</a><a class="btn" href="{WALK_CARD}" style="text-decoration:none">보행 카드</a><a class="btn" href="{STAIRS_CARD}" style="text-decoration:none">계단 카드</a><a class="btn" href="https://kkh4325.github.io/motion-anatomy-archive/hamstring/index.html" style="text-decoration:none">햄스트링 부상 카드</a><button class="btn" id="themeBtn">다크/라이트</button><button class="btn" id="copyBtn">JSON 복사</button></div>
</header>

<div class="src">
 <b>재료</b> · 3D 애니메이션: <a href="{RUN_VIEWER}">달리기 3D 뷰어</a> (같은 모델·같은 시행을 OpenSim이 계산한 뼈 자세와 근육 경로로 재생, 하지 근육은 BodyParts3D 해부 메시를 경로에 맞춰 변형, 허리·배 근육 색은 아래 체간 절의 정적 최적화 추정값, 팔·발 근육은 활성도 없음) · 해부학 파라미터: <b>Rajagopal 2016 full-body model</b> ·
 동작 데이터: opensim-models 저장소의 <b>Rajagopal 2016 예제 달리기 시행</b> — 보행 카드의 피험자와 <b>다른 사람</b>(체중 {RS['mass_kg']} kg, 키 1.78 m), <b>트레드밀</b> 달리기(골반이 전진하지 않음; 벨트 속도는 입각기 발 마커 속도로 약 3.8 m/s로 추정), 마커 100 Hz · 반력 1000 Hz · 표면 EMG 11채널 1000 Hz. OpenSim 4.6으로 Scale → IK → RRA ×3 → 근력 1.04배 보정 → CMC → ID 직접 계산 ·
 오른발 주기 기준 (접지 {RC['HS']} s → 다음 접지 {RC['HS_next']} s, {RC['duration_s']} s · toe-off {RC['TO']} s = {RC['stance_pct']}%) · 위상 구분: 이 피험자의 이벤트로 계산한 6위상(아래 설명)
</div>

<h2>주기 요약</h2>
<div class="tiles" id="tiles"></div>
<div class="phbar"><span>입각기 (stance) {RC['stance_pct']}% · 지면반력 기준</span><span>유각기 {round(100-RC['stance_pct'],1)}% (공중기 두 번 포함)</span></div>
<div class="phases" id="phases"></div>
<p class="muted" style="font-size:12px">{RD['phase_note']}. 걷기와 달리 두 발이 동시에 땅에 닿는 구간이 없고, 대신 두 발이 모두 떠 있는 공중기가 주기마다 두 번 있다.</p>

<h2>핵심 순간과 근육군 <span class="tag">환자 설명용 · 3D 뷰어 연동</span></h2>
<p class="sub">환자에게 보여줄 때는 뷰어의 <b>환자 설명 모드</b>(쉬운 말·큰 글씨·0.25배속)를 켜고 핵심 순간 버튼을 누르면 그 순간에서 멈추고 해당 근육군만 색이 남습니다. 아래 링크는 그 장면으로 바로 열립니다. 몸통(허리·배) 근육 색은 측정값이 아니라 모델 추정(정적 최적화)이고, 팔 근육은 자료가 없어 색이 변하지 않습니다.</p>
<div class="tablewrap"><table>
<tr><th>순간</th><th class="num">오른발 주기</th><th>강조 근육군</th><th>환자용 한 줄</th><th>뷰어</th></tr>
{km_rows(RUN_VIEWER)}</table></div>
<div class="note"><b>장면 코드 읽는 법</b> · 뷰어 주소 끝의 # 뒤가 장면 코드다. <code>simple</code> 환자 설명 모드 · <code>km</code>+순간(land/absorb/push/float/swing/brake/trunk) · <code>p24</code> 주기 24%에서 멈춤 · <code>g</code>+근육군(hipext/hipflex/hipabd/hipadd/kneeext/kneeflex/pf/df/shock/swing/trunk/arm/foot) · <code>v</code>+시점(side/front/back/iso) · <code>s25</code> 0.25배속 · <code>play</code>/<code>pause</code> · <code>srcso</code> 다리+체간 정적 최적화 활성도 · <code>srcemg</code> EMG 측정값. <code>L1</code>/<code>L2</code> 겉층/중간층까지 벗기기(깊은 근육 드러냄) · <code>ghost</code> 벗긴 근육을 반투명으로 남김 · <code>iso.soleus_r.soleus_l</code> 고른 근육만 보기(<code>hide.</code>는 고른 근육 숨기기 · 근육 키는 뷰어 '근육 고르기·벗기기' 패널에서 복사). 붙임표(-)로 이어 쓴다. 예: <a href="{RUN_VIEWER}#simple-kmtrunk-vback-s25-pause">#simple-kmtrunk-vback-s25-pause</a>. 뷰어의 '링크 복사' 버튼이 지금 장면의 코드를 만들어 준다. 인터넷이 없는 곳에서는 오프라인 묶음 파일(run_viewer_offline.html) 하나로 같은 기능을 쓸 수 있다.</div>

<h2>관절 운동학 (IK)</h2>
<p class="sub">마커 데이터 역운동학(Scale 후 IK, 마커 RMS 오차 {RS['ik_marker_rms_cm']} cm) 결과. 모두 오른쪽 다리, 굴곡/배측굴곡 양(+). 접지 순간 고관절 굴곡 38°, 무릎 12°, 발목 −4°(살짝 저측굴곡 = 발 중간이 먼저 닿는 편). 골반 경사는 모델 좌표 부호 그대로. 요추 각도는 아래 체간 절에. 호버로 값 확인.</p>
<div class="grid3" id="angleCharts"></div>

<h2>지면반력과 관절 모멘트 (ID)</h2>
<p class="sub">지면반력은 체중(BW)으로, 모멘트는 체질량(N·m/kg)으로 정규화. 모멘트는 내부(근육) 모멘트이며 굴곡/배측굴곡 양(+). 수직 반력은 뚜렷한 충격 봉우리 없이 16%에서 2.75 BW까지 오른다(트레드밀·중족 착지의 특징).</p>
<div class="note">관절 모멘트(ID)와 근활성(CMC)은 RRA로 다듬은 구간 <b>{RS['cmc_window_s'][0]:.2f}–{RS['cmc_window_s'][1]:.3f} s</b>에서 계산했고, 이 구간이 오른발 주기 전체(0.863–1.546 s)를 덮어 보행 카드와 달리 이어 붙인 곳이 없다. 품질: RRA 잔차 힘 RMS ≤ {max(v['rms'] for k,v in RS['rra_residuals'].items() if k in ('FX','FY','FZ'))} N, 잔차 모멘트 RMS ≤ {max(v['rms'] for k,v in RS['rra_residuals'].items() if k in ('MX','MY','MZ'))} N·m(최대 {max(v['max'] for k,v in RS['rra_residuals'].items() if k in ('MX','MY','MZ'))}); CMC 잔차 힘 RMS ≤ {max(v['rms'] for k,v in RS['cmc_residuals'].items() if k in ('FX','FY','FZ'))} N(최대 {max(v['max'] for k,v in RS['cmc_residuals'].items() if k in ('FX','FY','FZ'))}), 잔차 모멘트 RMS ≤ {max(v['rms'] for k,v in RS['cmc_residuals'].items() if k in ('MX','MY','MZ'))} N·m(최대 {max(v['max'] for k,v in RS['cmc_residuals'].items() if k in ('MX','MY','MZ'))}), 운동학 추적 오차 ≤ {RS['cmc_tracking_max_rms_deg']}°. OpenSim 권장 범위(잔차 힘 &lt; 10 N RMS, 모멘트 &lt; 50 N·m 최대) 안이지만 보행보다 크고, <b>CMC 예비 토크가 고관절 회전·내전에서 최대 {max(RS['cmc_reserve_max_Nm'].values())} N·m</b>까지 쓰였다 — 그 구간에서는 모델 근육만으로 모멘트를 다 내지 못했다는 뜻이므로 고관절 외전근·회전근 활성도 크기는 보수적으로 읽을 것.</div>
<div class="grid2" id="forceCharts"></div>

<h2>근활성 추정 (CMC) <span class="tag">시뮬레이션 · 같은 시행 EMG와 대조</span></h2>
<p class="sub">Computed Muscle Control이 추정한 활성도(0~1). 근육군은 모델 내 분할 근육을 평균. 달리기에서는 바로 아래 EMG 대조에서 보듯 <b>타이밍이 잘 맞는 근육이 대둔근(r 0.73)과 전경골근(0.59)뿐</b>이고, 대퇴직근과 내측 슬괵근은 EMG와 반대(r &lt; 0)다. CMC가 EMG보다 40~150 ms 늦는 경향이 모든 근육에서 나타나는데, 근전도가 힘보다 앞서는 전기역학적 지연(수십 ms)이 0.68 s짜리 짧은 주기에서는 주기의 10% 가까이 되기 때문이다. 3D 뷰어의 다리 근육 색이 이 값이다 — "어느 근육이 어느 위상에"의 경향으로만 쓸 것.</p>
<div class="grid3" id="actCharts"></div>

<h2>EMG 대조 (검증) <span class="tag">같은 피험자 · 같은 시행 · 오른쪽 11근육</span></h2>
<p class="sub">표면 EMG 포락선(측정)과 CMC 활성도(추정)를 달리기 주기 위에 겹쳤다. 두 신호는 <b>각각 자기 최대값으로 정규화</b>해 타이밍·모양만 비교한다(진폭 비교 아님). r = 피어슨 상관, 지연 = 교차상관 최대 지연(+면 CMC가 EMG보다 늦음), on/off 일치 = 각 신호 최대의 20% 기준 켜짐/꺼짐이 같은 시간 비율. 비교 구간 {RS['cmc_window_s'][0]:.2f}–{RS['cmc_window_s'][1]:.3f} s. 보행 카드(r 평균 0.43)보다 낮은 r 평균 {RD['emg']['summary']['r_mean']:.2f}.</p>
<div class="tiles" id="emgTiles"></div>
<div class="grid3" id="emgCharts"></div>
<div class="tablewrap"><table id="emgTable"></table></div>
<div class="note" id="emgNote"></div>

{trunk_section('run')}<h2>위상별 해부학 표</h2>
<p class="sub">각 위상 중간 지점의 관절각(IK)과 CMC 상위 3개 근육군, 그리고 문헌 EMG 기반 주동근(Novacheck 1998의 달리기 근전도 타이밍, Cappellini 2006 요약)을 나란히 둠. 두 열이 다른 곳이 "시뮬레이션 한계" 또는 "이 피험자 특성"으로 읽을 지점.</p>
<div class="tablewrap"><table id="phaseTable"></table></div>

<h2>근육 파라미터 (Rajagopal 2016) <span class="tag">모델 XML에서 자동 추출</span></h2>
<p class="sub">Hill형 근육 모델의 핵심 4개 파라미터와 기시·정지 분절(일반 모델 값, 이 피험자용 Scale·근력 보정 전). 열 머리글 클릭으로 정렬.</p>
<div class="filters" id="muscleFilters"></div>
<div class="tablewrap"><table id="muscleTable"></table></div>

<h2>임상 해석 메모</h2>
<ul style="font-size:14px">
 <li><b>접지–흡수 (0~17%)</b>: 접지 때 고관절 38°·무릎 12° 굴곡, 발목 −4°. 수직 반력은 16%에 2.75 BW, 무릎은 17%에 46°까지 굽혀지며 무릎 신전 모멘트가 14%에 3.23 N·m/kg — 보행(0.74)의 4배. CMC vasti는 최대 0.45(14%)에 그치고 EMG 외측·내측광근 최대(7%)보다 70~80 ms 늦다(r 0.23). 대둔근은 접지 직후 최대(CMC 0.57 at 14%, EMG r 0.73)로 가장 믿을 만한 근육.</li>
 <li><b>추진 (17~35%)</b>: 발목 저측굴곡 모멘트 3.51 N·m/kg(21%) = 보행 1.70의 2배. 가자미근 CMC 0.85(17%), 비복근 0.93(26%). EMG는 가자미근·내측 비복근이 11%, 외측 비복근이 16%에 최대라 CMC가 80~110 ms 늦음(r 0.25~0.39). 발끝이 떨어진 뒤 39%에 저측굴곡 30°.</li>
 <li><b>공중기–유각 (35~86%)</b>: 고관절 굴곡 모멘트 1.50 N·m/kg(43%), 장요근 CMC 1.0(69%), 대퇴근막장근 0.99(46%), 대퇴직근 0.93(78%). 그런데 대퇴직근 EMG는 접지 직후(8%)에 최대이고 유각 중반엔 낮아 r −0.41 — 모델이 유각에 대퇴직근을 과하게 쓴다. <b>대퇴직근 CMC 값은 쓰지 말 것.</b> 무릎 굴곡 최대 111.6°(68%), 고관절 굴곡 최대 55°(84%).</li>
 <li><b>착지 준비 (86~100%)</b>: EMG 대퇴이두·내측 슬괵근은 90%에 최대이고 접지까지 이어지지만, CMC 햄스트링은 47%(0.55)에 최대로 패턴이 다르다(MH r −0.55, BF 0.38). <b>햄스트링 CMC 값도 쓰지 말 것</b> — 대신 고관절 신전 모멘트 −2.0 N·m/kg(99%)가 접지 직전 햄스트링·대둔근의 감속 일을 보여 준다. 전경골근은 접지 전후로 켜져 EMG와 on/off 85% 일치(r 0.59).</li>
 <li><b>체간 (모델 추정)</b>: 요추 신전 모멘트 1.34 N·m/kg(17%)는 보행 0.40의 3.4배. 정적 최적화는 접지 직후 반대쪽(왼쪽) 최장근 0.34·내복사근 0.46·복횡근 0.51, 왼발 접지 뒤 오른쪽이 켜지는 교대 패턴과 공중기 복직근 0.50을 추정한다. 측정 EMG가 없으니 경향만 — 위 '체간 근활성 추정' 절의 한계 참고.</li>
 <li><b>모델·데이터 한계</b>: 트레드밀 달리기 1명(보행 피험자와 다른 사람), 마커 100 Hz, 짧은 주기(0.683 s)에 CMC가 EMG보다 40~150 ms 늦어 r 평균 0.23(보행 0.43). CMC 예비 토크 최대 31 N·m(고관절 회전·내전). Hicks 2015 원칙대로 <b>검증 안 된 근육(대퇴직근·슬괵근·광근 크기)은 쓰지 않고</b>, 대둔근·전경골근 타이밍, 관절각·모멘트·지면반력은 믿고 읽을 것.</li>
</ul>

<h2>참고문헌</h2>
<ol class="ref">
 <li>Rajagopal A, Dembia CL, DeMers MS, Delp DD, Hicks JL, Delp SL. Full-Body Musculoskeletal Model for Muscle-Driven Simulation of Human Gait. <i>IEEE Trans Biomed Eng</i>. 2016;63(10):2068-79. <a href="https://doi.org/10.1109/TBME.2016.2586891">doi:10.1109/TBME.2016.2586891</a> — 모델과 달리기 예제 데이터의 출처.</li>
 <li>Hicks JL, Uchida TK, Seth A, Rajagopal A, Delp SL. Is my model good enough? Best practices for verification and validation of musculoskeletal models and simulations of movement. <i>J Biomech Eng</i>. 2015;137(2):020905. <a href="https://doi.org/10.1115/1.4029304">doi:10.1115/1.4029304</a> — 잔차·예비 토크·EMG 대조 기준.</li>
 <li>Hamner SR, Seth A, Delp SL. Muscle contributions to propulsion and support during running. <i>J Biomech</i>. 2010;43(14):2709-16. <a href="https://doi.org/10.1016/j.jbiomech.2010.06.025">doi:10.1016/j.jbiomech.2010.06.025</a> — 달리기(3.96 m/s) 근육 구동 시뮬레이션: 입각 전반은 대퇴사두근이 제동·지지, 후반은 가자미근·비복근이 추진·지지.</li>
 <li>Hamner SR, Delp SL. Muscle contributions to fore-aft and vertical body mass center accelerations over a range of running speeds. <i>J Biomech</i>. 2013;46(4):780-7. <a href="https://doi.org/10.1016/j.jbiomech.2012.11.024">doi:10.1016/j.jbiomech.2012.11.024</a> — 2~5 m/s 달리기 10명; 가자미근이 모든 속도에서 가장 큰 상향·전방 가속 기여.</li>
 <li>Novacheck TF. The biomechanics of running. <i>Gait Posture</i>. 1998;7(1):77-95. <a href="https://doi.org/10.1016/S0966-6362(97)00038-6">doi:10.1016/S0966-6362(97)00038-6</a> — 달리기 주기(흡수·추진·공중기)와 근전도 타이밍 총설.</li>
 {REF_TRUNK} <li>Perry J, Burnfield JM. <i>Gait Analysis: Normal and Pathological Function</i>. 2nd ed. SLACK; 2010. — 보행 위상 체계(보행 카드와 대조용).</li>
 <li>OpenSim 모델·데이터 저장소: <a href="https://github.com/opensim-org/opensim-models">github.com/opensim-org/opensim-models</a> (Pipelines/Rajagopal 폴더의 예제 달리기 시행: 마커·반력·EMG).</li>
 <li>BodyParts3D, The Database Center for Life Science (DBCLS). <a href="https://lifesciencedb.jp/bp3d/">lifesciencedb.jp/bp3d</a> · CC BY-SA 2.1 JP — 3D 뷰어의 근육·몸통·팔 뼈 메시. Mitsuhashi N, et al. BodyParts3D: 3D structure database for anatomical concepts. <i>Nucleic Acids Res</i>. 2009;37:D782-5.</li>
</ol>

<h2>이 카드를 다른 동작으로 복제하려면</h2>
<ol style="font-size:14px">
 <li><b>동작 데이터</b>: 마커(.trc) + 지면반력(.mot) 한 시행. 트레드밀이면 벨트 속도를 발 마커의 입각기 속도로 구해 적는다.</li>
 <li><b>주기와 위상</b>: 달리기는 접지→접지. 위상 경계는 이벤트(toe-off, 반대발 접지·toe-off)와 입각기 무릎 굴곡 최대로 계산(build_card_data.py).</li>
 <li><b>파이프라인</b>: Scale → IK → RRA(달리기는 2~3회) → 근력 보정 → CMC → ID (run_pipeline_run.py). 잔차·예비 토크를 카드에 적는다.</li>
 <li><b>EMG가 있으면</b>: 원시 신호를 포락선으로 만들어(process_emg_run.py) CMC와 대조(validate_emg_cmc2.py). 달리기처럼 주기가 짧으면 지연이 상대적으로 커져 r이 낮게 나오니 on/off 일치와 봉우리 위치도 함께 본다.</li>
 <li><b>체간 근활성</b>: Bruno 2015 척추 모델의 요추·복부 다발 이식(trunk/transplant_trunk.py) → 정적 최적화 → trunk/so_summary.py. 측정값이 아님을 명시.</li>
 <li><b>문헌 3편</b>: 모델 논문 1 + 검증 기준 1 + 그 동작의 EMG/운동학 대표 논문 1.</li>
</ol>

<footer>데이터와 모델은 각 저작권자의 공개 라이선스를 따름. 이 카드의 수치는 예제 피험자 1명의 한 시행이며 규준치가 아님. 생성: OpenSim 4.6 파이프라인(run_pipeline_run.py) → build_card_data.py run → build_cards.py → 이 페이지 (체간: trunk/transplant_trunk.py → SO → trunk/so_summary.py).</footer>
</div>
<div class="tip" id="tip"></div>
<script id="data" type="application/json">{json.dumps(RD,ensure_ascii=False).replace('</','<\\/')}</script>
{JS}
</body>
</html>
'''
(HOME/'card_run/index.html').write_text(RUN_HTML,encoding='utf-8'); print('running card',len(RUN_HTML),'bytes; viewer url',RUN_VIEWER)
# ------------------------------------------------------------------ stairs card (Card 03)
SS=SD['simulation']; SC=SD['source']['cycle']; STK=SD['stairs']; SE=SD['emg']; STO=SD['trunk_so']; SG=STK['geometry']; DS=STK['donor_selfcheck']
_SM=json.load(open(HOME/'viewer_stairs/motion.json')); SKM=_SM['meta']['km']; SUB=_SM.get('upper_body',{'arm_flex_deg':[0,0],'elbow_deg':[0,0],'lean_deg':0})
GKO={'pf':'비복근 · 가자미근 (종아리, 늘어나면서 버티기)','shock':'대퇴사두근 · 중둔근 · 전경골근 (충격 흡수)','hipabd':'중둔근 · 대퇴근막장근 (골반 잡기)','kneeext':'대퇴사두근 (늘어나면서 브레이크)','kneeflex':'햄스트링 · 박근 (무릎 접기)','swing':'장요근 · 대퇴직근 · 전경골근 (다리 보내기)'}
def km_rows_stairs(V): return ''.join(f'<tr><td><b>{k["ko"]}</b></td><td class="num">{k["pct"]}%</td><td>{GKO.get(k["group"],k["group"])}</td><td>{k["desc"]}</td><td><a href="{V}#simple-km{k["id"]}">열기</a></td></tr>\n' for k in SKM)
def mx(a): v=[(x,i) for i,x in enumerate(a) if x is not None]; return max(v)
def mn(a): v=[(x,i) for i,x in enumerate(a) if x is not None]; return min(v)
A0=SD['angles']; M0=SD['moments_Nm_per_kg']; EC=SE['channels']
g1,gi=mx(SD['grf_BW']['vertical']); kem,kei=mx(M0['knee_extension_moment']); pfm,pfi=mn(M0['ankle_dorsiflexion_moment']); hfm,hfi=mx(M0['hip_flexion_moment']); hem,hei=mn(M0['hip_flexion_moment'])
kfa,kfi=mx(A0['knee_flexion']); hfa,hfai=mx(A0['hip_flexion']); dfa,dfi=mx(A0['ankle_dorsiflexion']); pfa,pfai=mn(A0['ankle_dorsiflexion']); kmin,kmini=mn(A0['knee_flexion'])
ph={p['abbr']:p for p in SD['phases']}; stp=SC['stance_pct']; lhs=round((SC['contralateral_HS'][0]-SC['HS'])/SC['duration_s']*100); lto=round((SC['contralateral_TO'][0]-SC['HS'])/SC['duration_s']*100)
act=SD['activation']; apk={k:mx(v) for k,v in act.items()}
def rr(c): return f"r {EC[c]['r']:.2f}, 지연 {EC[c]['lag_ms']:+d} ms"
emg_pk={c:int(max((x if x is not None else -1,i) for i,x in enumerate(EC[c]['cycle_emg']))[1]) for c in EC}
cmcR=SS['cmc_residuals']; rraR=SS['rra_residuals']
STAIRS_HTML=f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>계단 내려가기 카드 · Motion EMG Archive</title>
<meta name="claude:search" content="계단 내려가기(stair descent) 한 주기를 OpenSim Rajagopal 2016 모델과 Camargo 2021 공개 데이터셋(CC BY 4.0, 피험자 AB25, 마커·계단 반력판·표면 EMG 11채널)으로 정리한 동작 해부학 카드. OpenSim 4.6 Scale·IK·RRA·CMC·ID, McFadyen & Winter 1988 5위상(체중 받기·앞으로 옮기기·천천히 내리기·다리 당겨 넘기기·발 놓기), 관절각·모멘트·지면반력·근활성 곡선, CMC-EMG 대조 신뢰도 표, 체간 SO 추정(참고용), 계단이 그려진 3D 뷰어 링크. stair descent card, Camargo dataset, EMG validation.">
{css}
</head>
<body>
<div class="wrap">
<header>
 <div>
  <div class="kicker">Motion EMG Archive · Card 03</div>
  <h1>계단 내려가기 (Stair descent)</h1>
  <p class="sub">공개 계단 보행 데이터셋(Camargo 2021, CC BY 4.0) + OpenSim 공개 모델로 만든 동작 해부학 카드 · 다리 근활성은 같은 시행의 EMG와 대조(일치도 낮음) · 체간은 몸통 마커가 없어 참고용 · 템플릿 v0.3 · 2026-12-12</p>
 </div>
 <div style="display:flex;gap:8px;flex-wrap:wrap"><a class="btn" href="{STAIRS_VIEWER}" style="text-decoration:none">3D 뷰어 열기</a><a class="btn" href="{STAIRSUP_CARD}" style="text-decoration:none">계단 오르기 카드 (같은 사람)</a><a class="btn" href="{STAIRS2_CARD}" style="text-decoration:none">계단 II 카드 (몸통·팔 측정)</a><a class="btn" href="{WALK_CARD}" style="text-decoration:none">보행 카드</a><a class="btn" href="{RUN_CARD}" style="text-decoration:none">달리기 카드</a><button class="btn" id="themeBtn">다크/라이트</button><button class="btn" id="copyBtn">JSON 복사</button></div>
</header>

<div class="src">
 <b>재료</b> · 3D 애니메이션: <a href="{STAIRS_VIEWER}">계단 내려가기 3D 뷰어</a> (측정한 계단 치수대로 단을 그리고, OpenSim이 계산한 뼈 자세와 근육 경로로 재생; 하지 근육은 BodyParts3D 해부 메시를 경로에 맞춰 변형, 몸통·팔은 마커가 없어 계산은 골반에 고정, 화면의 움직임은 합성(측정 아님, 뷰어에서 끌 수 있음)·활성도 없음) · 해부학 파라미터: <b>Rajagopal 2016 full-body model</b> ·
 동작 데이터: <b>Camargo 등 2021</b> 공개 데이터셋(Mendeley Data, CC BY 4.0) 피험자 <b>AB25</b> — 걷기·달리기 카드와 <b>다른 사람</b>(체중은 평지 보행 수직 반력에서 55.4 kg로 추정, RRA 질량 보정 뒤 {SS['mass_kg']} kg; 저자 모델 53.7 kg와 일치. 키는 정적 마커로 약 1.67 m 추정) · 계단 4번(단 높이 {SG['riser_m']*100:.1f} cm · 디딤판 {SG['tread_m']*100:.1f} cm, 5단 + 상단 플랫폼, 반력판은 바닥·1·3·5단·플랫폼에만) 내려가기 시행 Stair_4_R_01_05 · 마커 200 Hz(하지 28개, 몸통 없음) · 반력 1000 Hz · 표면 EMG 오른쪽 11채널 1000 Hz. OpenSim 4.6으로 Scale → IK → RRA ×3 → 근력 {SS['pipeline'].split('근력 ')[1].split('배')[0]}배 보정 → CMC → ID 직접 계산 ·
 오른발 주기 기준: <b>3단 접지 {SC['HS']} s → 1단 접지 {SC['HS_next']} s</b> ({SC['duration_s']} s · toe-off {SC['TO']} s = {stp}%; 왼발은 4단 → 2단) · 위상 구분: McFadyen & Winter 1988의 5단계를 이 피험자의 사건으로 나눔(아래)
</div>

<h2>이 데이터의 특이사항 <span class="tag">읽기 전에</span></h2>
<ul style="font-size:14px">
 <li><b>몸통·팔 고정</b>: 데이터셋에 몸통 마커가 없어 요추·어깨 관절을 잠그고(팔꿈치 20°) 계산했다. 3D 뷰어에 보이는 몸통·팔 움직임은 측정이 아니라 보기 위한 <b>합성 동작</b>(몸통 {SUB['lean_deg']:.0f}° 앞 기울임, 골반 기울기 상쇄, 팔 앞뒤 {SUB['arm_flex_deg'][0]:.0f}~{SUB['arm_flex_deg'][1]:.0f}° 흔들기, 팔꿈치 {SUB['elbow_deg'][0]:.0f}~{SUB['elbow_deg'][1]:.0f}°)이며 뷰어에서 끌 수 있고 이 카드의 어떤 수치에도 쓰이지 않았다. 다리의 관절각·모멘트·근활성은 그대로 쓸 수 있지만, 요추 모멘트와 체간 근활성(아래 체간 절)은 <b>참고용</b>이고 골반 잔차 모멘트가 크다. 몸통·팔 마커가 있는 다른 데이터셋으로 같은 동작을 만든 <a href="{STAIRS2_CARD}">계단 II 카드(Card 03b, Lencioni 2019)</a>에서는 몸통·팔이 측정값이다.</li>
 <li><b>2단·4단 반력은 재구성값</b>: 반력판이 1·3·5단과 바닥·플랫폼에만 있어 왼발이 딛는 4단·2단의 반력은 측정되지 않았다. 같은 피험자가 3단 반력판을 왼발로 디딘 두 시행의 반력을 마커로 찾은 접지·이지 시각에 맞춰 시간 정규화하고 압력중심을 발 좌표계로 옮겨 넣었다. 같은 방법으로 측정된 오른발 1단 반력을 재구성해 비교하면 수직력 RMS 오차 {DS['rms_Fy_N']} N(체중의 {DS['rms_Fy_pctBW']}%), 앞뒤 {DS['rms_Fx_N']} N, 압력중심 RMS {DS.get('cop_rms_cm_when_loaded',DS.get('cop_rms_cm','–'))} cm였다. 오른발 주기의 오른발 반력(3단·1단)은 전부 측정값이다.</li>
 <li><b>계단 치수</b>: 반력판 높이와 발끝 마커로 잰 값(단 높이 {SG['riser_m']*100:.1f} cm — 공칭 7인치 17.8 cm, 디딤판 {SG['tread_m']*100:.1f} cm). 뷰어의 계단은 이 치수다.</li>
 <li><b>잔차</b>: RRA 뒤에도 골반 잔차 모멘트가 RMS {max(v['rms'] for k,v in rraR.items() if k in ('MX','MY','MZ')):.0f} N·m(최대 {max(v['max'] for k,v in rraR.items() if k in ('MX','MY','MZ')):.0f})로 걷기·달리기 카드보다 크다. 큰 값은 두 발이 함께 땅에 있는 구간(재구성 반력으로 하중을 나누는 곳)과 몸통 고정 탓으로, 다리 관절의 모멘트(바닥에서 위로 계산되는 값)에는 영향이 작다. 근활성 크기와 체간 수치는 그만큼 조심해서 읽을 것.</li>
 <li><b>EMG 대조는 낮다</b>: 오른쪽 10근육 r 평균 {SE['summary']['r_mean']:.2f}. 광근(VM r {EC['VM']['r']:.2f}, VL {EC['VL']['r']:.2f})과 대퇴직근({EC['RF']['r']:.2f})은 타이밍이 맞지만 CMC가 무릎 폄을 대퇴직근에 몰아주어 <b>광근 크기는 과소, 대퇴직근은 과대</b>(아래 CMC 절). 중둔근·가자미근·비복근은 타이밍도 다르다.</li>
</ul>

<h2>주기 요약</h2>
<div class="tiles" id="tiles"></div>
<div class="phbar"><span>입각기 (stance) {stp}% · 지면반력 기준</span><span>유각기 {round(100-stp,1)}%</span></div>
<div class="phases" id="phases"></div>
<p class="muted" style="font-size:12px">{SD['phase_note']}. 걷기와 달리 한 주기에 두 단(총 {SS['cycle_descent_m']*100:.0f} cm)을 내려가며 앞으로는 {SS['cycle_advance_m']:.2f} m(디딤판 두 개)만 나아간다. 두 발이 함께 땅에 있는 구간은 0~{lto}%와 {lhs}~{round(stp)}%.</p>

<h2>핵심 순간과 근육군 <span class="tag">환자 설명용 · 3D 뷰어 연동</span></h2>
<p class="sub">환자에게 보여줄 때는 뷰어의 <b>환자 설명 모드</b>(쉬운 말·큰 글씨·0.25배속)를 켜고 핵심 순간 버튼을 누르면 그 순간에서 멈추고 해당 근육군만 색이 남습니다. 아래 링크는 그 장면으로 바로 열립니다. 몸통·팔 근육은 이 시행에 측정 자료가 없어 색이 변하지 않습니다.</p>
<div class="tablewrap"><table>
<tr><th>순간</th><th class="num">오른발 주기</th><th>강조 근육군</th><th>환자용 설명</th><th>뷰어</th></tr>
{km_rows_stairs(STAIRS_VIEWER)}</table></div>
<div class="note"><b>장면 코드 읽는 법</b> · 뷰어 주소 끝의 # 뒤가 장면 코드다. <code>simple</code> 환자 설명 모드 · <code>km</code>+순간(land/accept/balance/lower/handoff/pull/place) · <code>p47</code> 주기 47%에서 멈춤 · <code>g</code>+근육군(hipext/hipflex/hipabd/hipadd/kneeext/kneeflex/pf/df/shock/swing/trunk/arm/foot) · <code>v</code>+시점(side/front/back/iso) · <code>s25</code> 0.25배속 · <code>play</code>/<code>pause</code> · <code>srcso</code> 다리 정적 최적화 활성도 · <code>srcemg</code> EMG 측정값. <code>L1</code>/<code>L2</code> 겉층/중간층까지 벗기기(깊은 근육 드러냄) · <code>ghost</code> 벗긴 근육을 반투명으로 남김 · <code>iso.soleus_r.soleus_l</code> 고른 근육만 보기(<code>hide.</code>는 고른 근육 숨기기 · 근육 키는 뷰어 '근육 고르기·벗기기' 패널에서 복사). 붙임표(-)로 이어 쓴다. 예: <a href="{STAIRS_VIEWER}#simple-kmlower-vside-s25-pause">#simple-kmlower-vside-s25-pause</a>. 뷰어의 '링크 복사' 버튼이 지금 장면의 코드를 만들어 준다. 인터넷이 없는 곳에서는 오프라인 묶음 파일(stairs_viewer_offline.html) 하나로 같은 기능을 쓴다.</div>

<h2>관절 운동학 (IK)</h2>
<p class="sub">마커 데이터 역운동학(정적 시행으로 Scale 후 IK, 마커 RMS 오차 {SS['ik_marker_rms_cm']} cm) 결과. 모두 오른쪽 다리, 굴곡/배측굴곡 양(+). 접지 순간 발목 {A0['ankle_dorsiflexion'][0]:.0f}°(저측굴곡 = <b>발끝부터 닿음</b>), 무릎 {A0['knee_flexion'][0]:.0f}°, 고관절 {A0['hip_flexion'][0]:.0f}°. 입각기에 발목은 {dfa:.0f}° 배측굴곡({dfi}%)까지, 무릎은 toe-off 직전 {A0['knee_flexion'][round(stp)]:.0f}°까지 굽혀지고 유각 최대 {kfa:.0f}°({kfi}%). 발을 놓기 전 발목이 {-pfa:.0f}° 저측굴곡({pfai}%)으로 아래 단을 더듬는다. 요추 각도는 0°로 고정(몸통 마커 없음). 호버로 값 확인.</p>
<div class="grid3" id="angleCharts"></div>

<h2>지면반력과 관절 모멘트 (ID)</h2>
<p class="sub">지면반력은 체중(BW)으로, 모멘트는 체질량(N·m/kg)으로 정규화. 모멘트는 내부(근육) 모멘트이며 굴곡/배측굴곡 양(+). 수직 반력은 발끝이 닿은 뒤 {gi}%에 {g1:.2f} BW로 한 번 솟고(걷기의 1.1~1.2 BW보다 큼), 무릎 신전 모멘트는 천천히 내리는 구간 {kei}%에 <b>{kem:.2f} N·m/kg</b>로 걷기(0.74)의 약 3배, 달리기(3.2)보다는 작다. 발목 저측굴곡 모멘트는 접지 직후 {pfi}%에 {-pfm:.2f} N·m/kg(걷기 1.70의 절반 이하 — 밀어내기가 없기 때문). 고관절은 내리는 구간에 굴곡 모멘트 {hfm:.2f} N·m/kg({hfi}%).</p>
<div class="note">관절 모멘트(ID)와 근활성(CMC)은 RRA로 다듬은 구간 <b>{SS['cmc_window_s'][0]:.3f}–{SS['cmc_window_s'][1]:.3f} s</b>에서 계산했고 오른발 주기 전체를 덮어 이어 붙인 곳이 없다. 품질: RRA 잔차 힘 RMS ≤ {max(v['rms'] for k,v in rraR.items() if k in ('FX','FY','FZ'))} N, 잔차 모멘트 RMS ≤ {max(v['rms'] for k,v in rraR.items() if k in ('MX','MY','MZ'))} N·m(최대 {max(v['max'] for k,v in rraR.items() if k in ('MX','MY','MZ'))}); CMC 잔차 힘 RMS ≤ {max(v['rms'] for k,v in cmcR.items() if k in ('FX','FY','FZ'))} N(최대 {max(v['max'] for k,v in cmcR.items() if k in ('FX','FY','FZ'))}), 잔차 모멘트 RMS ≤ {max(v['rms'] for k,v in cmcR.items() if k in ('MX','MY','MZ'))} N·m(최대 {max(v['max'] for k,v in cmcR.items() if k in ('MX','MY','MZ'))}), 예비 토크 최대 {max(SS['cmc_reserve_max_Nm'].values())} N·m, 운동학 추적 RMS ≤ {SS['cmc_tracking_max_rms_deg']}°. 잔차 모멘트는 Hicks 2015 권고를 넘는다(위 특이사항 참고).</div>
<div class="grid2" id="forceCharts"></div>

<h2>근활성 추정 (CMC) <span class="tag">시뮬레이션 · 같은 시행 EMG와 대조</span></h2>
<p class="sub">Computed Muscle Control이 추정한 활성도(0~1). 근육군은 모델 내 분할 근육을 평균. 내리는 구간에 무릎 폄(최대 {kem:.2f} N·m/kg)과 고관절 굽힘({hfm:.2f})이 동시에 필요해지자 CMC는 두 관절에 모두 작용하는 <b>대퇴직근을 {apk['rect_fem'][0]:.2f}까지 포화</b>시키고 광근은 {apk['vasti'][0]:.2f}에 그치게 배분했다. 측정 EMG는 반대로 내·외측광근이 그때 최대({emg_pk['VM']}·{emg_pk['VL']}%)이고 대퇴직근은 접지 직후({emg_pk['RF']}%)에만 중간 크기다. 종아리도 CMC는 비복근({apk['gastroc'][0]:.2f}, {apk['gastroc'][1]}%)만 쓰고 가자미근은 {apk['soleus'][0]:.2f}인데 EMG 가자미근은 접지 직후({emg_pk['SOL']}%) 최대. 3D 뷰어의 다리 근육 색이 이 값이다 — <b>대퇴직근·광근·종아리의 크기는 쓰지 말고</b> 전경골근·대퇴근막장근·장요근의 타이밍 정도만 경향으로 볼 것(환자 설명은 EMG 모드로).</p>
<div class="grid3" id="actCharts"></div>

<h2>EMG 대조 (검증) <span class="tag">같은 피험자 · 같은 시행 · 오른쪽 10근육 (+외복사근)</span></h2>
<p class="sub">표면 EMG 포락선(측정)과 CMC 활성도(추정)를 주기 위에 겹쳤다. 두 신호는 <b>각각 자기 최대값으로 정규화</b>해 타이밍·모양만 비교한다(진폭 비교 아님). r = 피어슨 상관, 지연 = 교차상관 최대 지연(+면 CMC가 EMG보다 늦음), on/off 일치 = 각 신호 최대의 20% 기준 켜짐/꺼짐이 같은 시간 비율. 비교 구간 {SE['window_s'][0]:.3f}–{SE['window_s'][1]:.3f} s. r 평균 {SE['summary']['r_mean']:.2f}(걷기 0.43, 달리기 0.23). 외복사근(11번째 채널)은 다리 모델에 없어 체간 절에서 따로 비교.</p>
<div class="tiles" id="emgTiles"></div>
<div class="grid3" id="emgCharts"></div>
<div class="tablewrap"><table id="emgTable"></table></div>
<div class="note" id="emgNote"></div>

{trunk_section('stairs')}<h2>위상별 해부학 표</h2>
<p class="sub">각 위상 중간 지점의 관절각(IK)과 CMC 상위 3개 근육군, 그리고 문헌 EMG 기반 주동근(McFadyen & Winter 1988의 계단 내려가기 근전도 요약)을 나란히 둠. 두 열이 다른 곳이 "시뮬레이션 한계" 또는 "이 피험자 특성"으로 읽을 지점.</p>
<div class="tablewrap"><table id="phaseTable"></table></div>

<h2>근육 파라미터 (Rajagopal 2016) <span class="tag">모델 XML에서 자동 추출</span></h2>
<p class="sub">Hill형 근육 모델의 핵심 4개 파라미터와 기시·정지 분절(일반 모델 값, 이 피험자용 Scale·근력 보정 전). 열 머리글 클릭으로 정렬.</p>
<div class="filters" id="muscleFilters"></div>
<div class="tablewrap"><table id="muscleTable"></table></div>

<h2>임상 해석 메모</h2>
<ul style="font-size:14px">
 <li><b>발끝으로 닿고 체중 받기 (0~{ph['WA']['end']}%)</b>: 발목 {A0['ankle_dorsiflexion'][0]:.0f}° 저측굴곡으로 발 앞부분이 먼저 닿고 뒤꿈치가 내려오는 동안 발목 저측굴곡 모멘트가 {-pfm:.2f} N·m/kg({pfi}%)까지 — 종아리가 늘어나면서 받는 첫 번째 충격 흡수(EMG 가자미근 최대 {emg_pk['SOL']}%, 비복근은 접지 전후 모두 높음). 수직 반력 {g1:.2f} BW({gi}%)와 무릎 신전 모멘트 {M0['knee_extension_moment'][gi]:.2f} N·m/kg. 중둔근 EMG는 접지 직후({emg_pk['GMED']}%)에 최대 — 골반을 잡는 두 번째 일. Riener 2002·McFadyen & Winter 1988가 기술한 전족부 접지·발목 원심성 흡수와 같은 그림.</li>
 <li><b>앞으로 옮기기 ({ph['FCN']['start']}~{ph['FCN']['end']}%)</b>: 골반 높이가 거의 수평으로 머물고(수직 속도 ≈ 0) 한 다리로 선다. 고관절은 거의 중립({A0['hip_flexion'][20]:.0f}°), 무릎 {A0['knee_flexion'][20]:.0f}°. CMC 대퇴근막장근·중둔근이 골반을 잡는 쪽으로 켜진다.</li>
 <li><b>천천히 내리기 ({ph['CL']['start']}~{ph['CL']['end']}%)</b>: 무릎이 {A0['knee_flexion'][ph['CL']['start']]:.0f}°→{A0['knee_flexion'][round(stp)]:.0f}°로 굽혀지며 몸을 두 단 아래로 내리고, 발목은 {dfa:.0f}° 배측굴곡({dfi}%)까지. 무릎 신전 모멘트 <b>{kem:.2f} N·m/kg({kei}%)</b>가 주기 최대 — 대퇴사두근의 원심성 브레이크가 계단 내려가기의 핵심이며(McFadyen & Winter 1988: 내려가기 에너지 흡수의 대부분이 무릎), EMG 내·외측광근이 {emg_pk['VM']}~{emg_pk['VL']}%에 최대. <b>무릎 앞 통증(슬개대퇴 통증)·사두근 약화에서 내려가기가 더 힘든 이유</b>가 이 숫자다. 반대 발이 {lhs}%에 아래 단에 닿은 뒤 {round(stp)}%에 발을 뗀다.</li>
 <li><b>다리 당겨 넘기기 ({ph['LP']['start']}~{ph['LP']['end']}%)</b>: 무릎 최대 {kfa:.0f}°({kfi}%), 고관절 최대 {hfa:.0f}°({hfai}%). 전경골근(CMC {apk['tib_ant'][0]:.2f} at {apk['tib_ant'][1]}%, EMG 최대 {emg_pk['TA']}%)이 발끝을 들어 단 모서리를 넘긴다. 햄스트링·박근 EMG도 toe-off 전후(48~74%)에 켜져 무릎을 접는다. 발끝이 걸려 넘어지는 사고가 이 구간에서 나므로, 발목 배측굴곡·무릎 굴곡 가동범위를 환자에게 설명할 지점.</li>
 <li><b>발 놓기 ({ph['FP']['start']}~100%)</b>: 무릎을 {A0['knee_flexion'][92]:.0f}°로 펴고 발목을 {-pfa:.0f}° 저측굴곡({pfai}%)해 발끝으로 아래 단을 찾는다. 비복근 EMG가 닿기 전부터 높아 접지 순간을 준비한다(선행 활성). 고관절 신전 모멘트는 작다({-hem:.2f} N·m/kg).</li>
 <li><b>체간 (참고용)</b>: 몸통 마커가 없어 고정한 모델의 요추 모멘트·SO 체간 활성도는 참고용이며, 측정한 외복사근 EMG(왼발 접지 직후 55% 최대)와 모델 추정(오른발 접지 직후 최대)의 타이밍이 맞지 않는다. 체간은 이 카드에서 결론을 내리지 말 것.</li>
 <li><b>모델·데이터 한계</b>: 공개 데이터셋 피험자 1명의 한 시행(걷기·달리기 피험자와 다른 사람), 체중·키 추정값, 2·4단 반력 재구성, 몸통·팔 고정, 잔차 모멘트 큼, EMG 대조 r 평균 {SE['summary']['r_mean']:.2f}. Hicks 2015 원칙대로 <b>관절각·지면반력·무릎/발목 모멘트와 전경골근·광근의 타이밍</b>은 믿고 읽되, <b>대퇴직근·광근·종아리·중둔근의 CMC 크기와 체간 수치는 쓰지 말 것</b>.</li>
</ul>

<h2>참고문헌</h2>
<ol class="ref">
 <li>Camargo J, Ramanathan A, Flanagan W, Young A. A comprehensive, open-source dataset of lower limb biomechanics in multiple conditions of stairs, ramps, and level-ground ambulation and transitions. <i>J Biomech</i>. 2021;119:110320. <a href="https://doi.org/10.1016/j.jbiomech.2021.110320">doi:10.1016/j.jbiomech.2021.110320</a> — 이 카드의 동작 데이터(Mendeley Data 공개, CC BY 4.0; 피험자 AB25, Stair_4). 22명, 계단 4높이·경사로·평지, 마커·반력·EMG·IMU·고니오미터.</li>
 <li>McFadyen BJ, Winter DA. An integrated biomechanical analysis of normal stair ascent and descent. <i>J Biomech</i>. 1988;21(9):733-44. <a href="https://doi.org/10.1016/0021-9290(88)90282-5">doi:10.1016/0021-9290(88)90282-5</a> — 계단 오르내리기 위상 체계(내려가기: 체중 수용·전방 이동·조절된 하강·다리 당겨 넘기기·발 놓기)와 근전도·모멘트·파워 패턴.</li>
 <li>Riener R, Rabuffetti M, Frigo C. Stair ascent and descent at different inclinations. <i>Gait Posture</i>. 2002;15(1):32-44. <a href="https://doi.org/10.1016/s0966-6362(01)00162-x">doi:10.1016/s0966-6362(01)00162-x</a> — 경사(24·30·42°)별 관절각·모멘트·파워, 내려가기의 전족부 접지.</li>
 <li>Protopapadaki A, Drechsler WI, Cramp MC, Coutts FJ, Scott OM. Hip, knee, ankle kinematics and kinetics during stair ascent and descent in healthy young individuals. <i>Clin Biomech (Bristol)</i>. 2007;22(2):203-10. <a href="https://doi.org/10.1016/j.clinbiomech.2006.09.010">doi:10.1016/j.clinbiomech.2006.09.010</a> — 젊은 성인 33명의 계단(18 cm) 오르내리기 규준 운동학·운동역학.</li>
 <li>Reeves ND, Spanjaard M, Mohagheghi AA, Baltzopoulos V, Maganaris CN. The demands of stair descent relative to maximum capacities in elderly and young adults. <i>J Electromyogr Kinesiol</i>. 2008;18(2):218-27. <a href="https://doi.org/10.1016/j.jelekin.2007.06.003">doi:10.1016/j.jelekin.2007.06.003</a> — 내려가기가 최대 근력 대비 얼마나 요구하는지(노인 비교) — 환자 설명 근거.</li>
 <li>Novak AC, Brouwer B. Sagittal and frontal lower limb joint moments during stair ascent and descent in young and older adults. <i>Gait Posture</i>. 2011;33(1):54-60. <a href="https://doi.org/10.1016/j.gaitpost.2010.09.024">doi:10.1016/j.gaitpost.2010.09.024</a> — 시상면·전두면 모멘트, 노인 비교.</li>
 <li>Zachazewski JE, Riley PO, Krebs DE. Biomechanical analysis of body mass transfer during stair ascent and descent of healthy subjects. <i>J Rehabil Res Dev</i>. 1993;30(4):412-22. PMID 8158557 — 질량중심·압력중심으로 본 체중 이동, 내려가기의 불안정성.</li>
 <li>Rajagopal A, Dembia CL, DeMers MS, Delp DD, Hicks JL, Delp SL. Full-Body Musculoskeletal Model for Muscle-Driven Simulation of Human Gait. <i>IEEE Trans Biomed Eng</i>. 2016;63(10):2068-79. <a href="https://doi.org/10.1109/TBME.2016.2586891">doi:10.1109/TBME.2016.2586891</a> — 근골격 모델.</li>
 <li>Handsfield GG, Meyer CH, Hart JM, Abel MF, Blemker SS. Relationships of 35 lower limb muscles to height and body mass quantified using MRI. <i>J Biomech</i>. 2014;47(3):631-8. <a href="https://doi.org/10.1016/j.jbiomech.2013.12.002">doi:10.1016/j.jbiomech.2013.12.002</a> — 키·체중에 따른 근육 부피 회귀식(근력 보정 {SS['pipeline'].split('근력 ')[1].split('배')[0]}배의 근거).</li>
 <li>Hicks JL, Uchida TK, Seth A, Rajagopal A, Delp SL. Is my model good enough? Best practices for verification and validation of musculoskeletal models and simulations of movement. <i>J Biomech Eng</i>. 2015;137(2):020905. <a href="https://doi.org/10.1115/1.4029304">doi:10.1115/1.4029304</a> — 잔차·예비 토크·EMG 대조 기준.</li>
 {REF_TRUNK} <li>BodyParts3D, The Database Center for Life Science (DBCLS). <a href="https://lifesciencedb.jp/bp3d/">lifesciencedb.jp/bp3d</a> · CC BY-SA 2.1 JP — 3D 뷰어의 근육·몸통·팔 뼈 메시. Mitsuhashi N, et al. BodyParts3D: 3D structure database for anatomical concepts. <i>Nucleic Acids Res</i>. 2009;37:D782-5.</li>
</ol>

<h2>이 카드를 다른 동작으로 복제하려면</h2>
<ol style="font-size:14px">
 <li><b>동작 데이터</b>: 마커(.trc) + 지면반력(.mot) 한 시행. 반력판이 없는 디딤면이 있으면 같은 피험자의 측정 스탠스를 접지·이지 시각에 맞춰 옮겨 넣고(stairs/export_camargo.py), 측정된 스탠스 하나로 오차를 스스로 검사해 카드에 적는다.</li>
 <li><b>환경 기하</b>: 계단·경사로 치수를 반력판 높이와 발 마커로 재서 motion.json의 meta.stairs에 넣으면 뷰어(v8)가 단을 그린다.</li>
 <li><b>주기와 위상</b>: 접지→접지. 위상 경계는 이벤트(반대발 접지·이지)와 골반 수직 속도·발끝 마커로 계산(build_card_data.py stairs).</li>
 <li><b>파이프라인</b>: Scale(정적 시행) → IK → RRA ×3 → 근력 보정(Handsfield 2014) → CMC → ID (stairs/make_scale_ik.py, stairs/make_dynamics.py, run_pipeline_stairs.py). 몸통 마커가 없으면 요추·어깨를 잠그고 그 사실을 적는다.</li>
 <li><b>EMG가 있으면</b>: 포락선(process_emg_stairs.py) → CMC 대조(validate_emg_cmc2.py stairs). 모델에 없는 근육(외복사근)은 체간 절에서 따로 비교.</li>
 <li><b>문헌 3편</b>: 데이터셋 논문 1 + 위상 체계 논문 1 + 그 동작의 규준 논문 1.</li>
</ol>

<footer>데이터와 모델은 각 저작권자의 공개 라이선스를 따름(Camargo 2021 데이터: CC BY 4.0). 이 카드의 수치는 공개 데이터셋 피험자 1명의 한 시행이며 규준치가 아님. 생성: OpenSim 4.6 파이프라인(stairs/make_scale_ik.py → run_pipeline_stairs.py) → build_card_data.py stairs → build_cards.py → 이 페이지 (체간: trunk/transplant_trunk.py stairs → SO → trunk/so_summary.py, 참고용).</footer>
</div>
<div class="tip" id="tip"></div>
<script id="data" type="application/json">{json.dumps(SD,ensure_ascii=False).replace('</','<\\/')}</script>
{JS}
</body>
</html>
'''
(HOME/'card_stairs').mkdir(exist_ok=True)
(HOME/'card_stairs/index.html').write_text(STAIRS_HTML,encoding='utf-8'); print('stairs card',len(STAIRS_HTML),'bytes; viewer url',STAIRS_VIEWER)
STAIRS_R_MEAN=SE['summary']['r_mean']
# ------------------------------------------------------------------ stairs II card (Card 03b, Lencioni 2019; measured trunk/arms)
if (HOME/'card_data_stairs2.json').exists() and (HOME/'viewer_stairs2/motion.json').exists(): exec(open(HOME/'build_card_stairs2_section.py',encoding='utf-8').read())
else: print('stairs2 card skipped (card_data_stairs2.json / viewer_stairs2 missing)')
# ------------------------------------------------------------------ stair ascent card (Card 04, Camargo 2021 AB25 ascent segment of the same trial)
if (HOME/'card_data_stairsup.json').exists() and (HOME/'viewer_stairsup/motion.json').exists(): exec(open(HOME/'build_card_stairsup_section.py',encoding='utf-8').read())
else: print('stairsup card skipped (card_data_stairsup.json / viewer_stairsup missing)')
# ------------------------------------------------------------------ stair ascent II card (Card 04b, Lencioni 2019 Subject22 StepUp: same subject/staircase as Card 03b, measured trunk/arms)
if (HOME/'card_data_stairsup2.json').exists() and (HOME/'viewer_stairsup2/motion.json').exists(): exec(open(HOME/'build_card_stairsup2_section.py',encoding='utf-8').read())
else: print('stairsup2 card skipped (card_data_stairsup2.json / viewer_stairsup2 missing)')
if (HOME/'card_data_sts.json').exists() and (HOME/'viewer_sts/motion.json').exists(): exec(open(HOME/'build_card_sts_section.py',encoding='utf-8').read())
if (HOME/'card_data_sit.json').exists() and (HOME/'viewer_sit/motion.json').exists(): exec(open(HOME/'build_card_sit_section.py',encoding='utf-8').read())
