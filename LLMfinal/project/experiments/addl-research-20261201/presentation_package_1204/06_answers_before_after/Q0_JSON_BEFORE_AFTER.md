# 파인튜닝 전후 실제 답변 원문 — Q0(JSON 5항목), G2 대표 8클립

- 출처: `presentation_1203/qa/qa_outputs.jsonl`(12-04 저장된 실제 생성, 원본 Qwen3-VL-4B = base, 최종 B_s42_e2 = ft), 정답 `qa_clips.json`. **저장 결과이며 실시간 추론 아님.**
- 같은 입력: PROMPT5, variable16 프레임, greedy 64 토큰.
- **Q1–Q5(자유형 답변)는 포함하지 않았다.** 사람 블라인드 판정(G2 80행·M1 40행) 대상이라 모델 표시가 붙은 원문은 대응표와 같은 정보다. 판정 완료 후 `qa_outputs.jsonl`에서 추가한다.
- Q0은 판정 대상이 아니다(판정표는 Q1–Q5만).

## 클립 1 (서브 종료/-)

- 정답: `{"server": "아래쪽", "shot_count": 2, "last_shot": "포핸드", "end_phase": "서브 종료", "point_winner": "아래쪽"}`
- 원본(파인튜닝 전): `{"server": "아래쪽", "shot_count": 12, "last_shot": "백핸드", "end_phase": "라리 종료", "point_winner": "아래쪽"}` (토큰 45, 한도 도달 False)
- 최종(파인튜닝 후): `{"server":"아래쪽","shot_count":2,"last_shot":"백핸드","end_phase":"서브 종료","point_winner":"아래쪽"}` (토큰 35, 한도 도달 False)

## 클립 2 (서브 종료/-)

- 정답: `{"server": "위쪽", "shot_count": 2, "last_shot": "백핸드", "end_phase": "서브 종료", "point_winner": "위쪽"}`
- 원본(파인튜닝 전): `{"server": "위쪽", "shot_count": 12, "last_shot": "백핸드", "end_phase": "라리 종료", "point_winner": "아래쪽"}` (토큰 44, 한도 도달 False)
- 최종(파인튜닝 후): `{"server":"위쪽","shot_count":2,"last_shot":"백핸드","end_phase":"서브 종료","point_winner":"위쪽"}` (토큰 33, 한도 도달 False)

## 클립 3 (랠리 종료/포핸드)

- 정답: `{"server": "아래쪽", "shot_count": 2, "last_shot": "포핸드", "end_phase": "랠리 종료", "point_winner": "위쪽"}`
- 원본(파인튜닝 전): `{"server": "아래쪽", "shot_count": 12, "last_shot": "백핸드", "end_phase": "라리 종료", "point_winner": "아래쪽"}` (토큰 45, 한도 도달 False)
- 최종(파인튜닝 후): `{"server":"아래쪽","shot_count":2,"last_shot":"백핸드","end_phase":"서브 종료","point_winner":"아래쪽"}` (토큰 35, 한도 도달 False)

## 클립 4 (랠리 종료/포핸드)

- 정답: `{"server": "아래쪽", "shot_count": 5, "last_shot": "포핸드", "end_phase": "랠리 종료", "point_winner": "위쪽"}`
- 원본(파인튜닝 전): `{"server": "아래쪽", "shot_count": 12, "last_shot": "백핸드", "end_phase": "래리 종료", "point_winner": "아래쪽"}` (토큰 45, 한도 도달 False)
- 최종(파인튜닝 후): `{"server":"아래쪽","shot_count":5,"last_shot":"포핸드","end_phase":"랠리 종료","point_winner":"위쪽"}` (토큰 34, 한도 도달 False)

## 클립 5 (랠리 종료/포핸드)

- 정답: `{"server": "아래쪽", "shot_count": 4, "last_shot": "포핸드", "end_phase": "랠리 종료", "point_winner": "위쪽"}`
- 원본(파인튜닝 전): `{"server": "아래쪽", "shot_count": 12, "last_shot": "백핸드", "end_phase": "라리 종료", "point_winner": "아래쪽"}` (토큰 45, 한도 도달 False)
- 최종(파인튜닝 후): `{"server":"아래쪽","shot_count":4,"last_shot":"백핸드","end_phase":"랠리 종료","point_winner":"위쪽"}` (토큰 34, 한도 도달 False)

## 클립 6 (랠리 종료/백핸드)

- 정답: `{"server": "위쪽", "shot_count": 9, "last_shot": "백핸드", "end_phase": "랠리 종료", "point_winner": "아래쪽"}`
- 원본(파인튜닝 전): `{"server": "아래쪽", "shot_count": 12, "last_shot": "백핸드", "end_phase": "라리 종료", "point_winner": "아래쪽"}` (토큰 45, 한도 도달 False)
- 최종(파인튜닝 후): `{"server":"위쪽","shot_count":9,"last_shot":"백핸드","end_phase":"랠리 종료","point_winner":"아래쪽"}` (토큰 34, 한도 도달 False)

## 클립 7 (랠리 종료/백핸드)

- 정답: `{"server": "위쪽", "shot_count": 4, "last_shot": "백핸드", "end_phase": "랠리 종료", "point_winner": "위쪽"}`
- 원본(파인튜닝 전): `{"server": "아래쪽", "shot_count": 12, "last_shot": "백핸드", "end_phase": "래리 종료", "point_winner": "아래쪽"}` (토큰 45, 한도 도달 False)
- 최종(파인튜닝 후): `{"server":"위쪽","shot_count":3,"last_shot":"포핸드","end_phase":"랠리 종료","point_winner":"위쪽"}` (토큰 33, 한도 도달 False)

## 클립 8 (랠리 종료/백핸드)

- 정답: `{"server": "위쪽", "shot_count": 3, "last_shot": "백핸드", "end_phase": "랠리 종료", "point_winner": "위쪽"}`
- 원본(파인튜닝 전): `{"server": "아래쪽", "shot_count": 12, "last_shot": "백핸드", "end_phase": "래리 종료", "point_winner": "아래쪽"}` (토큰 45, 한도 도달 False)
- 최종(파인튜닝 후): `{"server":"위쪽","shot_count":5,"last_shot":"포핸드","end_phase":"랠리 종료","point_winner":"위쪽"}` (토큰 33, 한도 도달 False)
