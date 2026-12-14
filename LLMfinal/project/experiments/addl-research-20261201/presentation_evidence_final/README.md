# TennisCast AI 최종 발표 추가 증거 (2026-12-09 갱신)

**이번 작업 범위**
- 8783 최종 서비스(B_s42_e2 + 규칙 기반 v2 P0)를 다시 켜서 **실제 모델 추론을 1회** 했다.
- 학습·모델·데이터·코드·평가 결과는 바꾸지 않았다.

## 핵심 사실
1. **클립:** `20250605-W-Roland_Garros-SF-Iga_Swiatek-Aryna_Sabalenka_131687_131834`. 최종 **B 학습 데이터(6,442개)에 포함**된 클립이다.
2. **원시 주석 → 학습 정답:** TennisVL 원시 주석에 `labels.target()`을 다시 적용한 결과가 저장된 학습 정답과 5/5 같다.
   - B 전체로도 6,442/6,442 일치한다.
   - 이것은 **변환 과정의 재현성**이다. 모델 정확도나 라벨 정확도 100%를 뜻하지 않는다.
3. **신규 실제 추론(12-09, job 65d672915e40):** 예측이 학습 정답과 **5/5 일치**했다.
   - 생성 시간 4.54 s, 브라우저 기준 전체 처리 13.8 s(첫 요청이라 모델 적재 포함)
   - GPU 최대 4,444 MiB
   - 학습 클립이므로 **기능 시연용**이다. 일반화 근거는 test-B(득점자 Macro-F1 0.713)다.
4. **343 MB 영상 타임라인:** 12-05에 분석해 **저장된 결과를 열람**한 화면이다(51/51, 실패 0). 재분석하지 않았다.
5. **음성:** 브라우저 음성 합성의 동작 상태(`speechSynthesis.speaking = true`)까지만 확인했다. **실제 소리 출력은 검증하지 못했다.**
6. **다운로드:** `result.json`, `commentary.txt`, 343 MB `timeline.json`을 읽기 전용으로 받았다. 3개 모두 HTTP 200이고 정상적으로 열렸으며, 저장 파일과 바이트가 같다(`DOWNLOAD_CHECK_1209.json`).
7. **서비스 종료:** PID 798684를 확인한 뒤 종료했다. GPU는 52 MiB(유휴)로 반환됐다.
8. **최종 서비스 구성:** B_s42_e2 + v2 P0. TC 기술 분류는 쓰지 않는다.

## 파일
| 파일 | 내용 |
|---|---|
| `RAW_ANNOTATION_EXAMPLE.json` | TennisVL 원시 메타데이터 1포인트(원본 필드명) |
| `TRAINING_TARGET_EXAMPLE.json` | B 학습 저장 정답 + 재변환 결과 |
| `ANNOTATION_TO_TARGET_TABLE.md` | 원시 필드 → 5항목 변환 표 |
| `DATA_PAIR_VERIFICATION.md` | 출처·sha256·일치 검증·프레임 정보 |
| `PROMPT5.txt` | 학습·서비스 지시문 원문 |
| `MODEL_RAW_OUTPUT_EXAMPLE.json` | 신규 추론의 모델 원문 출력·처리 정보(서버 경로 제외) |
| `PREDICTION_EXAMPLE.json` | 파싱된 5항목 예측 + 해설 |
| `PREDICTION_VS_TARGET.md` | 학습 정답 vs 예측 비교표 |
| `COMMENTARY_EXAMPLE.txt` | 생성된 v2 P0 한국어 해설 |
| `DEMO_CLIP_RESULT.md` | 신규 추론 조건·입력·출력·시간·자원 |
| `SERVICE_SCREEN_VERIFICATION.md` | 화면별 설명. 신규 추론과 저장 결과 열람을 구분하고, 가림 방식을 적었다 |
| `SERVICE_SCREEN_STATUS.md` | 재실행 전 상태 기록(12-09 오전) |
| `screens_external/*.png` | **외부 공유 가능 가림본** 11장. 방송 영상·서버 경로·서버 영상 파일명을 가렸다 |
| `DOWNLOAD_CHECK_1209.json` | 다운로드 API 3종 읽기 전용 확인 결과 |
| `service_run_gpu_samples_1209.csv` | 0.5초 간격 GPU·RSS 측정값. 열: 시각, GPU 전체 MiB, 프로세스별 MiB, 서버 RSS KB |
| `SHA256SUMS` | 해시 |

**가림 없는 원본 캡처**(`screens/`)는 **ZIP에 넣지 않았다.** 방송 영상과 계정명이 들어간 서버 경로가 보이기 때문이다. 내부 발표에 필요하면 서버 폴더에서 직접 가져온다.
