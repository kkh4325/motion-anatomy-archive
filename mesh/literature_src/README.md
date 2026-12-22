# 발 안쪽 근육·족저근막 문헌 곡선 (뷰어 v11 자료)

여섯 뷰어의 피험자 중 누구도 발 안쪽(내재) 근육 EMG를 재지 않았고(근육 속에 가는 전극을 꽂아야 함), Rajagopal 2016 모델에는
발 내재근과 족저근막이 없습니다. 그래서 뷰어 v11은 **논문 그림에서 읽어 낸 다른 사람들의 평균 패턴**으로 발 안쪽 근육과
족저근막 띠의 색을 입히고, 화면 곳곳에 "이 사람 측정값이 아님"을 적습니다. 이 폴더가 그 원자료와 읽어 낸 방법입니다.

## 파일
| 파일 | 내용 |
|---|---|
| `foot_literature_digitized.json` | 읽어 낸 곡선(각 101점, 입각기/유각기 0–100 %) + 출처·축·정규화 설명. 뷰어용 파일은 `mesh/build_literature_foot.py`가 이것으로 만듭니다(`viewer*/literature_foot.json`). |
| `dig.py` | 그림 디지타이저: 축 틀·눈금 찾기, 색 마스크(빨강·파랑·초록·검정·회색), 열(column) 추적기(기울기 예측·틈 보정), 중앙값 곡선, 101점 재표본, 검사용 오버레이 PNG. |
| `run_dig.py` | 1차 추출: Kelly 2015 Fig. 4(EMG 줄), Kelly 2016 Fig. 4, Kelly 2018 Fig. 3, McDonald 2016 Fig. 3. |
| `run_dig_part2.py` | 2차 추출(틀을 손으로 지정): Riddick 2019 Fig. 2, McDonald 2016 Fig. 4, Caravaggi 2009 Fig. 8, Zelik 2015 Fig. 1. |

논문 PDF는 저작권 때문에 저장소에 넣지 않았습니다. 입력은 그림이 있는 쪽을 600 dpi로 렌더한 PNG(`pdftoppm -r 600 -f N -l N`)입니다.

## 출처 (PubMed에서 서지·DOI 확인)
| 키 | 논문 | 쓴 그림 | 뷰어에 쓴 곳 |
|---|---|---|---|
| `kelly2015` | Kelly LA, Lichtwark G, Cresswell AG. *J R Soc Interface* 2015;12:20141076. [doi:10.1098/rsif.2014.1076](https://doi.org/10.1098/rsif.2014.1076) | Fig. 4 EMG 줄 — 무지외전근(AH)·단지굴근(FDB)·족저방형근(QP), 걷기 1.25·달리기 2.78·3.89 m/s, 9명, 전체 시행 최대값 대비 % | 걷기 뷰어(걷기 1.25), 달리기 뷰어(3.89 m/s; 이 뷰어의 주자는 3.82 m/s) |
| `zelik2015` | Zelik KE, La Scaleia V, Ivanenko YP, Lacquaniti F. *Eur J Appl Physiol* 2015;115:691–701. [doi:10.1007/s00421-014-3056-x](https://doi.org/10.1007/s00421-014-3056-x) | Fig. 1 — FDB·FDHL(파랑), 단무지신근 EHB·단지신근 EDB(빨강), 4 km/h, 7명, % MC(25 % 눈금 막대로 환산, 기준선 = 곡선 최저점) | 걷기 뷰어의 EHB·EDB (두 논문에 함께 있는 FDB 최대값 비율로 Kelly 척도에 맞춘 **근사값**) |
| `riddick2019` | Riddick R, Farris DJ, Kelly LA. *J R Soc Interface* 2019;16:20180680. [doi:10.1098/rsif.2018.0680](https://doi.org/10.1098/rsif.2018.0680) | Fig. 2 — 가자미근·FDB·AH, 제자리 디딤/26 cm 한 단 내려서기/올라서기, 10명, 입각기만, 피험자별 세 조건 최대 대비 | 계단 내려가기 I·II(내려서기), 오르기 I·II(올라서기). 유각기 자료 없음 |
| `mcdonald2016` | McDonald KA, Stearne SM, Alderson JA, et al. *PLoS One* 2016;11:e0152602. [doi:10.1371/journal.pone.0152602](https://doi.org/10.1371/journal.pone.0152602) | Fig. 4 — 신발 착용 달리기 2.7 m/s 족저근막 변형률(%), 앞발 착지(FFS)·뒤꿈치 착지(RFS) 집단; Fig. 3 — 맨발/신발/깔창 합산 변형률; 18명 | 달리기 뷰어 족저근막 띠(FFS·RFS 평균, 색 최대 2 %) |
| `caravaggi2009` | Caravaggi P, Pataky T, Goulermas JY, Savage R, Crompton R. *J Exp Biol* 2009;212:2491–2499. [doi:10.1242/jeb.025767](https://doi.org/10.1242/jeb.025767) | Fig. 8 — 걷기 중 족저근막 전체 장력(체중 배수), 윈들러스 운동학 모델, 3명 | 걷기 뷰어 족저근막 띠(색 최대 1.6 BW) |
| (기록만) `kelly2016`, `kelly2018` | Kelly 2016 *J R Soc Interface* 13:20160174 [doi:10.1098/rsif.2016.0174](https://doi.org/10.1098/rsif.2016.0174) (3.89 m/s 신발/맨발, 16명); Kelly 2018 *Med Sci Sports Exerc* 50:98–108 [doi:10.1249/MSS.0000000000001420](https://doi.org/10.1249/MSS.0000000000001420) (2.8 m/s 맨발, 13명) | Fig. 4 / Fig. 3 FDB·AH·MG·SOL | 뷰어 색에는 쓰지 않고 `variants`로 보관(신발·착지법 비교용) |

Chen 2019(유한요소, 1명)와 Farris 2019(발가락 신경 차단)는 수치만 카드 본문에 인용하고 곡선은 읽지 않았습니다.

## 읽어 낸 방법과 오차
1. 그림 쪽을 600 dpi로 렌더 → 축 틀(검은 사각형)과 눈금을 자동 검출(`find_frames`, `ticks_x/ticks_y`), 실패하면 틀을 손으로 지정(Riddick은 배경 음영 사각형, McDonald Fig. 4는 보조 눈금 0.2 % 간격).
2. 곡선 색 마스크 → 열마다 픽셀 덩어리를 찾아 이전 값과 기울기로 다음 점을 예측하며 따라감(`track`). 오차 막대·세로선·범례는 마스크에서 지우거나 건너뜀. 두 곡선이 겹쳐 가려진 구간(McDonald FFS)은 위에 그려진 곡선 값으로 메움.
3. 픽셀 → 축 값으로 바꾸고(선형 보정) 9점 이동평균 뒤 101점으로 재표본. Kelly 그림의 x축은 발 떼기→발 닿기→발 떼기라 접지(FC) 위치(음영 시작)에서 둘로 잘라 유각기·입각기로 나눔. Zelik은 발꿈치 최대 전진 시점에서 시작하는 보폭이라 stance|swing 막대로 자름.
4. 검증: 오버레이 PNG를 눈으로 확인, 논문 본문·표의 최대값과 대조(McDonald Table 1: 맨발 2.12/신발 1.85/깔창 0.64 % ↔ 읽은 값 2.09/1.82/0.61; Caravaggi 본문 1.5 BW ↔ 1.53; Riddick 곡선 위치를 색 마스크 좌표로 재확인).
5. 읽기 오차는 축 범위의 약 2–3 %. 무엇보다 **평균 곡선**이라 개인차(논문 음영 띠는 표준편차)가 큽니다. 환자 교육용이며 진단·연구용이 아닙니다.

## 뷰어에서 쓰는 방식
- 각 곡선을 이 피험자의 입각기 비율(`meta.stance_frac`)에 맞춰 입각기 0–100 %, 유각기 0–100 %로 펼침. 왼발은 반주기 뒤.
- 색 1.0 기준(`full`): Kelly·Zelik 100 %, Riddick 1.0(피험자별 최대), McDonald 2 % 변형률, Caravaggi 1.6 BW. 계단 뷰어의 유각기처럼 자료가 없는 구간은 '자료 없음' 색.
- 족저근막 띠는 BodyParts3D에 메시가 없어 발뼈 치수로 만든 합성 띠(`mesh/bind_skin.py`의 `synth_plantar_fascia`)입니다. 종골 결절에서 다섯 갈래로 갈라져 중족골두를 지나 발가락 밑마디까지 이어지고, 발가락이 젖혀질 때 늘어나는 것(윈들러스)이 보이도록 끝부분은 발가락 뼈에 묶었습니다.
