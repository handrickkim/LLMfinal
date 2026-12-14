# 12-04 자율 실행 종합 보고 (실제 서비스 검증·웹 점검·발표 근거)

## 완료
- B_s42_e2 실제 탑재 초기 검증(3/3, 평가 코드와 출력·해설 일치 3/3).
- ZA 1세트 웹 리허설, AF 외부 보조 평가 1회(오프라인), 채점, 웹 회귀·동기화 시험.
- 발표 근거 `presentation_1203/PRESENTATION_EVIDENCE_1204.md`(17절, 슬라이드 초안 18장, 예상 질문 13개).
- 재현 화면 `presentation_1203/screens_1204/`(ZA·AF 성공·실패 사례, M1 답변) — 저장 결과, 실시간 아님.
- 블라인드 판정 준비: `presentation_1203/qa/RATING_CLIPS.md`(답변 없는 판정용 화면), RATING_GUIDE 정정, 판정표 해시 `qa/RATING_FILES_1204.sha256`.

## 핵심 수치 [실측] — 상세 `SERVICE_VALIDATION_1204.md`
| 항목 | ZA 1세트(개발용) | AF 3세트(외부 보조) |
|---|---|---|
| 영상 → 처리 시간 | 489 s → 300 s | 1,446 s → 1,303 s |
| 분석 성공 | 33/33 | 119/119 |
| 분할 P / R (τ 0.5, 순환) | 0.909 / 1.000 | 1.000 / 0.975 |
| 누락 / 중복 | 0 / 0 | 3 / 0 |
| 서버 | 1.00 | 1.00 |
| 득점자 Acc (기준선) | 0.70 (0.50) | 0.723 (0.723) |
| 종료 국면 | 0.76 | 0.89 |
| 타구 수 | 0.21 | 판정 불가 |
| 해설 사실 정확도(P0) / 치명 | 0.20 / 0.30 | 0.68 / 0.28 |
| 추론 / 최대 메모리 | 4.05 s / 4.27 GiB | 3.94 s / 4.27 GiB |

## 실패·미검증
- 실패한 단계 없음. 단, 성능상 주의: ZA 타구 수 0.21, AF 득점자 Acc가 항상 서버 기준선과 같음.
- 미검증(사용자 확인 필요): 실제 브라우저 화면·재생, 음성 청취, 진행률 화면 표시, 끌어다 놓기 업로드, 실제 화면 캡처(헤드리스 Firefox 실행 불가). 대용량 업로드 node 시험 미재실행(시험 파일 없음).
- 블라인드 판정 미완료(G2 80행·M1 40행, 0행 입력).

## 서비스 접속 (실제 모델, 필요할 때만)
```bash
cd $TENNIS_WORKSPACE/tennis-commentary/inference-web-20261201
nvidia-smi --query-compute-apps=pid --format=csv,noheader   # 비어 있어야 함
CUDA_VISIBLE_DEVICES=0 taskset -c 16-19 nice -n 10 $TENNIS_WORKSPACE/tennis-vlm-env/bin/python -I -B infer_server.py --config config_final_test.json
```
- VSCode Ports 탭에서 8783 포워딩 → `http://localhost:8783/`. 끝나면 PID로 종료하고 GPU 반환 확인. Mock은 8781(그대로).
- ZA 리허설 결과(작업 ffd71f540b45)는 8783 jobs 폴더에 남아 있다. 서버를 다시 켰을 때 화면 목록에 나오는지는 확인하지 않았다(미검증).

## 사용자가 할 일
1. 블라인드 판정: `qa/RATING_CLIPS.md` 열기 → `report/rating_sheet.csv`(80행) → `report_m1/rating_sheet_m1.csv`(40행) → 집계(`qa/RATING_GUIDE.md`). 대응표는 끝까지 열지 않기.
2. 실제 브라우저 확인과 화면 캡처: 8783에서 업로드·분할·진행률·타임라인·재생 동기화·음성·다운로드.
3. 발표 근거 검토 후 PPT 제작 지시.

## 최종 상태
- GPU 52 MiB, 실행 중 GPU 프로세스 0. 시험 서버 8783 종료.
- 기존 포트 8765, 8770–8777, 8780, 8781 모두 응답 200. 8781은 mock.
