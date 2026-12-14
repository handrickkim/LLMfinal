# Test-B 시연 클립 선정 (2026-12-09, CPU·읽기 전용)
- 선정: 20230610-W-Roland_Garros-F-Iga_Swiatek-Karolina_Muchova_111495_111636 (2023 롤랑가로스 여자 단식 결승, 시비옹테크–무호바)
- 영상: addl-research-20261201/pool/data/clips/<clip_id>.mp4 · 1,097,583 B · 5.68 s(142프레임, 25 fps) · 1280×720 · sha256 928079f9…(testB frame manifest와 일치)
- 정답: 아래쪽 서버 · 3구 · 포핸드 · 랠리 종료 · 아래쪽 득점 (무호바 서브 → 시비옹테크 백핸드 리턴 → 무호바 인사이드아웃 포핸드 위너)
- 원시 주석 RAW_ANNOTATION_TESTB.json(rallies_test.jsonl 해당 1행), labels.target 재변환 = Test-B 정답 (TARGET_TESTB.json, identical=true)
- 방법: SELECTION_PREREG.md(추첨 전 고정, sha256 SELECTION_PREREG.sha256) → select_clip.py, 후보 143클립(18경기), random.Random(20261209).choice, 재추첨 없음
- 모델 예측·평가 파일(testB/results)은 열지 않음. 노출 기록 경기(Sinner–Alcaraz) 제외.
- 주의: Test-B는 최종 평가 데이터. 시연 결과는 기능 시연이며 성능 근거는 Test-B 380 전체 지표다.
