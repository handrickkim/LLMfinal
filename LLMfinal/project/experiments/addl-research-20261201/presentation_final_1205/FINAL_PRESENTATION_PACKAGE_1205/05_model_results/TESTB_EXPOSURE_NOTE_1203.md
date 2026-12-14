# test-B 정보 노출 가능성 기록 (12-03)

## 경위
- 12-03 약 11:50–12:00, 사용자 지시로 "중계 음성 전사(audio_transcription) 기존 자료"를 확인했다.
  - TennisVL 원본 파일 3개에서 문자열 출현 수를 셌다. 그중 하나가 TennisVL **test 분할** 파일(`tennisvl-integration-20261127/downloads/github/data/tennis_data_test_stats_.json`)이다.
  - 대표 8클립과 val-B ID가 각 파일에 있는지 대조했다(test 파일에는 0개).
- 이때 test 파일에서 `audio_transcription` 문자열 주변 약 600자를 화면(대화 로그)에 출력했다.
- 출력된 내용은 한 포인트의 기술형 주석 일부다.
  - `point_loser: Carlos Alcaraz`, `reason: Jannik Sinner forehand at net inside-in, winner`
  - 다음 포인트 메타의 시작 부분(`server: Jannik Sin…`)
  - 중계 전사 문장 1개(첫 서브 성공률 관련 해설)
- **clip_id는 출력되지 않았다.**

## test-B 포함 여부 확인 (허용된 manifest만 사용)
- `protocol/test_B_ids.jsonl`(clip_id와 match_id만, 정답 없음)을 확인했다.
  - test-B는 19경기 380클립이다.
  - Sinner–Alcaraz 경기는 `20250907-M-US_Open-F-Jannik_Sinner-Carlos_Alcaraz` 하나로, 20클립이 들어 있다.
- 출력된 발췌에 clip_id가 없다. 이 포인트가 그 경기인지, 그 경기라면 test-B 20클립 중 하나인지는 test 분할 데이터를 더 읽어야만 알 수 있다.
- 봉인된 정답과 추가 test 데이터는 열지 않았다.
- **판정: 미확인.**
  - 같은 경기가 test-B에 포함되어 있으므로 포함될 가능성은 있다.
  - 최악의 경우 test-B 1클립의 득점자(Sinner)와 마지막 타구(포핸드)가 노출된 것이다.

## 처리
- 이 내용은 모델 학습, 모델 선정, 프롬프트 수정, 평가 정책 결정에 **쓰지 않는다.** 노출 시점에는 다음이 이미 고정되어 있었다.
  - 모델과 학습 설정
  - 선정 규칙: PROTOCOL.md, make_final_selection
  - 해설 정책: COMMENTARY_POLICY_FREEZE
  - G1·G2 질문과 클립
- test-B 표본은 제거하거나 교체하지 않는다.
- test-B 결과 보고 때 이 기록을 함께 인용한다.
- 재발 방지: TennisVL test 분할 파일은 이후 열지 않는다. 문자열 검사가 필요하면 내용을 출력하지 않고 개수만 센다.
