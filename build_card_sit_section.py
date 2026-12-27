# -*- coding: utf-8 -*-
# Card 06: stand-to-sit — Gait120 S013, StandToSit trial 04 (same subject and chair as card 05). Executed from build_cards.py after build_card_sts_section.py
# (shares its namespace: css, JS, trunk_section, TRUNK_NOTE, REF_TRUNK, WALK_CARD, ..., STS_CARD, KOQ, mxq, mnq, rrq, kl, HOME, json, re).
SIT_CARD='https://kkh4325.github.io/motion-anatomy-archive/sit/index.html'; SIT_VIEWER='https://kkh4325.github.io/motion-anatomy-archive/sit/viewer/index.html'
D6=json.load(open(HOME/'card_data_sit.json')); S6=D6['simulation']; C6=D6['source']['cycle']; T6=D6['sit']; E6=D6['emg']; V6=E6['mvc']; O6=D6.get('trunk_so'); U6=T6['subject']; H6=T6['stool']; R6=T6['seat_reconstruction']; K6=T6['kinematics']; F6=R6['foot_split']; X6=R6['selfcheck_before_seat_contact']
KM6=json.load(open(HOME/'viewer_sit/motion.json'))['meta']['km']; sc=round(T6['seat_contact_pct']); P6=R6['thigh_split']
GK6={'shock':'대퇴사두근 · 대둔근 · 햄스트링 · 전경골근 (의자에 닿기)','kneeext':'대퇴사두근 (무릎 버티기, 원심성)','hipext':'대둔근 · 햄스트링 (엉덩이 버티기, 원심성)','pf':'비복근 · 가자미근','trunk':'척추기립근 · 다열근 · 복근 (움직임 측정 · 활성은 모델 추정 SO)'}
km_rows6=''.join(f'<tr><td><b>{k["ko"]}</b></td><td class="num">{k["pct"]}%</td><td>{GK6.get(k["group"],k["group"])}</td><td>{k["desc"]}</td><td><a href="{SIT_VIEWER}#simple-km{k["id"]}{"-srcso" if k["group"]=="trunk" else ""}">열기</a></td></tr>\n' for k in KM6)
mx6=lambda a,hi=101: max((x,i) for i,x in enumerate(a) if x is not None and i<=hi)
mn6=lambda a,hi=101: min((x,i) for i,x in enumerate(a) if x is not None and i<=hi)
a6=D6['angles']; m6=D6['moments_Nm_per_kg']; t6=D6['trunk_moments_Nm_per_kg']; g6=D6['grf_BW']; c6=E6['channels']; ph6={p['abbr']:p for p in D6['phases']}; pk6={k:mxq(v) for k,v in D6['activation'].items()}
ke6,kei6=mx6(m6['knee_extension_moment'],sc); he6,hei6=mn6(m6['hip_flexion_moment'],sc); pf6,pfi6=mn6(m6['ankle_dorsiflexion_moment'],sc); df6,dfi6=mx6(m6['ankle_dorsiflexion_moment'],sc); ff6,ffi6=mxq(g6['feet_vertical'])
kel6,_=mx6(m6['knee_extension_moment_l'],sc); hel6,_=mn6(m6['hip_flexion_moment_l'],sc)
hf6,hfi6=mxq(a6['hip_flexion']); kf6,kfi6=mxq(a6['knee_flexion']); ad6,adi6=mxq(a6['ankle_dorsiflexion']); lx6,lxi6=mnq(a6['lumbar_extension']); lm6,lmi6=mx6(t6['lumbar_extension_moment'],sc)
RR6=S6['rra_residuals']; CR6=S6['cmc_residuals']; RV6=S6['cmc_reserve_max_Nm']; rvk6=max(RV6,key=lambda k:RV6[k])
flat6=[c for c in c6 if c6[c]['cmc_peak']<0.05]; good6=[c for c in c6 if c6[c]['r']>=0.5 and c not in flat6]; mid6=[c for c in c6 if 0.2<=c6[c]['r']<0.5 and c not in flat6]; poor6=[c for c in c6 if c6[c]['r']<0.2 and c not in flat6]; quiet6=[c for c in V6 if V6[c]['peak_mvc_pct']<7]
rfs6=[x for x in D6['activation']['rect_fem'][sc+6:] if x is not None]; rfe6=max(x for x in V6['RF']['cycle_mvc_pct'][sc+12:] if x is not None)
fs6=S6['pipeline'].split('근력 ')[1].split('배')[0]
# same subject, sit-to-stand card (Q, QMV, so ... from build_card_sts_section.py)
cmp6=lambda c: f"<tr><td><b>{KOQ[c]}</b></td><td class=\"num\">{QMV[c]['peak_mvc_pct']:.0f} % ({QMV[c]['peak_pct']}%)</td><td class=\"num\">{V6[c]['peak_mvc_pct']:.0f} % ({V6[c]['peak_pct']}%)</td></tr>"
mv6=lambda c: f"{KOQ[c]} {V6[c]['peak_mvc_pct']:.0f}%MVC({V6[c]['peak_pct']}%)"
import numpy as np
RSJ=json.load(open(HOME/'sit/rise_vs_sit_mvc.json')); RS6={d:{c:(float(np.mean(v)),float(np.std(v,ddof=1))) for c,v in RSJ[d].items()} for d in ('rise','sit')}
_ms=lambda x: f'{x[0]:.0f} ± {x[1]:.0f}'
rows_rs=''.join(f'<tr><td><b>{KOQ[c]}</b></td><td class="num">{_ms(RS6["rise"][c])}</td><td class="num">{_ms(RS6["sit"][c])}</td></tr>\n' for c in KOQ if c in RS6['rise'])
CMPTXT=f"<b>대퇴직근은 앉을 때 더 컸고</b>({RS6['rise']['RF'][0]:.0f} → {RS6['sit']['RF'][0]:.0f}), <b>대퇴이두근은 앉을 때 훨씬 작았다</b>({RS6['rise']['BF'][0]:.0f} → {RS6['sit']['BF'][0]:.0f}); 두 근육은 5회 값이 서로 겹치지 않는다. 외측광근과 내측광근의 최대값은 두 동작에서 비슷했다."
assert max(RSJ['rise']['RF'])<min(RSJ['sit']['RF']) and max(RSJ['sit']['BF'])<min(RSJ['rise']['BF'])
_ch=lambda c: D6['emg']['channels'][c]; rfd=max((x,i) for i,x in enumerate(D6['activation']['rect_fem'][:sc-14]) if x is not None); rfde=V6['RF']['cycle_mvc_pct'][rfd[1]]; _so6={x['name']:x['so_peak'] for x in O6['leg_so_vs_cmc']}
assert max(rfs6)>=0.3 and rfd[0]>=0.3 and _ch('BF')['cmc_peak']>=0.5 and V6['BF']['peak_mvc_pct']<7   # the wording below states these mismatches as facts
RFNOTE=(f"<li><b>대퇴직근과 대퇴이두근의 CMC 크기는 믿지 말 것</b>: 계산은 내려가는 동안 두 근육을 함께 크게 켠다(대퇴직근 {rfd[1]}%에서 {rfd[0]:.2f}, 대퇴이두근 최대 {_ch('BF')['cmc_peak']:.2f}). 그런데 측정 EMG는 바로 그때 대퇴직근이 {rfde:.0f} %MVC였고, 대퇴이두근은 가장 클 때도 {V6['BF']['peak_mvc_pct']:.0f} %MVC였다. 대퇴이두근은 켜지는 모양만 맞고(r {_ch('BF')['r']:.2f}) 크기는 맞지 않는다. 같은 힘과 움직임을 근육의 수동 장력 없이 푼 다른 계산(SO)에서는 대퇴직근이 최대 {_so6['recfem_r']:.2f}이고 앉은 뒤에는 거의 꺼져 측정과 더 가깝다. 그래서 깊게 굽힌 자세에서 모델의 수동 장력이 큰 것과 CMC가 두 근육을 함께 켜는 풀이가 원인으로 보인다. SO에서도 대퇴이두근은 {_so6['bflh_r']:.2f}로 측정보다 크다. 실제로는 대둔근이나 내전근이 더 맡았을 수 있으나 이 근육들은 EMG가 없어 확인할 수 없다. 의자에 닿은 뒤에도 대퇴직근 CMC가 {max(rfs6):.2f}까지 오르지만 측정은 끝까지 {rfe6:.0f} %MVC 이하였다. EMG에 맞춰 조정하지 않았다. 뷰어에서 이 두 근육은 활성도를 EMG로 바꿔서 볼 것.</li>\n <li><b>고관절 회전은 근육이 다 만들지 못했다</b>: 엉덩이를 깊게 굽힌 자세에서 보조 토크(예비 토크)가 최대 {RV6[rvk6]:.0f} N·m까지 쓰였다(일어서기 카드도 {max(QS['cmc_reserve_max_Nm'].values()):.0f} N·m). 무릎과 발목은 보조 토크 없이 풀렸지만, 고관절을 벌리고 돌리는 근육의 CMC 값은 쓰지 말 것.</li>")
if O6:
    G6=O6['groups']; e6=G6['erector_lt']; i6=G6['erector_il']; u6=G6['multifidus']; ab6=max((G6[g][s]['peak'],g,s,G6[g][s]['peak_pct']) for g in ('rect_abd','int_obl','ext_obl','trans_abd') for s in 'rl'); LR6=O6['lumbar_reserve_Nm']; lr6=max(LR6[k]['max'] for k in ('lumbar_ext','lumbar_bend','lumbar_rot'))
    HJ=json.load(open(HOME/'sit/ref/hase2004_fig1A.json')); _ht=np.array(HJ['time_s_from_cue']); _he=np.array(HJ['channels']['ES']); _ev=HJ['events_read_off_s']
    # align the read-off curve (one subject) with this trial: phase 0 = hip flexion onset (3 deg above the start), phase 1 = seat contact
    _hf=np.array([np.nan if x is None else x for x in a6['hip_flexion']],float); _on=int(np.argmax(_hf>np.nanmin(_hf[:20])+3)); _so=np.array([np.nan if any(G6[g][s]['cycle'][i] is None for g in ('erector_lt','erector_il') for s in 'rl') else sum(G6[g][s]['cycle'][i]*G6[g][s]['sum_fmax'] for g in ('erector_lt','erector_il') for s in 'rl')/sum(G6[g][s]['sum_fmax'] for g in ('erector_lt','erector_il') for s in 'rl') for i in range(101)])
    _hp=(_ht-_ev['hip_flexion_onset'])/(_ev['hip_flexion_max_about_seat_contact']-_ev['hip_flexion_onset']); _op=(np.arange(101)-_on)/(sc-_on); _ok=(_op>=0)&(_op<=_hp.max())&np.isfinite(_so); _hi=np.interp(_op[_ok],_hp,_he); _hr=float(np.corrcoef(_so[_ok],_hi)[0,1]); _sp6=int(np.nanargmax(_so))
    HTXT=(f"대신 Hase 2004의 그림에서 읽은 <b>다른 한 사람</b>의 척추기립근 표면 EMG와 모양만 견주었다. 고관절이 굽기 시작한 때와 의자에 닿은 때를 맞춰 겹치면 r = {_hr:.2f}이다. 두 곡선 모두 내려가는 동안 켜지고 앉은 뒤 줄어드는지를 보는 수준의 비교이며, 그 사람은 팔짱을 끼고 더 낮은 40 cm 의자에 앉았으므로 검증으로 볼 수 없다. 추정값의 최대는 {_sp6}%에 있다.")
    TRUNK_NOTE['sit']=(f"<b>읽는 법</b> · 몸통·팔 마커가 있어 요추 각도는 측정값이다(골반 기준 몸통 굽힘 최대 {-lx6:.0f}°, {lxi6}%). 의자에 닿기 전 요추 신전 모멘트는 최대 {lm6:.2f} N·m/kg({lmi6}%)이고, 정적 최적화가 추정한 활성도는 최장근 R {e6['r']['peak']:.2f}({e6['r']['peak_pct']}%) / L {e6['l']['peak']:.2f}({e6['l']['peak_pct']}%), 장늑근 R {i6['r']['peak']:.2f} / L {i6['l']['peak']:.2f}, 다열근 R {u6['r']['peak']:.2f} / L {u6['l']['peak']:.2f}, 가장 큰 복근은 { {'rect_abd':'복직근','int_obl':'내복사근','ext_obl':'외복사근','trans_abd':'복횡근'}[ab6[1]]} {ab6[2].upper()} {ab6[0]:.2f}({ab6[3]}%)다. SO가 남긴 요추 예비 토크는 최대 {lr6:.1f} N·m. "
      "<b>이 자료에는 체간 EMG가 없어 같은 시행으로는 검증하지 못했다.</b> "+HTXT+" <b>한계</b> · 단일 요추 관절, 중립 자세 근육 경로(깊게 숙인 자세에서 오차가 커짐), 공동수축 과소추정, 광배근 제외.")
TR6=trunk_section('sit') if O6 else ''
if O6:
    _md=lambda L: sorted(x['r'] for x in L)[len(L)//2]   # same convention as the tile
    _L=[x for x in O6['leg_so_vs_cmc'] if x['r'] is not None]; _B=[x for x in _L if max(x['so_peak'],x['cmc_peak'])>=0.1]; _a='같은 SO로 계산한 다리 근육과 CMC의 상관(아래 타일)은 두 방법이 대체로 같은 그림을 그린다는 뜻이지 EMG 검증이 아니다.'
    assert TR6.count(_a)==1; TR6=TR6.replace(_a,f"같은 SO로 계산한 다리 근육과 CMC의 상관(아래 타일)은 전체 중앙값이 {_md(_L):.2f}로 낮다. 두 계산에서 모두 거의 꺼진 근육이 많기 때문이고, 어느 한쪽이라도 활성도 0.1을 넘은 {len(_B)}개만 보면 {_md(_B):.2f}이다. 이 상관은 EMG 검증이 아니다.")
    n6=lambda g: sum(G6[g][s]['n_fascicles'] for s in 'rl'); N6=sum(n6(g) for _,g in G5)
    assert TR6.count(a5)==1; TR6=TR6.replace(a5,f"다발 {N6}개("+' · '.join(f'{k} {n6(g)}' for k,g in G5)+(f"; 다른 카드의 166개 중 깊게 숙인 자세에서 지나치게 늘어나 힘을 낼 수 없는 {166-N6}개는 뺌)" if N6<166 else ")"))
SIT_HTML=f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>의자에 앉기 카드 · Motion EMG Archive</title>
<meta name="claude:search" content="의자에 앉기(stand-to-sit)를 OpenSim Rajagopal 2016 모델과 Gait120 공개 데이터셋(Boo 2025 Sci Data, figshare, CC BY 4.0; 피험자 S013)으로 정리한 동작 해부학 카드 06. 몸통 숙이기·천천히 내려가기·의자에 체중 싣기·몸통 세우기, 관절각·모멘트·지면반력·의자 반력 재구성, CMC 근활성과 표면 EMG 12채널 대조, %MVC, 일어서기와 비교, 체간 정적 최적화, 3D 뷰어 링크. stand-to-sit card, sitting down, eccentric quadriceps, OpenSim, EMG validation.">
{css}
</head>
<body>
<div class="wrap">
<header>
 <div>
  <div class="kicker">Motion EMG Archive · Card 06</div>
  <h1>의자에 앉기 (Stand-to-sit)</h1>
  <p class="sub">공개 데이터셋(Gait120, Sci Data 2025, CC BY 4.0) + OpenSim 공개 모델로 만든 동작 해부학 카드 · 서 있다가 높이 {H6['height_m']*100:.0f} cm 의자에 앉는 <b>한 번의 동작</b>(서 있음 0 % → 앉음 100 %) · <a href="{STS_CARD}">일어서기 카드</a>와 <b>같은 사람·같은 의자·같은 모델</b> · 머리·몸통·팔까지 측정 · 다리 근활성은 같은 시행의 EMG {E6['summary']['n']}채널과 대조 · <b>의자가 받치는 힘은 재구성</b></p>
 </div>
 <div style="display:flex;gap:8px;flex-wrap:wrap"><a class="btn" href="{SIT_VIEWER}" style="text-decoration:none">3D 뷰어 열기</a><a class="btn" href="{STS_CARD}" style="text-decoration:none">일어서기 카드</a><a class="btn" href="{WALK_CARD}" style="text-decoration:none">보행 카드</a><a class="btn" href="{RUN_CARD}" style="text-decoration:none">달리기 카드</a><a class="btn" href="{STAIRSUP2_CARD}" style="text-decoration:none">계단 오르기 II 카드</a><a class="btn" href="{STAIRS2_CARD}" style="text-decoration:none">계단 내려가기 II 카드</a><button class="btn" id="themeBtn">다크/라이트</button><button class="btn" id="copyBtn">JSON 복사</button></div>
</header>

<div class="src">
 <b>재료</b> · 3D 애니메이션: <a href="{SIT_VIEWER}">앉기 3D 뷰어</a> · 해부학 파라미터: <b>Rajagopal 2016 full-body model</b> ·
 동작 데이터: <b>Gait120</b>(Boo 등 2025, Sci Data; figshare, CC BY 4.0) 피험자 <b>{U6['id']}</b>(남, {U6['age']}세, 키 {U6['height_m']*100:.0f} cm, 체중 {U6['mass_kg']:.1f} kg; 일어서기 카드와 같은 사람)의 앉기 4번째 시행 · 등받이 없는 의자 높이 {H6['height_m']*100:.0f} cm, 맨발, 스스로 정한 속도 · 마커 39개 100 Hz(머리·몸통·팔 포함) · 반력판 1개 2000 Hz(두 발 함께) · 표면 EMG 오른쪽 12채널 2000 Hz와 근육별 최대 수의 수축(MVC). 크기를 맞춘 모델은 일어서기 카드의 것을 그대로 썼고, OpenSim 4.6으로 IK(마커 RMS {S6['ik_marker_rms_cm']} cm, 머리 마커 제외) → 의자 반력 재구성 → RRA ×3 → 근력 {fs6}배 보정 → 근육 값 개정(Lai 2017) → CMC → ID 직접 계산 ·
 동작 시간 <b>{C6['duration_s']:.2f} s</b>, 엉덩이가 의자에 닿는 때 <b>{T6['seat_contact_s']:.2f} s = {T6['seat_contact_pct']:.0f} %</b> · 위상 구분: 이 카드에서 정한 4단계
</div>

<h2>이 데이터의 특이사항 <span class="tag">읽기 전에</span></h2>
<ul style="font-size:14px">
 <li><b>주기가 아니라 한 번의 동작</b>: 0 %는 데이터 제공자가 잘라 둔 시작(서 있음), 100 %는 끝(앉음)이다. 끝과 시작이 이어지지 않으므로 뷰어도 끝에서 잠깐 멈춘 뒤 처음으로 돌아간다.</li>
 <li><b>시작 신호는 일부 잘렸다</b>: Hase 2004는 앉기가 비복근이 짧게 켜지고 척추기립근이 잠깐 꺼지는 준비로 시작한다고 했다. 이 시행에서도 내측 비복근과 가자미근 안쪽 채널이 짧게 켜지는데, 그 최대가 잘라 낸 구간의 시작과 겹친다({V6['GASMED']['peak_pct']}%, 내측 비복근 {V6['GASMED']['peak_mvc_pct']:.0f} %MVC). 그래서 카드에는 준비 신호의 뒷부분만 보인다.</li>
 <li><b>의자 반력은 측정값이 아니다</b>: 의자에 반력판이 없어서, 두 발의 측정 반력과 몸의 움직임만으로는 설명되지 않는 힘을 의자 반력으로 계산했다(끝날 때 의자 {R6['seat_Fy_end_BW']:.2f} BW, 두 발 {R6['foot_Fy_end_BW']:.2f} BW). 의자에 닿기 전에는 이 힘이 0이어야 하므로 그 구간에서 남는 힘으로 방법을 스스로 검사했다: 힘 RMS {max(X6['force_rms_pctBW']):.1f} % BW, 모멘트 RMS 최대 {max(X6['moment_rms_Nm']):.0f} N·m(앞뒤로 숙이는 축). 계산한 의자의 가운데 위치는 일어서기 시행에서 따로 구한 위치와 {abs(H6['center_x']-QST['center_x'])*1000:.0f} mm 차이였다. <b>의자에 닿은 뒤의 고관절·허리 모멘트는 이 재구성에 크게 좌우되므로 쓰지 말 것.</b> 의자 힘은 압력중심 위치에 따라 골반과 두 허벅지에 나눠 실었다(허벅지 몫 {P6['thigh_share_end_min_median_max'][1]*100:.0f}~{P6['thigh_share_end_min_median_max'][3]*100:.0f} %, 접촉 위치는 가정).</li>
 <li><b>좌우 발 분배는 가정</b>: 두 발이 반력판 하나에 있어서, 합력의 압력중심이 두 발 사이 어디에 있는지로 나눴다. 오른발 몫은 의자에 닿기 전 {F6['right_share_range_before_seat_contact'][0]*100:.0f}~{F6['right_share_range_before_seat_contact'][1]*100:.0f} %였다. 좌우 차이를 근거로 비대칭을 해석하지 말 것.</li>
 <li><b>근육 값은 일어서기 카드와 같은 개정판</b>: 깊은 굽힘에서 수동 장력이 지나치게 커지는 문제 때문에 두 카드만 Lai 2017 개정값을 쓴다. <b>일어서기와 앉기의 CMC는 서로 견줄 수 있지만, 걷기·달리기·계단 카드와는 비교하지 말 것.</b></li>
 {RFNOTE}
 <li><b>손</b>: 내려가는 동안 두 손이 허벅지 위로 옮겨 간다. 손으로 짚은 힘은 재지 않았으므로 0으로 두었다. 실제로 짚었다면 고관절과 허리의 모멘트는 이 카드 값보다 작다(무릎과 발목은 바닥 반력으로 정해지므로 바뀌지 않는다).</li>
 <li><b>%MVC</b>: 근육별 최대 수의 수축 자료가 있어 크기를 읽을 수 있다. 다만 {kl(quiet6)}은 최대가 7 %MVC도 되지 않아 거의 쉬는 상태이고, 이런 채널의 상관 r은 잡음의 영향을 크게 받는다. 대둔근·중둔근·몸통 EMG는 이 자료에 없다.</li>
 <li><b>건강한 젊은 남성 1명의 한 번</b>이다. 규준치가 아니며 노인·환자와 비교하는 기준값으로 쓰지 말 것.</li>
</ul>

<h2>동작 요약</h2>
<div class="tiles" id="tiles"></div>
<div class="phbar"><span>의자에 닿기 전 {sc}%</span><span>의자에 닿음 ~ 앉은 자세 {100-sc}%</span></div>
<div class="phases" id="phases"></div>
<p class="muted" style="font-size:12px">{D6['phase_note']}. 골반이 가장 빠르게 내려가는 속도 {-K6['pelvis_vy_min_m_s']:.2f} m/s({K6['pelvis_vy_min_pct']}%), 의자에 닿는 순간 {-K6['pelvis_vy_at_contact_m_s']:.2f} m/s, 몸통 최대 숙임 {K6['trunk_lean_max_deg']:.0f}°({K6['trunk_lean_max_pct']}%, 수직 기준).</p>

<h2>핵심 순간과 근육군 <span class="tag">환자 설명용 · 3D 뷰어 연동</span></h2>
<p class="sub">뷰어의 <b>환자 설명 모드</b>(쉬운 말·큰 글씨·0.25배속)에서 핵심 순간 버튼을 누르면 그 순간에서 멈추고 해당 근육군만 색이 남습니다. 아래 링크는 그 장면으로 바로 열립니다.</p>
<div class="tablewrap"><table>
<tr><th>순간</th><th class="num">동작</th><th>강조 근육군</th><th>환자용 설명</th><th>뷰어</th></tr>
{km_rows6}</table></div>
<div class="note"><b>장면 코드 읽는 법</b> · 뷰어 주소 끝의 # 뒤가 장면 코드다. <code>simple</code> 환자 설명 모드 · <code>km</code>+순간({'/'.join(k['id'] for k in KM6)}) · <code>p{sc}</code> 동작 {sc}%에서 멈춤 · <code>g</code>+근육군(hipext/hipflex/hipabd/hipadd/kneeext/kneeflex/pf/df/shock/trunk/arm/foot) · <code>v</code>+시점(side/front/back/iso) · <code>s25</code> 0.25배속 · <code>play</code>/<code>pause</code> · <code>srcemg</code> EMG 측정값 · <code>srcso</code> 다리+체간 정적 최적화. 붙임표(-)로 이어 쓴다. 예: <a href="{SIT_VIEWER}#simple-kmknee-vside-s25-pause">#simple-kmknee-vside-s25-pause</a>. 뷰어의 주황 화살표는 의자가 받치는 힘(재구성)이다.</div>

<h2>일어서기와 앉기 비교 <span class="tag">같은 사람 · 같은 의자 · 같은 모델</span></h2>
<p class="sub">두 카드의 시행을 나란히 놓았다. 관절 모멘트는 엉덩이가 의자에서 떨어져 있는 동안의 최대값이고 한 다리 기준이다.</p>
<div class="tablewrap"><table>
<tr><th>항목</th><th class="num">일어서기 (Card 05)</th><th class="num">앉기 (Card 06)</th></tr>
<tr><td>동작 시간</td><td class="num">{QC['duration_s']:.2f} s</td><td class="num">{C6['duration_s']:.2f} s</td></tr>
<tr><td>몸통 최대 숙임 (수직 기준)</td><td class="num">{QK['trunk_lean_max_deg']:.0f}°</td><td class="num">{K6['trunk_lean_max_deg']:.0f}°</td></tr>
<tr><td>골반 수직 속도 최대</td><td class="num">위로 {QK['pelvis_vy_max_m_s']:.2f} m/s</td><td class="num">아래로 {-K6['pelvis_vy_min_m_s']:.2f} m/s</td></tr>
<tr><td>두 발 수직 반력 최대</td><td class="num">{ffq:.2f} BW</td><td class="num">{ff6:.2f} BW</td></tr>
<tr><td>무릎 신전 모멘트 최대</td><td class="num">{kemq:.2f} N·m/kg</td><td class="num">{ke6:.2f} N·m/kg</td></tr>
<tr><td>고관절 신전 모멘트 최대</td><td class="num">{-hemq:.2f} N·m/kg</td><td class="num">{-he6:.2f} N·m/kg</td></tr>
</table></div>
<h3>측정 EMG 크기: 각 5회 시행의 평균 ± 표준편차 (%MVC)</h3>
<p class="sub">카드에 쓴 시행 하나가 아니라 같은 사람의 일어서기 5회와 앉기 5회를 모두 처리해 최대값을 비교했다. {CMPTXT}</p>
<div class="tablewrap"><table>
<tr><th>근육 (오른쪽)</th><th class="num">일어서기 최대</th><th class="num">앉기 최대</th></tr>
{rows_rs}</table></div>
<div class="note"><b>다른 연구와 견주면</b> · Ullah 2026의 건강한 대조군(평균 59세, 15명)에서는 외측광근이 일어설 때 최대 수축의 약 37 %, 앉을 때 약 28 %였고, 대둔근은 14 %와 11 %였다. 이 사람의 외측광근은 앉을 때 조금 작아 방향은 같지만, 시행 사이의 편차와 비슷한 크기의 차이다. 그러나 <b>대퇴이두근은 반대</b>다: 그 연구에서는 앉을 때 더 컸고(19 % → 26 %), 이 사람은 앉을 때 훨씬 작았다({RS6['rise']['BF'][0]:.0f} % → {RS6['sit']['BF'][0]:.0f} %). 나이, 의자, 정규화 방법이 모두 달라 이유는 이 자료로 알 수 없다. 햄스트링에 대해서는 이 카드 하나로 일반화하지 말 것.</div>

<h2>관절 운동학 (IK)</h2>
<p class="sub">선 자세에서 고관절 {a6['hip_flexion'][0]:.0f}°·무릎 {a6['knee_flexion'][0]:.0f}°로 시작한다. 고관절이 무릎보다 더 빨리, 더 깊게 굽혀져 {hf6:.0f}°({hfi6}%)에서 최대가 되고, 발목은 {ad6:.0f}° 배측굴곡({adi6}%)까지 굽혀졌다가 앉으면서 되돌아온다. 끝에서 무릎 {a6['knee_flexion'][-1]:.0f}°, 고관절 {a6['hip_flexion'][-1]:.0f}°, 발목 {a6['ankle_dorsiflexion'][-1]:.0f}°. 데이터 제공자가 계산해 둔 관절각과 견주면 고관절·무릎·발목 r은 모두 0.99 이상이었다(좌표 정의가 달라 절대값은 몇 도씩 다름). 굴곡/배측굴곡 양(+). 호버로 값 확인.</p>
<div class="grid3" id="angleCharts"></div>

<h2>지면반력과 관절 모멘트 (ID)</h2>
<p class="sub">반력은 체중(BW), 모멘트는 체질량(N·m/kg, <b>한 다리</b>)으로 정규화. 모멘트는 내부(근육) 모멘트이며 굴곡/배측굴곡 양(+). 두 발 합친 수직 반력은 의자에 닿기 직전 {ffi6}%에 {ff6:.2f} BW로 최대. 의자에 닿기 전 오른다리 최대값은 무릎 신전 <b>{ke6:.2f} N·m/kg({kei6}%)</b>, 고관절 신전 <b>{-he6:.2f}({hei6}%)</b>; 왼다리는 무릎 신전 {kel6:.2f}, 고관절 신전 {-hel6:.2f}(좌우 분배 가정에 따름). 의자에 닿은 뒤({sc}% 이후)의 고관절 모멘트는 의자 반력 재구성에 좌우된다.</p>
<div class="note">계산 구간 <b>{S6['cmc_window_s'][0]:.3f}–{S6['cmc_window_s'][1]:.3f} s</b>(그 밖의 처음과 끝은 가까운 값을 이어 표시). 품질: RRA 잔차 힘 RMS ≤ {rrq(RR6,FQ)} N, 잔차 모멘트 RMS ≤ {rrq(RR6,MQ)} N·m; CMC 잔차 힘 RMS ≤ {rrq(CR6,FQ)} N(최대 {rrq(CR6,FQ,'max')}), 잔차 모멘트 RMS ≤ {rrq(CR6,MQ)} N·m(최대 {rrq(CR6,MQ,'max')}), 예비 토크 최대 {RV6[rvk6]} N·m({rvk6.replace('_reserve','')}), 운동학 추적 RMS ≤ {S6['cmc_tracking_max_rms_deg']}°.</div>
<div class="grid2" id="forceCharts"></div>

<h2>근활성 추정 (CMC) <span class="tag">시뮬레이션 · 같은 시행 EMG와 대조</span></h2>
<p class="sub">Computed Muscle Control이 추정한 활성도(0~1). 광근 최대 {pk6['vasti'][0]:.2f}({pk6['vasti'][1]}%), 대퇴직근 {pk6['rect_fem'][0]:.2f}({pk6['rect_fem'][1]}%), 대둔근 {pk6['glut_max'][0]:.2f}({pk6['glut_max'][1]}%, EMG 없음), 전경골근 {pk6['tib_ant'][0]:.2f}({pk6['tib_ant'][1]}%), 비복근 {pk6['gastroc'][0]:.2f}({pk6['gastroc'][1]}%), 가자미근 {pk6['soleus'][0]:.2f}({pk6['soleus'][1]}%). 측정 EMG 최대 시점은 내측광근 {V6['VM']['peak_pct']}%, 외측광근 {V6['VL']['peak_pct']}%, 대퇴직근 {V6['RF']['peak_pct']}%, 전경골근 {V6['TA']['peak_pct']}%. 의자에 닿은 뒤의 고관절 근육 활성은 위 특이사항에 적은 이유로 쓰지 말 것.</p>
<div class="grid3" id="actCharts"></div>

<h2>EMG 대조 (검증) <span class="tag">같은 피험자 · 같은 시행 · 오른쪽 12채널</span></h2>
<p class="sub">표면 EMG 포락선(측정)과 CMC 활성도(추정)를 겹쳤다. 두 신호는 <b>각각 자기 최대값으로 정규화</b>해 타이밍·모양만 비교한다. r = 피어슨 상관, 지연 = 교차상관 최대 지연(+면 CMC가 늦음), on/off 일치 = 각 신호 최대의 20 % 기준. r ≥ 0.5: {kl(good6)}. 0.2 ≤ r &lt; 0.5: {kl(mid6)}. r &lt; 0.2: {kl(poor6)}. 판단 불가: {kl(flat6)}(CMC가 0.05 미만으로 거의 일정해 r에 뜻이 없음). 대퇴이두근은 모양만 맞고 크기는 맞지 않는다(위 특이사항). 짧은 동작 한 번이라 r은 한두 개의 봉우리가 겹치는지로 정해진다.</p>
<div class="tiles" id="emgTiles"></div>
<div class="grid3" id="emgCharts"></div>
<div class="tablewrap"><table id="emgTable"></table></div>
<div class="note" id="emgNote"></div>
<h3>최대 수의 수축 대비 크기 (%MVC)</h3>
<p class="sub">같은 날 잰 근육별 최대 수의 수축(MVC)으로 나눈 값. {mv6('VM')}, {mv6('VL')}, {mv6('TA')}, {mv6('RF')} 순으로 크다. 원심성 수축은 같은 힘을 낼 때 EMG가 구심성보다 작게 나오는 경향이 있으므로, %MVC가 비슷하다고 근육이 낸 힘도 비슷하다고 읽지 말 것. 전극 위치와 관절 각도의 영향도 있다.</p>
<div class="tablewrap"><table id="mvcTable"></table></div>

{TR6}<h2>위상별 해부학 표</h2>
<p class="sub">각 위상 중간 지점의 관절각(IK)과 CMC 상위 3개 근육군, 문헌 요약을 나란히 둠. 문헌은 다른 사람(건강한 남성 12명)이 더 낮은 40 cm 의자에 팔짱을 끼고 앉은 결과라 순서와 역할만 비교한다.</p>
<div class="tablewrap"><table id="phaseTable"></table></div>

<h2>근육 파라미터 (Rajagopal 2016) <span class="tag">모델 XML에서 자동 추출</span></h2>
<p class="sub">Hill형 근육 모델의 핵심 4개 파라미터와 기시·정지 분절(2016 일반 모델 값; 이 카드의 계산에는 Scale·근력 보정과 Lai 2017 개정값을 더 적용함). 열 머리글 클릭으로 정렬.</p>
<div class="filters" id="muscleFilters"></div>
<div class="tablewrap"><table id="muscleTable"></table></div>

<h2>임상 해석 메모</h2>
<ul style="font-size:14px">
 <li><b>시작 · 몸통 숙이기 (0~{ph6['ST']['end']}%)</b>: 엉덩이를 뒤로 보내는 만큼 몸통을 앞으로 숙여야 무게가 발 위에 남는다. 이 사람은 몸통을 {K6['trunk_lean_max_deg']:.0f}°까지 숙였다. 노인(평균 76세, 10명)은 젊은 성인보다 앉을 때 몸통을 약 10° 덜 숙였고, 일어설 때는 차이가 없었다(Dubost 2005). 저자들은 앞으로 넘어지는 것을 피하려는 전략으로 해석했다. 털썩 앉는 환자에게서 다리 힘과 함께 <b>숙이는 양</b>을 볼 이유가 된다.</li>
 <li><b>천천히 내려가기 ({ph6['LO']['start']}~{ph6['LO']['end']}%)</b>: 대퇴사두근이 늘어나면서 브레이크를 건다. 무릎 신전 모멘트는 {kei6}%에 {ke6:.2f} N·m/kg로, 일어설 때 최대 {kemq:.2f}와 견줄 수 있다. 앉는 연습을 <b>대퇴사두근의 원심성 운동</b>으로 쓸 수 있는 근거가 되는 구간이다. 척수손상 환자가 전기자극으로 앉을 때는 이 조절이 어려워 의자에 닿는 충격이 체중의 141 %로, 비장애인 5명의 71 %(48 cm 의자)보다 약 두 배 컸다(Chang 2014).</li>
 <li><b>의자에 체중 싣기 ({ph6['SL']['start']}~{ph6['SL']['end']}%)</b>: 닿는 순간 골반은 아직 {-K6['pelvis_vy_at_contact_m_s']:.2f} m/s로 내려가고 있다. 광근 EMG는 닿을 무렵까지 유지되다가 빠르게 꺼진다. Mourey 1998은 앉기가 일어서기보다 오래 걸리고 의자에 닿기 전에 속도를 줄이는 조절이 있다고 했다. "의자에 닿을 때까지 힘을 풀지 않기"가 연습의 핵심 지시가 될 수 있다.</li>
 <li><b>몸통 세우기 ({ph6['TU']['start']}~{ph6['TU']['end']}%)</b>: 의자가 체중의 대부분을 받은 뒤 몸통이 {K6['trunk_lean_end_deg']:.0f}°까지 돌아온다. Hase 2004에서는 이때 척추기립근이 한 번 더 켜졌다. 이 카드의 녹화는 몸통을 다 세우기 전에 끝난다.</li>
 <li><b>좌우 차이</b>: 만성 편마비 12명은 일어설 때와 앉을 때 모두 마비쪽 무릎 신전 모멘트가 작았고, 그 비대칭이 근력 비대칭과 강하게 관련됐다(Roy 2007). 이 카드의 좌우 값은 분배를 가정한 것이라 비교 기준으로 쓸 수 없다.</li>
 <li><b>모델·데이터 한계</b>: 한 사람의 한 번, 의자 반력 재구성, 좌우 분배 가정, 손으로 짚은 힘 모름, 요추 1관절. <b>관절각과 두 발 합친 반력</b>은 측정에 가깝게 읽고, <b>의자에 닿기 전의 모멘트</b>는 분배 가정을 감안해 읽고, <b>CMC 크기</b>는 EMG r이 낮은 근육에서 쓰지 말 것.</li>
</ul>

<h2>참고문헌</h2>
<ol class="ref">
 <li>Boo J, Seo D, Kim M, Koo S. Comprehensive human locomotion and electromyography dataset: Gait120. <i>Sci Data</i>. 2025;12:1023. <a href="https://doi.org/10.1038/s41597-025-05391-0">doi:10.1038/s41597-025-05391-0</a> — 이 카드의 동작 데이터(figshare <a href="https://doi.org/10.6084/m9.figshare.27677016">10.6084/m9.figshare.27677016</a>, CC BY 4.0). 구간을 잘라 새 좌표로 옮기고 다시 계산했다.</li>
 <li>Hase K, Sako M, Ushiba J, Chino N. Motor strategies for initiating downward-oriented movements during standing in adults. <i>Exp Brain Res</i>. 2004;158(1):18-27. <a href="https://doi.org/10.1007/s00221-004-1875-4">doi:10.1007/s00221-004-1875-4</a> — 앉기 시작의 근육 순서(건강한 남성 12명). 그림 1A의 한 사람 척추기립근 곡선을 읽어 모양만 비교(sit/ref/).</li>
 <li>Kralj A, Jaeger RJ, Munih M. Analysis of standing up and sitting down in humans: definitions and normative data presentation. <i>J Biomech</i>. 1990;23(11):1123-38. <a href="https://doi.org/10.1016/0021-9290(90)90005-N">doi:10.1016/0021-9290(90)90005-N</a> — 반력 사건으로 앉기·일어서기를 나누는 정의(초록만 확인).</li>
 <li>Ullah S, Iqbal K, Rizwan M. Normalized EMG Amplitude During Repeated Sit-to-Stand Transfers in Patients with Diabetic Peripheral Neuropathy. <i>Bioengineering (Basel)</i>. 2026;13(7):836. <a href="https://doi.org/10.3390/bioengineering13070836">doi:10.3390/bioengineering13070836</a> — 건강한 대조군의 일어서기·앉기 EMG 크기.</li>
 <li>Dubost V, Beauchet O, Manckoundia P, Herrmann F, Mourey F. Decreased trunk angular displacement during sitting down: an early feature of aging. <i>Phys Ther</i>. 2005;85(5):404-12. <a href="https://pubmed.ncbi.nlm.nih.gov/15842189/">PMID 15842189</a> — 노인은 앉을 때 몸통을 덜 숙임.</li>
 <li>Mourey F, Pozzo T, Rouhier-Marcer I, Didier JP. A kinematic comparison between elderly and young subjects standing up from and sitting down in a chair. <i>Age Ageing</i>. 1998;27(2):137-46. <a href="https://doi.org/10.1093/ageing/27.2.137">doi:10.1093/ageing/27.2.137</a> — 앉기가 더 오래 걸리고 끝에서 속도를 조절함.</li>
 <li>Chang SR, Kobetic R, Triolo RJ. Understanding stand-to-sit maneuver: implications for motor system neuroprostheses after paralysis. <i>J Rehabil Res Dev</i>. 2014;51(9):1339-51. <a href="https://doi.org/10.1682/JRRD.2013.12.0264">doi:10.1682/JRRD.2013.12.0264</a> — 의자에 닿는 충격.</li>
 <li>Roy G, Nadeau S, Gravel D, Piotte F, Malouin F, McFadyen BJ. Side difference in the hip and knee joint moments during sit-to-stand and stand-to-sit tasks in individuals with hemiparesis. <i>Clin Biomech (Bristol)</i>. 2007;22(7):795-804. <a href="https://doi.org/10.1016/j.clinbiomech.2007.03.007">doi:10.1016/j.clinbiomech.2007.03.007</a></li>
 <li>Rajagopal A, Dembia CL, DeMers MS, Delp DD, Hicks JL, Delp SL. Full-Body Musculoskeletal Model for Muscle-Driven Simulation of Human Gait. <i>IEEE Trans Biomed Eng</i>. 2016;63(10):2068-79. <a href="https://doi.org/10.1109/TBME.2016.2586891">doi:10.1109/TBME.2016.2586891</a> — 근골격 모델.</li>
 <li>Lai AKM, Arnold AS, Wakeling JM. Why are Antagonist Muscles Co-activated in My Simulation? A Musculoskeletal Model for Analysing Human Locomotor Tasks. <i>Ann Biomed Eng</i>. 2017;45(12):2762-74. <a href="https://doi.org/10.1007/s10439-017-1920-7">doi:10.1007/s10439-017-1920-7</a> — 깊은 굽힘에서 수동 장력을 줄인 개정 근육 값.</li>
 <li>Uhlrich SD, Jackson RW, Seth A, Kolesar JA, Delp SL. Muscle coordination retraining inspired by musculoskeletal simulations reduces knee contact force. <i>Sci Rep</i>. 2022;12:9842. <a href="https://doi.org/10.1038/s41598-022-13386-9">doi:10.1038/s41598-022-13386-9</a> — 공개된 개정 모델 파일의 두 번째 출처.</li>
 <li>Handsfield GG, Meyer CH, Hart JM, Abel MF, Blemker SS. Relationships of 35 lower limb muscles to height and body mass quantified using MRI. <i>J Biomech</i>. 2014;47(3):631-8. <a href="https://doi.org/10.1016/j.jbiomech.2013.12.002">doi:10.1016/j.jbiomech.2013.12.002</a> — 근력 보정 {fs6}배의 근거.</li>
 <li>Hicks JL, Uchida TK, Seth A, Rajagopal A, Delp SL. Is my model good enough? Best practices for verification and validation of musculoskeletal models and simulations of movement. <i>J Biomech Eng</i>. 2015;137(2):020905. <a href="https://doi.org/10.1115/1.4029304">doi:10.1115/1.4029304</a> — 잔차·예비 토크·EMG 대조 기준.</li>
 {REF_TRUNK} <li>BodyParts3D, The Database Center for Life Science (DBCLS). <a href="https://lifesciencedb.jp/bp3d/">lifesciencedb.jp/bp3d</a> · CC BY-SA 2.1 JP — 3D 뷰어의 근육·몸통·팔 뼈 메시.</li>
</ol>

<h2>이 카드를 다시 만들려면</h2>
<ol style="font-size:14px">
 <li><b>내보내기·IK</b>: sit/export_gait120_sit.py → sit/make_ik_sit.py(일어서기 카드의 Scale 모델 사용) → sit/check_ik_sit.py.</li>
 <li><b>재지 않은 힘</b>: sit/reconstruct_seat_sit.py(의자에 닿기 전 남는 힘으로 자체 검사).</li>
 <li><b>파이프라인</b>: sit/make_dynamics_sit.py → rajagopal_sim/run_pipeline_sit.py → sit/finish_sit.sh → build_cards.py. 시행 5회 비교는 sit/compare_trials.py.</li>
</ol>

<footer>데이터와 모델은 각 저작권자의 공개 라이선스를 따름(Gait120: CC BY 4.0). 이 카드의 수치는 공개 데이터셋 피험자 1명의 한 동작이며 규준치가 아님.</footer>
</div>
<div class="tip" id="tip"></div>
<script id="data" type="application/json">{json.dumps(D6,ensure_ascii=False).replace('</','<\\/')}</script>
{JS}
</body>
</html>
'''
(HOME/'card_sit').mkdir(exist_ok=True)
(HOME/'card_sit/index.html').write_text(SIT_HTML,encoding='utf-8'); print('sit card',len(SIT_HTML),'bytes')
