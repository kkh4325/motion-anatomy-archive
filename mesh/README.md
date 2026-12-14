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
   하지 보충 구조(치골근·대퇴방형근·슬와근·족척근·장경인대·서혜인대·백선), 발 내재근 7종. 정점마다 가장 가까운 두 뼈(거리 역제곱 가중)에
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

## 뷰어 v9 — 근육 고르기 · 층 벗기기 (네 뷰어 공통)

겉근육(비복근·대둔근·척추기립근 등)에 가려진 깊은 근육(가자미근·후경골근·장무지굴근·소둔근·이상근·다열근 등)을 보기 위한 기능. 템플릿 `viewer/index.html`에 `mesh/patch_viewer_v9.py`로 적용했고, 걷기·달리기·계단 I·계단 II 뷰어는 모두 이 템플릿에서 `trunk/merge_motion.py <trial>`로 다시 생성하므로 기능이 같다 (v8은 `viewer/index_v8_backup.html`).

- **층 등급**: 근육마다 1 겉층 / 2 중간층 / 3 깊은층을 표(`DEPTH`, 교과서식 층 구분)로 붙였다. 다리 OpenSim 근육 80개는 해부학 메시 단위 키(`soleus_r`, `glmax_l` 처럼 기본 이름+`_r/_l`; `addmagProx/Mid/Dist→addmag`, `glmax1-3→glmax`, `glmed1-3→glmed`, `glmin1-3→glmin`)로 합쳤고, 체간·상지·발 BodyParts3D 메시 145개는 `muscles_skin.json`의 이름을 그대로 키로 쓴다 (근육 키 209개, 부위 칩 105개).
- **벗기기**: `L1`은 겉층을, `L2`는 겉층+중간층을 숨긴다. 숨긴 근육은 정점을 한 점으로 접어 그리지 않고(그림자·마우스 판정에서도 빠짐), 오른쪽 '활성도 상위 근육' 목록에서도 제외한다. **반투명(ghost)** 을 켜면 숨긴 근육을 30 % 스크린도어 디더(Bayer 4×4, 그림자 패스도 같은 디더)로 남겨 겉모양 속에서 깊은 근육을 볼 수 있다.
- **고르기**: 패널(검색, 부위별 칩, 양쪽/오른쪽/왼쪽 필터)과 3D 화면 클릭(이동 6 px 미만이면 클릭으로 판정, 드래그는 회전). '고른 것만 보기'(iso)와 '고른 것 숨기기'(hide) 두 모드. 환자 설명 모드에서도 같은 패널을 쓴다.
- **장면 코드**: `L1` · `L2` · `ghost` · `iso.soleus_r.soleus_l` · `hide.gasmed_r` … (붙임표로 이어 씀, 예 `#L1-vback-p50`, `#iso.soleus_r.soleus_l.tibpost_r-vback`). 패널의 '링크 복사'가 현재 상태를 담은 주소를 만든다.
- **한계**: 층 구분은 교과서의 대략적인 층이지 절개면이 아니고, 벗기기는 근육을 통째로 없애는 것이지 단면을 자르는 것이 아니다. 체간·팔 근육의 활성도 없음(또는 SO 추정)은 이전과 같다. 층 표는 수동으로 만든 것이라 근육별 이견이 있을 수 있다(예: 봉공근·박근을 겉층, 중간광근을 깊은층으로 둠).
- **검사**: Playwright 헤드리스(`check_v9.js`)로 네 뷰어에서 토큰 왕복, 칩·한쪽 필터·숨기기·3D 클릭·검색을 확인(콘솔 오류 0). 소프트웨어 렌더링처럼 한 프레임이 0.5 s를 넘는 환경에서도 클릭이 되도록 클릭 판정 시간을 1.5 s로 두었다.

## 자료 요청 목록
체간·상지 EMG 문헌, 새 동작 데이터셋, 스포츠 EMG 논문·서적의 DOI 목록은 `docs/data_wantlist.md`에 있다(PubMed로 서지 확인).

## 한계
- 체간(허리·배) 근육은 11단계의 정적 최적화 **추정** 활성도로 색이 들어간다(측정 EMG 아님). 팔·발 근육은 여전히 활성도가 없다.
  문헌의 체간·상지 EMG 평균 곡선(Anders 2007, Saunders 2005, Cappellini 2006, Kuhtz-Buschbeck 2012 등)을 디지털화해 "문헌 EMG 패턴" 소스로 넣어 SO 추정과 나란히 놓고 검증하는 것이 다음 단계(`docs/data_wantlist.md`).
- 근육끼리의 겹침은 처리하지 않는다. 관통 방지는 무릎 세 뼈에만 적용된다.
- BodyParts3D 피험자의 체형을 이 피험자의 뼈대에 맞춰 늘린 것이라 근육 굵기 자체는 측정값이 아니다. 늑골·흉골은 모델과 1–2 cm 차이가 있어
  몸통 뼈 표시는 BodyParts3D 뼈로 통일했다. 손목은 고정, 손 내재근·전완 일부(척측수근굴근·천지굴근·척측수근신근·원회내근)는 미러 저장소에 없어 빠졌다.
