"""verify_result.json + ppt_result.json → 산출물(CSV·JSON·MD 표). 절대경로·계정 ID 제거."""
import csv, json, re, collections as C
from pathlib import Path
W = Path(__file__).resolve().parent; OUT = W.parent
VR = json.load(open(W / 'verify_result.json', encoding='utf-8')); PP = json.load(open(W / 'ppt_result.json', encoding='utf-8'))
def scrub(x):
    s = json.dumps(x, ensure_ascii=False)
    s = re.sub(r'/data/\d+/tennis-commentary/', '', s); s = s.replace('/mnt/data/', '')
    return json.loads(s)
VR, PP = scrub(VR), scrub(PP)
DEF = [('득점자 Macro-F1', '역할 기준 2클래스(서버 득점·리시버 득점) F1의 평균. 위치(위쪽/아래쪽) 기준 아님 — scripts/compare_models.py'),
       ('마지막 타구', '3클래스(서브·포핸드·백핸드) Macro-F1 / Accuracy'),
       ('5항목 전부', '서버·타구 수·마지막 타구·종료 국면·득점자 5개 모두 정답인 클립 비율(정수 아닌 타구 수 예측은 오답)'),
       ('all_5', '서버·타구 수·마지막 타구·종료 국면·득점자 5개 모두 정답인 클립 비율'),
       ('해설', 'v2 P0 해설이 진술한 사실(서버·득점자·타구 수·종료 국면)이 모두 정답(severity=none)인 클립 비율 — 문장 품질 아님'),
       ('Macro-F1', 'Macro-F1 = 클래스별 F1의 단순 평균'), ('Accuracy', '정답 수 / 평가 수')]
def definition(name):
    for k, v in DEF:
        if k in name: return v
    return ''
def sev(i):
    if i['status'] == 'PASS': return '일치'
    if i['status'] == 'UNVERIFIED': return '재계산 안 함(기록값 일치 확인)'
    return '불일치'
# METRIC_VERIFICATION.csv (원자료 재계산 항목 전체)
cols = ['id', 'section', 'name', 'system', 'dataset', 'metric', 'definition', 'presented', 'actual', 'numerator', 'denominator', 'status', 'category', 'source', 'note']
with open(OUT / 'METRIC_VERIFICATION.csv', 'w', encoding='utf-8-sig', newline='') as fh:
    wr = csv.DictWriter(fh, fieldnames=cols); wr.writeheader()
    for k, i in enumerate(VR['items'], 1):
        wr.writerow({**{c: i.get(c, '') for c in cols}, 'id': f'R{k:03d}', 'definition': definition(i['name'] + ' ' + i.get('metric', '')), 'category': sev(i), 'actual': str(i['actual'])})
# DATASET_VERIFICATION.csv
SLIDES = {'Train': '5, 6', 'Test': '5, 6', 'r1': '5, 8, 9', 'B 학습': '5, 7, 8, 9, 26', 'Val-B': '5, 9, 12, 14', 'Test-B': '5, 9, 15', 'D': '9, 12, 27', 'TC': '5, 20, 29', 'TS': '20, 29', 'M1': '17', 'test380': '(PPT 미표기, 11월 공식 test 평가)'}
dcols = ['dataset', 'presented', 'actual_clips', 'unique_clips', 'actual_matches', 'purpose', 'status', 'ppt_slides', 'source', 'note']
with open(OUT / 'DATASET_VERIFICATION.csv', 'w', encoding='utf-8-sig', newline='') as fh:
    wr = csv.DictWriter(fh, fieldnames=dcols, extrasaction='ignore'); wr.writeheader()
    for d in VR['datasets']:
        sl = next((v for k, v in SLIDES.items() if k in d['dataset']), '')
        wr.writerow({**d, 'ppt_slides': sl})
    for i in VR['items']:
        if i['section'] in ('3 관계', '3 해시', '3 노출'):
            wr.writerow({'dataset': f"[{i['section']}] {i['name']}", 'presented': i['presented'], 'actual_clips': str(i['actual']), 'status': i['status'], 'source': i['source'], 'note': i['note']})
# DATA_OVERLAP_VERIFICATION.json
ov = {'generated_from': 'presentation_data_consistency/_work/verify_all.py (CPU·읽기 전용)', 'definition': {
          'clip_overlap': 'clip_id(영상 파일명) 교집합 수', 'match_overlap': 'match_id 교집합 수', 'player_overlap': 'match_id에서 추출한 선수 이름 교집합 수(경기 단위 분할이라 선수는 겹칠 수 있음)'},
      'pairs': VR['overlap']['pairs'], 'B_train_vs_TC_train': VR['overlap']['B_train_vs_TC_train'], 'hashes_file_vs_config_train_sha256': VR['overlap']['hashes'],
      'testB_exposure_note': next(i for i in VR['items'] if i['section'] == '3 노출'),
      'interpretation': [
          'B 학습·Val-B·Test-B 사이 클립·경기 겹침 0 (선수 겹침 있음: Test-B 21명 전원이 B 학습 경기에 등장).',
          'Test-B(380)와 11월 공식 test 평가(380)는 같은 19경기, 다른 클립(클립 겹침 0, 경기 겹침 19).',
          'val340(11월 검증)과 Val-B(680)는 같은 17경기의 다른 클립 — 본문 16의 v1/v2 비교는 val340 기준.',
          'TC 평가 240: B 학습과 클립 0, 그러나 39경기 모두 B 학습 경기. TC 학습↔TC 평가 클립·경기 0. TC 학습 898 중 181클립은 B 학습 클립과 같음(116경기).',
          'r1 학습 3,113클립은 모두 B 6,442에 포함(추가 3,329).']}
json.dump(ov, open(OUT / 'DATA_OVERLAP_VERIFICATION.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
# PPT_CONSISTENCY_TABLE.md
esc = lambda s: str(s).replace('|', '\\|').replace('\n', ' ')
cnt = C.Counter(p['status'] for p in PP)
L = ['# PPT 수치 ↔ 원자료 대조표', '', '대상: `presentation_review/테니스_AI해설_최종발표_최종본.pptx` (36장: 본문 25 + 부록 11). 본문·표·차트 값·발표자 노트는 zipfile + xml.etree로 읽었고, 차트가 그림(PNG)인 5장(11·20·26·30·31)은 ppt/media 이미지를 육안 판독했다.', '',
     f"합계 {len(PP)}항목 — PASS {cnt['PASS']} · MISMATCH {cnt['MISMATCH']} · UNVERIFIED {cnt['UNVERIFIED']}. ‘슬라이드에 있음’ = 발표 문자열이 해당 슬라이드 XML에 실제로 있는지 자동 확인(그림은 해당 없음).", '',
     '| # | 슬라이드 | 위치 | 발표 표현 | 원자료 값 | 상태 | 분류 | 슬라이드에 있음 | 근거 |', '|---|---|---|---|---|---|---|---|---|']
for k, p in enumerate(sorted(PP, key=lambda p: p['slide']), 1):
    L.append(f"| P{k:03d} | {p['slide']} | {p['location']} | {esc(p['presented'])} | {esc(p['actual'])[:260]} | **{p['status']}** | {p['category']} | {'예' if p['presented_found_in_slide'] else ('그림' if '그림' in p['location'] else '아니오')} | `{p['source']}` |")
covered = sorted({p['slide'] for p in PP})
L += ['', '## 수치 대조 대상이 아닌 슬라이드', '', '| 슬라이드 | 내용 | 처리 |', '|---|---|---|',
      '| 1 | 표지 | 수치 없음 |', '| 2 | 연구 배경(시청자 댓글 5건 발췌) | 연구 데이터 수치 없음 |', '| 3 | 파이프라인 도식 | 수치 없음(8~16장 프레임 규칙은 본문 7에서 확인) |', '| 4 | 일정(11/17~12/5) | 일정 — 데이터 수치 아님 |',
      '| 35 | 평가 기준 자체 점검 | 자체 점검 표(수치 없음) |', '| 36 | 참고문헌 | 서지(arXiv 번호)는 데이터 수치가 아니라 대조 제외 |', '',
      f"수치 대조 슬라이드: {', '.join(map(str, covered))}"]
(OUT / 'PPT_CONSISTENCY_TABLE.md').write_text('\n'.join(L) + '\n', encoding='utf-8')
print('metric rows', len(VR['items']), C.Counter(i['status'] for i in VR['items']), '| ppt', cnt)
