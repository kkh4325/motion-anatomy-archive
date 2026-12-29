# Motion EMG Archive · 동작 근전도 아카이브

사람의 동작(걷기·달리기·계단 오르내리기·의자에서 일어서기와 앉기·야구 투구·바닥의 물건 들어올리기)을 공개 데이터셋의 **마커·지면반력·표면 근전도**로 OpenSim 근골격 모델에 재현하고,
실제 해부 메시(BodyParts3D) 위에 어느 근육이 언제 일하는지 색으로 보여 주는 환자 교육용 아카이브입니다.
근전도는 측정값이고, 근육 색의 일부(CMC·정적 최적화)는 모델 추정이며, 발 안쪽 근육·족저근막 색은 논문에 실린 다른 사람들의 평균 패턴(뷰어 v11, 문헌)입니다.

**사이트**: https://kkh4325.github.io/motion-anatomy-archive/

| 페이지 | 내용 |
|---|---|
| 첫 화면 | 동작 11개(걷기 · 달리기 · 계단 오르기 I · II · 계단 내려가기 I · II · 의자에서 일어서기 · 의자에 앉기 · 야구 투구 오타니형 · 야마모토형 · 바닥의 물건 들어올리기)의 카드와 3D 뷰어, 핵심 순간 바로 가기, 사용법, 최근 업데이트 |
| `emg/` EMG 아카이브 | 같은 근육을 여덟 동작에서 나란히 비교하고 CMC 추정과 겹침(상관 r · 지연 · on/off 일치) |
| `methods/` 만드는 법 | 데이터 → Scale/IK/RRA/CMC/ID → 체간 정적 최적화 → EMG 처리·비교 → 메시 정합 → 뷰어·카드 |
| `data/` 자료·출처 | 데이터셋·라이선스·자료 요청 목록·오프라인 파일 |
| `changelog/` | 업데이트 기록 (`CHANGELOG.md`) |

## 저장소 구성
```
index.html, card_run/, card_stairs/, card_stairs2/, card_stairsup/, card_stairsup2/, card_sts/, card_sit/, card_pitch/, card_pitch2/, card_lift/   동작별 카드(HTML)
card_hamstring/, card_elbow/, card_ankle/   부상 카드(HTML, 위험이 커지는 순간)
viewer/, viewer_run/, viewer_stairs/, viewer_stairs2/, viewer_stairsup/, viewer_stairsup2/, viewer_sts/, viewer_sit/, viewer_pitch/, viewer_pitch2/, viewer_lift/ 3D 뷰어(템플릿 viewer/index.html + 동작별 motion.json·메시 json, 각 ~17 MB)
card_data_*.json            카드 데이터(관절각·모멘트·반력·CMC·EMG 비교)
rajagopal_sim/              OpenSim 파이프라인 스크립트와 설정 파일(결과 .sto/.mot는 저장소에 없음, 재실행으로 생성)
emg/ trunk/ stairs/ stairs_lencioni/ sts/ sit/ pitch/ lift/ hamstring/ elbow/ ankle/ mesh/   EMG 처리, 체간 근다발 이식·정적 최적화, 계단 데이터 변환, 메시 정합·뷰어 패치·사이트 빌더
card3d/                     팔꿈치·발목 부상 카드 안의 3D 그림(뼈 메시와 움직임)
mesh/literature_src/        발 안쪽 근육·족저근막 문헌 곡선(논문 그림에서 읽어 냄)과 디지타이저 — 뷰어의 발 색(문헌 패턴)의 원자료
docs/                       만드는 법(methods.md), 자료 요청 목록, 참고 문헌
.github/workflows/pages.yml push마다 사이트를 만들어 GitHub Pages에 배포
```

## 업데이트 방법
1. 데이터·카드·뷰어를 다시 만듭니다(예: `python3 build_card_data.py` → `python3 build_cards.py`, 뷰어는 `python3 trunk/merge_motion.py <trial>`). 새 뷰어 기능은 템플릿 `viewer/index.html`에 패치(`mesh/patch_viewer_v*.py`)하고 모든 동작의 뷰어를 다시 생성(HTML만 바꿀 때는 `python3 trunk/merge_motion.py <trial> --html-only`)합니다.
   카드를 다시 만든 뒤에는 `python3 build_card_foot_section.py`로 "발바닥은?" 절을 다시 끼웁니다. 발 문헌 곡선을 고치면 `python3 mesh/build_literature_foot.py`로 여섯 뷰어의 `literature_foot.json`을 다시 씁니다.
2. `CHANGELOG.md` 맨 위에 날짜와 바뀐 내용을 적습니다(첫 화면 "최근 업데이트"에 자동으로 올라갑니다).
3. 커밋하고 `main`에 push하면 GitHub Actions가 `mesh/build_offline.py`(오프라인 번들 9개)와 `mesh/build_site.py`를 실행해 사이트를 올립니다(2–3분). 로컬에서 미리 보려면 `python3 mesh/build_site.py` 뒤 `dist/site/`에서 `python3 -m http.server 8000`.

새 동작을 추가할 때는 `viewer_<동작>/`·`card_<동작>/`을 같은 구조로 만들고 `mesh/build_site.py`의 동작 목록과 `mesh/site_emg.py`의 `MOTIONS`에 한 줄씩 보태면 됩니다.

## 라이선스와 출처
- 코드: MIT (`LICENSE`). 글·그림·카드·뷰어 화면·가공 데이터: CC BY-SA 4.0 (`LICENSE-CONTENT.md`). **투구(`pitch`, `pitch2`) 자료만 CC BY-NC-SA 4.0(비영리)**: `pitch/README.md`.
- BodyParts3D © DBCLS (CC BY-SA 2.1 JP), OpenSim · Rajagopal et al. 2016, Bruno et al. 2015 · Allaire et al. 2020 체간 모델(ross-wilkinson 저장소, MIT), Camargo et al. 2021 (CC BY 4.0), Lencioni et al. 2019 (CC BY 4.0), Mohseni et al. 2026 MMH (CC BY 4.0), three.js (MIT). 전체 표는 사이트의 "자료·출처 → 출처와 라이선스".
- 원시 측정 데이터는 포함하지 않았고(가공 결과만), 모든 자료는 공개 예제 피험자의 것입니다. **환자 자료는 올리지 않습니다.** 교육용 자료이며 진단·치료 결정을 대신하지 않습니다.
