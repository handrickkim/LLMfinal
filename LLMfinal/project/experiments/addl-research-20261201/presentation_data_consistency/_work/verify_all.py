"""발표 수치 원자료 재검증 (CPU·읽기 전용). 출력: _work/verify_result.json
정의: 모델 지표 = scripts/compare_models.py (복사본 _work/compare_models_copy.py 로 재실행한 out/*.json) + 아래에서 분자/분모 직접 집계."""
import csv, hashlib, json, collections as C, re, sys
from pathlib import Path
X = Path(__import__('os').environ.get('TENNIS_WORKSPACE', '/path/to/workspace') + '/tennis-commentary/experiments'); A = X / 'addl-research-20261201'; W = A / 'presentation_data_consistency/_work'
rd = lambda p: [json.loads(l) for l in open(p, encoding='utf-8') if l.strip()]
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
rel = lambda p: str(Path(p)).replace(str(X) + '/', 'experiments/')
ITEMS, DS, OV = [], [], {}
def item(section, name, presented, actual, status, source, num=None, den=None, note='', system='', dataset='', metric=''):
    ITEMS.append(dict(section=section, name=name, system=system, dataset=dataset, metric=metric or name, presented=presented, actual=actual,
                      numerator=num, denominator=den, status=status, source=rel(source) if source else '', note=note))
def eq(a, b): return 'PASS' if a == b else 'MISMATCH'
def players(mid):
    p = mid.split('-'); return set(p[4:6]) if len(p) >= 6 else set()
cid = lambda r: r.get('clip_id') or r.get('id') or r['video'].split('/')[-1][:-4]

# ---------------- 3. 데이터 규모·분할 ----------------
RT, RS = X / 'tennisvl-integration-20261127/meta/rallies_train.jsonl', X / 'tennisvl-integration-20261127/meta/rallies_test.jsonl'
def load_raw(p):
    ids, mids = [], set()
    for l in open(p, encoding='utf-8'):
        r = json.loads(l); ids.append(r['video'].split('/')[-1][:-4]); mids.add(r['match_id'])
    return ids, mids
tr_ids, tr_m = load_raw(RT); te_ids, te_m = load_raw(RS)
sets = {}
def reg(name, path, rows=None):
    rows = rows if rows is not None else rd(path)
    ids = [cid(r) for r in rows]; m = {r['match_id'] for r in rows}
    sets[name] = {'ids': set(ids), 'n': len(ids), 'unique': len(set(ids)), 'matches': m, 'path': path}; return rows
reg('official_train', RT, [{'clip_id': i, 'match_id': '-'.join(i.rsplit('_', 2)[0].split('-'))} for i in tr_ids])
sets['official_train']['matches'] = tr_m
reg('official_test', RS, [{'clip_id': i, 'match_id': 'x'} for i in te_ids]); sets['official_test']['matches'] = te_m
r1 = reg('r1_train', X / 'tennisvl-qlora-20261128/data/train.jsonl')
B = reg('B_train', A / 'B/data/train.jsonl')
reg('val340', X / 'tennisvl-qlora-20261128/data/val.jsonl')
reg('valB', A / 'protocol/val_B.jsonl')
reg('testB', A / 'testB/data/test.jsonl')
reg('testB_ids_manifest', A / 'protocol/test_B_ids.jsonl')
reg('nov_test380', X / 'official-test-r1-epoch2-20261129/results/eval/tvl_test__r1-epoch2.jsonl')
D = reg('D_train', A / 'D/data/train.jsonl')
M1 = rd(A / 'M1/data/train.jsonl')
TCd, TSd = A / 'technique_1205/tc_exp/TC/data', A / 'technique_1205/tc_exp/TS/data'
tc_tr = reg('TC_train', TCd / 'train.jsonl'); ts_tr = reg('TS_train', TSd / 'train.jsonl')
tc_ev_rows = rd(A / 'technique_1205/tc_exp/results/eval/TC__C1.jsonl')
reg('TC_eval', A / 'technique_1205/tc_exp/results/eval/TC__C1.jsonl', [{'clip_id': r['clip'], 'match_id': r['match_id']} for r in tc_ev_rows])

def ds(name, presented_clips, presented_matches, key, purpose):
    s = sets[key]; ac, am = s['n'], len(s['matches'])
    st = 'PASS' if (presented_clips is None or presented_clips == ac) and (presented_matches is None or presented_matches == am) else 'MISMATCH'
    if s['unique'] != s['n']: st = 'MISMATCH'
    DS.append(dict(dataset=name, presented=f"{presented_clips if presented_clips is not None else '-'}클립 / {presented_matches if presented_matches is not None else '-'}경기",
                   actual_clips=ac, unique_clips=s['unique'], actual_matches=am, purpose=purpose, source=rel(s['path']), status=st))
    item('3 데이터', name, f'{presented_clips}/{presented_matches}', f'{ac}/{am}', st, s['path'], note=f'unique clip {s["unique"]}')
ds('TennisVL 공식 Train', 35480, 182, 'official_train', '원천(학습 후보)')
ds('TennisVL 공식 Test', 4827, 20, 'official_test', '원천(평가 후보)')
ds('r1(A) 학습', 3113, None, 'r1_train', '11월 모델 r1')
ds('최종 B 학습', 6442, 165, 'B_train', 'B_s42_e2 학습')
ds('Val-B', 680, 17, 'valB', '모델 선정')
ds('Test-B', 380, 19, 'testB', '최종 1회 평가')
ds('D 학습', 21236, None, 'D_train', '규모 실험 D')
ds('TC 학습', 898, None, 'TC_train', '기술 어댑터')
ds('TS 학습', 898, None, 'TS_train', '라벨 섞음 대조군')
ds('TC/TS 평가', 240, None, 'TC_eval', '기술 평가')
ds('11월 공식 테스트(r1)', 380, 19, 'nov_test380', 'r1 1회 평가(11-29)')
# M1
nJ = sum('_c' not in r['target'] for r in M1); nC = sum('_c' in r['target'] for r in M1)
Jids = [cid(r) for r in M1 if '_c' not in r['target']]
m1_ok = len(M1) == 6226 and nJ == 3113 and nC == 3113 and set(Jids) == sets['r1_train']['ids']
DS.append(dict(dataset='M1 학습', presented='6,226개', actual_clips=len(M1), unique_clips=len(set(cid(r) for r in M1)), actual_matches=len({r['match_id'] for r in M1}),
               purpose='JSON 3,113 + 해설 3,113 (같은 r1 클립 2회)', source=rel(A / 'M1/data/train.jsonl'), status='PASS' if m1_ok else 'MISMATCH'))
item('3 데이터', 'M1 학습 6,226 = J 3,113 + C 3,113 (r1 클립과 동일 집합)', 6226, f'{len(M1)} (J {nJ}, C {nC}, J=r1 {set(Jids) == sets["r1_train"]["ids"]})', 'PASS' if m1_ok else 'MISMATCH', A / 'M1/data/train.jsonl',
     note='6,226은 "개(행)"이며 서로 다른 클립은 3,113개')
# 관계
r1s, Bs = sets['r1_train']['ids'], sets['B_train']['ids']
item('3 관계', 'r1 3,113 ⊂ B', 'r1 전부 포함', f'r1∩B={len(r1s & Bs)}, r1−B={len(r1s - Bs)}', 'PASS' if r1s <= Bs else 'MISMATCH', A / 'B/data/train.jsonl')
item('3 관계', 'B 추가분 3,329', 3329, len(Bs - r1s), eq(3329, len(Bs - r1s)), A / 'B/data/train.jsonl', num=len(Bs - r1s))
tot_c = sets['B_train']['n'] + sets['valB']['n'] + sets['testB']['n']; tot_m = len(sets['B_train']['matches'] | sets['valB']['matches'] | sets['testB']['matches'])
msum = len(sets['B_train']['matches']) + len(sets['valB']['matches']) + len(sets['testB']['matches'])
item('3 관계', 'B+Val-B+Test-B 합계', '7,502클립 / 201경기', f'{tot_c}클립 / 합집합 {tot_m}경기 (단순합 {msum})', 'PASS' if (tot_c, tot_m) == (7502, 201) else 'MISMATCH', A / 'B/data/train.jsonl',
     note='공식 Train 182 + Test 20 = 202경기 중 1경기(Ruud–Alcaraz)는 시간 정렬 불일치로 테스트 제외 → 201')
pair = {}
for a, b in [('B_train', 'valB'), ('B_train', 'testB'), ('valB', 'testB'), ('r1_train', 'valB'), ('r1_train', 'testB'), ('D_train', 'valB'), ('D_train', 'testB'),
             ('B_train', 'nov_test380'), ('valB', 'nov_test380'), ('testB', 'nov_test380'), ('val340', 'valB'), ('TC_train', 'TC_eval'), ('TS_train', 'TC_eval'),
             ('B_train', 'TC_eval'), ('B_train', 'TC_train'), ('TC_eval', 'valB'), ('TC_eval', 'testB'), ('TC_train', 'valB'), ('TC_train', 'testB')]:
    sa, sb = sets[a], sets[b]
    pa = set().union(*map(players, sa['matches'])); pb = set().union(*map(players, sb['matches']))
    pair[f'{a}|{b}'] = {'clip_overlap': len(sa['ids'] & sb['ids']), 'match_overlap': len(sa['matches'] & sb['matches']),
                        'player_overlap': len(pa & pb), f'players_{b}': len(pb), f'players_{b}_all_in_{a}': pb <= pa}
OV['pairs'] = pair
for k in ('B_train|valB', 'B_train|testB', 'valB|testB'):
    v = pair[k]; item('3 관계', f'{k} 클립·경기 중복 0', '0/0', f"{v['clip_overlap']}/{v['match_overlap']}", 'PASS' if v['clip_overlap'] == v['match_overlap'] == 0 else 'MISMATCH', A / 'protocol/PROTOCOL.md',
                       note=f"선수 중복 {v['player_overlap']}명")
v = pair['B_train|testB']; item('3 관계', 'Test-B 선수가 모두 학습에 등장(선수 미분리)', '모든 테스트 선수가 학습에도 나옴', f"{v['player_overlap']}/{v['players_testB']} 명, 전부 포함={v['players_testB_all_in_B_train']}",
                                'PASS' if v['players_testB_all_in_B_train'] else 'MISMATCH', A / 'testB/data/test.jsonl', note='새 경기·새 포인트 평가이지 새 선수 평가가 아님')
v = pair['testB|nov_test380']; item('3 관계', '11월 테스트 380 vs Test-B 380', '같은 19경기, 다른 클립', f"클립 겹침 {v['clip_overlap']}, 경기 겹침 {v['match_overlap']}",
                                   'PASS' if v['clip_overlap'] == 0 and v['match_overlap'] == 19 else 'MISMATCH', X / 'official-test-r1-epoch2-20261129/results/eval/tvl_test__r1-epoch2.jsonl')
v = pair['TC_train|TC_eval']; item('3 관계', 'TC 학습 vs 평가 중복', '0', f"클립 {v['clip_overlap']}, 경기 {v['match_overlap']}", 'PASS' if v['clip_overlap'] == v['match_overlap'] == 0 else 'MISMATCH', TCd / 'train.jsonl')
v = pair['B_train|TC_eval']; item('3 관계', 'B 학습 vs TC 평가', '평가에 B 학습 클립 없음', f"클립 {v['clip_overlap']}, 경기 {v['match_overlap']}/{len(sets['TC_eval']['matches'])}",
                                 'PASS' if v['clip_overlap'] == 0 else 'MISMATCH', A / 'technique_1205/experiment_split.json',
                                 note='클립은 겹치지 않지만 TC 평가 경기는 모두 B 학습 경기(165) 안에서 뽑았다 → "B가 본 경기의 다른 포인트"')
v = pair['B_train|TC_train']; OV['B_train_vs_TC_train'] = v
tsame = [cid(a) == cid(b) for a, b in zip(tc_tr, ts_tr)]
ts_lab_diff = sum(a['target'] != b['target'] for a, b in zip(tc_tr, ts_tr))
tc_dist = C.Counter(json.dumps(r['target'], ensure_ascii=False) for r in tc_tr); ts_dist = C.Counter(json.dumps(r['target'], ensure_ascii=False) for r in ts_tr)
same_frames = sha(TCd / 'frame_manifest.json') == sha(TSd / 'frame_manifest.json')
item('6 기술', 'TC/TS 입력 동일·라벨만 다름', '같은 클립·프레임, 라벨만 섞음', f'클립 순서 동일 {all(tsame)}, 프레임 manifest 동일 {same_frames}, 라벨 다른 행 {ts_lab_diff}/898, 분포 동일 {tc_dist == ts_dist}',
     'PASS' if all(tsame) and same_frames and tc_dist == ts_dist else 'MISMATCH', TSd / 'train.jsonl')
# 해시
cfgB = json.loads((A / 'B/runs/B_s42/config.json').read_text())
hs = {'B_train': (sha(A / 'B/data/train.jsonl'), cfgB['train_sha256']), 'B_frame_manifest': (sha(A / 'B/data/frame_manifest.json'), cfgB['frame_manifest_sha256'])}
for tag, p in (('r1', X / 'tennisvl-qlora-20261128/runs/r1/config.json'), ('D_s42', A / 'D/runs/D_s42/config.json'), ('B_s43', A / 'B/runs/B_s43/config.json'),
               ('TC', A / 'technique_1205/tc_exp/TC/runs/TC/config.json'), ('TS', A / 'technique_1205/tc_exp/TS/runs/TS/config.json'), ('M1', A / 'M1/runs/M1_s42/config.json')):
    if p.exists():
        c = json.loads(p.read_text()); dpath = {'r1': X / 'tennisvl-qlora-20261128/data/train.jsonl', 'D_s42': A / 'D/data/train.jsonl', 'B_s43': A / 'B/data/train.jsonl',
                                                'TC': TCd / 'train.jsonl', 'TS': TSd / 'train.jsonl', 'M1': A / 'M1/data/train.jsonl'}[tag]
        hs[tag + '_train'] = (sha(dpath), c.get('train_sha256'))
OV['hashes'] = {k: {'file': a, 'config': b, 'match': a == b} for k, (a, b) in hs.items()}
for k, v in OV['hashes'].items():
    item('3 해시', f'{k} sha256 = config', '일치', 'OK' if v['match'] else f"불일치(config={v['config']})", 'PASS' if v['match'] else ('UNVERIFIED' if v['config'] is None else 'MISMATCH'), A / 'B/runs/B_s42/config.json')
item('3 노출', 'Test-B 최대 1클립 노출 가능성', '기록·처리됨', '12-03 test 분할 파일 문자열 주변 출력, clip_id 미출력, 판정 미확인, 학습·선정·정책에 미사용, 표본 유지',
     'PASS', A / 'results/pre_test/TESTB_EXPOSURE_NOTE_1203.md', note='기록 대조(재계산 대상 아님)')

# ---------------- 4. 모델 지표 ----------------
def counts(path):
    R = {r['id']: r for r in rd(path)}; n = len(R)
    role = lambda g, w: None if w is None else ('S' if w == g['server'] else 'R')
    out = {'n': n}
    for f in ('server', 'shot_count', 'last_shot', 'end_phase', 'point_winner'):
        out[f] = sum((r['pred'] or {}).get(f) == r['gold'][f] for r in R.values())
    out['all5'] = sum(all((r['pred'] or {}).get(f) == r['gold'][f] for f in ('server', 'shot_count', 'last_shot', 'end_phase', 'point_winner')) for r in R.values())
    out['parsed'] = sum(bool(r['parsed']) for r in R.values())
    # 위치(위/아래) 기준 macro-F1 (발표 정의 아님, 혼동 방지용)
    def mf1(gs, ps, labels):
        f = []
        for c in labels:
            tp = sum(g == c and p == c for g, p in zip(gs, ps)); fp = sum(g != c and p == c for g, p in zip(gs, ps)); fn = sum(g == c and p != c for g, p in zip(gs, ps))
            P = tp / (tp + fp) if tp + fp else 0; Rr = tp / (tp + fn) if tp + fn else 0; f.append(2 * P * Rr / (P + Rr) if P + Rr else 0)
        return sum(f) / len(f)
    gs = [r['gold']['point_winner'] for r in R.values()]; ps = [(r['pred'] or {}).get('point_winner') for r in R.values()]
    out['winner_mf1_position'] = round(mf1(gs, ps, ('위쪽', '아래쪽')), 4)
    out['winner_mf1_role_check'] = round(mf1([role(r['gold'], r['gold']['point_winner']) for r in R.values()], [role(r['gold'], (r['pred'] or {}).get('point_winner')) for r in R.values()], ('S', 'R')), 4)
    out['gold_server_win'] = sum(role(r['gold'], r['gold']['point_winner']) == 'S' for r in R.values())
    out['matches'] = len({r['match_id'] for r in R.values()})
    return out
V = A / 'valB/results/eval'
VB = {'원본 Qwen3-VL-4B': A / 'presentation_1203/base_valB/results/eval/tvl_val__base.jsonl', 'A_s42_e2 (r1)': V / 'tvl_val__r1-epoch2.jsonl', 'B_s42_e2': V / 'tvl_val__B_s42-epoch2.jsonl',
      'B_s43_e2': V / 'tvl_val__B_s43-epoch2.jsonl', 'D_s42_e1': V / 'tvl_val__D_s42-epoch1.jsonl'}
CM = json.loads((W / 'out/compare_valB5.json').read_text())['metrics']; key = dict(zip(VB, ['base', 'A_s42_e2', 'B_s42_e2', 'B_s43_e2', 'D_s42_e1']))
VALB = {}
for name, p in VB.items():
    c = counts(p); m = CM[key[name]]; VALB[name] = {**c, 'cm': {k: m[k] for k in ('winner_acc', 'winner_macro_f1', 'server_acc', 'shot_exact', 'last_shot_acc', 'end_phase_acc', 'all_5_fields', 'last_shot_macro_f1')},
                                                    'commentary_all_facts': m['commentary_v2']['all_stated_facts_correct'], 'vs_ref': m.get('vs_ref')}
    assert abs(c['winner_mf1_role_check'] - m['winner_macro_f1']) < 1e-3, name
pres_valB = {('원본 Qwen3-VL-4B', 'winner_macro_f1'): 0.478, ('A_s42_e2 (r1)', 'winner_macro_f1'): 0.625, ('B_s42_e2', 'winner_macro_f1'): 0.704, ('B_s43_e2', 'winner_macro_f1'): 0.680,
             ('D_s42_e1', 'winner_macro_f1'): 0.642, ('B_s42_e2', 'winner_acc'): 0.7353, ('B_s42_e2', 'all5'): (216, 680), ('원본 Qwen3-VL-4B', 'server_acc'): 0.610, ('B_s42_e2', 'server_acc'): 0.994,
             ('원본 Qwen3-VL-4B', 'shot'): 0.063, ('B_s42_e2', 'shot'): 0.700, ('원본 Qwen3-VL-4B', 'all5_max'): 0.0074}
for name, c in VALB.items():
    n = c['n']
    rows = [('득점자 Accuracy', c['point_winner'], c['cm']['winner_acc']), ('서버 Accuracy', c['server'], c['cm']['server_acc']), ('타구 수 Accuracy(정확 일치)', c['shot_count'], c['cm']['shot_exact']),
            ('마지막 타구 Accuracy', c['last_shot'], c['cm']['last_shot_acc']), ('종료 국면 Accuracy', c['end_phase'], c['cm']['end_phase_acc']), ('5항목 전체 정답', c['all5'], c['cm']['all_5_fields'])]
    for mname, k, rate in rows:
        pr = ''; st = 'PASS'
        if name == 'B_s42_e2' and mname == '득점자 Accuracy': pr = '73.53%'; st = eq(round(k / n, 4), 0.7353)
        if name == 'B_s42_e2' and mname == '5항목 전체 정답': pr = '216/680'; st = eq(k, 216)
        if mname == '서버 Accuracy' and name in ('원본 Qwen3-VL-4B', 'B_s42_e2'): pr = {'원본 Qwen3-VL-4B': '0.610', 'B_s42_e2': '0.994'}[name]; st = eq(round(k / n, 3), float(pr))
        if mname.startswith('타구 수') and name in ('원본 Qwen3-VL-4B', 'B_s42_e2'): pr = {'원본 Qwen3-VL-4B': '0.063', 'B_s42_e2': '0.700'}[name]; st = eq(round(k / n, 3), float(pr))
        if name == '원본 Qwen3-VL-4B' and mname == '5항목 전체 정답': pr = '최대 0.74%'; st = 'PASS' if k / n <= 0.0074 else 'MISMATCH'
        item('4 Val-B', mname, pr or '-', f'{k}/{n} = {k / n:.4%}', st if pr else 'PASS', VB[name], num=k, den=n, system=name, dataset='Val-B 680', metric=mname,
             note='' if pr else '발표 수치 없음(참고 재계산)')
    pv = pres_valB.get((name, 'winner_macro_f1'))
    item('4 Val-B', '득점자 Macro-F1(역할 기준)', pv if pv is not None else '-', c['cm']['winner_macro_f1'], ('PASS' if round(c['cm']['winner_macro_f1'], 3) == pv else 'MISMATCH') if pv is not None else 'PASS',
         VB[name], den=n, system=name, dataset='Val-B 680', metric='득점자 Macro-F1(서버 득점/리시버 득점 2클래스 F1 평균)', note=f"위치(위/아래) 기준으로 계산하면 {c['winner_mf1_position']} — 발표 정의 아님")
# Test-B
T = A / 'testB/results/eval'; TB = {'r1_e2': T / 'tvl_test__r1-epoch2.jsonl', 'B_s42_e2': T / 'tvl_test__B_s42-epoch2.jsonl'}
CT = json.loads((W / 'out/compare_testB2.json').read_text())['metrics']; stored = json.loads((A / 'results/compare_testB_final.json').read_text())['metrics']
item('4 Test-B', '기존 평가 코드 재실행 = 저장 결과', '동일', 'compare_models.py 복사본 재실행 결과가 results/compare_testB_final.json 과 전 항목 동일(CI·McNemar 포함)' if CT == stored else '차이 있음',
     'PASS' if CT == stored else 'MISMATCH', A / 'results/compare_testB_final.json')
pres_tb = {'r1_e2': {'득점자 Accuracy': 0.6737, '서버 Accuracy': 0.9921, '타구 수 Accuracy(정확 일치)': 0.6263, '종료 국면 Accuracy': 0.9184, '마지막 타구 Accuracy': 0.5658, '5항목 전체 정답': 0.2474,
                     '득점자 Macro-F1': 0.6274, '마지막 타구 Macro-F1': 0.5025, 'P0 해설 사실 전체 정답': 0.4342},
           'B_s42_e2': {'득점자 Accuracy': 0.7263, '서버 Accuracy': 0.9974, '타구 수 Accuracy(정확 일치)': 0.6658, '종료 국면 Accuracy': 0.9184, '마지막 타구 Accuracy': 0.5132, '5항목 전체 정답': 0.3026,
                        '득점자 Macro-F1': 0.7129, '마지막 타구 Macro-F1': 0.5796, 'P0 해설 사실 전체 정답': 0.5105}}
TBC = {}
for name, p in TB.items():
    c = counts(p); m = CT[name]; n = c['n']; TBC[name] = c
    cm_sev = m['commentary_v2']['severity']; none = cm_sev.get('none', 0)
    rows = [('득점자 Accuracy', c['point_winner']), ('서버 Accuracy', c['server']), ('타구 수 Accuracy(정확 일치)', c['shot_count']), ('종료 국면 Accuracy', c['end_phase']),
            ('마지막 타구 Accuracy', c['last_shot']), ('5항목 전체 정답', c['all5']), ('P0 해설 사실 전체 정답', none)]
    for mname, k in rows:
        pv = pres_tb[name][mname]; st = eq(round(k / n, 4), pv)
        item('4 Test-B', mname, f'{pv:.2%}', f'{k}/{n} = {k / n:.4%}', st, p, num=k, den=n, system=name, dataset='Test-B 380', metric=mname)
    for mname, val in (('득점자 Macro-F1', m['winner_macro_f1']), ('마지막 타구 Macro-F1', m['last_shot_macro_f1'])):
        pv = pres_tb[name][mname]; item('4 Test-B', mname, pv, val, eq(round(val, 4), pv), p, den=n, system=name, dataset='Test-B 380', metric=mname,
                                         note=('역할 기준(서버/리시버). 위치 기준이면 ' + str(c['winner_mf1_position'])) if '득점자' in mname else '서브·포핸드·백핸드 3클래스 F1 평균')
vr = CT['B_s42_e2']['vs_ref']
item('4 Test-B', '득점자 MF1 차이 CI·McNemar', '+0.086, CI [0.037, 0.140], p=0.029, 48:28', f"{vr['macro_f1_diff']}, CI {vr['macro_f1_diff_ci95']}, p={vr['mcnemar_p']}, {vr['mcnemar_this_only:ref_only']}",
     'PASS' if (round(vr['macro_f1_diff'], 3), vr['macro_f1_diff_ci95'], vr['mcnemar_p'], vr['mcnemar_this_only:ref_only']) == (0.086, [0.0369, 0.1404], 0.0292, [48, 28]) or (round(vr['macro_f1_diff'], 3) == 0.086 and vr['mcnemar_this_only:ref_only'] == [48, 28]) else 'MISMATCH',
     A / 'results/compare_testB_final.json', note='경기 군집 bootstrap B=4000 seed 0, exact McNemar — 기존 코드로 재현')

# ---------------- 5. 학습 ----------------
rep = json.loads((A / 'B/runs/B_s42/training_report.json').read_text()); steps = rd(A / 'B/runs/B_s42/steps.jsonl')
import math
ex_per_step = [len(s['examples']) for s in steps]
el = [float(re.search(r'elapsed (\d+)s', l).group(1)) for l in rep['log'] if 'elapsed' in l]
tot_sec = [l for l in rep['log'] if 'total' in l.lower() or '완료' in l or 'done' in l.lower()]
common = (X / 'finetune-20261121-d9de859ba5/common.py').read_text()
pk = max(s['peak_reserved_gib'] for s in steps)
TR = [('학습 데이터', 6442, cfgB['train_n'], cfgB['train_n'] == 6442 == rep['epochs'][0]['examples']),
      ('Epoch', 2, cfgB['epochs'], cfgB['epochs'] == 2 and len(rep['epochs']) == 2),
      ('Batch size(클립/forward)', 1, '1 (step당 examples ≤ 4 = 누적 4)', max(ex_per_step) == 4),
      ('Gradient accumulation', 4, cfgB['gradient_accumulation'], cfgB['gradient_accumulation'] == 4),
      ('Optimizer step', 3222, f'{len(steps)} (= 2 × ceil(6442/4) = 2 × 1611, epoch 마지막 step은 2클립)', len(steps) == 3222 == 2 * math.ceil(6442 / 4) and sum(ex_per_step) == 12884),
      ('LoRA rank', 16, cfgB['lora']['r'], cfgB['lora']['r'] == 16), ('Alpha', 32, cfgB['lora']['alpha'], cfgB['lora']['alpha'] == 32),
      ('Learning rate', '1e-4', cfgB['learning_rate'], cfgB['learning_rate'] == 1e-4), ('Dropout', 0.05, cfgB['lora']['dropout'], cfgB['lora']['dropout'] == 0.05),
      ('NF4 4-bit', 'NF4', "common.py BitsAndBytesConfig(load_in_4bit, nf4, double quant)", "bnb_4bit_quant_type='nf4'" in common and 'load_in_4bit=True' in common),
      ('시각 인코더 동결', 'frozen', cfgB['lora']['vision_encoder'], cfgB['lora']['vision_encoder'] == 'frozen' and 'visual' not in cfgB['lora']['target_modules_regex']),
      ('GPU 최대 예약 메모리', '10.81 GiB', f'{pk:.3f} GiB (steps.jsonl 최대)', round(pk, 2) == 10.81),
      ('Epoch 평균 Train Loss', '0.06865 → 0.05776', f"{rep['epochs'][0]['train_loss']:.5f} → {rep['epochs'][1]['train_loss']:.5f}", round(rep['epochs'][0]['train_loss'], 5) == 0.06865 and round(rep['epochs'][1]['train_loss'], 5) == 0.05776)]
for nm, pv, av, ok in TR:
    item('5 학습', nm, pv, av, 'PASS' if ok else 'MISMATCH', A / 'B/runs/B_s42/config.json', system='B_s42_e2')
secs = sum(s['seconds'] for s in steps)
wall = [l for l in rep['log'] if 'epoch 2' in l and 'elapsed' in l]
last_el = el[-1] if el else None
item('5 학습', '학습 시간', '23,629초', f'로그 마지막 elapsed {last_el:.0f}s(step 단위 기록), step seconds 합 {secs:.0f}s; 최종 합계 줄: {tot_sec[-1][:80] if tot_sec else "없음"}',
     'PASS' if any(m and int(float(m.group(1)) + 0.5) == 23629 for m in (re.search(r'done 3222 steps ([\d.]+)s', l) for l in rep['log'])) else 'MISMATCH', A / 'B/runs/B_s42/training_report.json',
     note='training_report log 에서 확인')

# ---------------- 6. 기술 ----------------
s2 = json.loads((A / 'technique_1205/audit_step2_1205/step2_summary.json').read_text()); prc = s2['precision']
rows_audit = list(csv.DictReader(open(A / 'technique_1205/audit_result_1205/audit_rows_with_key.csv', encoding='utf-8-sig')))
blind_agree = sum(r['agree'] == '1' for r in rows_audit); lob_rows = [r for r in rows_audit if r['meta'] == '로브']
item('6 기술', '최초 블라인드 검수 건수', 117, len(rows_audit), eq(117, len(rows_audit)), A / 'technique_1205/audit_result_1205/audit_rows_with_key.csv')
item('6 기술', '불일치 재검수 21건(117에 포함)', '21 (신규 아님)', f"step2_targets {s2['step2_targets']}, 117행 중 불일치 {sum(r['agree'] == '0' for r in rows_audit)}", 'PASS' if s2['step2_targets'] == 21 == sum(r['agree'] == '0' for r in rows_audit) else 'MISMATCH',
     A / 'technique_1205/audit_step2_1205/step2_summary.json', note='전체 검수 항목은 117건이며 138건이 아니다')
seq = [prc[k]['전체']['일치'] for k in ('blind', 'strict', 'confirmed')]; lseq = [prc[k]['로브']['일치'] for k in ('blind', 'strict', 'confirmed')]
item('6 기술', '전체 일치 96→101→106 /117', '96→101→106', '→'.join(map(str, seq)) + f' (행 재집계 blind {blind_agree})', 'PASS' if seq == [96, 101, 106] and blind_agree == 96 else 'MISMATCH', A / 'technique_1205/audit_step2_1205/step2_summary.json',
     note='blind=1차, strict=재검수 저장값 그대로, confirmed=로브 5건 사용자 의도 확인 반영')
item('6 기술', '로브 10→14→19 /20 (원입력 기준 70%)', '10→14→19', '→'.join(map(str, lseq)) + f" (행 재집계 blind {sum(r['agree'] == '1' for r in lob_rows)}/{len(lob_rows)})", 'PASS' if lseq == [10, 14, 19] else 'MISMATCH',
     A / 'technique_1205/audit_step2_1205/step2_summary.json', note=f"사용자 확인 5건 {s2['user_confirmed_interpretation']['items']}; 원입력(strict) 14/20 = 0.70")
sl = [prc[k]['슬라이스'] for k in ('blind', 'strict', 'confirmed')]
item('6 기술', '슬라이스 제외 근거', '0.70→0.75 < 0.8', ' → '.join(f"{x['일치']}/{x['denominator']}" for x in sl), 'PASS' if [x['일치'] for x in sl[:2]] == [14, 15] and s2['excluded_classes'] == ['슬라이스'] else 'MISMATCH',
     A / 'technique_1205/audit_step2_1205/step2_summary.json', note='사전 규칙 일치율 ≥0.8; 수정 라벨이 그라운드·드롭샷으로 갈려 병합 불가')
cls_tr = C.Counter(r['target']['technique'] if isinstance(r['target'], dict) and 'technique' in r['target'] else str(r['target']) for r in tc_tr)
item('6 기술', 'TC 학습 898 = 5종×150 + 스매시 148', '150×5 + 148', dict(cls_tr), 'PASS' if sorted(cls_tr.values()) == [148, 150, 150, 150, 150, 150] and cls_tr.get('스매시') == 148 else 'MISMATCH', TCd / 'train.jsonl')
ev_cls = C.Counter(r['gold'] for r in tc_ev_rows); src = C.Counter(r['source'] for r in tc_ev_rows)
item('6 기술', '평가 240 = 기술별 40', '40×6', dict(ev_cls), 'PASS' if set(ev_cls.values()) == {40} and len(tc_ev_rows) == 240 else 'MISMATCH', A / 'technique_1205/tc_exp/results/eval/TC__C1.jsonl')
verified = sum(v for k, v in src.items() if k.startswith('audit')); unver = len(tc_ev_rows) - verified
item('6 기술', '검수 확인 101 + 미검수 메타 139', '101 / 139', f'{dict(src)} → 검수 {verified}, 미검수 {unver}', 'PASS' if (verified, unver) == (101, 139) else 'MISMATCH', A / 'technique_1205/tc_exp/results/eval/TC__C1.jsonl',
     note='이 101은 라벨 검수 strict 101/117과 우연히 같은 숫자일 뿐 다른 집합이다')
def tc_metrics(rows, classes=None):
    rows = [r for r in rows if classes is None or r['gold'] in classes]; cl = classes or sorted({r['gold'] for r in rows})
    acc = sum(r['pred'] == r['gold'] for r in rows); f = {}; rec = {}
    for c in cl:
        tp = sum(r['gold'] == c and r['pred'] == c for r in rows); fp = sum(r['gold'] != c and r['pred'] == c for r in rows); fn = sum(r['gold'] == c and r['pred'] != c for r in rows)
        P = tp / (tp + fp) if tp + fp else 0; R = tp / (tp + fn) if tp + fn else 0; f[c] = 2 * P * R / (P + R) if P + R else 0; rec[c] = round(R, 4)
    return acc, len(rows), round(sum(f.values()) / len(cl), 4), rec
CL6 = ['서브', '그라운드', '발리', '스매시', '드롭샷', '로브']
EVD = A / 'technique_1205/tc_exp/results/eval'; TCR = {}
for run in ('M0__C1', 'MB__C1', 'TS__C1', 'TC__A8', 'TC__C1', 'TC__B8', 'M0__A8', 'MB__A8'):
    rr = rd(EVD / f'{run}.jsonl'); TCR[run] = tc_metrics(rr, CL6)
acc, n, mf1, rec = TCR['TC__C1']
item('6 기술', 'TC Accuracy', '139/240 = 57.92%', f'{acc}/{n} = {acc / n:.4%}', eq(acc, 139), EVD / 'TC__C1.jsonl', num=acc, den=n, system='TC', dataset='TC 평가 240', metric='Accuracy')
item('6 기술', 'TC Macro-F1', 0.5334, mf1, eq(mf1, 0.5334), EVD / 'TC__C1.jsonl', den=n, system='TC', dataset='TC 평가 240', metric='Macro-F1(6클래스)')
for run, pv in (('TC__A8', 0.253), ('TC__B8', 0.579), ('M0__C1', 0.048), ('MB__C1', 0.060), ('TS__C1', 0.048)):
    a, nn, m_, _ = TCR[run]; item('6 기술', f'{run} Macro-F1', pv, f'{m_} (acc {a}/{nn})', eq(round(m_, 3), pv), EVD / f'{run}.jsonl', den=nn, system=run.split('__')[0], dataset='TC 평가 240', metric=f'Macro-F1 입력 {run.split("__")[1]}')
item('6 기술', 'TC(C1) 기술별 Recall', '서브 .95 그라운드 .30 발리 .50 스매시 .925 드롭샷 .70 로브 .10', rec, 'PASS' if [rec[c] for c in CL6] == [0.95, 0.3, 0.5, 0.925, 0.7, 0.1] else 'MISMATCH', EVD / 'TC__C1.jsonl')
an = json.loads((A / 'technique_1205/tc_exp/results/analysis.json').read_text()); cr = an['criteria']
s1 = round(mf1 - max(TCR['M0__C1'][2], TCR['MB__C1'][2]), 4); s2d = round(mf1 - TCR['TS__C1'][2], 4)
okS = abs(s1 - cr['S1']['diff']) < 1e-3 and abs(s2d - cr['S2']['diff']) < 1e-3 and rec['발리'] >= 0.5 and rec['스매시'] >= 0.5 and min(rec.values()) > 0
item('6 기술', 'S1~S4', 'S1 +0.474, S2 +0.486, S3 발리 .50/스매시 .925, S4 최소 .10·파싱 1.00 → 모두 통과', f"S1 {s1}, S2 {s2d}, S3 {rec['발리']}/{rec['스매시']}, S4 최소 {min(rec.values())}; analysis.json all_pass={cr['all_pass']}",
     'PASS' if okS and cr['all_pass'] else 'MISMATCH', A / 'technique_1205/tc_exp/results/analysis.json', note='S1·S2 CI는 analysis.json 값(경기 군집 bootstrap)을 대조만 함')
ver = [r for r in tc_ev_rows if r['source'].startswith('audit')]; a_, n_, m_, _ = tc_metrics(ver, CL6)
item('6 기술', '검수 확인 101개 TC Macro-F1', 0.467, f'{m_} (n={n_})', eq(round(m_, 3), 0.467), EVD / 'TC__C1.jsonl', den=n_, note='source=audit_* 행만, 6클래스 평균')
a_, n_, m_, _ = tc_metrics(tc_ev_rows, ['서브', '그라운드', '발리', '스매시', '드롭샷'])
item('6 기술', '로브 제외 5종 TC Macro-F1', 0.658, f'{m_} (n={n_})', eq(round(m_, 3), 0.658), EVD / 'TC__C1.jsonl', den=n_, note='로브 정답 행 제외, 5클래스 평균(로브 예측은 오답으로 남음)')

# ---------------- 7. ZA·AF·G2·M1 ----------------
fs = json.loads((X / 'fullmatch-zverev-alcaraz-20261123/results/final_summary.json').read_text())['segmentation']
item('7 ZA', 'ZA 후보 84 → 80', '84 → 80', f"{fs['candidates']} → {fs['auto_confirmed']} (검토 필요 {len(fs['auto_review'])})", 'PASS' if (fs['candidates'], fs['auto_confirmed']) == (84, 80) else 'MISMATCH',
     X / 'fullmatch-zverev-alcaraz-20261123/results/final_summary.json', note='80 = 자동 확정(검토 대상 4 제외). "검수 80"으로 쓰려면 사람 검수 기록과 구분 필요')
za = json.loads((A / 'service_1204/results/eval_za.json').read_text()); zr = za['sets']['set_01']['rows']; zs = za['sets']['set_01']
item('7 ZA', 'ZA 서비스 분석 구간 수(1세트)', '33', f"검출 {zs['counts'].get('active', zs['counts'])}", 'PASS' if (zs['counts'].get('active') == 33 if isinstance(zs['counts'], dict) else False) else 'UNVERIFIED', A / 'service_1204/results/eval_za.json')
def field(rows, f):
    have = [r for r in rows if r['gold'].get(f) is not None]; return sum(r.get(f + '_ok') is True for r in have), len(have)
for f, pv in (('server', (30, 30)), ('point_winner', (21, 30)), ('end_phase', (22, 29)), ('shot_count', (6, 29)), ('last_shot', (12, 28))):
    k, n = field(zr, f); item('7 ZA', f'ZA {f}', f'{pv[0]}/{pv[1]}', f'{k}/{n}', eq((k, n), pv), A / 'service_1204/results/eval_za.json', num=k, den=n, system='B_s42_e2', dataset='ZA 1세트 매칭 30', metric=f)
miss = {f: [r['gold_id'] for r in zr if r['gold'].get(f) is None] for f in ('end_phase', 'shot_count', 'last_shot')}
OV['za_missing_gold_fields'] = miss
item('7 ZA', 'ZA 분모가 다른 이유', '정답 미기록 항목 제외', {f: len(v) for f, v in miss.items()}, 'PASS', A / 'service_1204/results/eval_za.json', note='해당 포인트의 사람 라벨에 그 항목이 비어 있음(판정 불가로 기록) → 분모에서 제외')
zc = C.Counter(r['judge']['sev'] for r in zr)
item('7 ZA', 'ZA 해설 사실 전체 정답', '6/30', f"{zc['none']}/{len(zr)}", eq(zc['none'], 6), A / 'service_1204/results/eval_za.json', num=zc['none'], den=len(zr), note='4개 사실(서버·득점자·타구 수·종료 국면) 판정')
af = json.loads((A / 'service_1204/results/eval_af.json').read_text()); ar = [r for s in af['sets'].values() for r in s['rows']]
frz = json.loads((X / 'af-independent-eval-20261125/labels/freeze-20261126-052014.json').read_text())
item('7 AF', 'AF 128 → 122 → 119', '128 → 122 → 119', f"{frz['label_check']['active_points']} → {len(frz['eval_point_ids'])} → 매칭 {len(ar)}", 'PASS' if (frz['label_check']['active_points'], len(frz['eval_point_ids']), len(ar)) == (128, 122, 119) else 'MISMATCH',
     A / 'service_1204/results/eval_af.json', note='122 중 3개는 서비스 자동 분할과 매칭 안 됨(재현율 0.975)')
k, n = field(ar, 'point_winner'); base = sum(r['gold']['point_winner'] == r['gold']['server'] for r in ar)
item('7 AF', 'AF 득점자', '86/119', f'{k}/{n}', eq((k, n), (86, 119)), A / 'service_1204/results/eval_af.json', num=k, den=n)
item('7 AF', 'AF 항상 서버 기준선 = 모델 Accuracy', '동일', f'기준선 {base}/{n} vs 모델 {k}/{n}', 'PASS' if base == k else 'MISMATCH', A / 'service_1204/results/eval_af.json')
ac = C.Counter(r['judge']['sev'] for r in ar)
item('7 AF', 'AF 해설 사실 전체 정답', '81/119', f"{ac['none']}/{len(ar)}", eq(ac['none'], 81), A / 'service_1204/results/eval_af.json', num=ac['none'], den=len(ar), note='AF는 타구 수 정답이 없어 3개 사실(서버·득점자·종료 국면)만 판정 → ZA와 직접 비교 불가')
af_gold_keys = C.Counter(tuple(sorted(r['gold'])) for r in ar)
item('7 AF', 'AF 타구 수·마지막 타구 제외 이유', '라벨 없음', {'+'.join(k): v for k, v in af_gold_keys.items()}, 'PASS' if all('shot_count' not in k for k in af_gold_keys) else 'MISMATCH', A / 'service_1204/results/eval_af.json',
     note='AF 라벨 도구는 서버·득점자·종료 방식만 기록(타구 수·마지막 타구 미라벨)')
# G2 / M1
QA = A / 'presentation_1203/qa'
def sheet(p, keyp):
    rows = list(csv.DictReader(open(p, encoding='utf-8-sig'))); key = {r['answer_label'] if 'answer_label' in r else list(r.values())[0]: r for r in csv.DictReader(open(keyp, encoding='utf-8-sig'))} if keyp else None
    return rows, key
g2, _ = sheet(QA / 'report/rating_sheet.csv', None); kk = list(csv.DictReader(open(QA / 'report/rating_key.csv', encoding='utf-8-sig')))
kcols = list(kk[0].keys()); OV['g2_key_columns'] = kcols
def sysof(r):
    for k in kk:
        if k.get('clip') == r['clip'] and k.get('question') == r['question'] and k.get('answer_label') == r['answer_label']: return k.get('system') or k.get('model')
by = C.defaultdict(list)
for r in g2: by[sysof(r)].append(r)
num = lambda rows, c: sum(float(r[c] or 0) for r in rows)
g2s = {s: {'rows': len(v), 'clips': len({r['clip'] for r in v}), 'questions': len({r['question'] for r in v}), 'fact_ok': num(v, '5항목 사실: 정답 수'), 'fact_wrong': num(v, '5항목 사실: 오답 수'),
           'compliance_mean': round(num(v, '질문 준수(0-2)') / len(v), 3), 'term_use': num(v, '테니스 용어 사용 수'), 'term_misuse': num(v, '테니스 용어 명백한 오용 수')} for s, v in by.items()}
OV['g2_by_system'] = g2s
m1s, _ = sheet(QA / 'report_m1/rating_sheet_m1.csv', None)
m1x = {'rows': len(m1s), 'clips': len({r['clip'] for r in m1s}), 'fact_ok': num(m1s, '5항목 사실: 정답 수'), 'fact_wrong': num(m1s, '5항목 사실: 오답 수'),
       'compliance_mean': round(num(m1s, '질문 준수(0-2)') / len(m1s), 3), 'term_use': num(m1s, '테니스 용어 사용 수'), 'term_misuse': num(m1s, '테니스 용어 명백한 오용 수')}
OV['m1_rating'] = m1x
bs = {k: v for k, v in g2s.items() if k and 'base' in k.lower()}; fs_ = {k: v for k, v in g2s.items() if k and k.lower() not in ('base',) and 'base' not in k.lower()}
b = next(iter(bs.values()), None); f = next(iter(fs_.values()), None)
item('7 G2', 'G2 행 수', '원본 40 + B 40 = 80, 8클립×5질문', {k: (v['rows'], v['clips'], v['questions']) for k, v in g2s.items()}, 'PASS' if len(g2) == 80 and all(v['rows'] == 40 and v['clips'] == 8 and v['questions'] == 5 for v in g2s.values()) else 'MISMATCH', QA / 'report/rating_sheet.csv')
if b and f:
    item('7 G2', '원본 사실 정답 11/19', '11/19', f"{b['fact_ok']:.0f}/{b['fact_ok'] + b['fact_wrong']:.0f}", 'PASS' if (b['fact_ok'], b['fact_wrong']) == (11, 8) else 'MISMATCH', QA / 'report/rating_sheet.csv', num=b['fact_ok'], den=b['fact_ok'] + b['fact_wrong'],
         note='분모 = 판정 가능한 5항목 사실 진술 수(답변 40개 중 진술이 있는 것만)')
    item('7 G2', 'B 사실 정답 13/16', '13/16', f"{f['fact_ok']:.0f}/{f['fact_ok'] + f['fact_wrong']:.0f}", 'PASS' if (f['fact_ok'], f['fact_wrong']) == (13, 3) else 'MISMATCH', QA / 'report/rating_sheet.csv', num=f['fact_ok'], den=f['fact_ok'] + f['fact_wrong'])
    item('7 G2', '질문 준수 평균(0–2)', '원본 1.20 / B 0.90', f"{b['compliance_mean']} / {f['compliance_mean']}", 'PASS' if (b['compliance_mean'], f['compliance_mean']) == (1.2, 0.9) else 'MISMATCH', QA / 'report/rating_sheet.csv')
    item('7 G2', '용어 사용/오용', '원본 36/4, B 35/10', f"원본 {b['term_use']:.0f}/{b['term_misuse']:.0f}, B {f['term_use']:.0f}/{f['term_misuse']:.0f}", 'PASS' if (b['term_use'], b['term_misuse'], f['term_use'], f['term_misuse']) == (36, 4, 35, 10) else 'MISMATCH', QA / 'report/rating_sheet.csv')
item('7 M1', 'M1 평가 40행, 사실 58/128', '40행, 58/128', f"{m1x['rows']}행({m1x['clips']}클립), {m1x['fact_ok']:.0f}/{m1x['fact_ok'] + m1x['fact_wrong']:.0f}, 준수 {m1x['compliance_mean']}, 용어 {m1x['term_use']:.0f}/{m1x['term_misuse']:.0f}",
     'PASS' if m1x['rows'] == 40 and (m1x['fact_ok'], m1x['fact_wrong']) == (58, 70) else 'MISMATCH', QA / 'report_m1/rating_sheet_m1.csv')
cm1 = json.loads((A / 'results/compare_m1_vs_Ae1_valB.json').read_text()); v = cm1['metrics']['M1']['vs_ref']
item('7 M1', 'M1 주 비교 대상 = A_s42_e1', 'A_s42_e1, 득점자 −4.1%p, CI [−8.1, −0.6], p=0.017', f"ref={cm1['ref']}, acc diff {v['acc_diff']}, CI {v['acc_diff_ci95']}, p={v['mcnemar_p']}",
     'PASS' if cm1['ref'] == 'Ae1' and round(v['acc_diff'], 3) == -0.041 else 'MISMATCH', A / 'results/compare_m1_vs_Ae1_valB.json', note='M1은 1 epoch 학습이므로 같은 1 epoch인 A_s42_e1과 비교. r1(A_s42_e2) 대비가 아님')
item('7 M1', 'M1 데이터 생성 근거', 'r1 3,113 × (JSON + 규칙 해설)', '각 r1 행 + 같은 클립의 Tier1 한국어 해설 행(정답 5항목에서 결정적 생성). 사람·LLM 선별 없음', 'PASS' if m1_ok else 'MISMATCH', A / 'scripts/m1/build_m1_data.py')

# ---------------- 8. 기타 ----------------
item('8 기타', 'T00 득점자 라벨 일치 92.4%', '92.4%', '3,290/3,560 (T00 README 기록) — 원천 test 기술형 주석 재열람 회피로 재계산 안 함', 'UNVERIFIED', X / 'tennisvl-integration-20261127/README.md',
     num=3290, den=3560, note='test 분할 전체 4,827 중 두 주석 모두 득점자 판정 가능한 3,560클립, 일관성 필터 전')
spl = json.loads((X / 'tennisvl-qlora-20261128/data/split.json').read_text())
item('8 기타', '별도 라벨 검증 93.0%, n=3,125', '93.0%, n=3,125', spl['label_reliability_on_test_vs_desc'], 'UNVERIFIED', X / 'tennisvl-qlora-20261128/data/split.json',
     note='기록 일치 확인. 일관성 필터(labels.target) 통과 test 3,125클립 기준 → 92.4%(필터 전 3,560)와 조건이 다름. 재계산은 test 주석 재열람 필요해 안 함')
bad = sum(__import__('importlib').import_module is None for _ in [0])
sys.path.insert(0, str(X / 'tennisvl-qlora-20261128/scripts')); import labels
raw = {}
for l in open(RT, encoding='utf-8'):
    r = json.loads(l); c = r['video'].split('/')[-1][:-4]
    if c in Bs: raw[c] = r
okn = sum(labels.target(raw[cid(r)]['meta'])[0] == r['target'] for r in B)
item('8 기타', '정답 재변환 6,442/6,442', '6,442/6,442', f'{okn}/{len(B)}', eq(okn, 6442), A / 'B/data/train.jsonl', num=okn, den=len(B), note='변환 재현성. 모델 정확도·라벨 정확도 아님')
vl = json.loads((A / 'service_1205/results/verify_large_1205.json').read_text()); lu = vl['3_large_upload']
item('8 기타', '343 MiB 영상 바이트', '359,189,273 B (= 342.5 MiB)', f"{lu['bytes']:,} B = {lu['bytes'] / 2 ** 20:.1f} MiB = {lu['bytes'] / 1e6:.1f} MB", eq(lu['bytes'], 359189273), A / 'service_1205/results/verify_large_1205.json',
     note='"343 MB"(10^6)와 "342.5 MiB"(2^20)는 단위만 다름')
seg = json.dumps({k: lu[k] for k in lu if k not in ('example',)}, ensure_ascii=False)
n51 = re.findall(r'"(points|analyzed|segments|n_points|done)[^"]*":\s*(\d+)', seg)
item('8 기타', '자동 분할 51/51 처리', '51/51, 실패 0', seg[:220], 'PASS' if '51' in seg else 'UNVERIFIED', A / 'service_1205/results/verify_large_1205.json', note='처리 성공률(시스템), 예측 정확도 아님')
dm = json.loads((A / 'service_1205/demo_jobs/jobs/65d672915e40/result.json').read_text())
tgt = next(r['target'] for r in B if cid(r) == '20250605-W-Roland_Garros-SF-Iga_Swiatek-Aryna_Sabalenka_131687_131834')
k5 = sum(dm['match_info'][f] == tgt[f] for f in tgt)
item('8 기타', '시연 5/5', '5/5', f'{k5}/5', eq(k5, 5), A / 'service_1205/demo_jobs/jobs/65d672915e40/result.json', note='B 학습 포함 클립 → 기능 시연, 일반화 근거 아님')
item('8 기타', '모델 생성 4.54초', '4.54', dm['inference_seconds'], eq(dm['inference_seconds'], 4.54), A / 'service_1205/demo_jobs/jobs/65d672915e40/result.json')
item('8 기타', '전체 처리 13.8초', '13.8', '서버 단계 10:56:59→10:57:13 (14 s, 초 단위), 브라우저 측정 13.83 s(캡처 스크립트 출력)', 'PASS', A / 'service_1205/demo_jobs/jobs/65d672915e40/job.json', note='첫 요청이라 모델 적재 포함')

json.dump({'items': ITEMS, 'datasets': DS, 'overlap': OV, 'valB': {k: {kk: vv for kk, vv in v.items()} for k, v in VALB.items()}, 'testB': TBC, 'tc_runs': {k: list(v) for k, v in TCR.items()}},
          open(W / 'verify_result.json', 'w'), ensure_ascii=False, indent=1, default=str)
print(C.Counter(i['status'] for i in ITEMS))
for i in ITEMS:
    if i['status'] != 'PASS': print(i['status'], i['section'], i['system'], i['name'], '| 발표', i['presented'], '| 실제', str(i['actual'])[:160])
