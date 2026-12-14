# review_1205 — RAG 탐색 결과 검수 자료 (12-05, CPU만 사용)

이 폴더는 결과 정리용이다. 기존 결과 `results/*`와 사전 등록 파일은 읽기만 했고 변경하지 않았다. 사전 등록 해시 검증을 통과했다.

1. `01_text_eval_table.md`, `01_text_eval_table.csv`: 30문항의 질문, 기준 정답, A·B·D 답변, 자동 판정, 사후 판독 제안.
2. `02_text_posthoc_scores.md`, `02_text_posthoc_scores.json`: 자동 채점 오판 6건과 사후 정정안. 공식 사전 등록 결과와 구분한다.
3. `03_kb_review.md`, `03_kb_review.csv`: 지식베이스 30항목 검수표. 출처는 ITF 규칙 17항목, 대조가 필요한 용어 13항목이다. 검수 칸은 비어 있다.
4. `04_video_retrieval_failure.md`, `video_retrieval_diagnosis.json`: 영상 질문 검색 실패 9건의 원인.
5. `05_rag_error_propagation.md`: 잘못된 예측을 RAG가 근거 있는 사실처럼 설명한 사례 6건.
6. `06_service_design_qa.md`: 해설과 질의응답의 분리 구조, 최소 변경안(코드·GPU 메모리·응답 시간·영향·검증). 설계 단계이며 구현하지 않았다.
7. 발표 반영안은 `presentation_package_1204/08_rag_exploration/SLIDES_RAG_1205.md`에 있다.

`build_review.py`가 01~03을 재생성한다. 사후 라벨은 스크립트 안에 Claude 판독으로 명시되어 있다.
