# 부상 카드: 달리기, 햄스트링 부담이 커지는 순간 (Card 10)

- `analyse_speed.py`: Fukuchi 2017 공개 자료(doi 10.6084/m9.figshare.4543435, CC BY)의 `*processed.txt`와 `*forces.txt`에서 28명의 세 속도(2.5, 3.5, 4.5 m/s)를 비교해 `speed_28.json`(그룹 값만)을 만든다. 원본은 저장소에 없다. 받아서 폴더 경로를 넘긴다.
  `python3 -I hamstring/analyse_speed.py DATA_DIR hamstring/speed_28.json rajagopal_sim/CMC/run/subject_run_adjusted.osim`
- `build_card_hamstring.py`: `speed_28.json`으로 `card_hamstring/index.html`을 만든다. Chumanov 2011의 표 값은 이 파일 안에 적혀 있다.

뺀 자료: 논문에 실린 28명(RBDS001~028) 뒤에 추가된 참가자 가운데 029, 030, 032는 세 속도 자리에 같은 파일이 올라가 있고, 030은 4.5 m/s 무릎 각도도 맞지 않는다.

카드의 원칙: 다치는 장면을 만들지 않고 부담이 커지는 구간과 크기만 보인다. 반대 의견과 엇갈리는 근거를 함께 적는다.
