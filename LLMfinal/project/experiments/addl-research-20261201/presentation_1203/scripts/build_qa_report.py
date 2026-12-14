"""G2 결과 정리(CPU, 읽기만 + 새 폴더). 기준 = qa/EVAL_CRITERIA_PREREG.md §G2·화면.
usage: build_qa_report.py <qa_outputs.jsonl> <out_dir>      (out_dir 있으면 거부)
(판정 기준 = EVAL_CRITERIA_PREREG.md '보완 1'. 구체성은 판정표의 '5항목 사실: 정답 수'로 계산하며 따로 매기지 않는다.)
→ qa_table.md(원출력 전부), qa_auto.csv(자동 판정), rating_sheet.csv + rating_key.csv(블라인드), expert_table.md(해설 비교),
  screens/clip_NN.html, screens/clip_NN_novideo.html (저장 출력 재현 화면, 로컬 전용)."""
import csv, html, json, os, random, sys
from pathlib import Path
A = Path(__file__).resolve().parents[2]; X = A.parent; QA = A / 'presentation_1203/qa'
src, OUT = Path(sys.argv[1]), Path(sys.argv[2])
if OUT.exists(): raise SystemExit(f'{OUT} 이미 있음 — 덮어쓰지 않음')
sys.path.insert(0, str(X / 'tennisvl-commentary-bridge-v2-20261128')); import bridge_v2 as V2  # noqa: E402
CL = json.loads((QA / 'qa_clips.json').read_text())['clips']; QS = json.loads((QA / 'qa_questions.json').read_text())['questions']
O = {(r['clip_id'], r['question'], r['system']): r for r in map(json.loads, filter(str.strip, open(src)))}
SYS = {'base': '파인튜닝 이전(미학습 Qwen3-VL-4B)', 'ft': '파인튜닝 이후(최종 선정 모델)'}
VOC = {'server': {'위쪽', '아래쪽'}, 'point_winner': {'위쪽', '아래쪽'}, 'last_shot': {'서브', '포핸드', '백핸드'}, 'end_phase': {'서브 종료', '랠리 종료'}}
KEYS = ['server', 'shot_count', 'last_shot', 'end_phase', 'point_winner']
def vok(k, v): return isinstance(v, int) and 1 <= v <= 12 if k == 'shot_count' else v in VOC[k]
def pick(text, terms):
    hit = [t for t in terms if t in text]; return hit[0] if len(hit) == 1 else '모호'
def commentary(p, cid, drop_count):
    p = p or {}; inp = {'server': p.get('server'), 'point_winner': p.get('point_winner'), 'rally_count': None if drop_count else p.get('shot_count'),
                       'last_shot': p.get('last_shot'), 'serve_or_rally': p.get('end_phase'), 'players': {}}
    if p.get('last_shot') in ('포핸드', '백핸드'): inp['uncertain'] = ['last_shot']
    o = V2.bridge_v2(inp, seed_key=cid); return '(보류)' if o['route'] == 'hold' else o['text']
OUT.mkdir(parents=True); (OUT / 'screens').mkdir()
VREL = os.path.relpath(A / 'pool/data/clips', OUT / 'screens'); MP = src.parent / 'qa_meta.json'
AT = json.loads(MP.read_text()).get('at', '?') if MP.exists() else '?'
auto, table, exp = [], ['# G2 직접 질문 원출력 (저장 결과, 실시간 추론 아님)', ''], ['# 해설 비교 (같은 포인트)', '',
       '- TennisVL 참조 해설: WhisperX 중계 전사, TennisAbstract 타구 기록, 경기 정보를 Gemini 3 Pro로 종합한 분석적 해설(arXiv 2603.13397v2 §3.1.3·3.1.4·부록 B). 실제 인간 전문가 발언이 아니다.',
       '- 실제 중계 전사: 이 8클립(TennisVL train 분할)의 원본 JSON에는 없다(audio_transcription은 test 분할에만 있음). 신규 도구는 설치하지 않았다.',
       '- 최종 한국어 해설 = P1(타구 수 생략, 고정 정책의 잠정 기본안). P0도 함께 보인다.', '']
for n, c in enumerate(CL, 1):
    cid, g = c['clip_id'], c['gold']; table += [f'## {n}. {cid}', f"- 정답: {json.dumps(g, ensure_ascii=False)}", '']
    for q in QS:
        for s in ('base', 'ft'):
            r = O.get((cid, q['id'], s)); txt = r['output'] if r else '(출력 없음)'
            table += [f"**{q['id']} · {SYS[s]}** ({r['generated_tokens'] if r else '-'} tok, {r['seconds'] if r else '-'} s, 길이 한도 도달={r['reached_token_limit'] if r else '-'})", '```', txt, '```']
            a = {'clip': n, 'clip_id': cid, 'question': q['id'], 'system': s}
            if q['id'] == 'Q0_json':
                p = (r or {}).get('pred') or {}; a.update(parsed=(r or {}).get('parsed'), vocab_all5=all(vok(k, p.get(k)) for k in KEYS),
                                                        **{f'{k}_correct': vok(k, p.get(k)) and p.get(k) == g[k] for k in KEYS})
            elif q['id'] in ('Q1_server', 'Q2_winner'):
                v = pick(txt, ('위쪽', '아래쪽')); a.update(extracted=v, correct='모호' if v == '모호' else v == g['server' if q['id'] == 'Q1_server' else 'point_winner'])
            elif q['id'] == 'Q3_last_shot':
                v = pick(txt, ('서브', '포핸드', '백핸드')); a.update(extracted=v, correct='모호' if v == '모호' else v == g['last_shot'])
            auto.append(a)
        table.append('')
    pb, pf = (O.get((cid, 'Q0_json', 'base')) or {}).get('pred'), (O.get((cid, 'Q0_json', 'ft')) or {}).get('pred')
    E = {'TennisVL 참조 해설(영문, 생성형 종합)': c['tennisvl_reference_en'], '실제 중계 전사': '(없음 — 원본 JSON에 미제공)',
         '미학습 Q5 직접 해설': (O.get((cid, 'Q5_expert', 'base')) or {}).get('output'), '파인튜닝 Q5 직접 해설': (O.get((cid, 'Q5_expert', 'ft')) or {}).get('output'),
         '미학습 예측 → v2 P0': commentary(pb, cid, False), '미학습 예측 → v2 P1': commentary(pb, cid, True),
         '파인튜닝 예측 → v2 P0': commentary(pf, cid, False), '파인튜닝 예측 → v2 P1 (최종 한국어 해설)': commentary(pf, cid, True)}
    exp += [f'## {n}. {cid}', f"- 정답: {json.dumps(g, ensure_ascii=False)}", '', '| 출처 | 해설 |', '|---|---|'] + [f"| {k} | {str(v).replace('|', '/').replace(chr(10), ' ')} |" for k, v in E.items()] + ['']
    for nov in (False, True):
        vid = (f"<div class=nov>[방송 영상 가림 — 이용 권한 미확인]</div>" if nov else
               f"<video controls width=640 src='{html.escape(VREL)}/{html.escape(cid)}.mp4'></video>")
        rows = ''.join(f"<tr><td>{html.escape(q['prompt'] if q['prompt'] != '@PROMPT5' else 'PROMPT5 (5항목 JSON, 학습·평가와 동일)')}</td>"
                       f"<td><pre>{html.escape((O.get((cid, q['id'], 'base')) or {}).get('output', '(없음)'))}</pre></td>"
                       f"<td><pre>{html.escape((O.get((cid, q['id'], 'ft')) or {}).get('output', '(없음)'))}</pre></td></tr>" for q in QS)
        page = (f"<!DOCTYPE html><html lang=ko><meta charset=utf-8><title>G2 클립 {n}</title><style>body{{font-family:sans-serif;margin:24px}}"
                f".ban{{background:#fde68a;padding:8px;font-weight:bold}}.nov{{width:640px;height:360px;background:#999;color:#fff;display:flex;align-items:center;justify-content:center}}"
                f"td,th{{border:1px solid #ccc;padding:6px;vertical-align:top}}table{{border-collapse:collapse}}pre{{white-space:pre-wrap;margin:0}}</style>"
                f"<div class=ban>저장된 G2 출력의 재현 화면 — 실시간 추론 아님 (G2 생성 시각 {html.escape(AT)}, 출력 파일 {html.escape(src.name)}). 외부 배포 금지(방송 영상 권한 미확인).</div>"
                f"<h2>클립 {n}: {html.escape(cid)}</h2>{vid}<h3>정답 경기 정보</h3><pre>{html.escape(json.dumps(g, ensure_ascii=False))}</pre>"
                f"<table><tr><th>사용자 질문</th><th>{SYS['base']}</th><th>{SYS['ft']}</th></tr>{rows}</table>"
                f"<h3>최종 한국어 해설 (파인튜닝 예측 → v2 P1)</h3><p>{html.escape(E['파인튜닝 예측 → v2 P1 (최종 한국어 해설)'])}</p></html>")
        (OUT / 'screens' / f"clip_{n:02d}{'_novideo' if nov else ''}.html").write_text(page)
keys = sorted({k for a in auto for k in a}, key=lambda k: (k not in ('clip', 'clip_id', 'question', 'system'), k))
with open(OUT / 'qa_auto.csv', 'w', newline='') as f: w = csv.DictWriter(f, keys); w.writeheader(); w.writerows(auto)
rng = random.Random(20261203); sheet, key = [], []
for n, c in enumerate(CL, 1):
    for q in QS[1:]:
        order = ['base', 'ft']; rng.shuffle(order)
        for lab, s in zip('AB', order):
            sheet.append({'clip': n, 'question': q['id'], 'answer_label': lab, 'answer': (O.get((c['clip_id'], q['id'], s)) or {}).get('output', ''),
                          '질문 준수(0-2)': '', '5항목 사실: 정답 수': '', '5항목 사실: 오답 수': '', '판단 불가 진술 수': '', '테니스 용어 사용 수': '', '테니스 용어 명백한 오용 수': '', '메모': ''})
            key.append({'clip': n, 'question': q['id'], 'answer_label': lab, 'system': s})
for name, rows in (('rating_sheet.csv', sheet), ('rating_key.csv', key)):
    with open(OUT / name, 'w', newline='', encoding='utf-8-sig') as f: w = csv.DictWriter(f, list(rows[0])); w.writeheader(); w.writerows(rows)
(OUT / 'qa_table.md').write_text('\n'.join(table) + '\n'); (OUT / 'expert_table.md').write_text('\n'.join(exp) + '\n')
print(OUT, len(auto), 'auto rows', len(sheet), 'rating rows')
