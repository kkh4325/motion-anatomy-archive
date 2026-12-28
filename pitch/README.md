# 야구 투구 카드 (Card 07 `pitch` 오타니형 · Card 08 `pitch2` 야마모토형)

OpenBiomechanics Project(OBP, Driveline Baseball)의 익명 대학 투수 두 명의 직구 한 개씩을 OpenSim으로 다시 계산한 카드와 뷰어입니다.
- **오타니형** `2859_2`: 팔 각도(수평에서 34°)가 오타니 쇼헤이의 공개 수치(약 33~35°)와 비슷해서 골랐습니다. 185 cm, 94 kg, 91.5 mph.
- **야마모토형** `2965_2`: 야마모토 요시노부의 영상 정지 화면 2장(앞발을 내딛는 장면)에서 뽑은 관절 위치와 가까운 투수(오른손 78명 중 10위) 가운데, 몸이 앞으로 나가는 속도(3.27 m/s, 상위 21%)와 상체를 덜 숙이는 점(29°, 하위 30%)을 보고 골랐습니다. 팔 각도는 41°(공개 수치 약 41~47°)입니다. 185 cm, 87 kg, 86.6 mph로 야마모토(178 cm, 80 kg, 95.4 mph)보다 크고 공은 느립니다. 앞무릎은 야마모토보다 훨씬 높이 듭니다. 처음에 쓴 `3248_2`는 체격과 구속이 더 가까웠지만 상체가 옆으로 많이 기울고(25°, 상위 20%) 전진이 느려(하위 30%) 바꿨습니다.

**두 선수의 측정값이 아니며, 선수·구단과 관계가 없습니다.** 투수별 파일 이름, 체격, 구간은 `trials.json`, 카드와 뷰어의 문구는 `pitcher_types.py`에 있습니다. 스크립트는 환경 변수 `GC_PK`(기본 `pitch`, 야마모토형은 `pitch2`)로 투수를 고릅니다.

## 라이선스 (저장소의 다른 자료와 다름)
- OBP 자료는 **CC BY-NC-SA 4.0**입니다. 여기서 나온 `card_data_pitch.json`, `card_pitch/`, `viewer_pitch/motion.json`, `viewer_pitch/scene.json`, `trunk/so_pitch.json`과 이름이 `pitch2`인 같은 파일들, `pitch/*.json`, `rajagopal_sim/**/*pitch*`도 같은 조건을 따릅니다: 출처 표시, 비영리, 동일조건변경허락.
- 제공자의 안내에 따르면 비영리 조건은 이윤을 목적으로 하는 개인사업자에게도 적용되고, 프로 스포츠 구단이나 금융 분석 회사의 직원·계약자·주요 주주는 별도 서면 허가 없이 어떤 용도로도 쓸 수 없습니다. 원문: https://openbiomechanics.org
- 바꾼 것: 마커 이름과 축, 구간과 시간 축, 관절각·모멘트·근활성을 이 저장소의 모델로 다시 계산함.
- 근육·뼈 모양 파일(`muscles_mesh.json`, `muscles_skin.json`, `collision.json`)은 BodyParts3D 파생물로 CC BY-SA 2.1 JP입니다. 스크립트(`*.py`)는 MIT입니다.
- 원자료(C3D, CSV)와 논문 PDF는 저장소에 없습니다. 비영리 조건 때문에 한 파일로 묶는 오프라인 뷰어도 만들지 않습니다.

## 다시 만드는 순서
야마모토형은 먼저 `export GC_PK=pitch2`를 하고, 아래에서 인수로 쓰는 `pitch`를 `pitch2`로 바꿉니다.
1. OBP에서 `pitching_c3d.zip`과 `baseball_pitching/data`(full_sig, poi, metadata)를 받아 저장소 밖에 풉니다.
2. `python3 -I pitch/export_obp.py <c3d 폴더> <signals 폴더>` : 마커·반력·사건 시각.
3. `python3 pitch/make_scale_ik_pitch.py` → `python3 pitch/check_ik_pitch.py <signals>` : 어깨 축을 바꾸고 빗장뼈·견갑골 움직임을 더한 모델, 크기 맞춤, IK.
4. `python3 pitch/make_dynamics_pitch.py` → `python3 rajagopal_sim/run_pipeline_pitch.py rra` → `python3 pitch/check_rra_pitch.py 2 x` : 공의 힘, RRA 2회, 근력 보정, Lai 2017 근육 값, ID.
5. `python3 trunk/transplant_trunk.py pitch` → `python3 pitch/run_so_pitch.py` → `python3 trunk/so_summary.py pitch` : 다리·몸통 정적 최적화(네 구간을 나눠 동시에).
6. `python3 pitch/arm_moments.py <signals>` : 팔꿈치 내반 모멘트 검산.
7. `python3 pitch/build_literature_pitch.py` : DiGiovine 1992 표 1 → 팔·어깨 문헌 색.
8. `python3 pitch/build_card_data_pitch.py <signals> <poi.csv>`
9. `sh trunk/build_pitch_viewer.sh` → `python3 trunk/merge_motion.py pitch` → `python3 pitch/build_card_pitch.py`

## 알아 둘 한계
아래 수치는 오타니형입니다. 야마모토형의 값은 `card_data_pitch2.json`의 `simulation`, `leg_reserve_Nm`, `so_saturation`, `varus_check`에 있습니다.
- CMC는 앞다리를 가장 높이 든 자세(0.87 s)에서 풀리지 않았습니다. 다리와 몸통은 정적 최적화 결과만 씁니다.
- 정적 최적화 585개 순간 중 4개는 풀리지 않았고, 앞발이 닿을 무렵과 공을 놓은 뒤에는 근육의 30~36 %가 상한에 닿습니다. 앞다리 고관절 모음·벌림의 보조 토크가 최대 185 N·m, 허리가 최대 172 N·m입니다. 켜지는 순서만 보고 크기는 쓰지 마세요.
- 잔차 모멘트는 RMS 61~97 N·m로 걷기보다 훨씬 큽니다.
- 공의 힘은 손목과 손가락 마커에서 0.16 m 앞으로 늘린 점에 실었습니다. 손가락 끝으로 옮기면 팔꿈치 내반 모멘트 최대가 3~6 % 커집니다. 뷰어의 공은 손가락 끝에 그렸습니다.
- 팔꿈치 내반 모멘트의 자체 계산은 136 N·m로 제공자 값(116 N·m)보다 18 % 큽니다. 카드에는 제공자 값을 씁니다.
- 야마모토형 자료는 공을 놓은 뒤 0.22초에서 끝납니다. 감속과 마무리를 나누는 시각은 오타니형의 감속 시간(119 ms)을 그대로 썼습니다.
- 정적 최적화는 네 구간을 따로 시작하는데, 시작 순간에 허리 근육 다발 하나(장늑근 L4)의 길이가 풀리지 않는 시각이 있어 야마모토형은 나누는 시각을 `so_splits`로 정했습니다.
- 뒷발 반력판을 수평으로 볼지 기울어진 것으로 볼지는 몸 질량중심의 움직임과 맞춰 정했습니다. 야마모토형에서는 수평으로 볼 때 앞뒤 방향 오차가 0.53 cm, 기울이면 0.65 cm였습니다.
- 머리와 목은 그림에서만 따로 움직입니다(`head_motion.py`, 뷰어 v14). `build_pitch_viewer.sh`로 뷰어를 다시 내보낸 뒤 `GC_PK=<키> python3 -I pitch/head_motion.py <투수의 c3d 폴더>`, 이어서 `trunk/merge_motion.py` 순서로 실행합니다.
