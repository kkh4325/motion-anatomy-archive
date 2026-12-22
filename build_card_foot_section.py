# -*- coding: utf-8 -*-
"""Insert (or refresh) the '발바닥은?' section + its references in the six cards (viewer v11 literature foot patterns).
Idempotent: the block sits between <!-- foot-lit:start --> / <!-- foot-lit:end --> before '<h2>위상별 해부학 표', and the
reference items between <!-- foot-lit-refs:start --> / <!-- foot-lit-refs:end --> at the end of the first <ol class="ref">.
Run after build_cards.py / build_card_*_section.py:  python3 build_card_foot_section.py"""
import pathlib,re
H=pathlib.Path('/home/user/gait-card')
REFS='''<!-- foot-lit-refs:start -->
 <li>Kelly LA, Lichtwark G, Cresswell AG. Active regulation of longitudinal arch compression and recoil during walking and running. <i>J R Soc Interface</i>. 2015;12(102):20141076. <a href="https://doi.org/10.1098/rsif.2014.1076">doi:10.1098/rsif.2014.1076</a> — 맨발 트레드밀 걷기 1.25·달리기 2.78·3.89 m/s, 9명, 미세 와이어 EMG(무지외전근·단지굴근·족저방형근). 뷰어 발 안쪽 근육 색의 출처(걷기·달리기).</li>
 <li>Zelik KE, La Scaleia V, Ivanenko YP, Lacquaniti F. Coordination of intrinsic and extrinsic foot muscles during walking. <i>Eur J Appl Physiol</i>. 2015;115(4):691-701. <a href="https://doi.org/10.1007/s00421-014-3056-x">doi:10.1007/s00421-014-3056-x</a> — 걷기 4 km/h, 7명, 발등 짧은 폄근(단무지신근·단지신근) 포함. 걷기 뷰어의 발등 근육 색(근사 환산).</li>
 <li>Riddick R, Farris DJ, Kelly LA. The foot is more than a spring: human foot muscles perform work to adapt to the energetic requirements of locomotion. <i>J R Soc Interface</i>. 2019;16(150):20180680. <a href="https://doi.org/10.1098/rsif.2018.0680">doi:10.1098/rsif.2018.0680</a> — 26 cm 한 단 올라서기·내려서기·제자리 디딤, 10명, 미세 와이어 EMG(입각기). 계단 뷰어의 발 안쪽 근육 색.</li>
 <li>McDonald KA, Stearne SM, Alderson JA, North I, Pires NJ, Rubenson J. The Role of Arch Compression and Metatarsophalangeal Joint Dynamics in Modulating Plantar Fascia Strain in Running. <i>PLoS One</i>. 2016;11(4):e0152602. <a href="https://doi.org/10.1371/journal.pone.0152602">doi:10.1371/journal.pone.0152602</a> — 달리기 2.7 m/s, 18명, 운동학으로 계산한 족저근막 변형률(맨발 2.1 %, 신발 1.9 %, 아치 깔창 0.6 %). 달리기 뷰어 족저근막 띠 색.</li>
 <li>Caravaggi P, Pataky T, Goulermas JY, Savage R, Crompton R. A dynamic model of the windlass mechanism of the foot: evidence for early stance phase preloading of the plantar aponeurosis. <i>J Exp Biol</i>. 2009;212(Pt 15):2491-9. <a href="https://doi.org/10.1242/jeb.025767">doi:10.1242/jeb.025767</a> — 걷기 중 윈들러스 모델 족저근막 장력(최대 1.5 BW, 입각기 약 80 %), 3명. 걷기 뷰어 족저근막 띠 색.</li>
 <li>Farris DJ, Kelly LA, Cresswell AG, Lichtwark GA. The functional importance of human foot muscles for bipedal locomotion. <i>Proc Natl Acad Sci U S A</i>. 2019;116(5):1645-50. <a href="https://doi.org/10.1073/pnas.1812820116">doi:10.1073/pnas.1812820116</a> — 발 안쪽 근육을 신경 차단하면 걷기·달리기의 아치 압박은 거의 그대로이나 발가락으로 미는 힘(추진)이 줄어듦: 발 안쪽 근육의 역할 설명 근거.</li>
<!-- foot-lit-refs:end -->'''
COMMON=('<div class="note"><b>읽는 법</b> · 이 절과 뷰어의 발 안쪽 근육·족저근막 색은 <b>이 피험자의 측정값이 아니라</b> 논문에 실린 다른 사람들의 평균 패턴을 이 피험자의 입각기·유각기 길이에 맞춰 펼친 것이다(개인차 큼, 논문 그림의 음영 띠가 표준편차). 발 안쪽 근육은 근육 속에 가는 전극을 꽂아야 잴 수 있어 공개 보행 데이터셋에는 없고, Rajagopal 모델에도 발 안쪽 근육·족저근막·중족부 관절이 없다. 뷰어 <code>설정 → 발 문헌 패턴</code>을 끄면 이전처럼 회갈색(자료 없음)으로 돌아간다. 곡선을 읽어 낸 방법과 오차(축 범위의 약 2~3 %)는 저장소 <code>mesh/literature_src/README.md</code>. 족저근막 띠는 BodyParts3D에 메시가 없어 발뼈 치수로 만든 합성 띠로, 발가락이 젖혀질 때 늘어나는 윈들러스가 보이도록 끝을 발가락 뼈에 묶었다.</div>')
TXT={
 'walk':('<p class="sub">이 사람의 발 안쪽 근육 EMG는 없다. 뷰어 v11은 <b>Kelly 2015</b>(맨발 트레드밀 1.25 m/s, 9명, 미세 와이어 EMG)의 무지외전근(AH)·단지굴근(FDB) 평균 곡선과 <b>Zelik 2015</b>(4 km/h, 7명)의 단무지신근·단지신근 곡선(두 논문에 함께 있는 FDB 최대값 비율로 환산한 근사)을 입혔다. 걷기에서 발 안쪽 근육은 달리기 최대의 1/3 이하로 조용하다: AH 최대 약 33 %(입각 초·중기, 체중이 아치에 실릴 때), FDB 약 7 %, 족저방형근 약 29 %(말기 입각, 뷰어에 메시 없음). 발등의 짧은 폄근은 발을 떼기 직전~유각 초기에 켜진다. 족저근막 띠의 색은 <b>Caravaggi 2009</b> 윈들러스 모델의 장력(3명): 접지 직후 이미 약 0.5 BW로 당겨져 있다가(아치 preloading) 발뒤꿈치가 들리며 발가락이 젖혀지는 입각기 약 78 %에 최대 1.5 BW, 발을 떼면 0.</p>'),
 'run':('<p class="sub">이 주자의 발 안쪽 근육 EMG는 없다. 뷰어 v11은 <b>Kelly 2015</b>의 맨발 트레드밀 달리기 3.89 m/s(이 주자는 3.82 m/s) 평균 곡선(9명, 미세 와이어 EMG)을 입혔다: 무지외전근 최대 86 %(입각기 60 %), 단지굴근 32 %(66 %), 족저방형근 66 %(65 %, 메시 없음) — 발이 땅에 닿아 아치가 눌리는 동안 켜져 아치를 버티고, 발을 떼기 전에 꺼진다(아치 스프링을 능동적으로 조절하는 근육; Farris 2019에서 이 근육들을 차단하면 발가락으로 미는 힘이 줄었다). 걷기(1.25 m/s)의 AH 33 %·FDB 7 %와 견주면 2.6~4.5배다. 족저근막 띠의 색은 <b>McDonald 2016</b>(18명, 신발, 2.7 m/s)의 변형률로, 앞발 착지와 뒤꿈치 착지 집단의 평균: 최대 약 1.9 %(입각기 58 %), 맨발이면 2.1 %, 아치 깔창을 넣으면 0.6 %. 이 주자는 중족 착지라 두 집단의 평균을 썼다. 공중기(유각기)는 0.</p>'),
 'stairs_down':('<p class="sub">이 사람의 발 안쪽 근육 EMG는 없다. 뷰어 v11은 <b>Riddick 2019</b>(10명, 미세 와이어 EMG, 26 cm 한 단 내려서기, 입각기만)의 평균 곡선을 입혔다: 무지외전근·단지굴근이 접지 직후(입각기 0~15 %)에 가장 크고(피험자 최대의 50 %·34 %) 이후 낮아진다 — 내려설 때 발이 충격을 받아 내는 초기에 아치 근육이 일한다(같은 논문에서 발은 내려설 때 에너지를 흡수하는 쪽으로 일한다). 유각기 자료는 없어 유각기에는 색이 없다. 이 카드의 계단은 연속 계단 보행이라 한 단 디딤과 다를 수 있다. 계단 오르내리기 중 족저근막 장력·변형률을 보고한 논문은 아직 찾지 못해 띠는 색이 없다.</p>'),
 'stairs_up':('<p class="sub">이 사람의 발 안쪽 근육 EMG는 없다. 뷰어 v11은 <b>Riddick 2019</b>(10명, 미세 와이어 EMG, 26 cm 한 단 올라서기, 입각기만)의 평균 곡선을 입혔다: 무지외전근·단지굴근이 입각기 후반(83~85 %)에 최대(피험자 최대의 47 %·55 %) — 몸을 밀어 올리는 push-off에서 아치를 단단하게 해 발이 힘을 내도록 돕는다(같은 논문에서 발은 올라설 때 양의 일을 한다). 유각기 자료는 없어 유각기에는 색이 없다. 이 카드의 계단은 연속 계단 보행이라 한 단 디딤과 다를 수 있다. 계단 오르내리기 중 족저근막 장력·변형률을 보고한 논문은 아직 찾지 못해 띠는 색이 없다.</p>'),
}
CARDS={'index.html':'walk','card_run/index.html':'run','card_stairs/index.html':'stairs_down','card_stairs2/index.html':'stairs_down','card_stairsup/index.html':'stairs_up','card_stairsup2/index.html':'stairs_up'}
for f,key in CARDS.items():
    p=H/f; h=p.read_text(encoding='utf-8')
    h=re.sub(r'<!-- foot-lit:start -->.*?<!-- foot-lit:end -->\n?','',h,flags=re.S); h=re.sub(r'<!-- foot-lit-refs:start -->.*?<!-- foot-lit-refs:end -->\n?','',h,flags=re.S)
    extra=' 이 카드의 계단은 단 높이 18 cm(Lencioni 2019)다.' if 'stairs2' in f or 'stairsup2' in f else ''
    block=('<!-- foot-lit:start -->\n<h2>발바닥은? — 발 안쪽 근육·족저근막 <span class="tag">문헌 평균 패턴 · 이 피험자 측정 아님 · 뷰어 v11</span></h2>\n'+TXT[key].replace('</p>',extra+'</p>')+'\n'+COMMON+'\n<!-- foot-lit:end -->\n')
    anchor='<h2>위상별 해부학 표'; assert h.count(anchor)==1,(f,h.count(anchor)); h=h.replace(anchor,block+anchor)
    i=h.find('<h2>참고문헌'); j=h.find('</ol>',i); assert i>0 and j>0,(f,i,j); h=h[:j]+REFS+'\n'+h[j:]
    p.write_text(h,encoding='utf-8'); print(f,'foot section + refs inserted', len(h))
