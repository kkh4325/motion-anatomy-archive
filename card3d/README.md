# 부상 카드 안의 3D 그림

- `pack_ankle.py`, `pack_elbow.py`: BodyParts3D의 STL(저장소에 없음)에서 필요한 뼈와 근육만 줄여 `ankle_mesh.json`, `elbow_mesh.json`을 만든다. `python3 -I card3d/pack_ankle.py BP3D_ASSETS_DIR`
- `scene.js`: 두 카드가 함께 쓰는 무대(three.js r128, `viewer/three.min.js`). `ankle.js`, `elbow.js`: 각 그림의 움직임.
- 카드를 만드는 스크립트(`ankle/build_card_ankle.py`, `elbow/build_card_elbow.py`)가 이 파일들을 HTML 안에 넣는다.

잰 것과 가정한 것
- 발목: 정강이에 대한 발의 각도 세 가지와 바닥 힘의 크기는 Kristianslund 2011에서 읽은 값. 발이 바닥에 놓인 모양, 두 발목 관절이 나눠 맡는 비율, 힘이 닿는 자리는 가정.
- 팔꿈치: 전신은 OpenBiomechanics 투구 2859_2의 움직임. 확대 그림의 굽힘은 100명 평균이고, 벌어짐은 평균 내반 모멘트에 비례해 최대 12°로 **과장해 정한 값**(측정 아님). 팔꿈치가 굽는 축은 위팔뼈 관절면에 맞춘 원기둥에서 얻고 기울기는 6°로 정했다.
- 인대는 BodyParts3D에 없어 뼈 위의 두 점을 잇는 띠로 그렸다. 색은 꺾는 힘의 크기이며 인대가 받은 힘이 아니다.

라이선스: 메시는 BodyParts3D, © The Database Center for Life Science, CC BY-SA 2.1 JP. `elbow_mesh.json`의 움직임(`motion`, `ball`)은 OpenBiomechanics Project, CC BY-NC-SA 4.0.
