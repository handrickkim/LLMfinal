# Test-B 시연 클립 선정 — 사전 고정 기준 (2026-12-09, 추첨 전 작성)
- 모집단: testB/data/test.jsonl 380클립(19경기).
- 제외: 노출 가능성 기록 경기 20250907-M-US_Open-F-Jannik_Sinner-Carlos_Alcaraz 전체(20클립, TESTB_EXPOSURE_NOTE_1203.md).
- 중복 조건: clip_id·match_id가 B 학습, r1 학습, D 학습(s42·s43), TC/TS 학습·평가, M1 학습, Val-B 어디에도 없을 것.
- 파일 조건: pool/data/clips/<clip_id>.mp4 존재, sha256 = testB frame_manifest video_sha256.
- 길이: source_frames/source_fps 5.0–15.0 s.
- 가독성(정답 5항목만 사용, 모델 예측·정확도 미사용):
  end_phase = 랠리 종료, shot_count 3–6, last_shot ∈ {포핸드, 백핸드}.
- 추첨: 조건 통과 clip_id를 정렬 → random.Random(20261209).choice. 재추첨 없음.
- 사용하지 않는 것: testB/results/* (모든 모델 예측·평가), TennisVL test 기술형 주석 파일.
- 원시 주석: 선택된 1클립의 rallies_test.jsonl 행만 읽는다(test 평가는 12-04 1회로 종료됨).
