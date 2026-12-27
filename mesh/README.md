# 실제 해부 메시(BodyParts3D) 근육 파이프라인

뷰어(`viewer/index.html`)의 "실제 근육 메시" 모드는 BodyParts3D(DBCLS, CC BY-SA 2.1 JP)의 해부 메시를
Rajagopal 2016 모델의 뼈대에 맞춘 뒤 OpenSim이 계산한 근육 경로/뼈 자세를 따라 변형한다.

## 단계
1. `rest_bones.py` — 모델 뼈 메시(`viewer/scene.json`)를 기본 자세의 지면 좌표로 펼쳐 `rest_bones.npz`로 저장.
2. `register.py` — 하지 BodyParts3D 뼈(골반·대퇴·경골·거골·종골)를 뼈마다 스케일 포함 ICP로 정합 → `bone_transforms.json`.
   `register_torso.py` — 몸통(척추·늑골·흉골·견갑골·쇄골·두개골)과 상완골·척골·요골·손을 같은 방식으로 정합해 추가.
   RMS 오차: 골반 7.2 mm, 대퇴 3.8, 경골 6.7, 몸통 10.8(척추 3–9, 늑골 14), 상완 4.0, 척골 1.8, 요골 2.2, 손 4.3(강체).
3. `bind_muscles.py` — 하지 근육 31개 + 아킬레스건: 정점을 가장 가까운 OpenSim 근육 선의 국소 좌표(경로 위치 s, 반경 방향 u·w, 접선 a)로
   표현하고 양끝은 기시·정지 뼈에 강체로 섞음 → `viewer/muscles_mesh.json`.
4. `sdf.py` + `bind_collision.py` — 대퇴골·경골·슬개골(양쪽)의 부호 거리장(4 mm 격자, 뼈 좌표계)과, 각 근육 정점이 뚫을 수 있는
   후보 뼈(휴식 자세에서 6 cm 이내, 그 뼈에 강체 부착되지 않은 정점)와 허용 깊이(min(휴식 거리, 1 mm))를 계산 → `viewer/collision.json`.
   뷰어는 매 프레임 정점을 변형한 뒤 후보 뼈의 SDF를 삼선형 보간으로 읽어 허용 깊이보다 깊으면 기울기 방향으로 밀어낸다(최대 3회 반복).
   검증(헤드리스 크롬, 0.48–1.78 s 27프레임): 1 mm 넘게 뼈 안에 들어간 정점 평균 312개(최대 513, 최대 깊이 17.8 mm) → 0.4개(최대 2, 3.1 mm).
5. `bind_skin.py` — 모델에 근육 경로가 없는 구조: 체간·어깨·팔 근육(승모근·삼각근·대흉근·광배근·척추기립근·복근군·회전근개·상완·전완 등),
   하지 보충 구조(치골근·대퇴방형근·슬와근·족척근·장경인대·서혜인대·백선), 발 내재근 7종, 그리고 BodyParts3D에 없는 **족저근막 띠**를 발뼈 치수로 합성(`synth_plantar_fascia`: 종골 결절→중족골두→발가락 밑마디 다섯 갈래, 발바닥 근육·뼈의 바닥면 1.5 mm 아래, 끝은 toes 몸체에 묶여 윈들러스가 보임). 정점마다 가장 가까운 두 뼈(거리 역제곱 가중)에
   선형 블렌드 스키닝으로 묶는다(활성도 없음 → 회갈색, 인대·건은 상아색). 몸통·팔의 표시용 뼈도 BodyParts3D 메시로 교체 → `viewer/muscles_skin.json`.
6. `patch_viewer_v5.py` — v4 뷰어(`viewer/index_v4_backup.html`)에 위 데이터를 읽는 코드를 삽입해 `viewer/index.html`을 만든다.
7. `patch_viewer_v6.py` — v5 뷰어(`viewer/index_v5_backup.html`)에 환자 교육용 기능을 더해 `viewer/index.html`을 만든다.
   - 근육군 강조: `aHi` 정점 속성으로 고른 근육군(엉덩이 펴기·다리 앞으로 당기기·골반 옆 잡기·다리 모으기·무릎 펴기·무릎 굽히기·발끝 밀기·발 들기·충격 흡수·다리 보내기·몸통·팔·발, 13군)만
     색을 남기고 나머지는 회색(셰이더에서 mix). 하지 OpenSim 근육은 이름으로, 체간·상지 메시는 `muscles_skin.json`의 이름으로 묶는다.
   - 핵심 순간 6개(발뒤꿈치 닿기 3% · 한 다리로 서기 25% · 발끝으로 땅 밀기 52% · 발 들어 앞으로 보내기 74% · 내려놓기 전 속도 줄이기 90% · 몸통 세우기 50%):
     누르면 그 주기 지점에서 멈추고 근육군·시점을 함께 바꾼다. % 기준은 오른발 접지(RFS1) 기준 주기.
   - 환자 설명 모드(`body.simple`): 분석 패널과 기술 조작을 숨기고 큰 글씨 설명 패널(위상 설명·강조 근육 목록·순간 버튼)을 띄우며 0.25배속으로 바꾼다.
   - 장면 링크: 주소의 `#` 뒤 한 토큰(붙임표로 연결)으로 상태를 적는다. 예 `#simple-kmstand`, `#p25-ghipabd-vfront-s25-play`.
     claude.ai 아티팩트는 `#이름` 형태의 해시만 통과시키므로 `key=value`나 `?query`는 아티팩트에서 쓰지 않는다(오프라인 파일에서는 `?pct=25&group=hipabd&mode=simple`도 됨).
     '링크 복사' 버튼은 클립보드에 쓰고, 막혀 있으면 주소를 담은 상자를 띄운다. hashchange에도 반응한다.
8. `build_offline.py` — `viewer/index.html`에 three.min.js와 JSON 5개를 `<script type="application/json">`으로 인라인해 `dist/gait_viewer_offline.html`(약 17 MB) 하나로 묶는다.
   뷰어의 로더는 인라인 데이터가 있으면 그것을, 없으면 fetch를 쓴다. 인터넷 없는 진료실·태블릿용.

9. `../rajagopal_sim/run_pipeline_run.py` — 같은 저장소의 예제 **달리기** 시행(보행과 다른 피험자, 체중 73.4 kg·키 1.78 m, 트레드밀 약 3.8 m/s; 마커 100 Hz·지면반력 1000 Hz·표면 EMG 11채널 1000 Hz)에 보행과 같은 파이프라인을 돌린다
   (Scale → IK → RRA ×3 → 근력 1.04배 보정 → CMC → ID). 오른발 접지 0.863 s → 다음 접지 1.546 s(주기 0.683 s, 입각기 35.1%), CMC 창 0.86–1.535 s로 한 주기를 이어 붙임 없이 덮는다.
   품질: IK 마커 RMS 1.45 cm; RRA3 잔차 RMS 힘 0.5/4.9/1.0 N·모멘트 14.4/12.1/15.1 N·m; CMC 잔차 RMS 힘 2.8/8.1/4.3 N·모멘트 15.1/11.2/15.9 N·m(최대 42.6), 예비 토크 최대 31 N·m(왼 고관절 회전), 좌표 추적 오차 ≤1.1°.
10. `../emg/process_emg_run.py`, `../emg/validate_emg_cmc2.py` — 달리기 EMG 11채널(30–450 Hz 대역통과 → 정류 → 6 Hz 저역통과 → 시행 최대값 정규화)과 CMC 비교.
    r: 대둔근 0.73, 전경골근 0.59, 외측 비복근·중둔근·대퇴이두근 0.38–0.39, 가자미근 0.34, 내측 비복근 0.25, 내·외측광근 0.23, 대퇴직근 −0.41, 내측 슬괵근 −0.55(중앙값 0.34; 보행 0.43).
    CMC가 EMG보다 40–150 ms 늦다(전기역학적 지연 + 0.68 s의 짧은 주기). 대퇴직근·슬괵근·광근의 CMC 크기는 환자 설명에 쓰지 않는다(카드에 표시).
11. `../trunk/transplant_trunk.py` → `fix_states.py` → `so_summary.py` — **체간 근활성(모델 추정)**. Rajagopal 2016에는 요추 근육이 없어, ross-wilkinson/opensim-model-fullBodyMuscleActuated(MIT)의
    `cyclistFullBodyMuscle.osim`(Rajagopal/Lai 하지 + Bruno 2015·Allaire 2020 체간 + Saul/McFarland 팔)에서 골반·천골↔척추를 건너는 요추·복부 근다발 166개(장늑근 24, 최장근 34, 다열근 38, 외복사근 6, 내복사근 12,
    요방형근 26, 대요근 22, 복직근 2, 복횡근 2)를 스케일된 모델에 이식한다(경로점은 중립 자세에서 고정하고 Scale 배율로 축소·확대, 최적 섬유 길이·건 길이·Fmax도 배율 적용, Thelen2003Muscle; 광배근 제외).
    RRA 운동학 + 지면반력으로 AnalyzeTool 정적 최적화(활성도² 최소화, CMC 액추에이터 세트 그대로)를 돌려 다리 80근육 + 체간 166다발의 활성도를 얻는다.
    결과: 보행 — 요추 예비 토크 ≤0.4 N·m, 기립근 최대 0.08(접지 직후·반대발 접지 직후 두 번), 복근 ≤0.08, 다리 근육 SO–CMC 상관 중앙값 0.83(n=76).
    달리기 — 요추 예비 토크 최대 신전 3.0·측굴 4.7·회전 8.8 N·m, 최장근 왼 0.34(15%)·오른 0.20(62%), 다열근 0.11–0.14, 내복사근 0.46/0.22, 복직근 0.50/0.32, 복횡근 0.51/0.33, 요방형근 ≤0.04, 다리 SO–CMC 상관 중앙값 0.81(n=80).
    각 발 접지 뒤 반대쪽 기립근이 더 크게 켜진다(걷기는 같은 쪽). Saunders 2005·Cappellini 2006의 달리기 체간 EMG와 정성적으로 같은 방향이지만 **측정 EMG로 검증한 값이 아니다**.
    한계: 요추 관절이 하나(골반–몸통)라 분절별 분담이 없음, 근다발 경로를 중립 자세에서 고정, 복압·수동 조직·호흡 성분 없음, 활성도² 최소화는 길항근 동시수축을 과소평가. 색의 상대적 타이밍만 설명에 쓰고 크기 비교는 피할 것.
12. `../trunk/merge_motion.py` + `patch_viewer_v7.py` — 뷰어 v7(`viewer/index_v6_backup.html` → `viewer/index.html`): `motion.json`에 `meta`(제목·위상·핵심 순간·근육군 설명·카드 링크), `activation_so`(다리 80근육),
    `skin_act`(체간 피부 메시 18개의 SO 활성도; 극근은 최장근 값을 대신 씀)를 넣고, 뷰어는 이 메타로 제목·위상·핵심 순간·꼬리말을 그린다(메타가 없으면 v6 보행 기본값).
    활성도 소스에 **SO(모델 추정)**가 추가돼 체간 메시에 색이 들어간다(장면 코드 `srcso`; 호버 문구에 "모델 추정"을 표시). `../trunk/build_run_viewer.sh`가 달리기 모델로 1–5단계를 다시 돌려 `viewer_run/`을 만든다.
    `../build_card_data.py walk|run` → `card_data_*.json`, `../build_cards.py <달리기 뷰어 URL> <달리기 카드 URL>` → 보행 카드 v0.3(`index.html`)·달리기 카드(`card_run/index.html`).
13. `build_offline.py [뷰어 폴더] [출력 파일] [제목]` — 보행(`dist/gait_viewer_offline.html`)과 달리기(`dist/run_viewer_offline.html`) 오프라인 단일 파일(각 약 17 MB). `build_site.py`가 두 동작을 `dist/site`(gait/, run/)와 zip으로 묶는다.

검증(헤드리스 크롬, v6 기준): 콘솔 오류 0, 근육군 정의의 이름 누락 0, 핵심 순간 6개 토큰 왕복(buildToken→parseState) 일치, hashchange 반영, 오프라인 파일은 네트워크 요청 0으로 동작, setTime 약 12 ms/프레임.
v7 검증: 보행·달리기 뷰어 모두 콘솔 오류 0, 핵심 순간 토큰 왕복 일치, `srcso` 딥링크로 SO 소스 진입, 무릎 관통 최악 1.1 mm(보행)·2.5 mm(달리기, 정점 3개); 두 카드 콘솔 오류 0, 빈 자리표시 링크 0.

## 계단 내려가기 (Card 03) — 공개 데이터셋을 쓰는 경우의 추가 단계
Camargo 등 2021(Mendeley Data, CC BY 4.0) 피험자 AB25의 Stair_4 시행으로 만들었다. 원본 .mat(MATLAB 테이블)은 `stairs/mcos_table.py`로 읽는다.
1. `stairs/export_camargo.py <stair_dir> Stair_4_R_01_05` — 실험실 좌표를 OpenSim 세계 좌표(x 진행, y 위)로 돌리고 마커 .trc(동작·정적), 반력 .mot(힘 20 Hz 저역통과, 압력중심은 판 모멘트에서 계산), `stairs/stairs_events.json`(접지·이지, 계단 치수, 반력판이 없는 단의 **대체 반력** 정보)을 쓴다. 반력판이 없는 디딤면(2·4단)은 같은 피험자가 3단 판을 같은 발로 디딘 다른 시행의 스탠스를 마커 접지·이지에 맞춰 시간 정규화하고 압력중심을 발 좌표계로 옮겨 넣었다. 같은 방법으로 측정된 1단 스탠스를 재구성해 오차를 스스로 검사한다(수직력 RMS 6% BW).
2. `emg/process_emg_stairs.py` — 11채널(오른쪽) 포락선, 내려가기 구간 최대로 정규화.
3. `stairs/make_scale_ik.py` — 정적 시행 마커로 Scale(몸통 마커가 없어 몸통·팔은 다리 배율 평균, 요추·어깨 잠금) → IK. 체질량은 평지 보행 수직 반력에서 추정(RRA가 다시 보정).
4. `stairs/make_dynamics.py` → `rajagopal_sim/run_pipeline_stairs.py` — RRA ×3 → Handsfield 2014 근력 보정 → CMC → ID.
5. `trunk/transplant_trunk.py stairs` → `trunk/so_summary.py stairs` — 체간 SO는 요추를 풀고 약한 예비 액추에이터를 더해 돌리되, 몸통이 고정된 모델이라 **참고용**으로만 카드에 싣고 뷰어에는 색칠하지 않는다.
6. `emg/validate_emg_cmc2.py stairs` → `build_card_data.py stairs`(McFadyen & Winter 1988 5위상: 반대발 이지, 골반 수직 속도, 발끝 마커로 경계 계산) → `trunk/build_stairs_viewer.sh`(내보내기 + 메시 바인딩) → `trunk/merge_motion.py stairs`(뷰어 meta: 계단 치수 `meta.stairs`, 핵심 순간, 위상 설명) → `build_cards.py`.
7. 뷰어 v8(`mesh/patch_viewer_v8.py`)은 `meta.stairs`가 있으면 단을 그리고 카메라를 골반 높이로 따라가며 반력 화살표를 디딤면 높이에 그린다. 걷기·달리기 뷰어는 영향 없음.

8. **상지 합성 동작(보기 전용)** — `stairs/synth_upper.py`: 이 데이터셋에는 몸통·팔 마커가 없어 역학 계산은 요추·어깨를 잠근 채 했다. 뷰어에서만 자연스럽게 보이도록, 잠금을 푼 모델 사본(`subject_stairs_viz.osim`)과 요추·팔 열만 바꾼 상태 파일(`cmc_states_upper.sto`)로 몸통·팔 뼈의 변환만 다시 계산해 `motion.json`의 `bodies`에 넣고, 계산에 쓴 고정 자세는 `bodies_fixed`에 남긴다(뷰어의 '팔·몸통 합성 동작' 체크로 전환, `motion.upper_body.synthetic=true`로 표시). 몸통은 앞으로 6° 기울인 채 골반 기울기를 상쇄해 세우고(측굴 70%·회전 50% 상쇄), 팔은 같은 쪽 다리와 반대 위상으로 흔든다(굴곡 −3~15°, 외전 8°, 팔꿈치 20~32°). 수치·근육 경로·활성도에는 영향이 없다. `trunk/merge_motion.py stairs`보다 먼저 실행한다(merge는 `motion_pre_so.json`에서 다시 만든다). 측정 자료를 쓰려면: RRA에서 요추를 풀고 약한 추적으로 몸통 각도를 추정(옵션 B)하거나, 상지 마커가 있는 계단 데이터셋을 쓴다(옵션 C).

## 계단 내려가기 II (Card 03b) — 몸통·팔 마커가 있는 공개 데이터셋(Lencioni 2019)
Lencioni 등 2019(Sci Data 6:309, figshare 컬렉션 10.6084/m9.figshare.c.4494755, CC BY 4.0) 피험자 Subject22의 StepDown 시행 49(두 단 나무 계단, 단 높이 18 cm·첫 단 디딤판 38 cm, 반력판은 첫 단 아래 하나, LAMB 마커 29개: 뺨 2·C7·등·어깨 2·팔꿈치 2·손목 2 + 하지 18, 오른쪽 EMG 8채널)로 만들었다. 원본은 피험자별 .mat 구조체(`stairs_lencioni/inspect_mat.py`, `survey_stepdown.py`로 훑어봄). Camargo 카드와 다른 점만 적는다.
1. `stairs_lencioni/export_lencioni.py` — 실험실 좌표를 OpenSim 세계 좌표로(x_w = X0 − x_lab, y_w = y_lab − Y0, z_w = Z0 − z_lab, 오른쪽 +z), 마커 .trc(동작·기립), 오른발 반력 .mot(압력중심은 반력판 평면에서 단 윗면으로 보정: P = P_판 + h·(Fx,0,Fz)/Fy, h = 0.18 m), `stairs2_events.json`(사건은 마커·반력으로, 저자 보고 시공간 변수·관절각도 함께 저장). 한 시행은 반력판 접지에서 시작하므로 주기 앞에 여유 구간이 없다.
2. `emg/process_emg_stairs2.py` — 8채널 포락선(20–350 Hz 대역, 정류, 저역통과), 한 시행에 한 걸음뿐이라 **걸음 안 최대**로 정규화.
3. `stairs_lencioni/make_scale_ik_stairs2.py` — 모델 마커 위치를 피험자 기립 자료에서 정의한다(데이터셋의 Toe1은 엄지 발끝, Heel은 복사뼈 높이의 뒤꿈치 마커라 일반 마커 세트와 다름; 처음에 이것을 발허리 마커로 두었을 때 발 배율 1.37·골반 경사 +22°가 나왔던 것이 원인). 정적 맞춤은 해부학적 마커만(FH·허벅지·정강이 마커는 가중 0.2), 분절 배율은 좌우 평균, 상완은 어깨 마커가 C7보다 5 cm 아래라 1.03으로 수동 지정. IK는 요추 3자유도·어깨·팔꿈치 자유(손목만 마커가 없어 고정). 마커 RMS 1.25 cm. 저자들의 LAMB 관절각(같은 시행)과 기립 자세 기준으로 비교하면 고관절 RMS 1.5°, 무릎 2.1°, 발목 4.7°, 골반 경사 0.9°(원시 오프셋 무릎 +9°·발목 +32°는 관절 좌표계 정의 차이).
4. `stairs_lencioni/reconstruct_left_grf.py` — 반력판이 하나라 왼발 반력을 **전신 질량중심 가속도**(IK + 모델 질량 분포, 6 Hz 저역통과)로 재구성한다: F_왼 = m(a_COM+g) − F_오른(왼발 접지 구간, 이지 전 60 ms·접지 후 50 ms 코사인 페이드), 압력중심은 2단에서는 발 앞부분(엄지·5번 발허리 중점), 바닥에서는 측정한 오른발 압력중심 궤적을 발 좌표계로 옮겨 넣고 자유 모멘트 0. 같은 식을 오른발 단독 지지 구간에 적용해 측정값과 비교(수직력 RMS 3.1% BW, 앞뒤 2.8%, 좌우 1.2%). `rajagopal_sim/ExpData/grf_stairs2.mot`에 좌우 18열.
5. `stairs_lencioni/make_dynamics_stairs2.py` → `rajagopal_sim/run_pipeline_stairs2.py` — RRA ×3(요추·어깨·팔꿈치 과제 포함, 질량 변화 합 0.3 kg) → Handsfield 2014 근력 보정(실측 키 1.74 m·체중 71 kg, 0.974배) → CMC(10분) → ID. 잔차: 힘 RMS ≤ 2.9 N, 모멘트 RMS MX 28·MZ 19 N·m(양발 지지 구간의 재구성 반력과 관련), 예비 토크 최대 6.4 N·m, 추적 RMS ≤ 0.6°.
6. `trunk/fix_states.py` → `emg/validate_emg_cmc2.py stairs2`(장비골근 PL ↔ perlong 추가) → `build_card_data.py stairs2` → `trunk/transplant_trunk.py stairs2`(요추는 측정 움직임이므로 잠금 해제 없이 그대로 SO) → `trunk/so_summary.py stairs2` → `build_card_data.py stairs2` 재실행 → `trunk/build_stairs2_viewer.sh` → `trunk/merge_motion.py stairs2`(핵심 순간의 EMG 최대 시점은 데이터에서 계산) → `build_cards.py`(`build_card_stairs2_section.py`를 불러 `card_stairs2/index.html` 생성; 아티팩트 주소는 `stairs_lencioni/artifact_urls.json`).
7. 뷰어는 v8 그대로(`meta.stairs`에 두 단 치수). `bodies_fixed`가 없으므로 상지 합성 토글은 자동으로 숨고 몸통·팔은 측정값대로 움직인다. 허리·배 색은 SO(모델 추정, 체간 EMG 없음), 팔 근육은 활성도 없음.

## 계단 오르기 I (Card 04) — 내려가기 I과 같은 사람·같은 시행의 오르기 구간
Camargo 2021 피험자 AB25의 같은 시행 Stair_4_R_01_05에서 **오르기 구간**을 잘라 썼다(내려가기 I과 같은 계단: 단 높이 18.3 cm·디딤판 26.2 cm, 5단+상단 플랫폼). 계단 오르기 II(몸통·팔 마커 포함, Lencioni Subject22)는 아래 절.
1. `stairs_up/survey_ascent.py` — 오르기 구간의 오른발·왼발 접지(마커 접촉 보정 기준)와 반력판 순서를 조사해 주기 후보를 고른다.
   첫 주기(바닥→1단→3단)는 평지에서 계단으로 들어가는 전환 구간(골반 전진 0.687 m, 두 디딤판 0.524 m보다 큼)이라 제외하고, **정상 상태인 3단 접지 → 5단 접지** 주기를 썼다(`ASCENT_CYCLE=3,5`).
2. `stairs_up/export_camargo_up.py <stair_dir> Stair_4_R_01_05` — 내려가기 I과 같은 실험실→세계 좌표 변환에 **y축 180° 회전**을 더했다(x→−x, z→−z).
   오르기는 실험실에서 −x로 진행하는데 Rajagopal 모델의 `pelvis_rotation` 범위가 ±90°라 IK가 모델을 그쪽으로 돌리지 못했기 때문(첫 시도 골반 회전 −89.99°에 고정, 마커 RMS 9.8 cm → 회전 후 1.64 cm).
   계단 치수(`meta.stairs`)도 같이 거울상으로 쓰고 뷰어에 `dir:-1`을 줘서 단이 오른쪽으로 올라가게 그린다.
   마커 원자료 정제 3단계(`export_camargo_up.py`): 허벅지 판 앞·뒤 마커 라벨이 몇 프레임씩 바뀌는 구간은 무릎이 굽은 동안 발목 마커 쪽을 뒤로 보고 해부학적으로 고치고, 한두 프레임 튐(양쪽 ASIS 약 5 cm 등)은 7프레임 이동 중앙값에서 20 mm 넘게 벗어난 프레임을 이웃으로 보간하며, 한 마커만 수십 ms 벗어난 구간(R_Thigh_Upper 12 cm)은 분절 마커 묶음(4개)의 강체 맞춤에서 25 mm 넘게 어긋나면 나머지 셋으로 다시 놓는다. 보정 전에는 IK가 튐을 따라가 골반 잔차 모멘트 최대 366 N·m, 체간 복근 SO 활성도 1.0 포화 인공물이 생겼다(보정 뒤 IK RMS 1.58 cm, 한 마커 최대 5 cm).
   한 주기 안의 왼발 두 걸음(2단·4단)은 반력판이 없는 단이라 같은 피험자의 왼발 시행(Stair_4_L_01_02, 4단 반력판)에서 **공여 반력**을 가져와 접지·이지 시각에 맞춰 넣었다.
   자체 검사(반력판이 있는 오른발 3단 접지에 같은 방법을 적용해 실측과 비교): 수직력 RMS 24.8 N(체중의 4.6 %), 전후 5.4 N, 좌우 5.9 N, 최대 630.5 vs 618.9 N, 압력중심 RMS 1.6 cm, 충격량 비 1.007.
   주기: 오른발 3단 접지 77.128 s → 이지 77.875 s → 5단 접지 78.382 s(1.254 s, 입각기 59.6 %), 골반 상승 0.358 m(두 단 0.365 m).
3. `emg/process_emg_stairsup.py` — 11채널(오른쪽, 외복사근 포함) 포락선, 오르기 구간 최대로 정규화.
4. `stairs_up/make_ik_up.py` — Scale은 내려가기 I 모델을 그대로 쓰고(같은 사람·같은 날) IK만 다시 푼다: 마커 RMS 평균 1.64 cm(최대 2.84).
5. `stairs_up/make_dynamics_up.py` → `rajagopal_sim/run_pipeline_stairsup.py` — RRA ×3(질량 55.44 → 52.74 → 52.82 → 52.82 kg) → Handsfield 2014 근력 보정(0.744배, 추정 키 1.67 m) → CMC(10분) → ID. 12.8분.
   RRA3 잔차 RMS 힘 6.4/5.4/6.1 N, 모멘트 36/8/56 N·m(최대 96/29/184; x/y/z). CMC 잔차도 같은 수준(모멘트 RMS 37/8/53 N·m), 예비 토크 최대 11 N·m(왼 고관절 회전). 내려가기 I(모멘트 RMS 41/9/47)과 비슷하다.
6. `trunk/fix_states.py` → `emg/validate_emg_cmc2.py stairsup` → `trunk/transplant_trunk.py stairsup`(내려가기 I처럼 요추를 풀고 10 N·m 예비 액추에이터) → `trunk/so_summary.py stairsup` → `build_card_data.py stairsup`.
   EMG–CMC 상관(오른쪽 10근육, 한 주기): 전경골근 0.75, 대퇴직근 0.51, 가자미근 0.50, 외측광근 0.47, 내측광근 0.44, 박근 0.42, 중둔근 0.36, 대퇴이두근 0.25, 내측 비복근 −0.02, 반건양근 −0.42(평균 0.33, 중앙값 0.43; 켜짐/꺼짐 일치 평균 0.65).
   CMC가 EMG보다 60–110 ms 늦게 켜진다(전기역학적 지연). 비복근·반건양근·대퇴이두근의 CMC 크기는 환자 설명에 쓰지 않는다(카드에 표시).
   체간 SO(모델 추정): 요추 예비 토크 최대 1.5 N·m, 최장근 최대 0.15(왼, 60 %)·0.10(오른, 58 %), 복직근 0.47(오른, 21 %)·0.39(왼, 50 %), 내복사근 0.27/0.18; 다리 근육 SO–CMC 상관 중앙값 0.69(n=80).
7. 위상은 McFadyen & Winter 1988의 오르기 5위상(체중 받기 → 몸 끌어올리기 → 앞으로 옮기기 → 발 들어 넘기기 → 발 놓기)으로 나눴다: 반대발 이지, 무릎 각도가 입각기 최소에 5° 이내로 닿는 시점, 이지, 발끝 마커가 중간 단(4단) 코를 넘는 시점.
8. `trunk/build_stairsup_viewer.sh`(뷰어·메시) → `stairs_up/synth_upper_up.py`(보기 전용 합성 상지, 내려가기 I과 같은 방법·같은 표시) → `trunk/merge_motion.py stairsup` → `build_cards.py`(`build_card_stairsup_section.py`가 Card 04와 **오르기 vs 내려가기 비교표**를 만든다).

## 계단 오르기 II (Card 04b) — 내려가기 II와 같은 사람·같은 계단의 오르기 시행(Lencioni 2019)
Lencioni 2019 피험자 Subject22의 StepUp 시행 52로 만들었다(내려가기 II와 같은 세션: 두 단 나무 계단 18/36 cm, 첫 단 디딤판 38 cm, 반력판은 첫 단 아래 하나, LAMB 마커 29개, 오른쪽 EMG 8채널). 이 데이터셋의 계단은 두 단뿐이라 **바닥에 선 자세에서 계단에 올라서는 한 걸음**(오른발 1단(반력판) → 윗단, 왼발 바닥 → 윗단)이고, 정상 상태 걸음인 계단 오르기 I과 성격이 다르다(속도 0.50 m/s, 입각기 69.3 %, 한 주기에 골반 0.361 m 상승). 내려가기 II와 다른 점만 적는다.
1. `stairs_lencioni/survey_stepup.py` → `export_lencioni_up.py` — 오르기는 실험실 +x로 진행하므로 회전 없이 평행이동만(x_w = x_lab − X0, 윗단 블록 앞 모서리가 x = 0, 단이 +x로 올라감, 뷰어 `dir:-1`). 1단 앞 모서리는 **같은 계단의 내려가기 내보내기 값**을 쓴다(이 시행에서 가장 뒤에 실린 압력중심은 그보다 9 cm 앞이라 모순 없음). 압력중심 보정은 내려가기와 같음(h = 0.18 m). 반력판 접지 2.370 s는 가벼운 첫 닿음(약 0.13 s 동안 최대 103 N)이고 체중은 2.50 s부터 실린다 — 주기 0 %는 첫 닿음으로 두고 카드에 적었다. 주기: 1단 접지 2.370 → 왼발 바닥 이지 2.705(20 %) → 왼발 윗단 접지 3.250(52.5 %) → 오른발 이지 3.531(69.3 %) → 오른발 윗단 접지 4.045 s(마커; 1.675 s). 저자 스트라이드 끝 4.175 s.
2. `emg/process_emg_stairsup2.py` — 8채널, 걸음 안 최대로 정규화(EMG 최대 시점: TA 13 %, SOL 57, GASMED 52, PL 58, RF 13, VM 12, BF 69, GMAX 11).
3. `stairs_lencioni/make_ik_stairsup2.py` — Scale은 내려가기 II 모델을 그대로 쓰고(같은 사람·같은 기립 시행) IK만 다시 푼다(요추·어깨·팔꿈치 자유, 손목 고정): 마커 RMS 평균 1.12 cm(최대 1.47).
4. `stairs_lencioni/reconstruct_left_grf_up.py` — 왼발 반력을 전신 질량중심 가속도로 재구성(내려가기와 같은 식). 오르기에서는 왼발이 **바닥을 밀어내는 0–20 %**(압력중심은 발 앞부분 고정, 앞뒤력 최대 +114 N, 수직 최대 832 N = 1.20 BW)와 **윗단에 닿은 뒤 52.5–100 %**(측정한 오른발 오르기 입각기의 압력중심 궤적을 발 좌표계로)를 채운다. 오른발 단독 지지 구간(2.735–3.22 s) 자체 검사: 수직력 RMS 14.6 N(체중의 2.1 %), 앞뒤 1.8 %, 좌우 1.2 %, 치우침 −8.9 N. 두 발 합 0.69–1.51 BW.
5. `stairs_lencioni/make_dynamics_stairsup2.py` → `rajagopal_sim/run_pipeline_stairsup2.py` — RRA ×3(질량 변화 +0.011/−0.023/−0.000 kg) → Handsfield 2014 근력 보정(0.971배, 실측 키 1.74 m·체중 70.99 kg) → CMC → ID(2.375–4.095 s). RRA3 잔차 RMS 힘 1.3/2.2/1.8 N, 모멘트 12/4/24 N·m(최대 23/9/46). 4.3분.
   **CMC는 기본 설정(빠른 목표함수, 수렴 1e-4)으로 2.595 s(13 %)에서 Ipopt가 "탐색 방향이 너무 작음"으로 실패**했다(왼발이 바닥을 밀고 오른발에 체중이 실리기 시작하는 구간; 왼 발목 저측굴곡 요구 약 2 N·m/kg + 왼 무릎 굴곡 약 1 N·m/kg). 수렴 기준을 1e-3으로 풀어도 같은 자리에서 실패해(`rajagopal_sim/rerun_cmc_stairsup2.py --tol 1e-3`) **느린 목표함수**(`use_fast_optimization_target false`, 가속도 오차를 벌점으로; `rerun_cmc_stairsup2.py --tol 1e-4 --slow`, 약 30분)로 전 구간을 풀었다. 잔차·예비 토크·추적 RMS는 카드의 ID 절에 적혀 있고, 설정은 카드 '특이사항'에 밝혔다.
6. `trunk/fix_states.py` → `emg/validate_emg_cmc2.py stairsup2` → `trunk/transplant_trunk.py stairsup2`(요추는 측정 움직임이므로 그대로 SO) → `trunk/so_summary.py stairsup2` → `build_card_data.py stairsup2`(오르기 위상: 반대발 이지 → 무릎 폄 완료 → 이지 → 발끝이 윗단 모서리를 넘는 시점; 발끝–윗단 모서리 간격도 계산) → `trunk/build_stairsup2_viewer.sh` → `trunk/merge_motion.py stairsup2` → `build_cards.py`(`build_card_stairsup2_section.py`가 Card 04b와 **같은 사람의 오르기 vs 내려가기(II) 비교표**, **오르기 I vs II 비교표**를 만든다). 한 번에 돌리는 스크립트: `stairs_lencioni/finish_stairsup2.sh`.
   EMG–CMC 상관(오른쪽 8근육, 한 주기): 가자미근 0.70, 내측 비복근 0.60, 내측광근 0.58, 대둔근 0.55, 대퇴직근 0.35, 장비골근 0.34, 대퇴이두근 0.03, 전경골근 −0.14(평균 0.38, 중앙값 0.45; 켜짐/꺼짐 일치 평균 0.58). CMC가 EMG보다 90–150 ms 늦게 켜진다. 전경골근·대퇴이두근의 CMC 크기는 환자 설명에 쓰지 않는다(카드에 표시).
   CMC 품질: 잔차 힘 RMS ≤ 5.7 N(최대 24), 모멘트 RMS MX 13·MZ 26 N·m(최대 51); 예비 토크는 오른다리 최대 13 N·m(발목)이지만 **왼다리는 왼발이 바닥을 밀고 떠나는 8–36 % 구간에서 발목 54·고관절 회전 22·무릎 19 N·m**(재구성 반력 + 느린 목표함수); 추적 RMS 오른다리 ≤ 1.2°, 왼 무릎 3.0°(순간 최대 8°). 카드에 다리별로 적었다.
   체간 SO(모델 추정, 측정 체간 움직임 위): 요추 예비 토크 최대 1.1 N·m, 최장근 최대 0.13(왼, 24 %)·0.08(오른, 70 %), 장늑근 0.09/0.05, 다열근 0.07/0.03, 복횡근 0.10(오른, 6 %), 내복사근 0.09(왼, 24 %); 다리 근육 SO–CMC 상관 중앙값 0.71(n=80). 같은 사람의 내려가기 II보다 작다(몸통이 덜 흔들리는 느린 걸음).
   위상(McFadyen & Winter 1988): 체중 받기 0–20 %(왼발 바닥 이지) → 몸 끌어올리기 –41 %(무릎 폄 완료, 입각기 최소 14°) → 앞으로 옮기기 –69 %(이지; 53 %부터 양발) → 발 들어 넘기기 –85 %(발끝이 윗단 모서리를 6 cm 위로 통과) → 발 놓기 –100 %. 무릎 신전 모멘트 최대 1.10 N·m/kg(20 %), 고관절 신전 0.93(17 %), 발목 저측굴곡 1.73(58 %), 수직 반력 최대 1.10 BW(57 %), 몸통 굽힘 8–18°(골반 기준), 요추 신전 모멘트 최대 0.65 N·m/kg(20 %).
7. 뷰어는 v9 템플릿 그대로(`meta.stairs`에 두 단 치수, `dir:-1`). 상지 합성 토글은 자동으로 숨고(측정값) 허리·배 색은 SO, 팔 근육은 활성도 없음.

## 뷰어 v9 — 근육 고르기 · 층 벗기기 (여섯 뷰어 공통)

겉근육(비복근·대둔근·척추기립근 등)에 가려진 깊은 근육(가자미근·후경골근·장무지굴근·소둔근·이상근·다열근 등)을 보기 위한 기능. 템플릿 `viewer/index.html`에 `mesh/patch_viewer_v9.py`로 적용했고, 걷기·달리기·계단 오르기 I·II·계단 내려가기 I·II 뷰어는 모두 이 템플릿에서 `trunk/merge_motion.py <trial>`로 다시 생성하므로 기능이 같다 (v8은 `viewer/index_v8_backup.html`).

- **층 등급**: 근육마다 1 겉층 / 2 중간층 / 3 깊은층을 표(`DEPTH`, 교과서식 층 구분)로 붙였다. 다리 OpenSim 근육 80개는 해부학 메시 단위 키(`soleus_r`, `glmax_l` 처럼 기본 이름+`_r/_l`; `addmagProx/Mid/Dist→addmag`, `glmax1-3→glmax`, `glmed1-3→glmed`, `glmin1-3→glmin`)로 합쳤고, 체간·상지·발 BodyParts3D 메시 145개는 `muscles_skin.json`의 이름을 그대로 키로 쓴다 (근육 키 209개, 부위 칩 105개).
- **벗기기**: `L1`은 겉층을, `L2`는 겉층+중간층을 숨긴다. 숨긴 근육은 정점을 한 점으로 접어 그리지 않고(그림자·마우스 판정에서도 빠짐), 오른쪽 '활성도 상위 근육' 목록에서도 제외한다. **반투명(ghost)** 을 켜면 숨긴 근육을 30 % 스크린도어 디더(Bayer 4×4, 그림자 패스도 같은 디더)로 남겨 겉모양 속에서 깊은 근육을 볼 수 있다.
- **고르기**: 패널(검색, 부위별 칩, 양쪽/오른쪽/왼쪽 필터)과 3D 화면 클릭(이동 6 px 미만이면 클릭으로 판정, 드래그는 회전). '고른 것만 보기'(iso)와 '고른 것 숨기기'(hide) 두 모드. 환자 설명 모드에서도 같은 패널을 쓴다.
- **장면 코드**: `L1` · `L2` · `ghost` · `iso.soleus_r.soleus_l` · `hide.gasmed_r` … (붙임표로 이어 씀, 예 `#L1-vback-p50`, `#iso.soleus_r.soleus_l.tibpost_r-vback`). 패널의 '링크 복사'가 현재 상태를 담은 주소를 만든다.
- **한계**: 층 구분은 교과서의 대략적인 층이지 절개면이 아니고, 벗기기는 근육을 통째로 없애는 것이지 단면을 자르는 것이 아니다. 체간·팔 근육의 활성도 없음(또는 SO 추정)은 이전과 같다. 층 표는 수동으로 만든 것이라 근육별 이견이 있을 수 있다(예: 봉공근·박근을 겉층, 중간광근을 깊은층으로 둠).
- **검사**: Playwright 헤드리스(`check_v9.js`, 계단 오르기는 `check_stairsup.js`)로 여섯 뷰어에서 토큰 왕복, 칩·한쪽 필터·숨기기·3D 클릭·검색을 확인(콘솔 오류 0). 소프트웨어 렌더링처럼 한 프레임이 0.5 s를 넘는 환경에서도 클릭이 되도록 클릭 판정 시간을 1.5 s로 두었다.

## 뷰어 v10 — 휴대폰 레이아웃 · 터치 · 지연 로딩 (여섯 뷰어 공통)

PC용 고정 패널(정보창·우측 수치 막대·하단 조작막대)이 휴대폰 화면을 거의 다 덮어 모델이 보이지 않던 문제를 고친 판. 템플릿 `viewer/index.html`에 `mesh/patch_viewer_v10.py`로 적용했고(v9 백업 `viewer/index_v9_backup.html`), 나머지 다섯 뷰어 HTML은 `trunk/merge_motion.py <trial> --html-only`로 다시 만든다(제목 문자열만 바꾼 같은 템플릿).

- **좁은 화면 판정**: 가로 760 px 이하 **또는** 세로 520 px 이하(가로로 눕힌 폰)이면 `body.m`. CSS와 JS가 같은 미디어 쿼리를 쓰고, 창 크기가 바뀌면 양쪽으로 전환된다(PC 창을 좁혀도 같은 레이아웃).
- **패널 접기**: 분석 모드 정보창은 제목 한 줄 + `자세히`, 환자 설명 패널은 제목·위상·설명 두 줄 + `더 보기`로 접힌다(펼치면 스크롤). 우측 수치 패널(EMG 대 CMC·상위 근육·관절각)은 숨기고, 설정 서랍의 `수치 패널`을 켜면 조작막대 위에 34 vh 높이 시트로 나온다(숨겨진 동안은 매 프레임 다시 그리지 않음).
- **조작막대**: 평소에는 재생·타임라인·읽기값과 핵심 순간 칩(가로 스크롤)·`설정` 버튼만. 시점 4개, 근육군, 환자/분석 전환·근육 고르기·링크 복사, 배속·반복, 활성도 소스·배색·근육 표시, 켜고 끄기 체크박스는 `설정` 서랍으로 옮긴다(JS가 노드를 옮기고, 넓어지면 제자리로 돌려 PC 배치는 그대로). 가로로 눕힌 폰에서는 막대가 한 줄이 된다. 버튼·선택 상자 40 px 이상, 타임라인 손잡이 26 px, 아이폰 하단 안전 영역 반영.
- **카메라 띠 맞춤**: 패널이 비워 둔 세로 띠(접힌 머리글 아래 ~ 조작막대 위)에 몸 전체(1.95 m 기준)가 들어가도록 궤도 반지름 배율 `camFit.rs`를 계산하고, 띠의 가운데가 화면 가운데와 어긋난 만큼 시선점을 위·아래(눕힌 폰에서는 좌·우)로 옮긴다(`camFit.dx/dy`, 반지름의 비율). 접기/펼치기·회전·모드 전환 때 다시 계산한다. 세로 아이폰 13 기준 띠는 분석 모드 73 %, 환자 모드 63 %.
- **터치**: 한 손가락 드래그 회전, 두 손가락 벌리기 확대·모으기 축소, 두 손가락 끌기 이동(Pointer Events, `touch-action:none`). 짧게 누르면 근육 이름·활성도 말풍선(2.6 s), 0.55 s 이상 길게 누르면 PC의 클릭처럼 그 근육을 고른다(패널은 자동으로 열지 않음). 마우스 동작은 이전과 같다.
- **지연 로딩(폰에서만, 온라인 뷰어)**: 장면·동작·다리 근육 메시(~9.5 MB, three.js 포함)로 먼저 그린 뒤 몸통·팔·발 메시(5.4 MB)를 첫 프레임 뒤에 받아 붙인다(토스트로 알림, 근육 고르기 목록·체크박스·꼬리말을 그때 갱신). 무릎 관통 방지 거리장(2.6 MB, 매 프레임 SDF 계산)은 `뼈 관통 방지`를 켤 때만 받는다. 오프라인 번들은 데이터가 인라인이라 한 번에 읽고, PC는 전처럼 모두 먼저 읽는다. 픽셀 비율 상한 1.5, 그림자 맵 1024 px.
- **검사**: Playwright(`check_v10.js`) — 아이폰 13 세로(분석·환자)·가로, 픽셀 5, PC 1280×800. 패널이 덮는 비율 23–32 %(이전 99 %), 36 px 미만 터치 대상 0, 서랍 6행, 지연 로딩·관통 방지 주문형 로딩, 탭=이름·길게 누름=선택, 꼬집기 r 3.6→1.38, 두 손가락 이동, 회전, 핵심 순간 토큰 왕복, PC 창 1280→600→1280 전환 뒤 원상 복구, 콘솔 오류 0. 기존 `check_v9.js`·`check_stairsup2.js`도 통과.
- **한계**: 17.5 MB 데이터 자체는 그대로라 통신량은 같고 첫 화면만 빨라진다(메시 양자화는 다음 과제). 가로로 눕힌 폰에서는 머리글이 왼쪽을 차지해 모델이 오른쪽 띠에 작게 보인다. 두 손가락 제스처는 브라우저가 Pointer Events를 지원해야 한다(iOS 13+, 안드로이드 크롬).

## 자료 요청 목록
체간·상지 EMG 문헌, 새 동작 데이터셋, 스포츠 EMG 논문·서적의 DOI 목록은 `docs/data_wantlist.md`에 있다(PubMed로 서지 확인).

## 한계
- 체간(허리·배) 근육은 11단계의 정적 최적화 **추정** 활성도로 색이 들어간다(측정 EMG 아님). 팔·발 근육은 여전히 활성도가 없다.
  문헌의 체간·상지 EMG 평균 곡선(Anders 2007, Saunders 2005, Cappellini 2006, Kuhtz-Buschbeck 2012 등)을 디지털화해 "문헌 EMG 패턴" 소스로 넣어 SO 추정과 나란히 놓고 검증하는 것이 다음 단계(`docs/data_wantlist.md`).
- 근육끼리의 겹침은 처리하지 않는다. 관통 방지는 무릎 세 뼈에만 적용된다.
- BodyParts3D 피험자의 체형을 이 피험자의 뼈대에 맞춰 늘린 것이라 근육 굵기 자체는 측정값이 아니다. 늑골·흉골은 모델과 1–2 cm 차이가 있어
  몸통 뼈 표시는 BodyParts3D 뼈로 통일했다. 손목은 고정, 손 내재근·전완 일부(척측수근굴근·천지굴근·척측수근신근·원회내근)는 미러 저장소에 없어 빠졌다.

## 발 문헌 패턴 (뷰어 v11, 2026-12-22)
- `literature_src/` — 논문 그림에서 읽어 낸 발 안쪽 근육 EMG·족저근막 곡선(`foot_literature_digitized.json`), 출처·방법(`README.md`), 디지타이저(`dig.py`, `run_dig.py`, `run_dig_part2.py`). 논문 PDF는 없음.
- `build_literature_foot.py` — 위 곡선을 동작별(걷기 Kelly 2015+Zelik 2015 / 달리기 Kelly 2015 / 계단 Riddick 2019, 족저근막 Caravaggi 2009·McDonald 2016)로 골라 `viewer*/literature_foot.json`을 씀(입각기 101점·유각기 101점, 색 1.0 기준값 `full`, 출처·주의문 포함).
- `patch_viewer_v11.py` — 템플릿 v10 → v11: `literature_foot.json`을 읽어 발 근육·족저근막 띠에 색을 입히고(활성도 소스가 CMC/EMG/SO일 때, 이 피험자 입각기 비율로 펼침, 왼발 반주기 뒤) 모든 표시에 "문헌 평균 · 이 사람 측정 아님"을 붙임. `발 문헌 패턴` 체크박스(토큰 `nolit`). 오프라인 번들은 `d_lit`로 인라인.

## 의자에서 일어서기 (sts) · 뷰어 v12 (2026-12-27)
순서: `sts/export_gait120.py`(원자료 → trc/mot) → `sts/make_scale_ik_sts.py` · `rajagopal_sim/run_pipeline_sts.py`(Scale → IK → `sts/reconstruct_seat_sts.py` → RRA ×3 → 근력 보정 → `refine_muscles_lai.py` → `sts/split_seat_load.py` → CMC → ID) → `sts/finish_sts.sh`(EMG 대조, 뷰어 내보내기·메시 묶기, 체간 SO, 카드 데이터) → `build_cards.py`.
- **수동 장력**: 2016 근육 값으로는 엉덩이를 뗄 때 고관절을 펴는 수동 모멘트가 약 84 N·m → 대둔근 0, 대퇴직근 1.0, 발목 예비 토크 24.5 N·m. Lai 2017 값으로 약 41 N·m, 발목 예비 토크 0.
- **의자 하중 분배**: 전부 골반에 걸면 앉아 있는 동안 대퇴직근이 1.0. 압력중심(고관절보다 3~9 cm 앞)에 따라 골반(고관절 3 cm 뒤)과 허벅지(20 cm 앞, 가정)로 나누면 0.7~0.8. 실측은 5 %MVC 미만이라 여전히 과대. EMG에 맞춰 조정하지 않았다.
- **체간 다발**: 깊게 숙인 자세에서 최적 길이의 2.2배를 내내 넘는 다발 11개는 능동 힘이 거의 없고 평형을 풀 수 없어 뺐다(`trunk/transplant_trunk.py`, `trunk_transplant.json`의 `skipped`).
- **팔뼈 정합**: 가는 팔뼈는 크기를 자유롭게 둔 ICP가 배율 0으로 무너질 수 있다. `GC_ARM_REF=mesh`를 주면 `register_torso.py`가 걷기의 정상 정합을 꼭짓점 대응으로 옮겨 쓴다(배율 0.95~1.11). 달리기·계단 네 뷰어도 손 배율이 0.01~0.28로 무너져 있어 `fix_arm_registration.py`(팔뼈 네 개의 정합만 교체) → `bind_skin.py` → `splice_arm_skin.py`(팔 관련 메시만 기존 파일에 넣음)로 고쳤다. 허리·배·발 메시는 그대로다.
- **뷰어 v12**(`patch_viewer_v12.py`, v11 백업 `viewer/index_v11_backup.html`): `meta.oneshot`, `meta.stool`, `motion.grf.s`, `meta.cam_x/cam_y/cam_r`, 문구용 키. 키가 없으면 v11과 같다.
- **EMG 색 기준**: 다른 동작은 채널마다 자기 최대값이 1이지만, 이 동작은 MVC가 있어 1 = 50 %MVC(`meta.emg_full_mvc`). 거의 쉬는 근육이 밝게 보이지 않게 하기 위함.

## 의자에 앉기 (sit) (2026-12-27)
순서: `sit/export_gait120_sit.py` → `sit/make_ik_sit.py`(일어서기의 `Scale/subject_scaled_sts.osim`을 그대로 사용) → `sit/reconstruct_seat_sit.py` → `sit/make_dynamics_sit.py` → `rajagopal_sim/run_pipeline_sit.py`(RRA ×3 → 근력 보정 → `refine_muscles_lai.py` → `sit/split_seat_load_sit.py` → CMC → ID) → `sit/finish_sit.sh` → `build_cards.py`.
- 뷰어 템플릿은 v12 그대로다. `trunk/build_sit_viewer.sh`가 `GC_ARM_REF=mesh`를 켜서 팔뼈 정합이 무너지지 않게 한다.
- 의자 가운데 위치는 앉기와 일어서기에서 따로 재구성했고, 앞뒤 차이는 5 mm였다.
- `sit/compare_trials.py`: 일어서기 5회와 앉기 5회의 최대 %MVC(`sit/rise_vs_sit_mvc.json`).
- `sit/ref/`: Hase 2004 그림 1A에서 읽은 한 사람의 EMG 곡선과 읽는 코드(논문 PDF는 없음).
