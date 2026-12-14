# 블라인드 판정표 사용법 (평가자용)

기준은 `EVAL_CRITERIA_PREREG.md`(개정 1)이며 바꾸지 않는다.

## 판정할 파일
| 표 | 파일 | 행 수 | 답변 표지 |
|---|---|---|---|
| G2(원본 대 최종 모델) | `report/rating_sheet.csv` | 80 = 8클립 × Q1–Q5 × 2 | A/B(무작위) |
| M1(멀티태스크, 별도) | `report_m1/rating_sheet_m1.csv`(M1 완료 후 생성) | 40 = 8클립 × Q1–Q5 | C |

- **`rating_key*.csv`(답변 표지와 모델의 대응표)는 판정을 모두 마칠 때까지 열지 않는다.**
- 두 표는 섞지 않는다. G2 표를 먼저 끝낸다.

## 진행 방법
1. 클립 화면을 연다.
   - `report/screens/clip_NN.html`: 영상과 정답 5항목. 저장된 결과를 재현한 화면이며 실시간 추론이 아니다.
   - 영상을 보지 않고 판정하려면 `clip_NN_novideo.html`을 쓴다.
2. 각 행의 `answer`를 읽고 숫자 칸 6개를 채운다(모두 정수, 빈 칸 금지).

| 열 | 채우는 법 |
|---|---|
| 질문 준수(0-2) | 2 = 질문에 맞게 답함, 1 = 일부만 답하거나 형식이 어긋남, 0 = 답하지 않음 또는 반복·무관한 출력 |
| 5항목 사실: 정답 수 | 서버, 득점자, 타구 수, 마지막 타구, 종료 국면 가운데 답변이 **말한** 것 중 정답과 맞는 개수 |
| 5항목 사실: 오답 수 | 위 5항목 가운데 말했지만 정답과 다른 개수 |
| 판단 불가 진술 수 | 정답 5항목으로 확인할 수 없는 진술(코스, 기술, 감정, 점수, 이름 등). **오답으로 세지 않는다** |
| 테니스 용어 사용 수 | 테니스 용어가 쓰인 횟수(같은 용어 반복은 1회) |
| 테니스 용어 명백한 오용 수 | 용어의 뜻 자체가 맞지 않게 쓰인 횟수. 예: 1구인데 '랠리', 득점자가 서버인데 '더블폴트' |

- 메모 칸에는 반복, 길이 한도, 지어낸 정보 등을 자유롭게 적는다.
- 전술 판단은 하지 않는다. 비전문가 판정이다.

## 집계
```
cd experiments/addl-research-20261201/presentation_1203
$TENNIS_WORKSPACE/tennis-vlm-env/bin/python -I -B scripts/rating_tools.py aggregate qa/report/rating_sheet.csv qa/report/rating_key.csv qa/report/rating_result
$TENNIS_WORKSPACE/tennis-vlm-env/bin/python -I -B scripts/rating_tools.py aggregate qa/report_m1/rating_sheet_m1.csv qa/report_m1/rating_key_m1.csv qa/report_m1/rating_result_m1
```
- 빈 칸이 있으면 거부된다. 중간 확인만 하려면 `--partial`을 붙인다.

## 한계(보고서에 그대로 적는다)
- 연구자 1인이 판정한다.
- 판정 전에 모델별 사례와 자동 지표(반복률, 길이 한도 등)가 일부 공유됐다. 그래서 **완전한 블라인드가 아니다.**
- M1 표는 체계가 하나뿐이라 표 안에서 블라인드가 성립하지 않는다.

## 정정 (12-04 08:40): 판정 중에는 `report/screens/`를 쓰지 않는다
- `report/screens/clip_NN.html`과 `clip_NN_novideo.html`은 발표용이다. 답변이 "파인튜닝 이전/이후"로 표시돼 있어 A/B 대응이 드러난다.
- 판정에는 **`qa/RATING_CLIPS.md`**를 쓴다. 클립별 영상 링크와 정답 5항목, 질문 Q1–Q5만 있고 모델 답변은 없다. VSCode에서 영상 링크를 클릭하면 편집기 안에서 재생된다.
- 답변은 판정표 CSV의 `answer` 열에서만 읽는다.
