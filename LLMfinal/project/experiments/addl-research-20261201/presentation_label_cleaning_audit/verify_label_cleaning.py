"""S2 라벨 정제 감사(CPU, 읽기 전용). 기존 파일을 수정하지 않는다. 출력: 이 폴더의 verification.json, relabel_9.csv, excluded_116.csv"""
import csv, json, hashlib, math, collections as C
from pathlib import Path
X = Path(__file__).resolve().parents[2]; O = Path(__file__).resolve().parent
rd = lambda p: [json.loads(l) for l in open(p) if l.strip()]
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
P = {'r1_train': X/'tennisvl-qlora-20261128/data/train.jsonl', 's2_train': X/'tennisvl-s2clean-20261128/data/train.jsonl',
     's2_changes': X/'tennisvl-s2clean-20261128/data/s2_changes.json', 's2_precheck': X/'tennisvl-s2clean-20261128/results/s2_precheck.json',
     'refine_csv': X/'tennisvl-decomposed-h24-20261128/results/refine_candidates_r1train.csv', 'human24': X/'tennisvl-decomposed-h24-20261128/results/human24_linked.json',
     'mismatch_csv': X/'tennisvl-decomposed-20261128/results/mismatch_cases.csv', 'B_train': X/'addl-research-20261201/B/data/train.jsonl'}
EV = {'r1/e1': X/'tennisvl-qlora-20261128/results/eval/tvl_val__r1-epoch1.jsonl', 'r1/e2': X/'tennisvl-qlora-20261128/results/eval/tvl_val__r1-epoch2.jsonl',
      's2/e1': X/'tennisvl-s2clean-20261128/results/eval/tvl_val__s2-epoch1.jsonl', 's2/e2': X/'tennisvl-s2clean-20261128/results/eval/tvl_val__s2-epoch2.jsonl'}
r1 = {r['clip_id']: r for r in rd(P['r1_train'])}; s2 = {r['clip_id']: r for r in rd(P['s2_train'])}; B = {r['clip_id']: r for r in rd(P['B_train'])}
ch = json.load(open(P['s2_changes'])); cand = {c['clip_id']: c for c in csv.DictReader(open(P['refine_csv'], encoding='utf-8-sig'))}
H = {h['clip_id']: h for h in json.load(open(P['human24']))}; mm = {r['clip_id']: r for r in csv.DictReader(open(P['mismatch_csv'], encoding='utf-8-sig'))}
ex = [c['clip_id'] for c in ch if c['op'] == 'exclude']; rl = [c for c in ch if c['op'] == 'relabel_point_winner']
v = {'inputs_sha256': {k: sha(p) for k, p in {**P, **EV}.items()}}
v['counts'] = {'r1_train': len(r1), 's2_train': len(s2), 'excluded': len(ex), 'relabeled': len(rl), 'r1_minus_s2_equals_excluded': set(r1) - set(s2) == set(ex),
               's2_minus_r1': len(set(s2) - set(r1)), 's2_target_changed': sum(s2[k]['target'] != r1[k]['target'] for k in s2),
               'excluded_by_action': dict(C.Counter(cand[k]['action'] for k in ex)), 'excluded_orig_role': dict(C.Counter(cand[k]['orig_role'] for k in ex)),
               'excluded_matches': len({cand[k]['match_id'] for k in ex}), 'candidate_actions_all': dict(C.Counter(c['action'] for c in cand.values())),
               'r1_A_ne_C': sum(1 for r in mm.values() if r['in_r1_train'] == 'True')}
v['excluded_subtype_by_action'] = {a: dict(C.Counter(cand[k]['subtype'] for k in ex if cand[k]['action'] == a)) for a in v['counts']['excluded_by_action']}
v['excluded_evidence'] = dict(C.Counter((mm.get(k) or {}).get('evidence', '(A≠C 목록 아님: C 판정 불가)').split('|')[0].split('(')[0] for k in ex))
v['B'] = {'n': len(B), 'r1_all_in_B': all(k in B for k in r1), 'r1_target_same_in_B': sum(B[k]['target'] == r1[k]['target'] for k in r1),
          'excluded_116_in_B': sum(k in B for k in ex), 'relabel9_B_has_original': sum(B[c['clip_id']]['target']['point_winner'] == c['from'] for c in rl),
          'relabel9_B_has_corrected': sum(B[c['clip_id']]['target']['point_winner'] == c['to'] for c in rl)}
K = ('server', 'shot_count', 'last_shot', 'end_phase', 'point_winner'); M = {}; cor = {}
for s, p in EV.items():
    R = rd(p); G = [r['gold'] for r in R]; Pp = [r.get('pred') or {} for r in R]
    role = lambda x, g: None if x not in ('위쪽', '아래쪽') else ('S' if x == g['server'] else 'R')
    gr = [role(g['point_winner'], g) for g in G]; pr = [role(p.get('point_winner'), g) for p, g in zip(Pp, G)]
    f1 = []
    for l in 'SR':
        tp = sum(a == l and b == l for a, b in zip(gr, pr)); fp = sum(a != l and b == l for a, b in zip(gr, pr)); fn = sum(a == l and b != l for a, b in zip(gr, pr))
        pr_, rc = (tp / (tp + fp) if tp + fp else 0), (tp / (tp + fn) if tp + fn else 0); f1.append((2 * pr_ * rc / (pr_ + rc)) if pr_ + rc else 0)
        if l == 'R': rr = rc
    M[s] = {'n': len(R), 'winner_acc': round(sum(a == b for a, b in zip(gr, pr)) / len(R), 4), 'winner_macro_f1': round(sum(f1) / 2, 4), 'receiver_recall': round(rr, 4),
            **{f'{k}_acc': round(sum(p.get(k) == g[k] for p, g in zip(Pp, G)) / len(R), 4) for k in K},
            'all5_exact': round(sum(all(p.get(k) == g[k] for k in K) for p, g in zip(Pp, G)) / len(R), 4), 'all5_exact_n': sum(all(p.get(k) == g[k] for k in K) for p, g in zip(Pp, G))}
    cor[s] = {r['id']: (r.get('pred') or {}).get('point_winner') == r['gold']['point_winner'] for r in R}
a, b = cor['r1/e2'], cor['s2/e2']; n01 = sum(a[k] and not b[k] for k in a); n10 = sum(b[k] and not a[k] for k in a); n = n01 + n10
v['val340'] = M; v['mcnemar_winner_r1e2_vs_s2e2'] = {'r1_only': n01, 's2_only': n10, 'exact_p': round(min(1, 2 * sum(math.comb(n, i) for i in range(min(n01, n10) + 1)) / 2 ** n), 4)}
(O / 'verification.json').write_text(json.dumps(v, ensure_ascii=False, indent=1))
with open(O / 'relabel_9.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f); w.writerow(['review_no', 'clip_id', 'before_json', 'after_json', 'changed_field', 'H_manual', 'A_rally_rule', 'C_score_transition', 'outcome_subtype', 'evidence', 'score_before', 'score_next_turn', 'in_B_label'])
    for c in sorted(rl, key=lambda c: H[c['clip_id']]['no']):
        k = c['clip_id']; h = H[k]
        w.writerow([h['no'], k, json.dumps(r1[k]['target'], ensure_ascii=False), json.dumps(s2[k]['target'], ensure_ascii=False), f"point_winner {c['from']}→{c['to']}",
                    h['H_role'], h['A_role'], h['C_role'], h['subtype'], h['evidence'], h['score_before'], h['score_next_turn'], B[k]['target']['point_winner']])
with open(O / 'excluded_116.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f); w.writerow(['clip_id', 'action', 'orig_point_winner', 'orig_role', 'A_rule', 'C_score', 'C_status', 'subtype', 'evidence', 'in_B'])
    for k in ex:
        c = cand[k]; w.writerow([k, c['action'], c['orig_point_winner'], c['orig_role'], c['A_rule'], c['C_score'], c['C_status'], c['subtype'], (mm.get(k) or {}).get('evidence', ''), k in B])
print(json.dumps({k: v[k] for k in ('counts', 'excluded_evidence', 'B', 'mcnemar_winner_r1e2_vs_s2e2')}, ensure_ascii=False, indent=1))
for s, m in M.items(): print(s, m)
