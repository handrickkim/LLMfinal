# TennisCast 발표 데이터 일관성 검증 패키지 (2026-12-09)

최종 발표자료(36장)에 나온 수치가 실제 연구 원자료와 맞는지 다시 확인한 결과입니다. 학교 서버의 기존 파일을 CPU로 읽기만 했고, 학습·추론·GPU·서비스 실행·데이터 변경은 하지 않았습니다.

## 결과 한눈에

| 검증 | 항목 | PASS | MISMATCH | UNVERIFIED |
|---|---|---|---|---|
| 원자료 재계산 | 150 | 148 | 0 | 2 |
| PPT ↔ 원자료 대조 | 115 | 111 | 3 | 1 |

- 데이터 규모·분할·겹침·해시와 모델 지표에는 불일치가 없습니다.
- PPT 서술 3곳을 고치기를 권장합니다(본문 14, 본문 8 노트, 부록 27). 핵심 성능 수치는 바뀌지 않습니다.

## 파일

| 파일 | 내용 |
|---|---|
| `DATA_CONSISTENCY_REPORT.md` | 전체 보고서: 방법, 데이터·지표 요약, 평가 조건 차이, 한계 |
| `PPT_CORRECTIONS.md` | 슬라이드별 수정 권장. 기존 표현 → 권장 표현 → 원자료 근거 |
| `PPT_CONSISTENCY_TABLE.md` | PPT 수치 115항목 대조표(슬라이드·위치·발표 표현·원자료 값·상태) |
| `METRIC_VERIFICATION.csv` | 원자료 재계산 150항목(분자·분모, 지표 정의, 근거 파일) |
| `DATASET_VERIFICATION.csv` | 데이터셋 규모, 분할·겹침·해시 확인 |
| `DATA_OVERLAP_VERIFICATION.json` | 데이터 쌍별 클립·경기·선수 겹침, 학습 파일 해시 대조, 해석 |
| `scripts/` | 검증 스크립트 사본. 서버 절대경로를 `<PROJECT_ROOT>`로 바꿨으므로 실행하려면 실제 경로로 되돌려야 함 |
| `SHA256SUMS` | 위 파일들의 해시 + 검증 대상 PPT 파일의 해시(무변경 확인용) |

## 상태 표기

- **PASS**: 원자료와 일치(반올림 포함). `category` 열에서 ‘일치’, ‘반올림 일치’, ‘정의·조건 차이(주의)’, ‘문서 기록 일치’를 구분합니다.
- **MISMATCH**: 발표 표현이 원자료와 다릅니다.
- **UNVERIFIED**: 원칙상 또는 접근 제한 때문에 다시 계산하거나 확인하지 않았습니다(사유 기재).

## 포함하지 않은 것

원본 영상, 프레임, 모델 가중치, 전체 데이터셋, 클립별 개별 예측 파일, 계정·인증 정보, 발표자 개인정보는 넣지 않았습니다. 근거 파일은 서버 안의 상대경로(`experiments/...`)로만 표기했습니다.

## 재현 순서 (서버 내부)

```
python3 -I scripts/compare_models_copy.py <set> <ref> name=eval.jsonl ...   # Val-B·Test-B 지표
python3 -I scripts/verify_all.py                                              # 원자료 재계산 → verify_result.json
python3 -I scripts/extract_pptx.py <pptx>                                     # PPT 본문·표·차트·노트 추출
python3 -I scripts/verify_ppt.py                                              # PPT ↔ 원자료 대조 → ppt_result.json
python3 -I scripts/build_outputs.py                                           # CSV·JSON·대조표 생성
```
