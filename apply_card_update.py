import re, json
p='/home/user/gait-card/index.html'; s=open('/home/user/gait-card/index_gait2392.html').read()
def rep(old,new,count=1,regex=False):
    global s
    if regex: s,n=re.subn(old,new,s,count=count,flags=re.S)
    else: n=s.count(old); s=s.replace(old,new)
    assert n>=1,('NOT FOUND',old[:80]); print('ok',n,old[:50].replace('\n',' '))
D=json.load(open('/home/user/gait-card/gait_card_data_rajagopal.json'))
rep(r'<meta name="claude:search" content="[^"]*">','<meta name="claude:search" content="보행(walking gait) 한 동작을 OpenSim Rajagopal 2016 모델과 그 예제 피험자의 실측 데이터(마커·반력판·표면 EMG 10채널)로 정리한 동작 해부학 카드. OpenSim 4.6으로 Scale·IK·RRA·CMC·ID를 직접 돌려 보행주기 8단계, 관절각·관절모멘트·지면반력·근활성 곡선을 싣고, CMC 근활성을 같은 시행의 EMG와 대조한 신뢰도 표(상관·지연·on/off 일치)를 포함한다. Rajagopal 2016 하지 근육 파라미터 표, 참고문헌, 3D 뷰어 링크. 운동 해부학 아카이브의 첫 템플릿. gait card, EMG validation, CMC, motion analysis sheet, biomechanics reference.">',regex=True)
rep('<p class="sub">OpenSim 공개 모델 + 예제 보행 데이터로 만든 동작 해부학 카드 · 템플릿 v0.1 · 2026-12-08</p>','<p class="sub">OpenSim 공개 모델 + 예제 피험자 실측 데이터로 만든 동작 해부학 카드 · 근활성은 같은 시행의 EMG와 대조 · 템플릿 v0.2 · 2026-12-09</p>')
rep(r'<div class="src">.*?</div>','''<div class="src">
 <b>재료</b> · 3D 애니메이션: <a href="https://claude.ai/artifact/7dYTJuGimxFX9G12V25d79">보행 3D 뷰어</a> (같은 모델·같은 시행을 OpenSim이 계산한 뼈 자세와 근육 경로로 재생, 근육 색 = 아래 CMC 활성도 또는 EMG) · 해부학 파라미터: <b>Rajagopal 2016 full-body model</b> (Rajagopal2016.osim, opensim-models 저장소, 오른쪽 하지 근육 40개 파싱) ·
 동작 데이터: 같은 저장소의 <b>Rajagopal 2016 예제 피험자</b>(subject11, 자유 속도 보행 1.26 m/s, 체중 85.1 kg) 한 시행을 OpenSim 4.6으로 직접 계산 (마커 → Scale·IK 관절각, 반력판 → RRA·ID 관절모멘트, CMC 근활성) · 같은 시행의 <b>표면 EMG 10채널</b>로 CMC 대조 ·
 오른발 보행주기 기준 (heel strike 0.248 s → 다음 heel strike 1.3925 s, 1.145 s) · 위상 구분: Perry &amp; Burnfield 8단계
</div>''',regex=True)
rep('<div class="phbar"><span>입각기 (stance) 66.2% · 지면반력 기준</span><span>유각기 (swing) 33.8%</span></div>','<div class="phbar"><span>입각기 (stance) 67.8% · 지면반력 기준</span><span>유각기 (swing) 32.2%</span></div>')
rep('이 피험자의 실제 toe-off는 66.2% 지점이라 pre-swing 끝과 4% 정도 차이가 있음.','이 피험자의 실제 toe-off는 67.8% 지점이라 pre-swing 끝(62%)과 6% 정도 차이가 있음.')
rep(r'<p class="sub">마커 데이터 역운동학 결과.*?</p>','<p class="sub">마커 데이터 역운동학(Scale 후 IK, 마커 RMS 오차 1.95 cm) 결과. 모두 오른쪽 다리, 굴곡/배측굴곡 양(+). Rajagopal 모델은 무릎 굴곡이 양(+)이라 부호 반전 없음. 호버로 값 확인.</p>',regex=True)
rep(r'<div class="note">역동역학 예제 결과 파일이.*?</div>','<div class="note">관절 모멘트(ID)와 근활성(CMC)은 RRA로 다듬은 구간 <b>0.45–1.80 s</b>에서 계산했다. 이 구간은 오른발 주기의 18%(ID)/21%(CMC)부터 시작하므로, 그 앞부분(초기 접지~하중 반응)은 <b>다음 주기(1.39 s 이후)의 같은 위상</b>을 가져와 이어 붙였다. 그래프의 점선이 이음새. 품질: 잔차 힘 RMS ≤ 4.4 N(최대 8 N), 잔차 모멘트 RMS ≤ 11.6 N·m(최대 25 N·m), CMC 예비 토크 ≤ 1.7 N·m, 운동학 추적 오차 ≤ 0.3° — OpenSim 권장 범위(잔차 힘 &lt; 10 N, 모멘트 &lt; 50 N·m) 안.</div>',regex=True)
rep('<h2>근활성 추정 (CMC) <span class="tag">시뮬레이션 · EMG 미검증</span></h2>','<h2>근활성 추정 (CMC) <span class="tag">시뮬레이션 · 같은 시행 EMG와 대조</span></h2>')
rep(r'<p class="sub">Computed Muscle Control이 추정한.*?</p>','<p class="sub">Computed Muscle Control이 추정한 활성도(0~1). 근육군은 모델 내 분할 근육(예: glmax1~3)을 평균. 이 값은 바로 아래 \'EMG 대조\' 절에서 같은 시행의 표면근전도와 타이밍을 비교했다 — 일치도가 높은 근육(가자미근·광근·내측 슬괵근)은 믿고 읽고, 낮은 근육(중둔근·대퇴직근)은 경향만. 3D 뷰어의 근육 색이 이 값이다.</p>',regex=True)
rep('<h2>위상별 해부학 표</h2>','''<h2>EMG 대조 (검증) <span class="tag">같은 피험자 · 같은 시행 · 오른쪽 10근육</span></h2>
<p class="sub">표면 EMG 포락선(측정)과 CMC 활성도(추정)를 보행주기 위에 겹쳤다. 두 신호는 단위가 달라 <b>각각 자기 최대값으로 정규화</b>해 타이밍·모양만 비교한다(진폭 비교 아님). r = 피어슨 상관, 지연 = 교차상관 최대 지연(+면 CMC가 EMG보다 늦음), on/off 일치 = 각 신호 최대의 20% 기준 켜짐/꺼짐이 같은 시간 비율. 비교 구간 0.48–1.78 s.</p>
<div class="tiles" id="emgTiles"></div>
<div class="grid3" id="emgCharts"></div>
<div class="tablewrap"><table id="emgTable"></table></div>
<div class="note" id="emgNote"></div>

<h2>위상별 해부학 표</h2>''')
rep(r'(<h2>임상 해석 메모</h2>\s*)<ul style="font-size:14px">.*?</ul>',r'''\1<ul style="font-size:14px">
 <li><b>Loading response</b>: 무릎이 16.6°(12%)까지 굴곡하며 무릎 신전 모멘트가 0.74 N·m/kg(21%)까지 오르고 지면반력 1봉은 1.10 BW(20%). EMG에서는 외측·내측광근이 이 구간에 가장 크게 켜지지만(시행 최대의 0.85), CMC는 vasti를 0.10까지만 쓴다 — 모델의 광근 합계 근력(약 1만 N)이면 그 정도로 충분하다고 계산하기 때문. 공동수축을 반영하지 못하는 CMC의 전형적 한계이니 vasti 활성도의 <i>크기</i>는 믿지 말고 <i>타이밍</i>(r 0.73/0.69)만 읽을 것.</li>
 <li><b>Terminal stance</b>: 발목 배측굴곡 16.3°(52%)에서 저측굴곡 모멘트가 주기 최대 1.70 N·m/kg(52%)에 도달, 지면반력 2봉 1.13 BW(51%). 가자미근 EMG 최대도 같은 지점(약 52%)이라 CMC 가자미근(최대 0.48, 57%)과 r 0.78로 가장 잘 맞는 근육.</li>
 <li><b>Pre-swing → initial swing</b>: 고관절 굴곡 모멘트 0.72 N·m/kg(54%)와 함께 iliopsoas CMC 최대 0.81(54%). 비복근은 CMC 최대가 64%(0.56)인데 EMG 최대는 46%쯤이라 150 ms 정도 늦다(발끝 떼기 직전 CMC가 비복근을 무릎 굴곡에 쓰는 경향). 무릎 굴곡 최대 72.1°는 75% 지점.</li>
 <li><b>Swing → terminal swing</b>: 전경골근 CMC 최대 0.99(74%). EMG 전경골근은 중간 유각(약 81%)과 하중 반응(약 9%) 두 봉우리로 CMC와 on/off 일치 95%. 내측 슬괵근은 말기 유각부터 켜져 접지 직후 최대(EMG r 0.58, 지연 −20 ms)로 하퇴 감속과 고관절 신전을 맡는다.</li>
 <li><b>모델·데이터 한계</b>: Rajagopal 2016 모델은 무릎 1자유도(굴곡에 연동된 병진·회전은 포함), 거골하·중족지 관절 포함, 하지 근육 40×2, 상지는 토크 구동. CMC는 부하 분배를 최적화로 정하므로 공동수축을 과소추정하고, EMG는 피험자 1명·표면 전극 10채널이라 crosstalk(특히 대퇴직근)에 노출. 중둔근은 EMG가 초기 입각(5~20%)에, CMC는 입각 중반~후반(20~55%)에 몰려 r 0.07 — 이 근육의 CMC 값은 쓰지 말 것 (Hicks 2015의 "검증 안 된 출력은 쓰지 않는다" 원칙).</li>
</ul>''',regex=True)
rep('simtk.org/projects/full_body</a></li>','simtk.org/projects/full_body</a> · 이 카드의 동작·반력·EMG 데이터는 저장소의 Pipelines/Rajagopal 폴더(예제 피험자 1명).</li>')
rep('(이 카드의 build.py 그대로 사용)','(이 카드의 build_rajagopal.py 그대로 사용)')
rep(r'(<li><b>문헌 3편</b>.*?</li>)',r'\1\n <li><b>EMG가 있으면</b>: 같은 시행의 표면 EMG를 포락선으로 만들어 CMC/SO 활성도와 타이밍을 대조하고(validate_emg_cmc.py), 일치하지 않는 근육은 카드에 "쓰지 말 것"으로 표시. 검증 없는 근활성은 경향으로만 둔다.</li>',regex=True)
rep('생성: build.py (OpenSim 결과 파일 파싱) → 이 페이지.','생성: OpenSim 4.6 파이프라인(run_pipeline.py) → build_rajagopal.py → 이 페이지.')
rep(r'<script id="data" type="application/json">.*?</script>','<script id="data" type="application/json">'+json.dumps(D,ensure_ascii=False,separators=(',',':'))+'</script>',regex=True)
# ---- JS edits
rep('function lineChart(el,{title,desc,series,unit,yLabel,ymin,ymax,pad}){','function lineChart(el,{title,desc,series,unit,yLabel,ymin,ymax,pad,mark,markLabel}){')
rep(' svg+=`<rect x="${x(0)}" y="${m.t}" width="${x(st)-x(0)}" height="${ih}" fill="var(--stance)"/>`;',' svg+=`<rect x="${x(0)}" y="${m.t}" width="${x(st)-x(0)}" height="${ih}" fill="var(--stance)"/>`;\n if(mark!=null)svg+=`<line x1="${x(mark)}" x2="${x(mark)}" y1="${m.t}" y2="${m.t+ih}" stroke="var(--text-2)" stroke-dasharray="3 3"/><text x="${x(mark)+3}" y="${m.t+ih-4}" font-size="9" fill="var(--text-2)">${markLabel||""}</text>`;')
rep("series:[{name:'hip',v:M.hip_flexion_moment}]});","series:[{name:'hip',v:M.hip_flexion_moment}],mark:D.simulation.id_stitch_pct,markLabel:'이음새'});")
rep("series:[{name:'knee',v:M.knee_extension_moment}]});","series:[{name:'knee',v:M.knee_extension_moment}],mark:D.simulation.id_stitch_pct,markLabel:'이음새'});")
rep("series:[{name:'ankle',v:M.ankle_dorsiflexion_moment}]});","series:[{name:'ankle',v:M.ankle_dorsiflexion_moment}],mark:D.simulation.id_stitch_pct,markLabel:'이음새'});")
rep("],ymin:0,ymax:1});","],ymin:0,ymax:1,mark:D.simulation.cmc_stitch_pct,markLabel:'이음새'});",count=5)
rep('// ---- phase table','''// ---- EMG vs CMC
if(D.emg){const E=D.emg,chs=Object.keys(E.channels);const norm=a=>{const mx=Math.max(...a.filter(v=>v!=null));return a.map(v=>v==null?null:+(v/mx).toFixed(3))};
 const rs=chs.map(c=>E.channels[c].r);const lags=chs.map(c=>E.channels[c].lag_ms).sort((a,b)=>a-b);
 const et=[['EMG 채널',chs.length,'근육'],['상관 r 평균',E.summary.r_mean.toFixed(2),''],['r ≥ 0.6 (양호)',rs.filter(r=>r>=0.6).length,'근육'],['r < 0.3 (불일치)',rs.filter(r=>r<0.3).length,'근육'],['on/off 일치 평균',Math.round(E.summary.onoff_mean*100),'%'],['지연 중앙값',lags[Math.floor(lags.length/2)],'ms']];
 document.getElementById('emgTiles').innerHTML=et.map(t=>`<div class="tile"><div class="l">${t[0]}</div><div class="v">${t[1]}<span class="u">${t[2]}</span></div></div>`).join('');
 const ec=document.getElementById('emgCharts');
 chs.forEach(c=>{const d=E.channels[c];lineChart(card(ec),{title:`${c} · ${d.kor}`,desc:`r ${d.r.toFixed(2)} · 지연 ${d.lag_ms>0?'+':''}${d.lag_ms} ms · CMC 최대 ${d.cmc_peak.toFixed(2)}`,unit:'각 신호 최대=1',series:[{name:'EMG',v:norm(d.cycle_emg)},{name:'CMC',v:norm(d.cycle_cmc)}],ymin:0,ymax:1,mark:D.simulation.cmc_stitch_pct,markLabel:'이음새'})});
 const verdict=r=>r>=0.6?'<b>양호</b>':r>=0.3?'부분 일치':'<span style="color:var(--s3)">불일치</span>';
 let h='<tr><th>EMG</th><th>근육</th><th>모델 근육(평균)</th><th class="num">r</th><th class="num">지연 (ms)</th><th class="num">on/off 일치</th><th class="num">CMC 최대</th><th class="num">EMG 최대 (시행 대비)</th><th>판정</th></tr>';
 chs.slice().sort((a,b)=>E.channels[b].r-E.channels[a].r).forEach(c=>{const d=E.channels[c];h+=`<tr><td><b>${c}</b></td><td>${d.kor}</td><td class="muted">${d.muscles.map(m=>m.replace(/_r$/,'')).join(', ')}</td><td class="num">${d.r.toFixed(2)}</td><td class="num">${d.lag_ms>0?'+':''}${d.lag_ms}</td><td class="num">${Math.round(d.onoff_agree*100)}%</td><td class="num">${d.cmc_peak.toFixed(2)}</td><td class="num">${d.emg_peak_in_window.toFixed(2)}</td><td>${verdict(d.r)}</td></tr>`});
 document.getElementById('emgTable').innerHTML=h;
 const good=chs.filter(c=>E.channels[c].r>=0.6),part=chs.filter(c=>E.channels[c].r>=0.3&&E.channels[c].r<0.6),poor=chs.filter(c=>E.channels[c].r<0.3);const kn=c=>`${E.channels[c].kor}(${E.channels[c].r.toFixed(2)})`;
 document.getElementById('emgNote').innerHTML=`<b>읽는 법</b> · 타이밍이 잘 맞는 근육: ${good.map(kn).join(', ')}. 부분적으로 맞는 근육: ${part.map(kn).join(', ')}. 맞지 않는 근육: ${poor.map(kn).join(', ')}. 이 표는 시뮬레이션이 옳다는 증명이 아니라 <b>어느 근육의 CMC 값을 믿어도 되는지</b> 알려주는 신뢰도 표다. EMG 처리: ${E.processing}. EMG는 시행 최대값 기준이라 진폭은 CMC 활성도와 직접 비교하지 않는다. 3D 뷰어의 근육 색은 기본이 이 CMC 값이고, '활성도: EMG' 모드에서는 측정값 자체(오른쪽 10근육, 왼쪽은 반주기 이동)를 보여준다.`;}
// ---- phase table''')
open(p,'w').write(s); print('written',len(s))
