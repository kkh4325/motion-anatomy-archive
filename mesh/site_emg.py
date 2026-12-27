# -*- coding: utf-8 -*-
"""EMG archive page of the Motion EMG Archive site: the same muscle across motions,
measured EMG envelope (right leg) vs CMC estimate, one small chart per muscle x motion.
Imported by mesh/build_site.py (build(root, page) -> html). Data: card_data_*.json (channels compared
with CMC) + viewer*/motion.json emg.cycle (measured-only channels such as EO)."""
import json, html

MOTIONS=[('gait','걷기','card_data_walk.json','viewer','Rajagopal 2016 예제 피험자 · 자유 속도 1.26 m/s'),('run','달리기','card_data_run.json','viewer_run','Rajagopal 2016 예제 피험자(걷기와 다른 사람) · 트레드밀 약 3.8 m/s'),
         ('stairsup','계단 오르기 I','card_data_stairsup.json','viewer_stairsup','Camargo 2021, AB25 · 단 높이 18 cm · 몸통 고정 · 내려가기 I와 같은 사람·같은 시행'),
         ('stairsup2','계단 오르기 II','card_data_stairsup2.json','viewer_stairsup2','Lencioni 2019, Subject22 · 단 높이 18 cm · 몸통·팔 측정 · 내려가기 II와 같은 사람 · 두 단 계단에 올라서는 한 걸음'),
         ('stairs','계단 내려가기 I','card_data_stairs.json','viewer_stairs','Camargo 2021, AB25 · 단 높이 18 cm · 몸통 고정'),('stairs2','계단 내려가기 II','card_data_stairs2.json','viewer_stairs2','Lencioni 2019, Subject22 · 단 높이 18 cm · 몸통·팔 측정'),
         ('sts','의자에서 일어서기','card_data_sts.json','viewer_sts','Gait120 2025, S013 · 의자 49 cm · 몸통·팔 측정 · 한 번 하는 동작이라 0%=시작, 100%=끝'),
         ('sit','의자에 앉기','card_data_sit.json','viewer_sit','Gait120 2025, S013 · 의자 49 cm · 몸통·팔 측정 · 일어서기와 같은 사람 · 0%=서 있음, 100%=앉음')]
CANON={'GMAX':'gmax','GMED':'gmed','RF':'rf','VM':'vm','VL':'vl','BF':'bf','MH':'mh','ST':'mh','GRAC':'grac','GAS':'gasmed','GASMED':'gasmed','GASLAT':'gaslat','SOL':'sol','PL':'pl','PB':'pb','SOLM':'sol','TA':'ta','EO':'eo'}
ROWS=[('gmax','대둔근','Gluteus maximus','엉덩이'),('gmed','중둔근','Gluteus medius','엉덩이'),
      ('rf','대퇴직근','Rectus femoris','허벅지 앞'),('vm','내측광근','Vastus medialis','허벅지 앞'),('vl','외측광근','Vastus lateralis','허벅지 앞'),
      ('bf','대퇴이두근(장두)','Biceps femoris, long head','허벅지 뒤'),('mh','내측 슬괵근','Medial hamstrings','허벅지 뒤'),('grac','박근','Gracilis','허벅지 안쪽'),
      ('gasmed','내측 비복근','Gastrocnemius medialis','종아리'),('gaslat','외측 비복근','Gastrocnemius lateralis','종아리'),('sol','가자미근','Soleus','종아리'),('pl','장비골근','Peroneus longus','종아리'),('pb','단비골근','Peroneus brevis','종아리'),
      ('ta','전경골근','Tibialis anterior','정강이'),('eo','외복사근','External oblique','몸통')]
REGIONS=['엉덩이','허벅지 앞','허벅지 뒤','허벅지 안쪽','종아리','정강이','몸통']
CH_NOTE={'GAS':'내·외측 합산 채널','ST':'반건양근 채널','SOLM':'가자미근 안쪽 채널(바깥쪽 채널 SOLL은 카드에)'}
KOR_EXTRA={'EO':'외복사근'}
SWING={'ISw','F1','LP'}
KEYMAP={'glmax1_r':'glmax_r','glmax2_r':'glmax_r','glmax3_r':'glmax_r','glmed1_r':'glmed_r','glmed2_r':'glmed_r','glmed3_r':'glmed_r'}
NOCMC_KEYS={'EO':['ext_obl_r','ext_obl_l']}
# chart geometry (SVG units)
W,H=250,110; PL,PR,PT,PB=6,6,12,20; PW=W-PL-PR; PH=H-PT-PB
C_EMG='#257de0'; C_CMC='#f47230'   # validated pair (dataviz validate_palette.js, light): CVD dE 26.6, normal 35.2; orange <3:1 -> table view + labels

def X(p): return PL+p/100*PW
def Y(v): return PT+(1-min(1.0,max(0.0,v)))*PH
def path(vals,close=False):
    segs=[];cur=[]
    for i,v in enumerate(vals):
        if v is None:
            if cur: segs.append(cur); cur=[]
        else: cur.append((X(i),Y(v)))
    if cur: segs.append(cur)
    d=''
    for s in segs:
        d+='M'+' L'.join(f'{x:.1f},{y:.1f}' for x,y in s)
        if close: d+=f' L{s[-1][0]:.1f},{Y(0):.1f} L{s[0][0]:.1f},{Y(0):.1f} Z'
    return d
def argmax(vals):
    best=None
    for i,v in enumerate(vals):
        if v is not None and (best is None or v>vals[best]): best=i
    return best
def resample(arr,n=101):
    m=len(arr)
    if m==n: return [float(x) for x in arr]
    out=[]
    for p in range(n):
        t=p/(n-1)*(m-1); i=int(t); f=t-i
        out.append(float(arr[i]) if i>=m-1 else float(arr[i]*(1-f)+arr[i+1]*f))
    return out

def load(root):
    out=[]
    for key,ko,cf,vd,desc in MOTIONS:
        C=json.loads((root/cf).read_text(encoding='utf-8')); M=json.loads((root/vd/'motion.json').read_text(encoding='utf-8'))
        ph=C['phases']; stance=next((p['start'] for p in ph if p['abbr'] in SWING),None)
        if stance is None: stance=round(100*M['meta'].get('stance_frac',0.6))
        oneshot=bool(M['meta'].get('oneshot')); evt='의자에 닿음' if key=='sit' else '엉덩이 뗌'   # sit-to-stand: the band is 'on the seat', stand-to-sit: 'before seat contact'
        chans={}
        for ch,d in C['emg']['channels'].items():
            chans[ch]={'kor':d['kor'],'muscles':d['muscles'],'r':d['r'],'lag':d['lag_ms'],'onoff':d['onoff_agree'],'e':d['cycle_emg'],'c':d['cycle_cmc'],'cmc_peak':d['cmc_peak']}
        cyc=M.get('emg',{}).get('cycle',{}) or {}
        for ch,arr in cyc.items():
            if ch in chans or ch not in CANON: continue
            chans[ch]={'kor':KOR_EXTRA.get(ch,ch),'muscles':[],'r':None,'lag':None,'onoff':None,'e':resample(arr),'c':None,'cmc_peak':None}
        src=C.get('source',{})
        out.append({'key':key,'ko':ko,'phases':ph,'stance':stance,'chans':chans,'summary':C['emg']['summary'],'processing':C['emg']['processing'],
                    'mass':src.get('subject_mass_kg'),'trial':src.get('gait_trial',''),'desc':desc,'oneshot':oneshot,'evt':evt})
    return out

def viewer_link(m,ch,d,peak):
    keys=[]
    for mu in d['muscles']:
        k=KEYMAP.get(mu,mu)
        if k not in keys: keys.append(k)
    if not keys: keys=NOCMC_KEYS.get(ch,[])
    tok=f"#iso.{'.'.join(keys)}-srcemg-p{peak}-vside-pause" if keys else f"#srcemg-p{peak}-vside-pause"
    return f"../{m['key']}/viewer/index.html{tok}"

def cell_svg(m,ch,d,cid):
    e=d['e']; c=d['c']; pe=argmax(e); pc=argmax(c) if c else None
    st=m['stance']; parts=[]
    parts.append(f'<svg class="cell" viewBox="0 0 {W} {H}" data-id="{cid}" tabindex="0" role="img" aria-label="{html.escape(m["ko"])} {html.escape(d["kor"])}: 측정 EMG와 CMC 추정, {"동작" if m.get("oneshot") else "오른발 주기"} 0~100%">')
    parts.append(f'<rect class="stance" x="{PL}" y="{PT}" width="{X(st)-PL:.1f}" height="{PH}"/>')
    parts.append(f'<line class="grid" x1="{PL}" x2="{W-PR}" y1="{Y(0.5):.1f}" y2="{Y(0.5):.1f}"/><line class="grid" x1="{PL}" x2="{W-PR}" y1="{Y(1):.1f}" y2="{Y(1):.1f}"/>')
    parts.append(f'<line class="axis" x1="{PL}" x2="{W-PR}" y1="{Y(0):.1f}" y2="{Y(0):.1f}"/>')
    parts.append(f'<path class="emg-area" d="{path(e,True)}"/><path class="emg-line" d="{path(e)}"/>')
    if c: parts.append(f'<path class="cmc-line" d="{path(c)}"/>')
    if pc is not None: parts.append(f'<circle class="dot cmc" cx="{X(pc):.1f}" cy="{Y(c[pc]):.1f}" r="4"/>')
    if pe is not None:
        parts.append(f'<circle class="dot emg" cx="{X(pe):.1f}" cy="{Y(e[pe]):.1f}" r="4"/>')
    parts.append(f'<text class="tick" x="{PL}" y="{H-6}">0</text><text class="tick" x="{X(st):.1f}" y="{H-6}" text-anchor="middle">{m["evt"] if m.get("oneshot") else "입각 끝"} {st}%</text><text class="tick" x="{W-PR}" y="{H-6}" text-anchor="end">100%</text>')
    parts.append(f'<line class="cross" x1="0" x2="0" y1="{PT}" y2="{PT+PH}" visibility="hidden"/><circle class="cur emg" r="4" visibility="hidden"/><circle class="cur cmc" r="4" visibility="hidden"/>')
    parts.append('</svg>')
    return ''.join(parts),pe,pc

CSS='''
.emgwrap{--surface:#fff;--ink:#191919;--ink2:#666;--grid:#e7e7e7;--axis:#c2c2c2;--band:#efefef;--emg:#257de0;--cmc:#f47230}
.emgwrap .legend{display:flex;flex-wrap:wrap;gap:16px;align-items:center;font-size:13px;color:var(--ink2);margin:8px 0 14px}
.emgwrap .legend span{display:inline-flex;align-items:center;gap:6px}
.emgwrap .sw{display:inline-block;width:22px;height:12px;border-radius:3px}
.emgwrap .sw.emg{background:rgba(37,125,224,.12);border-top:2px solid var(--emg)}.emgwrap .sw.cmc{height:0;border-top:2px solid var(--cmc)}.emgwrap .sw.band{background:var(--band)}
.emgwrap .filters{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 12px}
.emgwrap .filters button{font:inherit;font-size:13px;padding:5px 11px;border-radius:999px;border:1px solid #d6dde4;background:#fff;color:var(--ink);cursor:pointer}
.emgwrap .filters button.on{background:#1f6fd0;border-color:#1f6fd0;color:#fff}
.emgwrap table.grid{border-collapse:separate;border-spacing:0;width:100%;table-layout:fixed}
.emgwrap table.grid th{font-weight:600;font-size:13px;text-align:left;color:var(--ink);padding:6px 8px;border:0;border-bottom:1px solid #d6dde4;vertical-align:bottom;background:#fff;position:sticky;top:0;z-index:2}
.emgwrap table.grid th small{display:block;font-weight:400;color:var(--ink2);font-size:11.5px;line-height:1.35;margin-top:2px}
.emgwrap table.grid td{padding:8px 8px 10px;border:0;border-bottom:1px solid #eef1f4;vertical-align:top}
.emgwrap table.grid th.mus,.emgwrap table.grid td.mus{width:150px}.emgwrap td.mus b{display:block;font-size:14px}.emgwrap td.mus i{font-style:normal;color:var(--ink2);font-size:12px;display:block}.emgwrap td.mus em{font-style:normal;color:var(--ink2);font-size:11px}
.emgwrap svg.cell{width:100%;height:auto;display:block;background:var(--surface);border-radius:6px;outline:none;touch-action:none}
.emgwrap svg.cell:focus{box-shadow:0 0 0 2px #1f6fd0}
.emgwrap .stance{fill:var(--band)}.emgwrap .grid{stroke:var(--grid);stroke-width:1}.emgwrap .axis{stroke:var(--axis);stroke-width:1}
.emgwrap .emg-area{fill:var(--emg);fill-opacity:.10}.emgwrap .emg-line{fill:none;stroke:var(--emg);stroke-width:2;stroke-linejoin:round;stroke-linecap:round}
.emgwrap .cmc-line{fill:none;stroke:var(--cmc);stroke-width:2;stroke-linejoin:round;stroke-linecap:round}
.emgwrap .dot{stroke:var(--surface);stroke-width:2}.emgwrap .dot.emg,.emgwrap .cur.emg{fill:var(--emg)}.emgwrap .dot.cmc,.emgwrap .cur.cmc{fill:var(--cmc)}
.emgwrap .cur{stroke:var(--surface);stroke-width:2}.emgwrap .cross{stroke:var(--ink2);stroke-width:1}
.emgwrap .lbl{font:11px system-ui,-apple-system,sans-serif;fill:var(--ink2)}.emgwrap .tick{font:10px system-ui,-apple-system,sans-serif;fill:var(--ink2);font-variant-numeric:tabular-nums}
.emgwrap .cap{font-size:11.5px;color:var(--ink2);line-height:1.45;margin-top:4px}.emgwrap .cap b{color:var(--ink);font-weight:600}.emgwrap .cap a{white-space:nowrap}
.emgwrap td.none{color:var(--ink2);font-size:12px;background:#fafbfc}
.emgwrap .tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:10px;margin:10px 0 18px}
.emgwrap .tile{background:#fff;border:1px solid #d6dde4;border-radius:10px;padding:10px 12px}.emgwrap .tile .lab{font-size:12px;color:var(--ink2)}.emgwrap .tile .val{font-size:22px;font-weight:600;margin:2px 0}.emgwrap .tile .sub{font-size:11.5px;color:var(--ink2);line-height:1.4}
.emgwrap details{margin:16px 0}.emgwrap details summary{cursor:pointer;font-weight:600}
.emgwrap table.num{border-collapse:collapse;width:100%;font-size:12.5px;margin-top:8px}.emgwrap table.num th,.emgwrap table.num td{border:1px solid #d6dde4;padding:5px 7px;text-align:left}.emgwrap table.num td.n{text-align:right;font-variant-numeric:tabular-nums}.emgwrap table.num th{background:#eef3f8}
.emgtip{position:fixed;z-index:50;pointer-events:none;background:#191919;color:#fff;font-size:12px;line-height:1.45;padding:7px 9px;border-radius:7px;box-shadow:0 4px 14px rgba(0,0,0,.18);display:none;max-width:260px}
.emgtip .em{color:#9cc6f5}.emgtip .cm{color:#f9b48a}
@media (max-width:760px){.emgwrap table.grid,.emgwrap table.grid thead,.emgwrap table.grid tbody,.emgwrap table.grid tr,.emgwrap table.grid td,.emgwrap table.grid th{display:block;width:auto}.emgwrap table.grid thead{display:none}.emgwrap td.mus{width:auto;border-bottom:0;padding-bottom:0}.emgwrap td[data-m]::before{content:attr(data-m);display:block;font-size:12px;font-weight:600;margin-bottom:2px}.emgwrap td.none{display:none}}
'''

JS=r'''
(function(){
const D=JSON.parse(document.getElementById('emgd').textContent);
const W=__W__,PL=__PL__,PW=__PW__,PT=__PT__,PH=__PH__;
const tip=document.createElement('div');tip.className='emgtip';document.body.appendChild(tip);
function Y(v){return PT+(1-Math.min(1,Math.max(0,v)))*PH}
function phaseOf(d,p){for(const f of d.ph){if(p>=f[2]&&p<f[3])return f[1]+' ('+f[0]+')';}const l=d.ph[d.ph.length-1];return l?l[1]+' ('+l[0]+')':''}
document.querySelectorAll('svg.cell').forEach(svg=>{
  const d=D[svg.dataset.id];if(!d)return;const cross=svg.querySelector('.cross'),ce=svg.querySelector('.cur.emg'),cc=svg.querySelector('.cur.cmc');
  let cur=-1;
  function show(p,cx,cy){p=Math.max(0,Math.min(100,p));cur=p;const x=PL+p/100*PW;cross.setAttribute('x1',x);cross.setAttribute('x2',x);cross.setAttribute('visibility','visible');
    const e=d.e[p],c=d.c?d.c[p]:null;
    if(e!=null){ce.setAttribute('cx',x);ce.setAttribute('cy',Y(e));ce.setAttribute('visibility','visible')}else ce.setAttribute('visibility','hidden');
    if(c!=null){cc.setAttribute('cx',x);cc.setAttribute('cy',Y(c));cc.setAttribute('visibility','visible')}else cc.setAttribute('visibility','hidden');
    tip.innerHTML='<b>'+d.m+' · '+d.k+'</b><br>'+(d.os?'동작 ':'주기 ')+p+'% · '+phaseOf(d,p)+(d.os?(d.ev==='의자에 닿음'?(p<d.st?' · 의자에 닿기 전':' · 의자에 닿은 뒤'):(p<d.st?' · 앉음':' · 엉덩이 뗌')):(p<d.st?' · 입각기':' · 유각기'))+'<br><span class="em">측정 EMG '+(e==null?'–':e.toFixed(2))+'</span>'+(d.c?' · <span class="cm">CMC '+(c==null?'–':c.toFixed(2))+'</span>':' · CMC 없음(모델에 근육 없음)');
    tip.style.display='block';const tw=tip.offsetWidth,th=tip.offsetHeight;let lx=cx+14,ly=cy+14;if(lx+tw>innerWidth-8)lx=cx-tw-14;if(ly+th>innerHeight-8)ly=cy-th-14;tip.style.left=lx+'px';tip.style.top=ly+'px';}
  function hide(){cross.setAttribute('visibility','hidden');ce.setAttribute('visibility','hidden');cc.setAttribute('visibility','hidden');tip.style.display='none';cur=-1}
  function pctFromEvent(ev){const r=svg.getBoundingClientRect();const x=(ev.clientX-r.left)/r.width*W;return Math.round((x-PL)/PW*100)}
  svg.addEventListener('pointermove',ev=>{const p=pctFromEvent(ev);if(p<-3||p>103){hide();return}show(p,ev.clientX,ev.clientY)});
  svg.addEventListener('pointerleave',hide);
  svg.addEventListener('focus',()=>{const r=svg.getBoundingClientRect();show(d.pe!=null?d.pe:0,r.left+r.width/2,r.top+r.height/2)});
  svg.addEventListener('blur',hide);
  svg.addEventListener('keydown',ev=>{if(ev.key==='ArrowRight'||ev.key==='ArrowLeft'){ev.preventDefault();const r=svg.getBoundingClientRect();const p=(cur<0?(d.pe||0):cur)+(ev.key==='ArrowRight'?(ev.shiftKey?10:1):(ev.shiftKey?-10:-1));show(p,r.left+PL/W*r.width+p/100*PW/W*r.width,r.top+r.height/2)}else if(ev.key==='Escape')hide();});
});
// region filter (one row above the grid; survivors keep their colors)
const btns=document.querySelectorAll('.emgwrap .filters button');
btns.forEach(b=>b.addEventListener('click',()=>{btns.forEach(x=>x.classList.toggle('on',x===b));const reg=b.dataset.region;document.querySelectorAll('.emgwrap tr[data-region]').forEach(tr=>{tr.style.display=(reg==='all'||tr.dataset.region===reg)?'':'none'})}));
})();
'''

def build(root):
    MS=load(root)
    data={}; rows_html=[]; table_rows=[]
    for rid,ko,en,region in ROWS:
        cells=[]; present=False
        for m in MS:
            ch=next((c for c in m['chans'] if CANON.get(c)==rid),None)
            if not ch:
                cells.append(f'<td class="none" data-m="{html.escape(m["ko"])}">이 자료에는 채널 없음</td>'); continue
            present=True; d=m['chans'][ch]; cid=f'{m["key"]}:{ch}'
            svg,pe,pc=cell_svg(m,ch,d,cid)
            data[cid]={'m':m['ko'],'k':d['kor'],'e':d['e'],'c':d['c'],'st':m['stance'],'os':m['oneshot'],'ev':m['evt'],'pe':pe,'ph':[[p['abbr'],p['ko'],p['start'],p['end']] for p in m['phases']]}
            note=CH_NOTE.get(ch); link=viewer_link(m,ch,d,pe if pe is not None else 0)
            if d['r'] is None:
                cap=f'<b>{ch}</b>{" · "+note if note else ""} · 측정만(모델에 근육 없음) · EMG 최대 {pe}%'
            else:
                cap=f'<b>{ch}</b>{" · "+note if note else ""} · r {d["r"]:.2f} · 지연 {d["lag"]:+d} ms · on/off 일치 {d["onoff"]*100:.0f}%<br>EMG 최대 {pe}% · CMC 최대 {d["cmc_peak"]:.2f} @ {pc}%'
            cells.append(f'<td data-m="{html.escape(m["ko"])}">{svg}<div class="cap">{cap} · <a href="{link}">뷰어에서 보기</a></div></td>')
            table_rows.append((ko,m['ko'],ch,d['r'],d['lag'],d['onoff'],pe,pc,d['cmc_peak']))
        if present:
            rows_html.append(f'<tr data-region="{html.escape(region)}"><td class="mus"><b>{html.escape(ko)}</b><i>{html.escape(en)}</i><em>{html.escape(region)}</em></td>'+''.join(cells)+'</tr>')
    head=''.join(f'<th>{html.escape(m["ko"])}<small>{html.escape(m["desc"])}<br>{"체중 %d kg · " % int(m["mass"]+0.5) if m["mass"] else ""}{m["evt"] if m["oneshot"] else "입각기"} {m["stance"]}% · 채널 {len(m["chans"])}개</small></th>' for m in MS)
    flat=lambda m: [c for c in m['chans'].values() if m['key'] in ('sts','sit') and c.get('cmc_peak') is not None and c['cmc_peak']<0.05]   # one-shot trial: CMC stays at its minimum, r has no meaning
    good5=lambda m: m['summary']['n_r_ge_0_5']-sum(1 for c in flat(m) if (c['r'] or 0)>=0.5)
    tiles=''.join(f'<div class="tile"><div class="lab">{html.escape(m["ko"])} · EMG–CMC 상관 r 평균</div><div class="val">{m["summary"]["r_mean"]:.2f}</div><div class="sub">채널 {m["summary"].get("n",len([c for c in m["chans"].values() if c["r"] is not None]))}개 중 r ≥ 0.5 {good5(m)}개{f" (CMC가 거의 0이라 판단 불가 {len(flat(m))}개)" if flat(m) else ""} · on/off 일치 평균 {m["summary"]["onoff_mean"]*100:.0f}%</div></div>' for m in MS)
    proc='\n'.join(f'<li><b>{html.escape(m["ko"])}</b>: {html.escape(m["processing"])}</li>' for m in MS)
    filt='<div class="filters"><button class="on" data-region="all">전체</button>'+''.join(f'<button data-region="{html.escape(r)}">{html.escape(r)}</button>' for r in REGIONS)+'</div>'
    trs=''.join(f'<tr><td>{html.escape(a)}</td><td>{html.escape(b)}</td><td>{c}</td><td class="n">{"–" if r is None else f"{r:.2f}"}</td><td class="n">{"–" if lag is None else f"{lag:+d}"}</td><td class="n">{"–" if oo is None else f"{oo*100:.0f}%"}</td><td class="n">{pe if pe is not None else "–"}%</td><td class="n">{pc if pc is not None else "–"}{"%" if pc is not None else ""}</td><td class="n">{"–" if cp is None else f"{cp:.2f}"}</td></tr>' for a,b,c,r,lag,oo,pe,pc,cp in table_rows)
    body=f'''
<div class="emgwrap">
<p class="lead">여덟 동작에서 잰 <b>표면 근전도(오른쪽 다리)</b>를 근육별로 나란히 놓고, 같은 시행을 OpenSim으로 푼 <b>CMC 활성도 추정</b>을 겹쳤습니다. 가로축은 오른발이 닿는 순간을 0 %로 한 한 주기, 회색 띠는 입각기입니다(일어서기는 주기가 아니라서 동작 시작이 0 %, 다 선 때가 100 %이고 회색 띠는 의자에 앉아 있는 동안, 앉기는 서 있는 때가 0 %이고 회색 띠는 의자에 닿기 전까지). 마우스를 올리거나 칸을 선택하고 ←/→ 키를 누르면 그 시점의 값과 위상이 나옵니다.</p>
<div class="tiles">{tiles}</div>
<div class="legend"><span><i class="sw emg"></i>측정 EMG (면 + 선)</span><span><i class="sw cmc"></i>CMC 추정 (선)</span><span><i class="sw band"></i>입각기 (일어서기는 앉아 있는 동안, 앉기는 의자에 닿기 전)</span><span>● 최대 시점</span></div>
{filt}
<table class="grid"><thead><tr><th class="mus">근육</th>{head}</tr></thead><tbody>
{''.join(rows_html)}
</tbody></table>
<details><summary>수치 표 (상관 r · 지연 · on/off 일치 · 최대 시점)</summary>
<div style="overflow-x:auto"><table class="num"><tr><th>근육</th><th>동작</th><th>채널</th><th>r</th><th>지연 ms</th><th>on/off 일치</th><th>EMG 최대</th><th>CMC 최대 시점</th><th>CMC 최대값</th></tr>{trs}</table></div>
<p style="font-size:12.5px;color:#666">r: CMC 계산 구간(100 Hz)에서 EMG 포락선과 CMC 활성도의 피어슨 상관. 지연: ±150 ms 안에서 정규화 교차상관이 최대가 되는 CMC의 이동(양수 = CMC가 EMG보다 늦음). on/off 일치: 각자 최대값의 20 %를 기준으로 켜짐/꺼짐이 같은 시간의 비율. 최대 시점은 오른발 주기의 %.</p></details>
<h2>읽을 때 주의</h2>
<ul>
<li><b>크기는 동작끼리 비교하지 마세요.</b> 채널마다 그 시행 안의 최대값으로 정규화했으므로(최대 수의적 수축 아님) 0~1은 "그 동작에서의 상대 크기"입니다. 동작 간에는 <b>타이밍과 모양</b>만 비교할 수 있습니다.</li>
<li>동작마다 <b>다른 사람</b>입니다(걷기·달리기: Rajagopal 2016 예제 피험자 두 명, 계단 I: Camargo 2021 AB25, 계단 II: Lencioni 2019 Subject22, 일어서기·앉기: Gait120 S013 한 사람의 두 시행). 근육 한 명의 한 시행이라 규준치가 아닙니다.</li>
<li>CMC는 측정이 아니라 모델 추정입니다. r이 낮은 칸(예: 계단 I의 종아리, 달리기의 대퇴직근·슬괵근)은 뷰어 색을 믿지 말고 EMG 모드(<code>srcemg</code>)로 보세요. 각 칸의 "뷰어에서 보기"는 그 근육만 남기고 EMG 색으로 최대 시점에 멈춘 장면을 엽니다.</li>
<li>외복사근(계단 I)은 측정값만 있습니다. 다리 모델에 그 근육이 없어 CMC와 비교하지 않았고, 허리·배 근육의 뷰어 색은 별도의 정적 최적화 추정입니다.</li>
</ul>
<h2>처리 방법</h2>
<ul>{proc}</ul>
<p>비교 스크립트: <code>src/emg/validate_emg_cmc2.py</code> (EMG 포락선 ↔ CMC 활성도), 카드 데이터: <code>src/card_data_*.json</code>. 파이프라인 전체는 <a href="../methods/index.html">만드는 법</a>에 있습니다.</p>
</div>
<script type="application/json" id="emgd">{json.dumps(data,ensure_ascii=False,separators=(",",":"))}</script>
<script>{JS.replace('__W__',str(W)).replace('__PL__',str(PL)).replace('__PW__',str(PW)).replace('__PT__',str(PT)).replace('__PH__',str(PH))}</script>
'''
    return body, CSS, len(rows_html), sum(len(m['chans']) for m in MS)

if __name__=='__main__':
    import pathlib
    b,c,nr,nc=build(pathlib.Path('.')); print('emg page body',len(b),'bytes; rows',nr,'channels',nc)
