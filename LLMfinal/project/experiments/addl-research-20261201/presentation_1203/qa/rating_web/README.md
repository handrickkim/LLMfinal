# 블라인드 판정 웹 화면 (로컬 전용, 127.0.0.1:8790)
- 구성: `rating_server.py`(Python 표준 라이브러리), `index.html`(HTML/JS). 기존 서비스 코드·포트와 무관.
- 읽음: `../RATING_CLIPS.md`, `../report/rating_sheet.csv`, `../report_m1/rating_sheet_m1.csv`, `../RATING_FILES_1204.sha256`. 대응표(rating_key*)는 열지 않음. 집계 기능 없음.
- 씀: 판정표의 숫자 6칸·메모만(검증 → 임시 파일 → 재검증 → 원자적 교체). 최초 저장 전 백업 `../rating_web_data/backups/`, 재개 위치 `../rating_web_data/state.json`, 저장 기록 `../rating_web_data/save_log.jsonl`.
- 실행(qa 폴더에서): `setsid nohup python3 -I -B rating_web/rating_server.py --port 8790 > rating_web/logs/server_8790.log 2>&1 < /dev/null &`
- 종료: `pgrep -f "rating_server.py --port 8790"`로 PID 확인 후 `kill <PID>`.
- 시험(12-05, 가상 데이터, scratchpad): 39/39 PASS — 입력 범위·CSV 보존(BOM·CRLF·다른 행 바이트)·백업·재개·G2→M1 잠금·변조 감지·영상 Range·대응표 경로 차단.
