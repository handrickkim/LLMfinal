"""멀티태스크(5항목 JSON + 검증 가능 해설) 준비 분석. CPU, 읽기만. 학습·추론 없음.
test-B, TennisVL test 분할은 읽지 않는다(원시 메타 = rallies_train.jsonl만).
usage: mt_prep.py → multitask_1203/results/{mt_prep.json, examples10.json, examples10.md} (있으면 거부)
1) 참조 해설(commentary_en) 문장 분류: 영상 밖 정보(점수·통계·순위·심리·관중·컨디션) 포함 여부, 검증 가능 주장 유형, 메타와의 일치
2) 확장 후보 필드의 내부 일관성(네트 접근 대 좌표, 서브 코스 대 바운드 x)
3) 근거 기반 한국어 해설 정답 생성기(규칙, Tier1 = 5항목 + 결정적 유도) 적용률과 길이
4) 실제 예시 10개(B 학습, 층화, 진술별 근거)"""
import json, re, random, collections as C, statistics as S
from pathlib import Path
A = Path(__file__).resolve().parents[2]; X = A.parent; R = A / 'multitask_1203/results'
OUTS = [R / 'mt_prep.json', R / 'examples10.json', R / 'examples10.md']
for o in OUTS:
    if o.exists(): raise SystemExit(f'{o} 이미 있음 — 덮어쓰지 않음')
R.mkdir(parents=True, exist_ok=True)
META = {}
for l in open(X / 'tennisvl-integration-20261127/meta/rallies_train.jsonl'):
    r = json.loads(l); META[Path(r['video']).stem] = r['meta']
rd = lambda p: [json.loads(l) for l in open(p) if l.strip()]
B = rd(A / 'B/data/train.jsonl'); VB = rd(A / 'protocol/val_B.jsonl')

# ---------- 1) 문장 분류 ----------
EXT = {  # 영상 16프레임만으로 확인할 수 없는 정보
 '점수·경기상황': r"\b(break points?|set points?|match points?|game points?|deuce|advantage|love|\d+-(\d+|all)|\w+-all|first set|second set|third set|fourth set|fifth set|decider|tiebreak|tie-break|the set|the match|serving for|serve for|hold(s|ing)? (serve|to)|broken|the break|consolidat\w*|lead(s|ing)?|trail\w*|double break|championship)\b",
 '통계·순위·기록': r"\b(world (no\.?|number)|ranked|ranking|seed(ed)?|percent|%|statistic\w*|stats?|so far|today|this match|this tournament|tournament|career|title|season|head-to-head|h2h|grand slam|record|times? (in|this)|\d+(st|nd|rd|th) (ace|double|winner|unforced|break))\b",
 '심리·의도': r"\b(frustrat\w*|confiden\w*|pressure|nerv\w*|momentum|emotion\w*|composure|belief|mental\w*|desperat\w*|relie\w*|anger|angry|fired up|pumped|determin\w*|wants?|knows?|clearly|must|needs?|hopes?|tight|rattled|statement)\b",
 '관중·컨디션·부상': r"\b(crowd|fans?|roar\w*|applau\w*|stadium|arena|heat|wind\w*|sun|rain|injur\w*|blister\w*|toe|ankle|knee|tape|physio|tired|fatigue\w*|cramp\w*|new balls|medical|trainer)\b",
}
CLAIM = {  # 영상·메타로 판정 가능한 주장 유형
 'ace': r"\bace\b", 'double_fault': r"double[- ]fault", 'winner': r"\bwinners?\b",
 'unforced': r"unforced", 'forced': r"(\bforced error|forces? (the|an) error|forcing (the|an) error)",
 'error': r"\b(error|errs|misses|missed|into the net|nets? it|net cord|long|sails|wide of|goes wide|flies)\b",
 'forehand': r"\bforehand", 'backhand': r"\bbackhand",
 'volley': r"\bvolley", 'smash': r"\b(smash|overhead)", 'drop': r"\bdrop[- ]?shot|\bdropper", 'lob': r"\blob", 'slice': r"\bslic",
 'crosscourt': r"cross[- ]?court", 'dtl': r"down the line", 'inside_out': r"inside[- ]out", 'inside_in': r"inside[- ]in",
 'serve_wide': r"(out wide|serve wide|wide serve|wide slice|swings? (it )?wide)", 'serve_T': r"(down the t\b|\bt serve|up the t\b|on the t\b)",
 'net': r"\b(net rush|rushes|approach\w*|comes? (in|forward)|moves? forward|at the net|to the net|serve[- ]and[- ]volley)\b",
}
def claim_ok(k, m):
    ral = m['rally']; last = ral[-1]; oc = last['shot_outcome']; n = len(ral)
    tech = {h.get('technique') for h in ral}; dirs = {h.get('direction_rough') for h in ral}
    return {'ace': n == 1 and oc == 'winner', 'double_fault': n == 1 and oc != 'winner',
            'winner': oc == 'winner', 'unforced': oc == 'unforced-error', 'forced': oc == 'forced-error', 'error': oc != 'winner',
            'forehand': any(h.get('wing') == 'forehand' for h in ral), 'backhand': any(h.get('wing') == 'backhand' for h in ral),
            'volley': 'volley' in tech, 'smash': 'smash' in tech, 'drop': 'drop' in tech, 'lob': 'lob' in tech, 'slice': 'slice' in tech,
            'crosscourt': 'cross-court' in dirs, 'dtl': 'down the line' in dirs, 'inside_out': 'inside-out' in dirs, 'inside_in': 'inside-in' in dirs,
            'serve_wide': ral[0].get('direction_rough') == 'serve-wide', 'serve_T': ral[0].get('direction_rough') == 'serve-T',
            'net': any(h.get('approach_net') for h in ral) or 'volley' in tech or 'smash' in tech}[k]
def last_wing_ok(k, m):  # 엄격: 마지막 타구 기준(포·백 언급이 마지막 타구를 가리킨다고 가정)
    return m['rally'][-1].get('wing') == k
SPLIT = re.compile(r'(?<=[.!?])\s+')
def names_of(m):
    ns = set()
    for p in ('player_1', 'player_2'):
        full = m['match_info'][p]['name']; ns |= {full, full.split()[-1], full.split()[0], m['match_info'][p]['short'].title()}
        if len(full.split()) > 2: ns.add(' '.join(full.split()[-2:]))
    return {x for x in ns if len(x) > 2}
def classify(sent, m):
    s = sent.lower(); ext = [k for k, p in EXT.items() if re.search(p, s)]
    cl = [k for k, p in CLAIM.items() if re.search(p, s)]
    nm = any(re.search(r'\b' + re.escape(x.lower()) + r'\b', s) for x in names_of(m))
    return ext, cl, nm
st = C.Counter(); claim_n = C.Counter(); claim_ok_n = C.Counter(); lw = C.Counter(); ext_n = C.Counter(); clip_keep = C.Counter(); words = []
for r in B:
    m = META[r['clip_id']]; sents = [x for x in SPLIT.split(r['commentary_en'].strip()) if x]
    kept = 0
    for s in sents:
        ext, cl, nm = classify(s, m); st['문장'] += 1; st['이름 포함'] += nm
        for e in ext: ext_n[e] += 1
        if ext: st['영상 밖 정보 포함 → 제외'] += 1
        elif cl:
            st['영상 밖 정보 없음 + 검증 가능 주장 ≥1'] += 1
            oks = [claim_ok(k, m) for k in cl]
            if all(oks): st['└ 주장 전부 메타와 일치(유지 후보)'] += 1; kept += 1; words.append(len(s.split()))
            else: st['└ 메타와 불일치 주장 포함 → 제외'] += 1
        else: st['영상 밖 정보 없음 + 검증 가능 주장 없음(묘사·수사) → 제외'] += 1
        for k in cl:
            claim_n[k] += 1; claim_ok_n[k] += claim_ok(k, m)
            if k in ('forehand', 'backhand'): lw[k] += last_wing_ok(k, m)
    clip_keep['유지 문장 ≥1 클립'] += kept > 0; clip_keep['유지 문장 0 클립'] += kept == 0
claims = {k: {'문장 수': claim_n[k], '메타 일치율': round(claim_ok_n[k] / claim_n[k], 3)} for k in CLAIM if claim_n[k]}
for k in ('forehand', 'backhand'): claims[k]['마지막 타구 날개 일치율(엄격)'] = round(lw[k] / claim_n[k], 3)

# ---------- 2) 확장 후보 내부 일관성 ----------
ic = C.defaultdict(list)
for r in B:
    m = META[r['clip_id']]; ral = m['rally']
    for h in ral:
        xy = h.get('hitter_pos_xy')
        if xy and len(xy) == 2 and xy[1] is not None: ic['net_y_true' if h.get('approach_net') else 'net_y_false'].append(abs(xy[1]))
    s0 = ral[0]; b = s0.get('bounce_pos_xy')
    if b and len(b) == 2 and b[0] is not None:
        ic['serve_x_' + str(s0.get('direction_rough'))].append(abs(b[0]))
def q(v): v = sorted(v); return {'n': len(v), 'p10': round(v[int(.1 * len(v))], 2), 'p50': round(v[len(v) // 2], 2), 'p90': round(v[int(.9 * len(v))], 2)} if v else None
icons = {k: q(v) for k, v in ic.items()}
nt, nf = ic['net_y_true'], ic['net_y_false']
icons['net_approach_True_|y|<6.4m(서비스라인 안)'] = round(sum(y < 6.4 for y in nt) / len(nt), 3)
icons['net_approach_False_|y|<6.4m'] = round(sum(y < 6.4 for y in nf) / len(nf), 3)

# ---------- 3) 근거 기반 한국어 해설 생성기 (Tier1: 5항목 + 결정적 유도만) ----------
def compose(t, m=None, tier2=False, seed=0):
    """정답 5항목만으로 해설을 만든다. 반환: (해설, [(진술, 근거)])"""
    rnd = random.Random(seed); Sv = t['server']; Rc = '아래쪽' if Sv == '위쪽' else '위쪽'; W = t['point_winner']; n = t['shot_count']; ls = t['last_shot']
    out = []
    srv = rnd.choice([f'{Sv} 선수의 서브로 포인트가 시작됩니다.', f'{Sv} 선수가 서브를 넣습니다.'])
    out.append((srv, 'server'))
    if n == 1:
        if W == Sv: out.append((rnd.choice([f'리턴이 이어지지 못하고 서브 한 번으로 {Sv} 선수가 득점합니다.', f'서브 한 방으로 끝납니다. {Sv} 선수의 서브 득점입니다.']), 'shot_count=1 ∧ point_winner=server ⇒ 서브 득점(에이스·서비스 위너 구분 안 함)'))
        else: out.append((rnd.choice([f'서브가 들어가지 않아 {Rc} 선수가 포인트를 가져갑니다. 더블폴트입니다.', f'{Sv} 선수의 더블폴트로 {Rc} 선수가 득점합니다.']), 'shot_count=1 ∧ point_winner=receiver ⇒ 더블폴트'))
    elif n == 2:
        if W == Sv: out.append((rnd.choice([f'{Rc} 선수의 리턴이 실패하며 {Sv} 선수가 포인트를 가져갑니다.', f'{Rc} 선수가 리턴을 넘기지 못합니다. {Sv} 선수의 득점입니다.']), 'shot_count=2 ∧ point_winner=server ⇒ 리턴 실수'))
        else: out.append((rnd.choice([f'{Rc} 선수가 {ls} 리턴으로 바로 득점합니다.', f'{Rc} 선수의 {ls} 리턴이 그대로 득점으로 이어집니다.']), 'shot_count=2 ∧ point_winner=receiver ⇒ 리턴 위너, last_shot'))
    else:
        L = ('짧은' if n <= 4 else '중간 길이의' if n <= 8 else '긴')
        nn = f'{n}구' if n < 12 else '12구 이상의'
        out.append((f'{nn} {L} 랠리가 이어집니다.', 'shot_count(구간: 1–4 짧음, 5–8 중간, 9+ 긺)'))
        if n < 12:
            lh = Sv if n % 2 == 1 else Rc
            if lh == W: out.append((rnd.choice([f'{W} 선수가 {ls}로 마무리하며 포인트를 가져갑니다.', f'마지막은 {W} 선수의 {ls} 위너입니다.']), 'last_shot, point_winner, 홀짝(타자=득점자 ⇒ 위너)'))
            else: out.append((rnd.choice([f'{lh} 선수의 {ls}가 실수로 이어지며 {W} 선수가 득점합니다.', f'{lh} 선수가 {ls}에서 실수하고, 포인트는 {W} 선수에게 갑니다.']), 'last_shot, point_winner, 홀짝(타자≠득점자 ⇒ 실수)'))
        else: out.append((f'마지막 타구는 {ls}였고, 포인트는 {W} 선수가 가져갑니다.', 'last_shot, point_winner (12구 이상은 홀짝 불가 → 위너/실수 언급 안 함)'))
    if tier2 and m is not None:
        last = m['rally'][-1]; tq = last.get('technique')
        if tq in ('volley', 'smash'): out.append(({'volley': '마지막 타구는 네트 앞 발리였습니다.', 'smash': '마지막 타구는 스매시였습니다.'}[tq], f'[Tier2·미검증] rally[-1].technique={tq}'))
    return ' '.join(s for s, _ in out), out
lens = [len(compose(r['target'], seed=i)[0]) for i, r in enumerate(B)]
tier2_n = sum(META[r['clip_id']]['rally'][-1].get('technique') in ('volley', 'smash') for r in B)

# ---------- 4) 예시 10개 ----------
def bucket(r):
    t = r['target']; m = META[r['clip_id']]; n = t['shot_count']; oc = m['rally'][-1]['shot_outcome']; srvwin = t['point_winner'] == t['server']
    tech = m['rally'][-1].get('technique')
    if n == 1: return '서브 득점' if srvwin else '더블폴트'
    if n == 2: return '리턴 실수' if srvwin else '리턴 위너'
    if tech in ('volley', 'smash'): return '네트 마무리(Tier2)'
    if n >= 12: return '12구 이상'
    return {'winner': '랠리 위너', 'forced-error': '랠리 강요 실수', 'unforced-error': '랠리 자책 실수'}[oc] + (' (짧은)' if n <= 4 else ' (중간·긴)')
want = ['서브 득점', '더블폴트', '리턴 실수', '리턴 위너', '랠리 위너 (짧은)', '랠리 위너 (중간·긴)', '랠리 강요 실수 (중간·긴)', '랠리 자책 실수 (짧은)', '12구 이상', '네트 마무리(Tier2)']
rng = random.Random(20261203); pool = C.defaultdict(list)
for r in B: pool[bucket(r)].append(r)
ex = []
for i, b in enumerate(want):
    r = rng.choice(pool[b]); m = META[r['clip_id']]
    txt, st_ = compose(r['target'], m, tier2=True, seed=i)
    sents = [x for x in SPLIT.split(r['commentary_en'].strip()) if x]; ref = []
    for s in sents:
        e, cl, nm = classify(s, m)
        verdict = ('제외: 영상 밖 정보(' + ','.join(e) + ')' if e else ('제외: 메타 불일치(' + ','.join(k for k in cl if not claim_ok(k, m)) + ')' if cl and not all(claim_ok(k, m) for k in cl)
                   else '유지 후보(이름은 위치로 치환 필요)' if cl and nm else '유지 후보' if cl else '제외: 검증 가능 주장 없음'))
        ref.append({'sentence': s, 'verdict': verdict, 'claims': cl})
    ex.append({'bucket': b, 'clip_id': r['clip_id'], 'gold5': r['target'], 'raw_last_shot': {k: m['rally'][-1].get(k) for k in ('shot_outcome', 'technique', 'wing', 'approach_net')},
               'n_raw_shots': len(m['rally']), 'target_ko': txt, 'statements': [{'text': s, 'evidence': g} for s, g in st_], 'reference_en_filter': ref})

res = {'scope': 'B 학습 6,442(TennisVL train 분할). test 분할·test-B 미열람', 'sentence_stats': dict(st), 'ext_category_sentence_counts': dict(ext_n),
       'clip_keep': dict(clip_keep), 'kept_sentence_words(p50)': S.median(words) if words else None, 'claims_vs_meta': claims,
       'internal_consistency': icons, 'composer': {'n': len(B), 'coverage': 1.0, 'chars_p10_p50_p90': [sorted(lens)[int(len(lens) * f)] for f in (.1, .5, .9)],
       'tier2_last_volley_smash_clips': tier2_n}, 'valB_n_for_reference': len(VB)}
OUTS[0].write_text(json.dumps(res, ensure_ascii=False, indent=1)); OUTS[1].write_text(json.dumps(ex, ensure_ascii=False, indent=1))
md = ['# 근거 기반 해설 학습 데이터 예시 10개 (B 학습, 자동 생성 — `mt_prep.py`)', '',
      '- 정답 해설은 **정답 5항목과 그 결정적 유도만** 사용한다(Tier1). [Tier2·미검증] 표시는 원시 메타의 미검증 필드다.',
      '- 참조 해설(영어) 문장별 판정은 키워드 규칙 결과다(사람 검수 전).', '']
for i, e in enumerate(ex, 1):
    md += [f'## {i}. {e["bucket"]} — `{e["clip_id"]}`', f'- 정답 5항목: `{json.dumps(e["gold5"], ensure_ascii=False)}` / 원시 마지막 타구: `{json.dumps(e["raw_last_shot"], ensure_ascii=False)}`, 원시 타구 수 {e["n_raw_shots"]}',
           f'- **학습 정답(한국어 해설):** {e["target_ko"]}', '', '| 진술 | 근거 |', '|---|---|']
    md += [f'| {s["text"]} | {s["evidence"]} |' for s in e['statements']]
    md += ['', '참조 해설 문장 필터:', '']
    md += [f'- {f["verdict"]}: "{f["sentence"]}"' for f in e['reference_en_filter']]
    md += ['']
OUTS[2].write_text('\n'.join(md))
print(json.dumps(res, ensure_ascii=False, indent=1))
