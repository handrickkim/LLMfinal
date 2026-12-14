"""사후 탐색 분석(CPU, 읽기 전용): B·D 결합(사전 고정 BD 규칙 1개) + v2 해설 신뢰성(정보 생략 정책 P0–P4, oracle 상한 별도).
공식 선정(PROTOCOL.md)과 분리. 규칙·정책은 ../PREREG.md 에 결과 계산 전 고정(sha256 ../PREREG.sha256 확인 후 실행).
usage: taskset -c 2-3 nice -n 15 python -I -B explore_1203/scripts/ensemble_reliability.py [--seed 42|43]
입력: valB/results/eval 의 완료된 예측(요약 파일 + 680줄). test-B·AF 미사용. 출력: explore_1203/results/s<seed>/ (기존 파일 덮어쓰기 거부)."""
import hashlib, json, sys, collections as C
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
E = Path(__file__).resolve().parents[1]; A = E.parent; X = A.parent
sys.path.insert(0, str(X / 'tennisvl-commentary-bridge-v2-20261128')); import bridge_v2 as V2  # noqa: E402
BR = V2.BR; EV = A / 'valB/results/eval'
pr = (E / 'PREREG.sha256').read_text().split()[0]
assert hashlib.sha256((E / 'PREREG.md').read_bytes()).hexdigest() == pr, 'PREREG.md 변경됨 — 중단'
SEED = int(sys.argv[sys.argv.index('--seed') + 1]) if '--seed' in sys.argv else 42
SYSF = {'A': 'r1/epoch2', 'B': f'B_s{SEED}/epoch2', 'D': f'D_s{SEED}/epoch1'}
LAB = {'A': 'A_s42_e2(기준)', 'B': f'B_s{SEED}_e2', 'D': f'D_s{SEED}_e1', 'BD': f'BD_s{SEED}(B+D 마지막 타구)'}
OUT = E / 'results' / f's{SEED}'
if (OUT / 'analysis.json').exists(): raise SystemExit(f'{OUT} 이미 있음 — 덮어쓰지 않음')
OUT.mkdir(parents=True, exist_ok=True)
done = {s for f in EV.glob('tvl_val__summary__*.json') for s in json.loads(f.read_text())['meta']['systems']}
rd = lambda p: [json.loads(l) for l in open(p) if l.strip()]
D = {}
for k, s in SYSF.items():
    f = EV / f"tvl_val__{s.replace('/', '-')}.jsonl"
    if s not in done or not f.exists() or sum(1 for _ in open(f)) != 680: raise SystemExit(f'평가 미완료: {s}')
    D[k] = {r['id']: r for r in rd(f)}
ids = sorted(D['A']); assert all(set(D[k]) == set(ids) for k in D)
G = {i: D['A'][i]['gold'] for i in ids}; MID = {i: D['A'][i]['match_id'] for i in ids}
assert all(D[k][i]['gold'] == G[i] for k in D for i in ids)
P = {k: {i: dict(D[k][i]['pred'] or {}) for i in ids} for k in D}
P['BD'] = {i: {**P['B'][i], 'last_shot': P['D'][i].get('last_shot')} for i in ids}   # 사전 고정 규칙
F5 = ['server', 'shot_count', 'last_shot', 'end_phase', 'point_winner']; LS = ('서브', '포핸드', '백핸드'); WR = ('서버 득점', '리시버 득점')
role = lambda g, w: None if w is None else ('서버 득점' if w == g['server'] else '리시버 득점')
NAMES = [BR.name_of(x, {}) for x in ('위쪽', '아래쪽')]; pos = lambda nm: next((q for q in ('위쪽', '아래쪽') if BR.name_of(q, {}) == nm), None)

# ---------- 경기 군집 bootstrap 가중(service_fit_analysis.py 와 같은 방식) ----------
ms = sorted(set(MID.values())); cm = np.array([ms.index(MID[i]) for i in ids])
draws = np.random.default_rng(0).integers(0, len(ms), size=(4000, len(ms)))
W = np.vstack([np.ones(len(ids))[None], np.stack([np.bincount(d, minlength=len(ms)) for d in draws]).astype(float)[:, cm]])   # 행 0 = 원표본
ci = lambda v: [round(float(x), 4) for x in np.quantile(v[1:], [0.025, 0.975])]

def f1w(g, p, cls):
    out = []
    for c in cls:
        tp = W @ ((g == c) & (p == c)); fp = W @ ((g != c) & (p == c)); fn = W @ ((g == c) & (p != c)); den = 2 * tp + fp + fn
        out.append(np.where(den > 0, 2 * tp / np.where(den > 0, den, 1), 0.0))
    return sum(out) / len(cls)
rate = lambda v: (W @ v) / W.sum(1)

# ---------- 해설 생성·판정 ----------
def judge(cl, g):   # = compare_models.judge + 항목별 기록
    J = {'server': None if not cl['server'] else pos(cl['server']) == g['server'], 'winner': None if not cl['winner'] else pos(cl['winner']) == g['point_winner']}
    if cl['count']:
        n, plus = cl['count']; J['count_diff'] = 0 if (plus and g['shot_count'] >= 12) else abs(n - g['shot_count'])
    else: J['count_diff'] = None
    J['phase'] = None if not cl['phase'] else cl['phase'] == g['end_phase']
    sev = 'critical' if J['server'] is False or J['winner'] is False else 'major' if (J['count_diff'] or 0) >= 2 else 'minor' if J['count_diff'] == 1 or J['phase'] is False else 'none'
    return sev, J

def comment(q, i, drop=(), hold=False, ls_uncertain=True):
    if hold: return {'route': 'hold'}
    inp = {'server': q.get('server'), 'point_winner': q.get('point_winner'), 'rally_count': q.get('shot_count'), 'last_shot': q.get('last_shot'), 'serve_or_rally': q.get('end_phase'), 'players': {}}
    for f in drop: inp[f] = None
    if ls_uncertain and q.get('last_shot') in ('포핸드', '백핸드'): inp['uncertain'] = ['last_shot']
    return V2.bridge_v2(inp, seed_key=i)

def evaluate(outs):
    """outs: {id: bridge 출력} → 클립 벡터"""
    v = C.defaultdict(list)
    for i in ids:
        o = outs[i]; g = G[i]
        if o['route'] == 'hold':
            for k, x in [('prov', 0), ('ok', 0), ('crit', 0), ('major', 0), ('minor', 0), ('stated', 0), ('stated_ok', 0)]: v[k].append(x)
            v['sev'].append('hold'); continue
        sev, J = judge(V2.read_claims(o['text'], NAMES), g)
        st = [J['server'] is not None, J['winner'] is not None, J['count_diff'] is not None, J['phase'] is not None]
        sok = [J['server'] is True, J['winner'] is True, J['count_diff'] == 0, J['phase'] is True]
        for k, x in [('prov', 1), ('ok', sev == 'none'), ('crit', sev == 'critical'), ('major', sev == 'major'), ('minor', sev == 'minor'), ('stated', sum(st)), ('stated_ok', sum(sok))]: v[k].append(float(x))
        v['sev'].append(sev)
    return {k: (np.array(x, dtype=object) if k == 'sev' else np.array(x, float)) for k, x in v.items()}

def evaluate2(outs):   # 말한 사실 중 틀린 항목(클립 순서, 보류 = 0)
    e = {nm: [] for nm in ('server', 'winner', 'count', 'phase')}
    for i in ids:
        o = outs[i]
        if o['route'] == 'hold':
            for nm in e: e[nm].append(0.0)
            continue
        _, J = judge(V2.read_claims(o['text'], NAMES), G[i])
        e['server'].append(float(J['server'] is False)); e['winner'].append(float(J['winner'] is False))
        e['count'].append(float((J['count_diff'] or 0) > 0)); e['phase'].append(float(J['phase'] is False))
    return {f'err_{k}': np.array(x) for k, x in e.items()}

def pol_metrics(v):
    tot = W.sum(1); prov = W @ v['prov']
    return {'제공률': prov / tot, '사실정확(전체기준)': (W @ v['ok']) / tot, '사실정확(제공분)': (W @ v['ok']) / np.where(prov > 0, prov, 1),
            '치명오류율(전체)': (W @ v['crit']) / tot, '정보제공률': (W @ v['stated']) / (4 * tot), '사실단위정밀도': (W @ v['stated_ok']) / np.where(W @ v['stated'] > 0, W @ v['stated'], 1)}

# ---------- 1. 결합 ----------
def vec(k):
    q = P[k]
    return {'wg': np.array([role(G[i], G[i]['point_winner']) for i in ids], object), 'wp': np.array([role(G[i], q[i].get('point_winner')) for i in ids], object),
            'lg': np.array([G[i]['last_shot'] for i in ids], object), 'lp': np.array([q[i].get('last_shot') for i in ids], object),
            'all5': np.array([all(q[i].get(f) == G[i][f] for f in F5) for i in ids], float),
            'srv': np.array([q[i].get('server') == G[i]['server'] for i in ids], float), 'end': np.array([q[i].get('end_phase') == G[i]['end_phase'] for i in ids], float),
            'shot': np.array([q[i].get('shot_count') == G[i]['shot_count'] for i in ids], float)}
SY = ['A', 'B', 'D', 'BD']; VV = {k: vec(k) for k in SY}
COMM = {k: {i: comment(P[k][i], i) for i in ids} for k in SY}
EVA = {k: {**evaluate(COMM[k]), **evaluate2(COMM[k])} for k in SY}
ref_cmp = json.loads((A / 'results/compare_svcfit_valB.json').read_text())['metrics']
chk = {}
for k, nm in [('A', 'A_s42_e2'), ('B', f'B_s{SEED}_e2'), ('D', f'D_s{SEED}_e1')]:
    if nm in ref_cmp:
        a = round(float(EVA[k]['ok'].mean()), 4); b = ref_cmp[nm]['commentary_v2']['all_stated_facts_correct']; chk[nm] = [a, b]; assert abs(a - b) < 1e-3, f'해설 판정 불일치 {nm} {a} {b}'
        assert abs(float(VV[k]['all5'].mean()) - ref_cmp[nm]['all_5_fields']) < 1e-3

def mvec(k):
    v = VV[k]
    m = {'득점자 MF1': f1w(v['wg'], v['wp'], WR), '마지막 타구 MF1': f1w(v['lg'], v['lp'], LS), '5항목': rate(v['all5']), '해설 사실': rate(EVA[k]['ok']),
         '서버': rate(v['srv']), '타구 수 정확': rate(v['shot']), '종료 국면': rate(v['end'])}
    for c in LS: m[f'{c} F1'] = f1w(v['lg'], v['lp'], (c,))
    return m
MV = {k: mvec(k) for k in SY}
KEYS = list(MV['A'])
ens = {'point': {LAB[k]: {kk: round(float(MV[k][kk][0]), 4) for kk in KEYS} for k in SY}, 'diff': {}}
for a_, b_ in [('BD', 'B'), ('BD', 'D'), ('BD', 'A'), ('D', 'B')]:
    ens['diff'][f'{LAB[a_]} − {LAB[b_]}'] = {kk: {'diff': round(float(MV[a_][kk][0] - MV[b_][kk][0]), 4), 'ci95': ci(MV[a_][kk] - MV[b_][kk])} for kk in KEYS}

def lsprf(k):
    v = VV[k]; out = {}
    for c in LS:
        tp = int(((v['lg'] == c) & (v['lp'] == c)).sum()); fp = int(((v['lg'] != c) & (v['lp'] == c)).sum()); fn = int(((v['lg'] == c) & (v['lp'] != c)).sum())
        out[c] = {'P': round(tp / (tp + fp), 3) if tp + fp else 0.0, 'R': round(tp / (tp + fn), 3) if tp + fn else 0.0, 'pred_n': tp + fp, 'gold_n': tp + fn}
    return out
ens['last_shot_prf'] = {LAB[k]: lsprf(k) for k in SY}

overlap = {}
for fld, ok in [('득점자', lambda k: VV[k]['wg'] == VV[k]['wp']), ('마지막 타구', lambda k: VV[k]['lg'] == VV[k]['lp']), ('서버', lambda k: VV[k]['srv'] == 1),
                ('타구 수', lambda k: VV[k]['shot'] == 1), ('종료 국면', lambda k: VV[k]['end'] == 1)]:
    b, d = ~ok('B'), ~ok('D'); n = len(ids)
    overlap[fld] = {'B 오답': int(b.sum()), 'D 오답': int(d.sum()), '둘 다 오답': int((b & d).sum()), 'B만 오답': int((b & ~d).sum()), 'D만 오답': int((~b & d).sum()),
                    '오류 Jaccard': round(float((b & d).sum() / max(1, (b | d).sum())), 3), 'P(D 오답|B 오답)': round(float((b & d).sum() / max(1, b.sum())), 3),
                    '예측 불일치율': round(float(np.mean([P['B'][i].get(F) != P['D'][i].get(F) for i, F in zip(ids, [{'득점자': 'point_winner', '마지막 타구': 'last_shot', '서버': 'server', '타구 수': 'shot_count', '종료 국면': 'end_phase'}[fld]] * n)])), 3),
                    'oracle 둘 중 하나 정답(상한)': round(float(1 - (b & d).mean()), 3)}

# 마지막 타구 문장을 켰을 때(배포 설정 아님): 포/백을 말한 클립에서 그 문장 정답률
ls_on = {}
for k in SY:
    st = [(i, o) for i in ids for o in [comment(P[k][i], i, ls_uncertain=False)] if o['route'] != 'hold' and '마지막 타구는' in o['text']]
    ls_on[LAB[k]] = {'말한 클립': len(st), '정답': sum(P[k][i].get('last_shot') == G[i]['last_shot'] for i, _ in st),
                     '정답률': round(sum(P[k][i].get('last_shot') == G[i]['last_shot'] for i, _ in st) / max(1, len(st)), 3)}

# ---------- 모순 검사 ----------
def contra(q):
    n, ls, ph = q.get('shot_count'), q.get('last_shot'), q.get('end_phase'); r = []
    if isinstance(n, int) and ls in LS and ((n == 1) != (ls == '서브')): r.append('R1')
    if isinstance(n, int) and ph == '서브 종료' and n >= 3: r.append('R2')
    if isinstance(n, int) and ph == '랠리 종료' and n == 1: r.append('R3')
    if ls == '서브' and ph == '랠리 종료': r.append('R4')
    return r
CON = {}
for nm, src in [('정답', G)] + [(LAB[k], P[k]) for k in SY]:
    rr = [contra(src[i]) for i in ids]; cnt = C.Counter(x for r in rr for x in r)
    CON[nm] = {'모순 클립': sum(bool(r) for r in rr), '비율': round(sum(bool(r) for r in rr) / len(ids), 4), **{x: cnt.get(x, 0) for x in ('R1', 'R2', 'R3', 'R4')}}
    if nm != '정답':
        k = next(k for k in SY if LAB[k] == nm); dropped = sum(any('충돌' in s for s in (COMM[k][i].get('notes') or [])) for i in ids)
        crit_c = [EVA[k]['sev'][j] for j, r in enumerate(rr) if r]
        CON[nm].update({'v2 충돌 처리로 항목 버림': dropped, '모순 클립의 해설 사실 정확': round(float(np.mean([s == 'none' for s in crit_c])), 3) if crit_c else None,
                        '비모순 클립의 해설 사실 정확': round(float(np.mean([EVA[k]['sev'][j] == 'none' for j, r in enumerate(rr) if not r])), 3)})
        CON[nm]['모순 클립의 5항목 정답'] = round(float(np.mean([VV[k]['all5'][j] for j, r in enumerate(rr) if r])), 3) if crit_c else None

# ---------- 2. 정보 생략 정책 ----------
pb = P['B']; pd = P['D']
POL = {'P0 현재 v2': {i: COMM['B'][i] for i in ids},
       'P1 타구 수 생략': {i: comment(pb[i], i, drop=('rally_count',)) for i in ids},
       'P2 서버·득점자만': {i: comment(pb[i], i, drop=('rally_count', 'serve_or_rally')) for i in ids},
       'P3 B·D 득점자 불일치 보류': {i: comment(pb[i], i, hold=pb[i].get('point_winner') != pd[i].get('point_winner')) for i in ids},
       'P4 P3 + 불일치 항목 생략': {i: comment(pb[i], i, hold=pb[i].get('point_winner') != pd[i].get('point_winner'),
                                         drop=tuple(f for f, ff in (('rally_count', 'shot_count'), ('serve_or_rally', 'end_phase')) if pb[i].get(ff) != pd[i].get(ff))) for i in ids}}
ORA = {'oracle 틀린 항목만 생략(상한)': {i: comment(pb[i], i, hold=pb[i].get('point_winner') != G[i]['point_winner'] or pb[i].get('server') != G[i]['server'],
                                              drop=tuple(f for f, ff in (('rally_count', 'shot_count'), ('serve_or_rally', 'end_phase')) if pb[i].get(ff) != G[i][ff])) for i in ids}}
PE = {k: {**evaluate(o), **evaluate2(o)} for k, o in {**POL, **ORA}.items()}
PM = {k: pol_metrics(v) for k, v in PE.items()}
pol = {'point': {k: {kk: round(float(x[0]), 4) for kk, x in m.items()} for k, m in PM.items()},
       'diff_vs_P0': {k: {kk: {'diff': round(float(PM[k][kk][0] - PM['P0 현재 v2'][kk][0]), 4), 'ci95': ci(PM[k][kk] - PM['P0 현재 v2'][kk])} for kk in PM[k]} for k in POL if k != 'P0 현재 v2'},
       'severity': {k: dict(C.Counter(v['sev'])) for k, v in PE.items()},
       'error_facts': {k: {nm: int(v[f'err_{nm}'].sum()) for nm in ('server', 'winner', 'count', 'phase')} for k, v in PE.items()}}
sev_models = {LAB[k]: {'severity': dict(C.Counter(EVA[k]['sev'])), 'error_facts(말한 사실 중 틀린 것)': {nm: int(EVA[k][f'err_{nm}'].sum()) for nm in ('server', 'winner', 'count', 'phase')},
                       'count_diff_dist': None} for k in SY}
# 득점자 불일치 vs 정답 여부(보류 신호의 질)
dis = np.array([pb[i].get('point_winner') != pd[i].get('point_winner') for i in ids]); bw = np.array([pb[i].get('point_winner') == G[i]['point_winner'] for i in ids])
signal = {'B·D 득점자 불일치 클립': int(dis.sum()), '불일치 클립에서 B 득점자 정답률': round(float(bw[dis].mean()), 3), '일치 클립에서 B 득점자 정답률': round(float(bw[~dis].mean()), 3),
          'B 득점자 오답 중 불일치로 잡힌 비율': round(float(dis[~bw].mean()), 3)}

res = {'note': '사후 탐색 분석 — 공식 모델 선정과 분리. 사전 고정 PREREG.md 규칙만 계산, 다른 조합 탐색 없음. test-B·AF 미사용.', 'prereg_sha256': pr, 'seed': SEED, 'systems': SYSF,
       'n_clips': len(ids), 'n_matches': len(ms), 'consistency_check_vs_compare_svcfit(해설사실 재계산, 기존값)': chk, 'ensemble': ens, 'error_overlap_B_D': overlap,
       'last_shot_statement_if_enabled(배포 설정 아님)': ls_on, 'contradictions': CON, 'policies': pol, 'disagreement_signal': signal, 'severity_by_model': sev_models}
(OUT / 'analysis.json').write_text(json.dumps(res, ensure_ascii=False, indent=1))

# ---------- 보고서 ----------
f3 = lambda x: f'{x:.3f}'
L = [f'# B·D 결합 및 해설 신뢰성 사후 탐색 분석 (val-B 680, seed {SEED})', '',
     '> **기존 공식 모델 선정(PROTOCOL.md)과 분리된 사후 탐색 분석이다.** 결합 규칙·생략 정책은 결과 계산 전 `PREREG.md` 에 고정했고(sha256 `' + pr[:12] + '…`), 다른 조합은 탐색하지 않았다. '
     '저장된 val-B 예측만 사용(GPU·학습·라벨링 없음), test-B·AF 미사용. 실제 서비스 적용은 별도 승인 사항이다.', '',
     f'- 모델: A = {SYSF["A"]}(기준), B = {SYSF["B"]}, D = {SYSF["D"]}. BD = B 의 서버·타구 수·국면·득점자 + D 의 마지막 타구.',
     f'- CI: 경기 군집 paired bootstrap(17경기, B=4000, seed 0) 95%. 다중 비교 보정 없음(탐색적).',
     f'- 재현 점검: 해설 사실 정확도 재계산 = 기존 compare_svcfit_valB 값 {chk}.', '', '## 1. B·D 결합', '',
     '| 모델 | ' + ' | '.join(KEYS) + ' |', '|---' * (len(KEYS) + 1) + '|']
for k in SY: L.append(f'| {LAB[k]} | ' + ' | '.join(f3(ens['point'][LAB[k]][kk]) for kk in KEYS) + ' |')
L += ['', '차이 [95% CI]:', '', '| 비교 | 득점자 MF1 | 마지막 타구 MF1 | 5항목 | 해설 사실 | 서버 | 타구 수 정확 | 종료 국면 | 백핸드 F1 |', '|---|---|---|---|---|---|---|---|---|']
for nm, d in ens['diff'].items(): L.append(f'| {nm} | ' + ' | '.join(f"{d[kk]['diff']:+.3f} {d[kk]['ci95']}" for kk in ['득점자 MF1', '마지막 타구 MF1', '5항목', '해설 사실', '서버', '타구 수 정확', '종료 국면', '백핸드 F1']) + ' |')
L += ['', '마지막 타구 클래스별 P/R (예측 수/정답 수):', '', '| 모델 | 서브 | 포핸드 | 백핸드 |', '|---|---|---|---|']
for nm, d in ens['last_shot_prf'].items(): L.append(f'| {nm} | ' + ' | '.join(f"{d[c]['P']:.2f}/{d[c]['R']:.2f} ({d[c]['pred_n']}/{d[c]['gold_n']})" for c in LS) + ' |')
L += ['', '### 오류 중복 (B vs D, 680 클립)', '', '| 항목 | B 오답 | D 오답 | 둘 다 | B만 | D만 | 오류 Jaccard | P(D 오답∣B 오답) | 예측 불일치율 | oracle 둘 중 하나 정답(상한) |', '|---|---|---|---|---|---|---|---|---|---|']
for fld, d in overlap.items(): L.append(f'| {fld} | ' + ' | '.join(str(d[x]) for x in ['B 오답', 'D 오답', '둘 다 오답', 'B만 오답', 'D만 오답', '오류 Jaccard', 'P(D 오답|B 오답)', '예측 불일치율', 'oracle 둘 중 하나 정답(상한)']) + ' |')
L += ['', '- oracle 열은 정답을 보고 둘 중 맞는 쪽을 고른 상한이다. 실제로 쓸 수 있는 결합 규칙의 성능이 아니다.',
      '- 배포 설정에서 포/백 마지막 타구는 해설 문장에 넣지 않는다(uncertain). 따라서 BD 의 해설 차이는 v2 충돌 처리(타구 수↔마지막 타구 모순 시 둘 다 버림)를 통해서만 생긴다.',
      '', '마지막 타구 문장을 켰다고 가정할 때(배포 설정 아님) 포/백을 말한 클립의 정답률: ' + ', '.join(f"{k} {v['정답']}/{v['말한 클립']} = {v['정답률']}" for k, v in ls_on.items()),
      '', '## 2. 5항목 논리 모순', '', '규칙: R1 (타구 수=1)≠(마지막 타구=서브), R2 서브 종료 & 타구 수≥3, R3 랠리 종료 & 타구 수=1, R4 마지막 타구=서브 & 랠리 종료. 정답에도 적용해 규칙을 점검.', '',
      '| 대상 | 모순 클립 | 비율 | R1 | R2 | R3 | R4 | v2 충돌 처리로 항목 버림 | 모순 클립 해설 사실 정확 | 비모순 클립 해설 사실 정확 | 모순 클립 5항목 |', '|---|---|---|---|---|---|---|---|---|---|---|']
for nm, d in CON.items(): L.append(f"| {nm} | {d['모순 클립']} | {d['비율']:.3f} | {d['R1']} | {d['R2']} | {d['R3']} | {d['R4']} | {d.get('v2 충돌 처리로 항목 버림', '-')} | {d.get('모순 클립의 해설 사실 정확', '-')} | {d.get('비모순 클립의 해설 사실 정확', '-')} | {d.get('모순 클립의 5항목 정답', '-')} |")
L += ['', '## 3. 해설 신뢰성 (v2, B 출력 기준)', '', '### 오류 유형·심각도 (P0 = 현재 v2, 680)', '',
      '심각도: critical = 서버·득점자 틀림, major = 타구 수 차 ≥2, minor = 타구 수 차 1 또는 국면 틀림. 오류 항목 = 문장에 말한 사실 중 틀린 것(한 클립에 여러 개 가능).', '',
      '| 모델 | 정확(none) | minor | major | critical | 보류 | 틀린 서버 | 틀린 득점자 | 틀린 타구 수 | 틀린 국면 |', '|---|---|---|---|---|---|---|---|---|---|']
for nm, d in sev_models.items():
    s = d['severity']; e = d['error_facts(말한 사실 중 틀린 것)']
    L.append(f"| {nm} | {s.get('none', 0)} | {s.get('minor', 0)} | {s.get('major', 0)} | {s.get('critical', 0)} | {s.get('hold', 0)} | {e['server']} | {e['winner']} | {e['count']} | {e['phase']} |")
MK = ['제공률', '사실정확(전체기준)', '사실정확(제공분)', '치명오류율(전체)', '정보제공률', '사실단위정밀도']
L += ['', '### 정보 생략 정책 (예측만 사용 — 실제 서비스에서 가능한 정책)', '',
      '- 제공률 = 보류 아닌 비율. 사실정확(전체기준) = 보류도 오답 처리(기존 지표와 같음). 사실정확(제공분) = 제공된 해설 중 말한 사실이 모두 맞은 비율. 정보제공률 = 말한 사실 수 / (4 × 680).', '',
      '| 정책 | ' + ' | '.join(MK) + ' |', '|---' * (len(MK) + 1) + '|']
for k in POL: L.append(f'| {k} | ' + ' | '.join(f3(pol["point"][k][m]) for m in MK) + ' |')
L += ['', 'P0 대비 차이 [95% CI]:', '', '| 정책 | ' + ' | '.join(MK) + ' |', '|---' * (len(MK) + 1) + '|']
for k, d in pol['diff_vs_P0'].items(): L.append(f'| {k} | ' + ' | '.join(f"{d[m]['diff']:+.3f} {d[m]['ci95']}" for m in MK) + ' |')
L += ['', '정책별 심각도 분포: ' + '; '.join(f"{k}: {dict(sorted(v.items()))}" for k, v in pol['severity'].items()), '',
      f"보류 신호 점검(B·D 득점자 불일치): {signal}", '',
      '### oracle 상한 (정답 사용 — 실제 서비스 성능 아님)', '', '| 정책 | ' + ' | '.join(MK) + ' |', '|---' * (len(MK) + 1) + '|']
for k in ORA: L.append(f'| {k} | ' + ' | '.join(f3(pol["point"][k][m]) for m in MK) + ' |')
L += ['', '- oracle 은 정답을 보고 틀린 항목만 지운 결과다. 신뢰도 추정이 완벽할 때의 이론 상한이며, 서비스 성능으로 주장하지 않는다.']
(OUT / 'REPORT.md').write_text('\n'.join(L) + '\n')
print('\n'.join(L))
