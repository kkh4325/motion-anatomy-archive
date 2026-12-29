# 바닥의 물건 들어올리기 (Card 09)

자료: MMH 데이터셋, Mohseni M, Hulleck AA, El Rich M, Arjmand N. bioRxiv 2026, doi 10.64898/2026.04.22.718747 (CC BY 4.0, 심사 전 논문). 참가자 S04의 L1 파일에서 바닥의 2 kg 물건을 허리 굽혀 드는 구간(`stoop`)과 쪼그려 앉아 드는 구간(`squat`)을 썼습니다. 원본 파일은 저장소에 없습니다.

## 순서
1. `scan_windows.py`, `export_mmh.py`: 들기 구간과 물건이 떨어지는 순간(`lift_events.json`), 마커·반력·손 힘 내보내기
2. `knee_centre.py`, `make_scale_ik_lift.py`: 움직임에서 구한 무릎 중심, 크기 조절, IK. 두 동작이 같은 모델을 씀
3. `run_dynamics_lift.py`: 거른 움직임과 역동역학(`dynamics_lift.json`)
4. `trunk/transplant_trunk.py K`, `run_so_lift.py K`, `trunk/so_summary.py K`, `correct_back_arm.py K`: 정적 최적화와 허리 근육 지렛대 보정 (K = stoop, squat)
5. `emg/process_emg_lift.py`, `survey_ten.py`: 양쪽 다리 EMG, 10명 확인(`survey_ten.json`)
6. `build_card_data_lift.py K`, `trunk/build_lift_viewer.sh`, `trunk/merge_motion.py K`, `build_literature_lift.py`, `build_card_lift.py`: 카드 데이터, 뷰어, 문헌 값, 카드

## 알아 둘 점
- 손에 걸린 힘은 재지 않았습니다. 물건 무게와 손의 가속도로 추정했습니다. 상자 크기는 자료에 없어 그림입니다.
- 허리는 관절 하나이고 인대는 없습니다. 디스크 압박력은 계산하지 않았습니다.
- 정적 최적화는 앉아 들기의 대퇴직근·전경골근을 거의 0으로, 굽혀 들기의 전경골근을 너무 크게 냅니다. 근전도와 맞지 않으니 쓰지 마세요.
- 광배근은 이 자료에서 측정도 계산도 없습니다. 뷰어 색은 문헌 평균입니다(`build_literature_lift.py`). 앉아 들기는 Vakos 1994의 네 구간 값, 굽혀 들기는 거기에 Frost 2009의 자세별 비율(약 1.6)을 곱한 환산값, 빈손으로 내려가는 구간은 자료 없음(회갈색)입니다. 복횡근은 계산에서 뺐습니다.
- 카드의 몸통 근전도 표는 `trunk_emg_literature.json`에서 옵니다. Vakos와 Frost의 값은 논문 그래프에서 읽은 것이고, 논문 파일은 저장소에 없습니다.
- 근전도는 이 사람의 72번 동작 중 최대를 1로 놓았습니다(최대 수축 측정 없음).
