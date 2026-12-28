# 콘텐츠 라이선스 (글·그림·카드·뷰어 화면)

이 저장소의 **설명 글, 카드, 뷰어 화면, EMG 아카이브 페이지, 가공한 데이터 json**은
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.ko) (저작자표시-동일조건변경허락)으로 배포합니다.
코드(`*.py`, `*.sh`, 워크플로)는 MIT(`LICENSE`)입니다.

동일조건변경허락을 고른 이유: 뷰어의 근육·뼈 모양 파일(`viewer*/muscles_mesh.json`, `muscles_skin.json`, `collision.json`)은
BodyParts3D(DBCLS, **CC BY-SA 2.1 JP**)의 해부 메시를 변형한 파생물이라 같은 조건으로만 재배포할 수 있습니다.

**예외 — 야구 투구(`pitch`, `pitch2`)**: `card_data_pitch.json`, `card_pitch/`, `viewer_pitch/motion.json`·`scene.json`, `trunk/so_pitch.json`과 이름에 `pitch2`가 붙은 같은 파일들, `pitch/*.json`, `rajagopal_sim`의 `pitch`·`pitch2` 설정·모델 파일은
OpenBiomechanics Project(Driveline Baseball)의 자료를 바꿔 만든 것이라 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.ko)(저작자표시-**비영리**-동일조건변경허락)을 따릅니다.
프로 스포츠 구단이나 금융 분석 회사의 관계자는 별도 허가 없이 쓸 수 없습니다. 자세한 조건은 `pitch/README.md`에 있습니다.

재배포·수정할 때 지킬 것(자세한 표는 사이트의 "자료·출처 → 출처와 라이선스"):
- BodyParts3D © DBCLS (CC BY-SA 2.1 JP), OpenSim·Rajagopal et al. 2016, Bruno et al. 2015·Allaire et al. 2020 체간 모델(ross-wilkinson 저장소, MIT),
  Camargo et al. 2021 (Mendeley Data, CC BY 4.0), Lencioni et al. 2019 (Sci Data·figshare, CC BY 4.0), three.js (MIT)의 출처 문구를 지우지 말 것.
- 원시 측정 데이터는 포함되어 있지 않으며(가공 결과만), 모든 자료는 공개 예제 피험자의 것입니다. 환자 자료를 이 저장소나 사이트에 올리지 마세요.
- 발 안쪽 근육·족저근막의 문헌 곡선(`viewer*/literature_foot.json`, `mesh/literature_src/`)은 Kelly 2015, Zelik 2015, Riddick 2019, McDonald 2016, Caravaggi 2009 논문의 그림에서 읽어 낸 수치(집단 평균)입니다. 논문 본문·그림은 포함하지 않았으며, 재배포할 때 출처(DOI)를 남기세요. 족저근막 띠 메시는 BodyParts3D 발뼈 치수로 만든 합성 메시(CC BY-SA 2.1 JP 파생물)입니다.
- 교육용 자료이며 진단·치료 결정을 대신하지 않는다는 안내를 남겨 두세요.
