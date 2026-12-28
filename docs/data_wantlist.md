# 동작 해부학 아카이브 · 자료 요청 목록 (2026-12-09 작성 · 2026-12-22 갱신)

PubMed에서 서지·DOI를 확인한 목록입니다. 각 항목 뒤에 "왜 필요한지"와 "어떻게 쓸지"를 적었습니다.
업로드 형식: 논문은 PDF(그림이 선명해야 곡선을 디지털화할 수 있음), 서적은 해당 장(章)의 스캔/PDF, 데이터셋은 원본 압축파일 그대로.

## 0. 먼저 솔직한 답
- **(2026-12-11 갱신)** 체간(허리·배) 근육 색은 이제 모델 추정으로 들어가 있습니다: Bruno 2015 요추·복부 근다발 166개를 이식한 모델에 정적 최적화를 돌린 값(보행·달리기 뷰어의 활성도 소스 "SO"). 측정 EMG로 검증하지 않은 값이므로, 아래 체간 EMG 문헌의 역할은 "색을 칠할 유일한 근거"에서 "모델 추정을 검증·보정할 근거"로 바뀌었고 여전히 필요합니다(우선 Anders 2007/2009, Saunders 2005, Cappellini 2006, Van Criekinge 2023 데이터셋).
- 지금 뷰어의 체간·상지 근육에 활성도가 없는 이유는 "문헌이 없어서"가 아니라, 이 피험자 시행의 EMG가 하지 10채널뿐이고 모델(Rajagopal 2016)에 체간·팔 근육이 없기 때문입니다. 이전 작업에서는 문헌 검색을 하지 않았습니다.
- 척추기립근·복근·광배근·삼각근의 보행 중 EMG 평균 곡선은 문헌에 여러 편 있습니다(아래 1절). 다만 "다른 피험자 집단의 평균 패턴"이므로 뷰어에서는 CMC/EMG와 구분되는 세 번째 소스 "문헌 EMG 패턴"으로, 색과 설명을 따로 달아 넣는 것이 맞습니다.
- 공개 데이터셋 중에도 체간(등) 근육 EMG가 포함된 보행 데이터가 있습니다(Van Criekinge 2023, 등·하지 14근육). 이것이 들어오면 "같은 피험자의 측정값"으로 체간 색을 칠할 수 있습니다.
- **(2026-12-15 추가) 발 안쪽 근육·족저근막**: 달리기 뷰어(Card 02)에 발바닥 활성도가 없는 이유도 같습니다. 이 시행의 EMG 11채널(BF, GASLAT, GASMED, GMAX, GMED, MH, RF, SOL, TA, VL, VM)에 발 안쪽 근육이 없고, Rajagopal 2016 모델에는 발 안쪽 근육·족저근막·중족부 관절이 없어(발 = 거골·종골·발가락, MTP 관절만) CMC/SO 추정도 불가능합니다. 발 안쪽 근육 EMG는 근내(fine-wire) 전극이 필요해 공개 데이터셋(Camargo 2021, Lencioni 2019 포함)에도 없습니다. 문헌으로 보충하려면 1b절.

## 1. 걷기·달리기 중 체간·상지 EMG (곡선 디지털화 대상) — 우선순위 순

| 우선 | 논문 | DOI | 왜·어떻게 |
|---|---|---|---|
| ★★★ | Anders C, Wagner H, Puta C, Grassme R, Petrovitch A, Scholle HC. Trunk muscle activation patterns during walking at different speeds. J Electromyogr Kinesiol 2007;17(2):245-252 | 10.1016/j.jelekin.2006.01.002 | 남성 15명, 트레드밀 2–6 km/h, 체간 5근육(요추 다열근·척추기립근·복직근·외복사근·내복사근) 보행주기 정규화 grand-average 곡선. 4 km/h(≈1.1 m/s) 곡선을 디지털화해 뷰어 체간 근육의 "문헌 EMG 패턴" 소스로 사용. |
| ★★★ | Anders C, Wagner H, Puta C, Grassme R, Scholle HC. Healthy humans use sex-specific co-ordination patterns of trunk muscles during gait. Eur J Appl Physiol 2009;105(4):585-594 | 10.1007/s00421-008-0938-9 | 106명(여 51, 남 55) 2–6 km/h, 5쌍 체간 근육. 표본이 커서 규준 곡선으로 더 적합. 2007 논문과 둘 중 하나만 있어도 됨(둘 다면 비교 가능). |
| ★★★ | Cappellini G, Ivanenko YP, Poppele RE, Lacquaniti F. Motor patterns in human walking and running. J Neurophysiol 2006;95(6):3426-3437 | 10.1152/jn.00081.2006 | 32개 근육(하지+체간+어깨) 걷기 3–12 km/h, 달리기. 상지·체간을 한 번에 덮는 유일한 다채널 자료. 달리기 뷰어(다음 동작)에도 그대로 쓰임. |
| ★★ | White SG, McNair PJ. Abdominal and erector spinae muscle activity during gait. Clin Biomech 2002;17(3):177-184 | 10.1016/s0268-0033(02)00007-4 | 38명, 내·외복사근·복직근·요추 기립근, 5% 구간 RMS(%MVIC). MVIC 정규화라 "얼마나 세게"의 절대 수준 참고 가능. |
| ★★ | Kuhtz-Buschbeck JP, Jing B. Activity of upper limb muscles during human walking. J Electromyogr Kinesiol 2012;22(2):199-206 | 10.1016/j.jelekin.2011.08.014 | 20명, 팔·어깨 근육(삼각근 전·후부, 광배근, 승모근, 이두·삼두 등) 정상 팔 흔들기. 팔 근육 색의 유일한 근거. |
| ★★ | Ceccato JC, de Sèze M, Azevedo C, Cazalets JR. Comparison of trunk activity during gait initiation and walking in humans. PLoS One 2009;4(12):e8193 | 10.1371/journal.pone.0008193 | 척추기립근 여러 높이의 EMG + 체간 운동학. 오픈액세스(직접 받을 수 있음). 기립근의 상→하 전파 패턴 설명에 사용. |
| ★★ | Saunders SW, Schache A, Rath D, Hodges PW. Changes in three dimensional lumbo-pelvic kinematics and trunk muscle activity with speed and mode of locomotion. Clin Biomech 2005;20(8):784-793 | 10.1016/j.clinbiomech.2005.04.004 | 걷기 1–2 m/s, 달리기 2–5 m/s; 복부·척추주위근(fine-wire 포함). 달리기 체간 근육의 핵심 자료. |
| ★ | Saunders SW, Rath D, Hodges PW. Postural and respiratory activation of the trunk muscles changes with mode and speed of locomotion. Gait Posture 2004;20(3):280-290 | 10.1016/j.gaitpost.2003.10.003 | 심부 근육(다열근·복횡근) 자세·호흡 성분. 설명 텍스트 근거. |
| ★ | Callaghan JP, Patla AE, McGill SM. Low back three-dimensional joint forces, kinematics, and kinetics during walking. Clin Biomech 1999;14(3):203-216 | 10.1016/s0268-0033(98)00069-2 | 보행 속도·팔 흔들기와 요추 부하·체간 근활성. 요통 환자 설명("걷기는 허리에 안전한가")에 쓸 수치. |
| ★ | Thorstensson A, Carlson H, Zomlefer MR, Nilsson J. Lumbar back muscle activity in relation to trunk movements during locomotion in man. Acta Physiol Scand 1982;116(1):13-20 | 10.1111/j.1748-1716.1982.tb10593.x | 다열근·최장근 근내 EMG, 걷기 1–2.5 m/s·달리기 2–7 m/s. "양쪽 발 닿기 직전 두 번 켜진다"는 고전 근거. |
| ★ | Winter DA, Yack HJ. EMG profiles during normal human walking: stride-to-stride and inter-subject variability. Electroencephalogr Clin Neurophysiol 1987;67(5):402-411 | 10.1016/0013-4694(87)90003-4 | 16근육(척추기립근 포함) 프로파일과 변동성. Winter 서적 부록과 같은 데이터. |
| 참고 | Ivanenko YP, Poppele RE, Lacquaniti F. Five basic muscle activation patterns account for muscle activity during human locomotion. J Physiol 2004;556(Pt 1):267-282 | 10.1113/jphysiol.2003.057174 | 12–16 하지·체간 근육, 속도·체중지지 변화. PMC 오픈액세스. |

## 1b. 달리기·걷기 중 발 안쪽 근육 EMG · 족저근막 장력 (2026-12-15 추가, PubMed에서 서지·DOI 확인)

> **2026-12-22 갱신**: 아래 (A)·(B)의 ✓ 표시 9편을 받아 곡선을 읽어 내고 뷰어 v11에 반영했습니다(`mesh/literature_src/README.md`). 표의 "왜·어떻게"는 당시 계획이며, 실제 처리는 그 README를 보세요.

지금 상태: 뷰어의 발 근육 7개(abd_hal, fdb, abd_dm_foot, edb, ehb, fdmb_foot, dors_int_foot; BodyParts3D)는 활성도 없이 모양만 따라 움직이고, 긴 발가락 굽힘근·폄근(fdl, fhl, edl, ehl)만 모델에 있어 CMC 추정이 표시됩니다. BodyParts3D 부품 목록에 족저근막(plantar aponeurosis) 메시는 없고(FMA 목록에 일반 'aponeurosis'뿐), 네모 발바닥근(quadratus plantae)도 없습니다 → 족저근막은 종골 결절→중족골두·기절골 띠 메시를 직접 만들어야 합니다. 달리기 시행 속도는 트레드밀 약 3.8 m/s입니다.

### (A) 발 안쪽 근육 EMG — 곡선 디지털화 대상

| 우선 | 논문 | DOI | 왜·어떻게 |
|---|---|---|---|
| ★★★ | Kelly LA, Lichtwark G, Cresswell AG. Active regulation of longitudinal arch compression and recoil during walking and running. J R Soc Interface 2015;12(102):20141076 | 10.1098/rsif.2014.1076 | 걷기 1.25 m/s, 달리기 2.78·**3.89 m/s**(우리 달리기 시행 ≈3.8 m/s와 거의 같음), 9명; 엄지벌림근(AH)·짧은발가락굽힘근(FDB)·네모발바닥근(QP) 근내 EMG + 근건 길이. 입각기 평균 곡선 → AH·FDB 메시의 "문헌 EMG 패턴" 소스. OA(PMC4277100) · **✓ 받음 · v11 반영(걷기·달리기 AH·FDB)** |
| ★★★ | Kelly LA, Farris DJ, Lichtwark GA, Cresswell AG. The influence of foot-strike technique on the neuromechanical function of the foot. Med Sci Sports Exerc 2018;50(1):98-108 | 10.1249/MSS.0000000000001420 | 맨발 2.8 m/s, 뒤꿈치 vs 앞발 착지 13명; FDB·AH EMG + 중족부 모멘트·일(앞발 착지에서 FDB +20%, AH +17%). 착지 방식별 두 번째 곡선 · **✓ 받음 · 변형(variants)으로 보관** |
| ★★ | Kelly LA, Lichtwark GA, Farris DJ, Cresswell A. Shoes alter the spring-like function of the human foot during running. J R Soc Interface 2016;13(119):20160174 | 10.1098/rsif.2016.0174 | 신발 유무 비교: 신발에서 FDB 최대 +60%, 아치 압축 −25%. 신발 조건 설명문. OA(PMC4938082) · **✓ 받음 · 변형(variants)으로 보관** |
| ★★ | Riddick R, Farris DJ, Kelly LA. The foot is more than a spring: human foot muscles perform work to adapt to the energetic requirements of locomotion. J R Soc Interface 2019;16(150):20180680 | 10.1098/rsif.2018.0680 | 26 cm 스텝 오르기·내리기 중 FDB·AH EMG(평지 대비 +69~410%) → 계단 카드(03·04)의 발 그룹 설명·패턴. OA(PMC6364639) · **✓ 받음 · v11 반영(계단 네 뷰어)** |
| ★★ | Farris DJ, Kelly LA, Cresswell AG, Lichtwark GA. The functional importance of human foot muscles for bipedal locomotion. Proc Natl Acad Sci USA 2019;116(5):1645-1650 | 10.1073/pnas.1812820116 | 경골신경 차단 실험(걷기·달리기): 발 안쪽 근육은 아치 강성엔 기여가 작고, 밀어내기 때 발 앞부분을 굳히는 데 기여. 환자 설명 문구의 근거. OA(PMC6358692) · **✓ 받음 · 카드 설명에 인용(곡선 미사용)** |
| ★ | Zelik KE, La Scaleia V, Ivanenko YP, Lacquaniti F. Coordination of intrinsic and extrinsic foot muscles during walking. Eur J Appl Physiol 2015;115(4):691-701 | 10.1007/s00421-014-3056-x | 걷기 표면 EMG(EHB·EDB·FHB·AH 등), MTP 굴곡근→폄근 순차 최대 타이밍 → 걷기 뷰어의 edb·ehb 메시 패턴 · **✓ 받음 · v11 반영(걷기 EHB·EDB 근사)** |
| ★ | Mann R, Inman VT. Phasic activity of intrinsic muscles of the foot. J Bone Joint Surg Am 1964;46:469-481 | (DOI 없음, PMID 14131426) | 고전 근내 EMG; 교과서 위상 그림의 원출처 |
| ★ | Reeser LA, Susman RL, Stern JT. Electromyographic studies of the human foot: experimental approaches to hominid evolution. Foot Ankle 1983;3(6):391-407 | 10.1177/107110078300300607 | FDL·FDB·QP·AH·새끼벌림근 근내 EMG, 4명 |

### (B) 족저근막 장력·변형률 — 띠 메시 색의 근거

| 우선 | 논문 | DOI | 왜·어떻게 |
|---|---|---|---|
| ★★★ | McDonald KA, Stearne SM, Alderson JA, North I, Pires NJ, Rubenson J. The role of arch compression and metatarsophalangeal joint dynamics in modulating plantar fascia strain in running. PLoS One 2016;11(4):e0152602 | 10.1371/journal.pone.0152602 | 달리기 중 족저근막 변형률 곡선(아치 압축분 + MTP분), 앞발·뒤꿈치 착지 18명 → 달리기 뷰어 띠 색의 1순위 근거. OA CC BY(PMC4824348) · **✓ 받음 · v11 반영(달리기 족저근막 띠)** |
| ★★★ | Welte L, Kelly LA, Kessler SE, Lieberman DE, D'Andrea SE, Lichtwark GA, Rainbow MJ. The extensibility of the plantar fascia influences the windlass mechanism during human running. Proc Biol Sci 2021;288(1943):20202095 | 10.1098/rspb.2020.2095 | 고속 X선으로 달리기 중 족저근막 신장을 직접 측정. 변형률 곡선 교차 검증. OA(PMC7893268) |
| ★★ | Caravaggi P, Pataky T, Goulermas JY, Savage R, Crompton R. A dynamic model of the windlass mechanism of the foot: evidence for early stance phase preloading of the plantar aponeurosis. J Exp Biol 2009;212(Pt 15):2491-2499 | 10.1242/jeb.025767 | 걷기 중 족저근막 5갈래 장력(최대 1.5 BW), 초기 입각기 preloading → 걷기 뷰어 띠 색 · **✓ 받음 · v11 반영(걷기 족저근막 띠)** |
| ★★ | Erdemir A, Hamel AJ, Fauth AR, Piazza SJ, Sharkey NA. Dynamic loading of the plantar aponeurosis in walking. J Bone Joint Surg Am 2004;86(3):546-552 | 10.2106/00004623-200403000-00013 | 사체 보행 시뮬레이션: 족저근막 장력 최대 96±36% BW, 아킬레스건 힘과 r=0.76 → "아킬레스 힘 비례 거친 추정"의 유일한 근거(걷기·사체 자료라 달리기 외삽은 근거 없음) |
| ★★ | Chen TL, Wong DW, Wang Y, Lin J, Zhang M. Foot arch deformation and plantar fascia loading during running with rearfoot strike and forefoot strike: a dynamic finite element analysis. J Biomech 2019;83:260-272 | 10.1016/j.jbiomech.2018.12.007 | 유한요소: 앞발 착지에서 족저근막 장력 +18.7~109%. 착지 방식 설명 · **✓ 받음 · 수치만 인용(FE 1명, 곡선 미사용)** |
| ★ | Giddings VL, Beaupré GS, Whalen RT, Carter DR. Calcaneal loading during walking and running. Med Sci Sports Exerc 2000;32(3):627-634 | 10.1097/00005768-200003000-00012 | 유한요소: 아킬레스건 힘 걷기 3.9 BW·달리기 7.7 BW, 최대 하중 시점(걷기 입각 70%, 달리기 60%). 족저근막 힘 곡선은 본문 확인 필요 |

### (C) 설명문 근거 (디지털화 대상 아님, 대부분 OA)

- Ker RF, Bennett MB, Bibby SR, Kester RC, Alexander RM. The spring in the arch of the human foot. Nature 1987;325:147-149. DOI 10.1038/325147a0
- Kelly LA, Cresswell AG, Farris DJ. The energetic behaviour of the human foot across a range of running speeds. Sci Rep 2018;8:10576. DOI 10.1038/s41598-018-28946-1 (OA CC BY; 2.2·3.3·4.4 m/s, 발 전체 일·파워)
- Farris DJ, Birch J, Kelly L. Foot stiffening during the push-off phase of human walking is linked to active muscle contraction, and not the windlass mechanism. J R Soc Interface 2020;17(168):20200208. DOI 10.1098/rsif.2020.0208 (OA)
- Kelly LA, Cresswell AG, Racinais S, Whiteley R, Lichtwark G. Intrinsic foot muscles have the capacity to control deformation of the longitudinal arch. J R Soc Interface 2014;11(93):20131188. DOI 10.1098/rsif.2013.1188 (OA)
- Kelly LA, Farris DJ, Cresswell AG, Lichtwark GA. Intrinsic foot muscles contribute to elastic energy storage and return in the human foot. J Appl Physiol 2019;126(1):231-238. DOI 10.1152/japplphysiol.00736.2018
- Welte L, Kelly LA, Lichtwark GA, Rainbow MJ. Influence of the windlass mechanism on arch-spring mechanics during dynamic foot arch deformation. J R Soc Interface 2018;15(145):20180270. DOI 10.1098/rsif.2018.0270 (OA)
- Holowka NB, Richards A, Sibson BE, Lieberman DE. The human foot functions like a spring of adjustable stiffness during running. J Exp Biol 2021;224(Pt 1):jeb219667. DOI 10.1242/jeb.219667
- Smith RE, Lichtwark GA, Kelly LA. Flexor digitorum brevis utilizes elastic strain energy to contribute to both work generation and energy absorption at the foot. J Exp Biol 2022;225(8):jeb243792. DOI 10.1242/jeb.243792 (OA; 스텝·점프·착지)
- Wisdish SJ, Rice HM, Farris DJ. Torque-angle relationships of human toe flexor muscles highlight their capacity for propulsion in gait. J Exp Biol 2025;228(1):jeb249816. DOI 10.1242/jeb.249816 (OA)
- Wearing SC, Smeathers JE, Urry SR, Hennig EM, Hills AP. The pathomechanics of plantar fasciitis. Sports Med 2006;36(7):585-611. DOI 10.2165/00007256-200636070-00004 (리뷰; 족저근막염 환자 설명)

### (D) 발 다분절 모델 (제대로 하려면 — 중족부·전족부 마커가 있는 새 데이터셋이 필요)

- Malaquias TM, Silveira C, Aerts W, De Groote F, Dereymaeker G, Vander Sloten J, Jonkers I. Extended foot-ankle musculoskeletal models for application in movement analysis. Comput Methods Biomech Biomed Engin 2017;20(2):153-159. DOI 10.1080/10255842.2016.1206533 (KU Leuven 5분절 발 모델)
- Kim Y, Lee KM, Koo S. Joint moments and contact forces in the foot during walking. J Biomech 2018;74:79-85. DOI 10.1016/j.jbiomech.2018.04.022 (5분절 발 모델 + 인대, 걷기 10명)

## 2. 새 동작용 공개 데이터셋 (마커 + 지면반력, 일부 EMG) — 애니메이션을 만들 수 있는 것

| 동작 | 데이터셋 | DOI / 위치 | 비고 |
|---|---|---|---|
| 달리기 | Rajagopal 2016 예제 달리기 시행 — **제작 완료(Card 02, 트레드밀 약 3.8 m/s)** | opensim-models 저장소 | 마커·GRF·하지 표면 EMG 11채널 있음(이전 목록의 "EMG 없음"은 오류). 체간 EMG는 없어 체간 색은 모델 추정. |
| 달리기 2–5 m/s | Hamner SR, Delp SL. Muscle contributions to fore-aft and vertical body mass center accelerations over a range of running speeds. J Biomech 2013;46(4):780-787 | 10.1016/j.jbiomech.2012.11.024 · simtk.org/home/nmbl_running | 10명, 마커·GRF·EMG·완성된 OpenSim 시뮬레이션 공개. 달리기 카드의 1순위. |
| 달리기(트레드밀) | Fukuchi RK, Fukuchi CA, Duarte M. A public dataset of running biomechanics… PeerJ 2017;5:e3298 | 10.7717/peerj.3298 · figshare 10.6084/m9.figshare.4543435 | 28명 러너, 속도별. EMG 없음. |
| 걷기 속도별·노인 | Fukuchi CA, Fukuchi RK, Duarte M. A public dataset of overground and treadmill walking kinematics and kinetics in healthy individuals. PeerJ 2018;6:e4640 | 10.7717/peerj.4640 | 42명(청년 24, 노인 18). EMG 없음. |
| 걷기 5속도 | Schreiber C, Moissenet F. A multimodal dataset of human gait at different walking speeds… Sci Data 2019;6:111 | 10.1038/s41597-019-0124-4 | 50명, 마커·GRF·EMG. |
| **걷기 + 등 근육 EMG** | Van Criekinge T, et al. A full-body motion capture gait dataset of 138 able-bodied adults across the life span and 50 stroke survivors. Sci Data 2023;10:852 | 10.1038/s41597-023-02767-y | 전신 운동학 + GRF + **등·하지 14근육 EMG**. 체간 색을 "측정값"으로 칠할 수 있는 유일한 공개 보행 데이터. 뇌졸중 50명 → 정상-환자 나란히 보기 자료. |
| 계단·경사 | Camargo J, Ramanathan A, Flanagan W, Young A. A comprehensive, open-source dataset of lower limb biomechanics in multiple conditions of stairs, ramps, and level-ground ambulation and transitions. J Biomech 2021;119:110320 | 10.1016/j.jbiomech.2021.110320 | 22명, 마커·GRF·EMG 11근육(하지). 계단 오르기/내리기 카드 1순위. **사용함**(Card 03, AB25 계단 내려가기). 남은 요청: 몸통 마커(또는 체간 EMG)가 있는 계단 데이터 — 지금은 몸통·팔을 고정해 체간 수치가 참고용이고, 반력판이 없는 단의 반력을 재구성해야 했음. |
| 계단·발끝/뒤꿈치 걷기 | Lencioni T, Carpinella I, Rabuffetti M, Marzegan A, Ferrarin M. Human kinematic, kinetic and EMG data during different walking and stair ascending and descending tasks. Sci Data 2019;6:309 | 10.1038/s41597-019-0323-z | 50명(6–72세), 마커·GRF·하지 EMG. **2026-12-13 채택**: figshare 컬렉션 10.6084/m9.figshare.c.4494755에서 받아 계단 내려가기 II 카드(Card 03b, Subject22, 몸통·팔 마커 포함)를 만들었다. |
| 걷기·달리기·계단·앉았다 일어서기 전환 | Reznick E, et al. Lower-limb kinematics and kinetics during continuously varying human locomotion. Sci Data 2021;8:282 | 10.1038/s41597-021-01057-9 | 10명. EMG 없음. 앉기-서기 전환 포함. |
| 일어서기·앉기·경사·계단 | Boo J, Seo D, Kim M, Koo S. Comprehensive human locomotion and electromyography dataset: Gait120. Sci Data 2025;12:1023 | 10.1038/s41597-025-05391-0 | 건강한 남성 120명, 마커 + 반력판 1개 + EMG 12채널(오른쪽)과 최대 수의 수축. **사용함**(Card 05 S013 일어서기, Card 06 같은 사람 앉기). 남은 후보: 경사 오르내리기. |
| 보행 모드·앉았다 일어서기 + HD-EMG | Dimitrov H, Bull AMJ, Farina D. High-density EMG, IMU, kinetic, and kinematic open-source data for comprehensive locomotion activities. Sci Data 2023;10:789 | 10.1038/s41597-023-02679-x | 10명, 고밀도 EMG + 마커 + 힘. |
| 스쿼트·앉았다 일어서기·점프 | Uhlrich SD, et al. OpenCap: Human movement dynamics from smartphone videos. PLoS Comput Biol 2023;19(10):e1011462 | 10.1371/journal.pcbi.1011462 · simtk.org/projects/opencap | 검증 데이터셋에 마커·GRF·OpenSim 결과 포함(스쿼트, 앉았다 일어서기, 드롭 점프, 걷기). EMG 없음. |
| **야구 투구·타격** | Driveline OpenBiomechanics Project (github.com/drivelineresearch/openbiomechanics, GitHub Release `dataset-v1`) | 라이선스 CC BY-NC-SA 4.0 | 투구 411시행/100명, 타격 677스윙/98명. C3D(마커 + 반력판 3장), 관절각·모멘트 CSV. EMG 없음. 전체 1.1 GB. 제 환경에서는 GitHub 인증이 막혀 못 받습니다 → 선생님이 `pitching_c3d.zip`(또는 hitting)과 `metadata.csv`를 받아 **선수 1–2명 폴더(정적 시행 포함)**만 올려주시면 됩니다. 주의: **비영리(NonCommercial) 조건** — 유료 진료의 환자 교육 자료에 쓰려면 Driveline에 문의가 안전합니다. |

## 3. 스포츠 동작 EMG 논문 (위상별 %MVIC 표 → 근육 색)

| 동작 | 논문 | DOI | 비고 |
|---|---|---|---|
| 투구(상지 29근육) | DiGiovine NM, Jobe FW, Pink M, Perry J. An electromyographic analysis of the upper extremity in pitching. J Shoulder Elbow Surg 1992;1(1):15-25 | 10.1016/S1058-2746(09)80011-6 | fine-wire, 6위상 %MVIC 표. 투구 뷰어 상지 색의 표준. |
| 투구·타격·골프·테니스 총정리 | Escamilla RF, Andrews JR. Shoulder muscle recruitment patterns and related biomechanics during upper extremity sports. Sports Med 2009;39(7):569-590 | 10.2165/00007256-200939070-00004 | 리뷰. 어깨 근육 위상별 %MVIC 표가 종목별로 정리되어 있어 **이 한 편으로 투구·타격·골프의 어깨 색을 다 채울 수 있음**. 1순위. |
| 투구(하지) | Campbell BM, Stodden DF, Nixon MK. Lower extremity muscle activation during baseball pitching. J Strength Cond Res 2010;24(4):964-971 | 10.1519/JSC.0b013e3181cb241b | 양측 하지 5근육, 4위상. |
| 투구(팔꿈치) | Werner SL, Fleisig GS, Dillman CJ, Andrews JR. Biomechanics of the elbow during baseball pitching. J Orthop Sports Phys Ther 1993;17(6):274-278 | 10.2519/jospt.1993.17.6.274 | 팔꿈치 근육 EMG + 내반 토크. |
| 타격(12근육) | Shaffer B, Jobe FW, Pink M, Perry J. Baseball batting. An electromyographic study. Clin Orthop Relat Res 1993;(292):285-293 | (DOI 없음, PMID 8519123) | 하지·체간·상지 12근육, 위상별 %MMT. 타격 뷰어의 표준. |
| 골프(체간) | Pink M, Perry J, Jobe FW. Electromyographic analysis of the trunk in golfers. Am J Sports Med 1993;21(3):385-388 | 10.1177/036354659302100310 | 복사근·기립근 양측. |
| 골프(체간 8근육) | Watkins RG, Uppal GS, Perry J, Pink M, Dinsay JM. Dynamic electromyographic analysis of trunk musculature in professional golfers. Am J Sports Med 1996;24(4):535-538 | 10.1177/036354659602400420 | 프로 13명. |
| 골프(고관절·무릎) | Bechler JR, Jobe FW, Pink M, Perry J, Ruwe PA. Electromyographic analysis of the hip and knee during the golf swing. Clin J Sport Med 1995;5(3):162-166 | 10.1097/00042752-199507000-00005 | 양측 7근육. |

(투구 체간 EMG: Watkins 등 1989 Am J Sports Med "Dynamic electromyographic analysis of trunk musculature in professional baseball pitchers"는 PubMed 검색으로 서지를 확인하지 못해 목록에서 뺐습니다. 갖고 계시면 유용합니다.)

## 4. 서적 (해당 장만 있어도 됨)
1. Perry J, Burnfield JM. Gait Analysis: Normal and Pathological Function, 2nd ed. SLACK, 2010 — 체간·골반·머리 장과 상지 장의 EMG 타이밍 표/그림. 환자용 위상 설명 문구의 근거로 이미 쓰고 있어 원문이 있으면 정확히 맞출 수 있음.
2. Winter DA. Biomechanics and Motor Control of Human Gait: Normal, Elderly and Pathological, 2nd ed. Univ. of Waterloo Press, 1991 — 부록의 16근육 EMG 프로파일(척추기립근 포함)이 **숫자 표**로 실려 있어 디지털화 오차 없이 바로 쓸 수 있음. 가장 효율적.
3. Neumann DA. Kinesiology of the Musculoskeletal System, 3rd ed. Elsevier, 2017 — 보행 장의 근활성 요약 그림(체간 포함)과 그림 설명. 환자 설명 문구 참고.
4. (선택) Basmajian JV, De Luca CJ. Muscles Alive, 5th ed. 1985 — 보행 중 체간·상지 EMG 고전 요약.
5. (스포츠, 선택) Fleisig GS, Andrews JR, Dillman CJ, Escamilla RF. Kinetics of baseball pitching with implications about injury mechanisms. Am J Sports Med 1995;23(2):233-239, DOI 10.1177/036354659502300218 — 투구 6위상 정의와 관절 부하. 투구 카드의 위상 체계 기준.

## 5. 받으면 이렇게 처리합니다
1. 논문 그림의 평균 곡선을 디지털화(축 보정 포함)해 보행주기 0–100% 101점으로 재표본 → `viewer/literature_emg.json`에 근육별로 저장(출처 DOI, 피험자 수, 속도, 정규화 방식 함께).
2. 뷰어에 네 번째 활성도 소스 "문헌 EMG 패턴(다른 집단 평균)"을 추가(지금은 CMC·EMG·SO 추정의 세 소스). 체간 근육은 SO 추정과 문헌 패턴을 나란히 비교해 타이밍이 맞는지 검증하고, 상지 근육은 이 소스로만 색이 칠해진다. 범례와 호버에 "이 피험자 측정 아님"을 명시.
3. 데이터셋(C3D/TRC+GRF)이 오면 지금의 파이프라인(Scale→IK→RRA→CMC→ID, 메시 바인딩)으로 새 동작 카드+뷰어를 만듭니다. 투구·타격은 상지 근육이 있는 모델이 필요하므로 체간·팔 근육은 BodyParts3D 메시를 뼈에 붙여 움직이고, 색은 3절의 위상별 %MVIC 표로 칠하는 방식(측정 EMG 대체)으로 시작합니다.
4. **(2026-12-15 계획 → 2026-12-22 완료, 뷰어 v11)** 발 안쪽 근육(AH·FDB)은 2번의 "문헌 EMG 패턴" 소스로 넣고, 족저근막은 종골 결절→중족골두·기절골로 이어지는 띠 메시를 만들어(BodyParts3D에 없음) 문헌 변형률(달리기 McDonald 2016, 걷기 Caravaggi 2009)로 색칠합니다. 둘 다 "다른 피험자 평균(문헌)" 표시를 붙여 이 피험자의 CMC/EMG와 구분하고, 네모발바닥근(QP)은 메시가 없어 곡선만 보관합니다.

## 6. 다음 요청 (2026-12-22, 뷰어 v11 뒤) — 받으면 바로 "문헌 패턴" 방식으로 반영
PubMed에서 서지·DOI를 확인한 목록입니다(검색일 2026-12-22). 처리 방식은 5절과 같고, 발 근육(v11)처럼 모든 표시에 "문헌 평균 · 이 사람 측정 아님"을 붙입니다.

### 6-1. 계단 네 뷰어의 족저근막 띠 색
PubMed 검색("plantar fascia/aponeurosis" × "stair/step ascent/descent" × "strain/tension/force", "windlass × stair", 모델 논문 포함)에서 **계단 오르내리기 중 족저근막 장력·변형률을 직접 재거나 모델링한 논문은 없었습니다.** 대신:

| 순위 | 자료 | DOI | 어떻게 쓰나 |
|---|---|---|---|
| 1 (새 논문 불필요) | **Riddick 2019 그림 4** — 한 단 내려서기·올라서기·제자리 디딤 중 발바닥 근건복합체(plantar MTU: 종골→중족지절) 길이 추정 곡선, 10명 (이미 받음) | 10.1098/rsif.2018.0680 | 입각기 길이 변화를 선 자세 길이 대비 변형률로 환산해 띠 색으로 사용. 족저근막 자체가 아니라 발바닥 근건복합체 길이(=아치 길이)의 대리치이므로 "아치 늘어남(근사)"으로 표기. |
| 2 (요청) | Hageman ER, Hall M, Sterner EG, Mirka GA. Medial longitudinal arch deformation during walking and stair navigation while carrying loads. Foot Ankle Int 2011;32(6):623-629 | 10.3113/FAI.2011.0623 | 17명, 걷기·계단 오르기·내려가기 중 아치 길이 늘어남·주상골 하강(입각기). 1번의 계단/걷기 비율을 점검하고, 곡선이 있으면 그대로 디지털화. |
| 3 (보조) | DiLiberto FE, Nawoczenski DA, Houck J. Ankle and midfoot power during walking and stair ascent in healthy adults. J Appl Biomech 2018;34(4):262-269 | 10.1123/jab.2017-0095 | 12명, 걷기 vs 표준 단·높은 단 오르기의 중족부 각도·파워(다분절 발). 올라서기 쪽 보강. |
| 3 (보조) | Gerstle EE, O'Connor K, Keenan KG, Cobb SC. Foot and ankle kinematics during descent from varying step heights. J Appl Biomech 2017;33(6):453-459 | 10.1123/jab.2016-0301 | 5·15·25 cm 내려서기, 7분절 발 모델의 후족·중족·전족 각도. 내려서기 쪽 보강(단 높이 효과). |

### 6-2. 걷기·달리기 뷰어의 체간·팔 색 (1절 ★★★ 그대로, 우선순위만 다시 정리)
| 순위 | 논문 | DOI | 왜 |
|---|---|---|---|
| 1 | Cappellini G, Ivanenko YP, Poppele RE, Lacquaniti F. Motor patterns in human walking and running. J Neurophysiol 2006;95(6):3426-3437 | 10.1152/jn.00081.2006 | 한 편으로 걷기·달리기의 체간(기립근·복근)과 어깨(삼각근·승모근 등) 32근육을 덮음 → 두 뷰어의 체간·팔을 한 번에. |
| 2 | Anders C, et al. Trunk muscle activation patterns during walking at different speeds. J Electromyogr Kinesiol 2007;17(2):245-252 (또는 2009 Eur J Appl Physiol 105:585, 106명) | 10.1016/j.jelekin.2006.01.002 · 10.1007/s00421-008-0938-9 | 체간 5근육 속도별 규준 곡선. 지금 뷰어의 정적 최적화(SO) 체간 색을 검증·보정. |
| 3 | Kuhtz-Buschbeck JP, Jing B. Activity of upper limb muscles during human walking. J Electromyogr Kinesiol 2012;22(2):199-206 | 10.1016/j.jelekin.2011.08.014 | 팔 근육(삼각근 전·후부, 광배근, 승모근, 이두·삼두) 걷기 곡선 — 팔 색의 가장 자세한 근거. |
| 4 | Saunders SW, Schache A, Rath D, Hodges PW. Changes in three dimensional lumbo-pelvic kinematics and trunk muscle activity with speed and mode of locomotion. Clin Biomech 2005;20(8):784-793 | 10.1016/j.clinbiomech.2005.04.004 | 달리기 2–5 m/s 체간(심부 포함) — 달리기 뷰어 체간 보강. |
| 5 | White SG, McNair PJ. Abdominal and erector spinae muscle activity during gait. Clin Biomech 2002;17(3):177-184 | 10.1016/s0268-0033(02)00007-4 | %MVIC라 "얼마나 세게"의 절대 수준(색 1.0 기준값) 설정에 사용. |
| 책 | Winter DA. Biomechanics and Motor Control of Human Gait, 2nd ed. 1991 — 부록 EMG 프로파일 표(척추기립근 포함) | — | 숫자 표라 디지털화 오차 없음. 해당 부록만 있어도 됨. |

### 6-3. 계단 네 뷰어의 체간·팔 색 (지금은 회갈색) — PubMed에서 찾은 후보
건강 성인의 계단 보행 중 체간·팔 EMG **시간 곡선**을 실은 논문은 드물고, 아래는 위상별 진폭이 대부분입니다(그 경우 위상별 평균값으로 거칠게 색칠).

| 순위 | 논문 | DOI | 비고 |
|---|---|---|---|
| 1 | Lamont EV, Zehr EP. Task-specific modulation of cutaneous reflexes expressed at functionally relevant gait cycle phases during level and incline walking and stair climbing. Exp Brain Res 2006;173(1):185-192 | 10.1007/s00221-006-0586-4 | 스테핑 밀 계단 오르기·평지·경사 걷기 중 **팔·다리·체간 EMG**를 주기 위상별 배경 EMG로 제시(반사 연구). 계단 중 팔 근육까지 덮는 유일한 후보. |
| 2 | Gou Y, et al. Spinal muscle characteristics during three different types of locomotion activities among college students with idiopathic scoliosis. BMC Musculoskelet Disord 2024;25:862 (OA) | 10.1186/s12891-024-07954-5 | 대조군 28명: 척추기립근 T6·T10·L3, 외복사근·복직근, 둔근 — 평지·계단 오르기·내려가기 %MVIC. 대조군 값만 사용. |
| 3 | Lee AY, et al. Effects of abdominal hollowing during stair climbing on the activations of local trunk stabilizing muscles. Ann Rehabil Med 2013;37(6):804-813 (OA) | 10.5535/arm.2013.37.6.804 | 건강 남성 20명, 계단 오르기 체간 6근육 %MVC(진폭). 일반 조건 값만 사용. |
| 4 | Vadez G, et al. Motor adaptations during stair ascent and descent in individuals with chronic primary low back pain. J Electromyogr Kinesiol 2026;86:103101 | 10.1016/j.jelekin.2025.103101 | 대조군 20명, 요추 고밀도 EMG를 오르기·내려가기 × 입각·유각으로 제시. 대조군 값만 사용. |

### 6-4. 제가 직접 받을 수 있는지 확인할 것 (요청 아님)
- Van Criekinge 2023 보행 데이터셋(등 근육 EMG 포함, 2절) — figshare에서 받을 수 있으면 걷기 체간 색을 "측정값"으로 바꾸는 별도 카드가 가능.

## 일어서기·앉기 논문 (2026-12-27 원문 확인)
| 논문 | DOI | 쓸 수 있는 것 |
|---|---|---|
| Hase K, et al. Exp Brain Res 2004;158:18-27 | 10.1007/s00221-004-1875-4 | **앉기** 시작의 근육 순서(12명), 척추기립근·내측광근·햄스트링·전경골근·비복근의 한 사람 곡선(그림 1A, mV). 카드 06에서 척추기립근 모양 비교에 **사용함**(`sit/ref/`). |
| Goulart FR, Valls-Solé J. Clin Neurophysiol 1999;110:1634-40 | 10.1016/s1388-2457(99)00109-1 | 일어서기에서 복근·요추 척추세움근·흉쇄유돌근·승모근까지 켜지는 시각(20명). 곡선과 %MVC는 없음. |
| Bryanton MA, Bilodeau M. Eur J Appl Physiol 2019;119:61-71 | 10.1007/s00421-018-3999-4 | 일어서기에서 **대둔근**을 포함한 %MVC와 시점(젊은 성인 11명). 일어서기 카드의 대둔근 추정을 견줄 기준. |
| Ullah S, et al. Bioengineering 2026;13:836 | 10.3390/bioengineering13070836 | 일어서기와 앉기의 대둔근·중둔근·광근·대퇴이두근 크기(최대 수축 대비, 대조군 15명). 카드 06에서 **사용함**. |
| Roldán-Jiménez C, et al. PLoS One 2015;10:e0141675 | 10.1371/journal.pone.0141675 | 5·10·30회 연속 일어서기에서 척추기립근·복직근 포함 8근육 %MVC 표(30명). 연속 동작 전체의 값이라 시점은 알 수 없음. |
| Burnett DR, et al. J Electromyogr Kinesiol 2011;21:610-5 | 10.1016/j.jelekin.2011.03.006 | 좌우 대칭 지수만 있음(곡선·크기 없음). |

아직 없는 것: 건강한 사람의 **앉기** 동안 척추기립근·대둔근 EMG를 여러 명 평균한 %MVC 곡선.

## 투구 논문 (2026-12-28 원문 확인)
| 논문 | DOI | 쓸 수 있는 것 |
|---|---|---|
| DiGiovine NM, et al. J Shoulder Elbow Surg 1992;1:15-25 | 10.1016/S1058-2746(09)80011-6 | 팔·어깨 29근육의 단계별 평균과 표준편차(투수 56명). 카드 07·08에서 **사용함**. |
| Escamilla RF, et al. J Appl Biomech 2018;34:377-385 | 10.1123/jab.2017-0211 | 프로 투수의 팔 각도별(오버핸드·쓰리쿼터·사이드암) 각도·속도·힘. 카드 07·08에서 **사용함**. |
| Escamilla RF, Andrews JR. Sports Med 2009;39:569-90 | 10.2165/00007256-200939070-00004 | 투구 단계별 근육 역할 설명. 카드 07·08에서 **사용함**. |
| Gowan ID, et al. Am J Sports Med 1987;15:586-90 | 10.1177/036354658701500611 | 프로와 아마추어의 어깨 근전도 차이. 카드 07·08에서 **사용함**. |

아직 없는 것: 투구 중 **다리 근전도** 원문(Campbell BM, et al. J Strength Cond Res 2010;24:964-71, 10.1519/JSC.0b013e3181cb241b; 초록만 확인), 몸통 근전도 곡선, 유명 선수의 몸 전체 움직임 측정값.
