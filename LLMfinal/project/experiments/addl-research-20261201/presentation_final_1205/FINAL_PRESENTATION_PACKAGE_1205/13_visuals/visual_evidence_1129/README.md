# 발표용 실제 연구 증거 자료 (2026-11-29)

기존 파일과 **이미 실행 중인** 로컬 웹 서버 화면에서만 추출했다.
- 하지 않은 것: 새 학습, GPU 추론, 기존 코드 수정, 서버 재시작.
- 화면 캡처: 별도 헤드리스 Firefox로 열람과 목록 선택만 했다. 저장 버튼은 누르지 않았다.
  - 캡처 뒤 라벨·상태 파일이 바뀌지 않았음을 확인했다. 바뀐 것은 서버 접속 로그뿐이다.
- 그래프·카드: 흰 배경, 300 dpi PNG.

## ⚠ 이용 권한

- **이용 권한 확인 필요**: 파일명이 `_original`로 끝나는 화면, `04_*/P??_frames_and_json.png`, `06_*/existing_*`에는 방송 영상(ZA·AF) 또는 TennisVL 영상·프레임이 포함될 수 있다.
- **영상 없이 사용 가능**:
  - 파일명이 `_novideo`로 끝나는 화면. 영상과 프레임 영역을 브라우저 화면에서만 회색으로 가렸고, 원본 파일은 바꾸지 않았다.
  - `*_text_only.png`, 카드·표 PNG, CSV.
- **서버 경로 가림**: AF 화면 배너의 서버 경로(계정 ID 포함)는 캡처 때 `[서버 경로 비공개]`로 바꿨다.

## 폴더

| 폴더 | 내용 | 출처 |
|---|---|---|
| `01_r1_train_loss/` | r1 학습 1,558 optimizer step별 Train Loss CSV(이동평균·grad_norm·메모리 포함), 한글/영문 그래프 | `tennisvl-qlora-20261128/runs/r1/steps.jsonl` (클립 ID 열 제외) |
| `02_labeling_web_AF_ZA/` | AF 라벨링(`/label-af`)·ZA 전체 경기 검수(`/match`) 웹 화면, 화면 크기와 전체 페이지 | 실행 중인 8765 semiauto-commentary |
| `03_tennisvl_label_review/` | TennisVL 라벨 불일치 검수 화면 3종<br>(a) 8773 주석 득점자 vs 점수 전이 불일치 판정<br>(b) 8775 검증 라벨 의심 7건 블라인드 검수<br>(c) 8774 시각 감사 | 실행 중인 각 서버 |
| `04_vlm_input_output/` | P27·P07·P21의 실제 VLM 입력 프레임(8/16/12장), 저장된 JSON 원문, 정답 비교, 입력 프롬프트. 텍스트 버전 카드와 `vlm_io_cases.json` 포함 | `frames_variable16/`, `tvl_val__r1-epoch2.jsonl`, `runs/r1/config.json`, `demo_cases.json` |
| `05_P27_P07_P21_v1_v2/` | 세 사례의 v1·v2 해설 CSV(위치 표기와 이름 표기, 평가 A 점수·선호·메모 요지)와 비교 카드 | `ab_comparison.csv`, `demo_cases.json`, `commentary_v1_v2.jsonl` |
| `06_demo_8771/` | 8771 데모 첫 화면과 P27·P07·P21 상세(오늘 캡처), 11-27 점검 스크린샷 4장, **동작 범위 안내 카드** | 실행 중인 8771, `browser_check/shots/` |
| `07_v2_saved_outputs/` | 최종 v2 해설의 저장 출력 340개 CSV(위치 표기·이름 표기), 요약 JSON, 상황별 대표 예 표 | `tennisvl-commentary-bridge-v2-20261128/results/commentary_v1_v2.jsonl`, `compare.json`, `test_bridge_v2.json` |
| `scripts/` | 캡처·생성 스크립트, 캡처 로그 | — |

`MANIFEST.csv`에는 파일별 출처, 영상 포함 여부, 메모가 있다. `SHA256SUMS`도 함께 있다.

## 8771 데모에 대해 꼭 밝힐 것

- **저장된 예측**: 화면의 Qwen 결과는 r1 epoch2를 미리 실행해 **저장한 예측**이다(TennisVL 검증 340). 데모 안에서 VLM 실시간 추론은 하지 않는다.
- **해설은 v1**: 화면의 해설 문장은 **규칙 기반 v1**이다. 최종 연구 구성은 **r1 epoch2 + v2**이므로, v2 문장은 `05`·`07` 폴더 자료를 써야 한다.
- **실시간 부분**: 실시간으로 도는 것은 사용자가 고친 5필드로 규칙 문장을 다시 만드는 CPU 처리(`POST /api/bridge`)뿐이다.

## 알아둘 점

- **영상이 안 보이는 화면**: 헤드리스 Firefox가 일부 MP4를 디코딩하지 못해 AF·ZA·8773 화면 원본의 영상 영역이 검거나 "No video with supported format"으로 보인다. 브라우저 코덱 문제(기존 기록에도 있음)이며 서버 문제가 아니다. 발표에는 `_novideo` 판을 권장한다.
- **8775·8774 화면**: 사람 판정이 저장된 상태가 그대로 보인다(검수 결과 열람).
- **평가 A**: P27·P07·P21의 평가 A 점수와 메모는 평가자 1명(연구자 본인)이 AI 보조를 받아 남긴 개발용 평가다.
- **검증 손실 없음**: r1 학습에는 검증 손실이 기록되지 않았다. 그래프는 Train Loss만 보여 준다.
