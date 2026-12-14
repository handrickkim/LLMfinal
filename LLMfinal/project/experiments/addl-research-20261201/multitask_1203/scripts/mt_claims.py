"""한국어 해설 → 사실 진술 추출(규칙). 멀티태스크 해설 출력의 자동 사실 채점용(사전 준비, CPU).
추출: server, point_winner, shot_count(정수 또는 구간), last_shot, kind(서브 득점/더블폴트/리턴 실수/리턴 위너/위너/실수),
      금지 정보(이름·점수·숫자 점수·통계·심리) 탐지.
usage(자체 검사): mt_claims.py --selftest  → mt_prep.compose 출력 왕복 검사(파일 쓰기 없음)"""
import re, sys
POS = r'(위쪽|아래쪽)'
FORBID = {'점수': r'(\d+\s*[-:대]\s*\d+|브레이크 포인트|세트 포인트|매치 포인트|듀스|어드밴티지|타이브레이크|게임 스코어|\d+세트)',
          '통계·순위': r'(세계 랭킹|랭킹|\d+위|시드|퍼센트|%|통계|상대 전적|커리어|우승)',
          '심리·컨디션': r'(자신감|부담|긴장|압박감|흐름을|분위기|관중|부상|피로|지친|좌절|집중력)'}
def parse(text, names=()):
    c = {}
    m = re.search(POS + r' 선수(의 서브|가 서브)', text); c['server'] = m.group(1) if m else None
    w = (re.search(POS + r' 선수(가|의) (서브 득점|득점|포인트를 가져)', text) or re.search(r'포인트는 ' + POS, text)
         or re.search(POS + r' 선수(가|의) [가-힣]+ 리턴으로 바로 득점', text) or re.search(r'마지막은 ' + POS + r' 선수의 [가-힣]+ 위너', text) or re.search(POS + r' 선수가 [가-힣]+로 마무리하며', text) or re.search(POS + r' 선수의 [가-힣]+ 리턴이 그대로 득점', text))
    c['point_winner'] = w.group(1) if w else None
    if not c['point_winner']:
        w = re.search(r'더블폴트로 ' + POS + ' 선수가 득점', text) or re.search(r'들어가지 않아 ' + POS, text); c['point_winner'] = w.group(1) if w else None
    n = re.search(r'(\d+)구', text); c['shot_count'] = int(n.group(1)) if n else (1 if re.search('서브 한|더블폴트', text) else 2 if '리턴' in text else None)
    ls = re.search(r'(서브|포핸드|백핸드)(로 마무리| 위너|가 실수|에서 실수| 리턴|였고)', text); c['last_shot'] = ls.group(1) if ls else ('서브' if c['shot_count'] == 1 else None)
    c['kind'] = ('더블폴트' if '더블폴트' in text else '서브 득점' if '서브 득점' in text or '서브 한 번으로' in text else '리턴 실수' if '리턴이 실패' in text or '리턴을 넘기지' in text
                 else '리턴 위너' if '리턴으로 바로' in text or '리턴이 그대로' in text else '위너' if '위너' in text or '마무리하며' in text else '실수' if '실수' in text else None)
    c['forbidden'] = [k for k, p in FORBID.items() if re.search(p, text)] + (['이름'] if any(x and x in text for x in names) else [])
    return c
def gold_kind(t):
    n, S, W = t['shot_count'], t['server'], t['point_winner']
    if n == 1: return '서브 득점' if W == S else '더블폴트'
    if n == 2: return '리턴 실수' if W == S else '리턴 위너'
    if n >= 12: return None
    lh = S if n % 2 == 1 else ('아래쪽' if S == '위쪽' else '위쪽'); return '위너' if lh == W else '실수'
if __name__ == '__main__' and '--selftest' in sys.argv:
    import json, importlib.util, collections as C
    from pathlib import Path
    A = Path(__file__).resolve().parents[2]
    src = (Path(__file__).parent / 'mt_prep.py').read_text(); fn = src[src.index('def compose'):src.index('lens = [')]
    ns = {'random': __import__('random')}; exec(fn, ns)
    rows = [json.loads(l) for l in open(A / 'B/data/train.jsonl')]; bad = C.Counter(); n = 0
    for i, r in enumerate(rows):
        t = r['target']; txt, _ = ns['compose'](t, seed=i); p = parse(txt, (r['server_name'], r['returner_name'])); n += 1
        for k in ('server', 'point_winner'): bad[k] += p[k] != t[k]
        bad['last_shot(언급 시)'] += p['last_shot'] is not None and p['last_shot'] != t['last_shot']; bad['last_shot 미언급'] += p['last_shot'] is None
        bad['shot_count'] += p['shot_count'] != t['shot_count']; bad['kind'] += p['kind'] != gold_kind(t); bad['forbidden'] += bool(p['forbidden'])
        if p['point_winner'] != t['point_winner'] and bad['_shown'] < 3: bad['_shown'] += 1; print('불일치 예:', txt, p, t)
    print('왕복 검사 n =', n, {k: v for k, v in bad.items() if not k.startswith('_')})
