# TennisCast AI 웹 서비스 구조 (12-05 최종, 8783)

- **근거:** 실제 코드 `inference-web-20261201/`(infer_server.py, chunked_upload.py, library.py, match_analysis.py, segment_edit.py, static/).
- 이 문서는 코드를 읽어 정리한 것이다. 코드는 바꾸지 않았다. 예외는 12-05 ImportError 수정 1곳이다(`FIX_IMPORT_ERROR_1205.md`).

## 1. 구성

| 계층 | 구성 요소 | 내용 |
|---|---|---|
| 화면 | `static/index.html`, `app.js`(포인트), `match.js`(전체 경기), `app.css` | 업로드·진행 단계·결과·타임라인 편집. 음성은 **브라우저 내장 speechSynthesis**(서버 TTS 아님) |
| 서버 | `infer_server.py`(Python 표준 `ThreadingHTTPServer`) | 127.0.0.1 전용. 작업 폴더별 `job.json` 상태 저장 |
| 업로드 | `chunked_upload.py` UploadStore | 10 MB 청크 스트리밍, 청크·전체 SHA-256, 상한 10 GB, 디스크 여유·세션 수 검사, 취소·TTL 정리 |
| 서버 영상 | `library.py` | 승인된 폴더만, 불투명 ID 선택(경로 입력 없음), 심볼릭 링크 제외 |
| 모델 | QwenBackend | Qwen3-VL-4B-Instruct NF4 + **B_s42_e2** LoRA, 첫 요청 때 적재, 추론 잠금(1개씩) |
| 해설 | `bridge_v2`(규칙 기반 v2, P0) | 5항목 → 한국어 문장, 불확실 항목은 생략(notes) |
| 전체 경기 | `match_analysis.py`, `segment_edit.py` | 분할 → 포인트별 순차 추론 → 타임라인. 구간 수정·추가·삭제 기록 |

## 2. 처리 흐름

**포인트 영상(1–90 s, ≤ 200 MB)**
1. `POST /api/jobs`로 업로드한다.
2. OpenCV로 길이·코덱을 검증한다.
3. 가변 프레임(최대 16장)을 추출한다.
4. 모델이 5항목 JSON(서버, 타구 수, 마지막 타구, 종료 국면, 득점자)을 낸다.
5. v2 해설을 만든다.
6. `result.json`, `commentary.txt`로 받는다.

**전체 경기(≤ 10 GB·4 h)**
1. 영상은 두 경로로 들어온다.
   - 청크 업로드: `POST /api/uploads` → `PUT …/chunks/{i}` → `POST …/complete`
   - 서버 영상 선택: `POST /api/library/{id}/analyze`
2. probe: 모든 프레임의 HSV 히스토그램과 코트 점수를 계산한다. 프레임당 약 512 B다.
3. 자동 분할: ZA 규칙(court_score)과 AF v2 규칙(회녹색 코트) 중 자동 선택한다.
4. 유효 구간마다 프레임 추출 → 추론 → 해설을 순차로 진행한다. 실패한 포인트는 그 포인트에만 기록한다.
5. `timeline.json`을 만든다. 영상 재생과 동기화되고 구간 편집 뒤 재분석할 수 있다.

**자원 제어**
- 전체 경기 분석은 `MATCH_SEM`으로 한 번에 1개만 돈다.
- 모델은 1개만 상주하고 추론은 잠금으로 직렬화한다.
- 시작 스크립트가 FINAL_SELECTION 해시(17/17)를 확인하고, GPU를 다른 프로세스가 쓰고 있으면 시작하지 않는다(서비스 자체에는 메모리 감시 기능이 없다).

## 3. 검증 이력

| 일시 | 검증 | 결과 | 근거 |
|---|---|---|---|
| 12-04 | 통합 3클립 | 3/3, 평가 코드와 출력 일치(PARITY_OK), 추론 약 4 s, 4.09 GiB | `07_service_ZA_AF/` |
| 12-04 | ZA 1세트 웹 리허설 | 489 s 영상 → 300 s, 33/33 | 같은 곳 |
| 12-04 | AF 3세트 오프라인 | 1,446 s → 1,303 s, 119/119 | 같은 곳 |
| 12-05 | 재시작 스모크 | 6단계 통과, 13.1 s | `smoke_1205.json` |
| 12-05 | ImportError 수정 후 | 343 MB 업로드 → 51/51 타임라인(426 s), 조코비치 11/11, 포인트 2회 정상, 검증 오류 문구 4종 | `import_error_fix/`, `verify_343MB/` |

## 4. 서비스 범위와 한계
- **기능:** 5항목 인식과 규칙 기반 해설뿐이다. TC 기술 어댑터는 탑재하지 않았다(NO-GO).
- **처리 방식:** 사후 처리이며 실시간 중계가 아니다.
- **영상 형식:** ffmpeg이 없어 변환하지 않는다. OpenCV로 읽을 수 있는 mp4·webm·mov·m4v·mkv만 처리한다.
- **분할 품질:** ZA·AF 두 중계 외 영상에서는 검증하지 않았다.
- **업로드 규모:** 2 GB는 업로드 세션 승인까지만 확인했고, 실제 전송은 343 MB까지 확인했다.
