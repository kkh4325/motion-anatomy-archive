# 부상 카드: 투구, 팔꿈치 안쪽 부담이 커지는 순간 (Card 11)

- `analyse_elbow.py`: OpenBiomechanics Project(github.com/drivelineresearch/openbiomechanics, baseball_pitching)의 full_sig(`forces_moments`, `joint_angles`, `landmarks`)와 `poi_metrics.csv`, `metadata.csv`를 읽어 `elbow_100.json`(그룹 값)과 `figure_pitch.json`(투구 2859_2의 관절 위치. 지금 카드에는 앞발 닿기와 공 놓기 시각만 쓴다)을 만든다. 원본은 저장소에 없다.
  `python3 -I elbow/analyse_elbow.py FULL_SIG_DIR POI_DIR`
- `build_card_elbow.py`: 두 JSON과 `pitch/digiovine1992.json`, `card3d/`의 3D 그림으로 `card_elbow/index.html`을 만든다. 논문 값은 이 파일 안에 적혀 있다.

축: `elbow_moment_y`의 양의 값이 내반 모멘트다. 397개 투구 모두 최대가 `poi_metrics.csv`의 `elbow_varus_moment`와 1 N·m 안에서 같다.

라이선스: 이 폴더의 JSON과 카드는 바탕 자료를 따라 CC BY-NC-SA 4.0(비영리, 동일조건)이다.

카드의 원칙: 그림은 다치는 사람의 영상이 아니라 표준 뼈 모형에 입힌 설명용 움직임이고, 가정하거나 과장한 부분을 카드에 적는다. 반대 의견과 엇갈리는 근거를 함께 적는다.
