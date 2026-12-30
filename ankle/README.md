# 부상 카드: 발목을 삐끗하는 0.2초 (Card 12)

- `read_figures.py`: Kristianslund 2011(doi 10.1016/j.jbiomech.2011.07.014)의 그림 1과 2에서 선을 읽어 `kristianslund_curves.json`(5 ms 간격)을 만든다. 축과 범례의 화소 위치는 `figure_frames.json`에 있다. 논문 파일과 그림은 저장소에 없다.
  `pdfimages -png -f 2 -l 2 논문.pdf FIG_DIR/fig` 다음에 `python3 -I ankle/read_figures.py FIG_DIR [확인용 그림을 둘 폴더]`
- `cases.json`: Fong 2012(doi 10.1177/0363546512458259) 표 2의 아홉 사례.
- `build_card_ankle.py`: 위 두 파일과 `card3d/`의 3D 그림으로 `card_ankle/index.html`을 만든다. 다른 논문의 값은 이 파일 안에 적혀 있다.

읽은 값의 정확도: 본문의 숫자와 견주면 138 ms 꺾는 힘 79 N·m(같음), 안쪽 꺾임 24°(본문 23°), 첫 번째 꺾임 15°(본문 16°). 짧게 솟은 꼭대기는 조금 낮게 읽힌다. `control`은 문제없던 두 시행의 가운데 값이고, 두 선이 멀어지는 곳(발이 닿기 전과 떨어진 뒤)에서는 덜 정확하다.

카드의 원칙: 그림은 다치는 사람의 영상이 아니라 표준 뼈 모형에 입힌 설명용 움직임이고, 가정하거나 과장한 부분을 카드에 적는다. 사례의 선수를 알아볼 수 있는 정보는 적지 않는다. 반대 의견과 엇갈리는 근거를 함께 적는다.

온몸 3D 뷰어(`viewer_ankle/`)를 다시 만드는 순서
- `python3 ankle/read_cut.py 자료_폴더`: Nitschke 2022 공개 자료(doi 10.5281/zenodo.6949012, CC BY 4.0)에서 방향 바꾸기 1회를 읽어 `cut_source.json`을 만든다. 원자료는 저장소에 없다. 마커에서 푼 관절각은 자료에 든 값과 0.5° 안에서 같다.
- `python3 -I ankle/read_cut_emg.py 자료_폴더 get`: Scherpereel 2023 공개 자료(doi 10.35090/gatech/70296, CC BY 4.0)에서 빠르게 방향을 바꿀 때 바깥다리 근육 8개의 근전도를 읽어 `cut_emg.json`을 만든다. 달리기 자료가 온전한 9명의 중앙값이다.
- `python3 -I ankle/read_emg_figures.py 폴더`: Gehring 2013(실제로 접질린 1회), Oliveira 2013, Maniar 2019의 그림에서 근전도 곡선을 읽어 `emg_figures.json`을 만든다. 논문과 그림은 넣지 않고 읽은 숫자만 둔다.
- `python3 -I ankle/read_sprain_body.py 폴더`: Gehring 2013의 그림 1과 2에서 접질린 한 번의 발목·발·골반·무릎·엉덩관절 각도와 발목 모멘트, 문제없던 16회의 범위를 읽어 `gehring_body.json`을 만든다.
- `python3 ankle/make_motion_cut.py`: 문제없는 방향 바꾸기(`motion_cut_ok.json`). OpenSim이 필요하다.
- `python3 ankle/make_motion_sprain.py`: 달려와 멈추며 돌다 삐끗한 디딤(`motion.json`). 한 선수의 같은 한 번을 발에서 골반까지 쌓아 올린다.
- `python3 ankle/make_motion.py`: 곧게 달리다 삐끗한 디딤(`motion_run.json`)과 문제없는 달리기(`motion_run_ok.json`).
- `python3 ankle/make_ligaments.py`: 확대 화면의 뼈와 바깥쪽 인대(`ligaments.json`).
- `python3 ankle/make_emg.py`: 위 근전도를 네 동작에 넣는다. 동작을 다시 만들면 이것도 다시 돌린다.
- `python3 ankle/viewer_meta_ankle.py`: 글, 카메라, 확대 설정과 `index.html`. 몸 모양 파일은 `viewer_run/`에서 복사하며 저장소에는 넣지 않는다.
- 급히 돌다 삐끗: 발목·발·골반·무릎 각도와 근전도는 한 선수의 측정값(300 ms까지). 몸통·머리·팔·왼다리, 몸의 위치, 300 ms 뒤는 가정.
- 달리다 삐끗: 발목 각도와 바닥 힘(Kristianslund 2011), 달리는 몸, 근전도가 서로 다른 사람의 것이다. 디딘 뒤 몸의 모습과 240 ms 뒤는 가정.
