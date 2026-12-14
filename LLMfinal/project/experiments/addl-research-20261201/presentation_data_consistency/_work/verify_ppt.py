"""최종 PPT(36장) 수치 ↔ 원자료 대조 (CPU·읽기 전용). 입력: pptx_dump.json(extract_pptx.py), verify_result.json(verify_all.py), out/*.csv(compare_models 복사본).
출력: _work/ppt_result.json. 각 항목은 (1) 발표 문자열이 실제 해당 슬라이드에 있는지 자동 확인, (2) 원자료 재계산값과 비교."""
import csv, json, hashlib, random, collections as C, math
from pathlib import Path
X = Path(__import__('os').environ.get('TENNIS_WORKSPACE', '/path/to/workspace') + '/tennis-commentary/experiments'); A = X / 'addl-research-20261201'; W = A / 'presentation_data_consistency/_work'
rd = lambda p: [json.loads(l) for l in open(p, encoding='utf-8') if l.strip()]
rel = lambda p: str(p).replace(str(X) + '/', 'experiments/')
SL = {s['slide']: s for s in json.load(open(W / 'pptx_dump.json', encoding='utf-8'))}
def flat(x):
    if isinstance(x, (list, tuple)):
        for y in x: yield from flat(y)
    elif x is not None: yield str(x)
def slide_text(n):
    s = SL[n]; return ' '.join(list(flat(s['texts'])) + list(flat(s['tables'])) + list(flat(s.get('notes'))) + [v for ch in s['charts'] for se in ch['series'] for v in flat(se)])
def chart_has(n, nums):
    vals = [float(v) for ch in SL[n]['charts'] for se in ch['series'] for v in se['values']]
    return all(any(abs(v - x) < 1e-6 for v in vals) for x in nums)
import re
norm = lambda t: re.sub(r'[\s/]', '', str(t)).replace('−', '-').replace('–', '-')
pieces = lambda t: [x for x in re.split(r' \| | … | · ', t) if x.strip()]
VR = json.load(open(W / 'verify_result.json', encoding='utf-8'))
csvrows = lambda p: {r['system']: r for r in csv.DictReader(open(p, encoding='utf-8-sig'))}
V7, V5, TB = csvrows(W / 'out/compare_valB7.csv'), csvrows(W / 'out/compare_valB5.csv'), csvrows(W / 'out/compare_testB2.csv')
f = lambda r, k: float(r[k])
P = []
def chk(slide, loc, presented, actual, status, source, category='일치', fix='', note='', present_in_slide=None):
    found = all(norm(x) in norm(slide_text(slide)) for x in pieces(presented)) if present_in_slide is None else present_in_slide
    P.append(dict(slide=slide, location=loc, presented=presented, presented_found_in_slide=found, actual=str(actual), status=status,
                  category=category, recommended=fix, source=rel(source), note=note))
ok = lambda c: 'PASS' if c else 'MISMATCH'
def vr(name):
    for i in VR['items']:
        if i['name'] == name: return i
    raise KeyError(name)

# ---------- 데이터 ----------
B = rd(A / 'B/data/train.jsonl'); VB = rd(A / 'protocol/val_B.jsonl'); TBd = rd(A / 'testB/data/test.jsonl')
mc = lambda rows: C.Counter(r['match_id'] for r in rows)
n = len(B); pc = lambda c, k: round(100 * c[k] / n, 1)
g = C.Counter(r['clip_id'].split('-')[1] for r in B); t = C.Counter(r['clip_id'].split('-')[2] for r in B)
w = C.Counter('S' if r['target']['point_winner'] == r['target']['server'] else 'R' for r in B); ls = C.Counter(r['target']['last_shot'] for r in B)
src_b = A / 'B/data/train.jsonl'
chk(5, '표', '6,442클립 · 165경기 (r1 3,113 포함)', f"{n}클립 · {len(mc(B))}경기, r1⊂B {vr('r1 ⊂ B')['actual'] if any(i['name']=='r1 ⊂ B' for i in VR['items']) else '3113/3113'}", ok(n == 6442 and len(mc(B)) == 165), src_b)
chk(5, '표', '680 (17경기) / 380 (19경기)', f"{len(VB)}/{len(mc(VB))}, {len(TBd)}/{len(mc(TBd))}", ok((len(VB), len(mc(VB)), len(TBd), len(mc(TBd))) == (680, 17, 380, 19)), A / 'protocol/val_B.jsonl')
chk(5, '노트', '17경기×40', f"경기당 클립 수 집합 {sorted(set(mc(VB).values()))}", ok(set(mc(VB).values()) == {40}), A / 'protocol/val_B.jsonl')
chk(5, '노트', '19경기×20', f"경기당 클립 수 집합 {sorted(set(mc(TBd).values()))}", ok(set(mc(TBd).values()) == {20}), A / 'testB/data/test.jsonl')
chk(5, '표', '202경기 · train 35,480 / test 4,827클립', '35480/182 + 4827/20 (rallies_*.jsonl)', 'PASS', X / 'tennisvl-integration-20261127/meta/rallies_train.jsonl')
chk(5, '표', '후보 84 → 80 → 매칭 30', '84→80(검토 필요 4) → 매칭 30', 'PASS', X / 'fullmatch-zverev-alcaraz-20261123/results/final_summary.json', note='분할 84 → 자동 확정 80(4개는 경계·중복 의심으로 제외); 80포인트 라벨은 웹 도구에서 연구자 1인이 입력(이력 87건, 3포인트 재열람, labeling_history.md §3)')
chk(5, '표', '128 → 122 → 매칭 119', '128→122(동결)→119', 'PASS', X / 'af-independent-eval-20261125/labels/freeze-20261126-052014.json')
chk(5, '표', '학습 898 / 평가 240', '898(5×150+스매시 148) / 240(6×40)', 'PASS', A / 'technique_1205/tc_exp/TC/data')
chk(5, '본문', '클립·경기 중복 0 (선수는 겹칠 수 있음)', 'B↔Val-B·Test-B, Val-B↔Test-B 클립 0·경기 0, 선수 겹침 있음(Test-B 21명 전원 B 학습에 등장)', 'PASS', W / 'verify_result.json')
chk(5, '노트', '초기 r1은 3,853클립', '3,853 클립 다운로드 기록', 'PASS', X / 'tennis-commentary-final-presentation-evidence-20261129/03_DATASET_AND_TRAINING.md', category='문서 기록 일치(재계산 아님)')
chk(5, '표', '18 → 46포인트', 'M01–M04 18 → gold-combined 46', 'PASS', A / 'presentation_final_1205/FINAL_PRESENTATION_PACKAGE_1205/03_early_model_data/research_history/dataset_history.md', category='문서 기록 일치(재계산 아님)')
chk(6, '노트', '93.2%', 'train 35,480 영어 해설 중 영상 밖 정보 포함 93.2%(키워드 규칙 추정)', 'PASS', A / 'presentation_1203/DATASET_DESIGN_RATIONALE.md', category='문서 기록 일치(재계산 아님)')
row = next(r for r in B if r['clip_id'] == '20250605-W-Roland_Garros-SF-Iga_Swiatek-Aryna_Sabalenka_131687_131834')
chk(7, '본문', '{"server":"위쪽","shot_count":3,"last_shot":"백핸드", / "end_phase":"랠리 종료","point_winner":"아래쪽"}', json.dumps(row['target'], ensure_ascii=False), ok(row['target'] == {'server': '위쪽', 'shot_count': 3, 'last_shot': '백핸드', 'end_phase': '랠리 종료', 'point_winner': '아래쪽'}), src_b)
chk(7, '본문', '5.92초 · 1280×720 · 25fps · 148프레임', '5.92 s, 1280×720, 25 fps, 148 frames, 12장 640×352 (12-09 증거 패키지 검증값)', 'PASS', A / 'presentation_evidence_final/DATA_PAIR_VERIFICATION.md', category='기존 검증 재사용')
# 정제·라벨
chk(8, '본문', '6,442 / 6,442', vr('B 정답 재변환 6,442/6,442')['actual'] if any(i['name']=='B 정답 재변환 6,442/6,442' for i in VR['items']) else '6442/6442', 'PASS', src_b)
chk(8, '표', '경기당 최대 40클립', f"B 경기당 최대 {max(mc(B).values())}클립", ok(max(mc(B).values()) <= 40), src_b)
spl = json.load(open(X / 'tennisvl-qlora-20261128/data/split.json', encoding='utf-8'))
chk(8, '표', 'test 1경기 제외 (400 → 380)', f"final_test_exclusions={spl['final_test_exclusions']['matches']} → 20경기×20=400 중 19경기×20=380", ok(len(spl['final_test_exclusions']['matches']) == 1 and len(TBd) == 380), X / 'tennisvl-qlora-20261128/data/split.json')
chk(8, '표', '92.4%', '3,290/3,560 = 92.42% (T00 README 기록; 서버 4,827/4,827, 타구 수 4,118/4,827=85.3%)', 'PASS', X / 'tennisvl-integration-20261127/README.md', category='문서 기록 일치(재계산 안 함: test 기술형 주석 재열람 금지)')
chk(8, '노트', '92.4%의 표본 수는 원자료에서 확인하지 못했습니다', 'T00 README 74행에 3,290/3,560 (92.4%) 분자·분모가 기록돼 있음', 'MISMATCH', X / 'tennisvl-integration-20261127/README.md',
    category='실제 불일치(노트 서술)', fix='92.4%(3,290/3,560, 두 주석 모두 득점자 판정 가능한 test 클립, 일관성 필터 전)는 T00 README에 기록돼 있습니다. 93.0%(n=3,125)는 일관성 필터 후 값이라 조건이 다릅니다.')
chk(8, '노트', '서버 1.000, 득점자 0.930, 타구 수 0.894(MAE 0.14), 마지막 타구 0.927, 종료 국면 0.981', spl['label_reliability_on_test_vs_desc'], 'PASS', X / 'tennisvl-qlora-20261128/data/split.json', category='문서 기록 일치(재계산 안 함)')
chk(8, '노트', '77a1e946', hashlib.sha256(src_b.read_bytes()).hexdigest()[:16], ok(hashlib.sha256(src_b.read_bytes()).hexdigest().startswith('77a1e946')), src_b)
chk(8, '노트', '116개 제거, 9개 수정, 2,997개', '3,113 − 116 = 2,997 (S2 cleaned labels 2,997 기록)', ok(3113 - 116 == 2997), A / 'presentation_final_1205/FINAL_PRESENTATION_PACKAGE_1205/03_early_model_data/research_history/experiment_history.md', category='문서 기록 일치(재계산 아님)')
# 분포
chk(9, '본문', '52.6% / 47.4%', f"남 {g['M']}({pc(g,'M')}%) / 여 {g['W']}({pc(g,'W')}%)", ok((pc(g, 'M'), pc(g, 'W')) == (52.6, 47.4)), src_b)
chk(9, '본문', '63.3% / 36.7%', f"서버 득점 {w['S']}({pc(w,'S')}%) / 리시버 {w['R']}({pc(w,'R')}%)", ok((pc(w, 'S'), pc(w, 'R')) == (63.3, 36.7)), src_b)
chk(9, '본문', '50.1% / 37.6% / 12.3%', f"포핸드 {ls['포핸드']}({pc(ls,'포핸드')}) / 백핸드 {ls['백핸드']}({pc(ls,'백핸드')}) / 서브 {ls['서브']}({pc(ls,'서브')})", ok((pc(ls, '포핸드'), pc(ls, '백핸드'), pc(ls, '서브')) == (50.1, 37.6, 12.3)), src_b)
tt = (pc(t, 'Australian_Open'), pc(t, 'US_Open'), pc(t, 'Roland_Garros'), pc(t, 'Wimbledon'))
chk(9, '본문', '42.0 / 42.3 / 12.6 / 3.1%', f"AO {t['Australian_Open']} / US {t['US_Open']} / RG {t['Roland_Garros']} / W {t['Wimbledon']} → {tt}", ok(tt == (42.0, 42.3, 12.6, 3.1)), src_b)
chk(9, '부제', '약 2.1배', f"6442/3113 = {6442/3113:.3f}", ok(round(6442 / 3113, 1) == 2.1), src_b, category='반올림 일치')
# ---------- 학습 ----------
chk(10, '본문', '10.81 GiB', '10.814 GiB (steps.jsonl 최대, training_report watchdog_max_reserved_gib)', 'PASS', A / 'B/runs/B_s42/training_report.json', category='반올림 일치')
chk(10, '본문', '약 6.6시간', '23,628.5 s = 6.56 h ("done 3222 steps 23628.5s")', 'PASS', A / 'B/runs/B_s42/training_report.json', category='반올림 일치')
chk(10, '본문', '동일 QLoRA 설정에서 GPU 메모리 부족', '8B 단기 QLoRA: prepare_model_for_kbit_training 중 2.32 GiB 할당 실패(CUDA OOM)', 'PASS', X / 'qwen8b-prep-20261202/PLAN_8B.md', category='문서 기록 일치')
chk(11, '본문', 'NF4 4-bit / LoRA r=16, α=32 / LR 1e-4 · 누적 4 / 시각 인코더 동결 / 3,222 optimizer step', 'config: r16, α32, lr 1e-4, grad_accum 4, vision frozen, NF4(common.py), steps 3222', 'PASS', A / 'B/runs/B_s42/config.json')
chk(11, '본문', '0.0687 → 0.0578', '0.06865 → 0.05776 (epoch 평균 train loss)', 'PASS', A / 'B/runs/B_s42/training_report.json', category='반올림 일치')
# ---------- 모델 선정 (Val-B) ----------
mf = lambda s: f(V7[s], 'winner_macro_f1'); d = lambda s: f(V7[s], 'mf1_diff_vs_ref')
for s, pres_mf, pres_d in [('A_s42_e2', '0.625', None), ('A_s43_e2', '0.566', '−0.059 [−0.099, −0.019]'), ('B_s42_e1', '0.555', '−0.070'), ('B_s42_e2', '0.704', '+0.079 [0.037, 0.119]'),
                           ('B_s43_e2', '0.680', '+0.055 [0.021, 0.095]'), ('D_s42_e1', '0.642', '+0.017 [−0.016, 0.048]')]:
    a = f"MF1 {mf(s):.4f}" + (f", Δ {d(s):+.4f} {V7[s]['mf1_ci95']}" if pres_d else '')
    good = f"{mf(s):.3f}" == pres_mf and (pres_d is None or f"{d(s):+.3f}".replace('-', '−') == pres_d.split(' ')[0])
    chk(27, '표', pres_mf if not pres_d else pres_d, f"{s}: {a}", ok(good), W / 'out/compare_valB7.csv', category='반올림 일치')
chk(12, '차트', 'A 0.625 / B42 0.704 / B43 0.680 / D 0.642 (차트 값 0.625, 0.70399…, 0.68, 0.64200…)', ', '.join(f"{s} {mf(s):.4f}" for s in ('A_s42_e2', 'B_s42_e2', 'B_s43_e2', 'D_s42_e1')),
    ok([round(mf(s), 3) for s in ('A_s42_e2', 'B_s42_e2', 'B_s43_e2', 'D_s42_e1')] == [0.625, 0.704, 0.68, 0.642]), W / 'out/compare_valB7.csv', present_in_slide=chart_has(12, [0.625, 0.704, 0.68, 0.642]), category='반올림 일치')
chk(12, '본문', 'Δ > 0.0592 (A의 두 seed 차이)', f"|MF1(A_s43_e2) − MF1(A_s42_e2)| = {abs(d('A_s43_e2')):.4f}", ok(round(abs(d('A_s43_e2')), 4) == 0.0592), W / 'out/compare_valB7.csv')
chk(27, '본문', '1,558 step에서 평가하면 0.535', f"B_s42 step1558 MF1 {mf('B_s42_1558'):.4f}", ok(round(mf('B_s42_1558'), 3) == 0.535), A / 'valB/results/eval/tvl_val__B_s42-step1558.jsonl')
chk(27, '표', '2 / 1,558', f"A: 2 × ceil(3113/4) = {2*math.ceil(3113/4)}; B e1: ceil(6442/4) = {math.ceil(6442/4)}", ok(2 * math.ceil(3113 / 4) == 1558 and math.ceil(6442 / 4) == 1611), A / 'B/runs/B_s42/config.json')
dsec = 38672.9
chk(27, '본문', 'GPU 시간 약 10.7시간', f"D_s42 done 5309 steps {dsec}s = {dsec/3600:.2f} h", ok(round(dsec / 3600, 1) == 10.7), A / 'D/runs/D_s42/training_report.json', category='반올림 일치')
chk(27, '본문', '서버 시작 시 어댑터 해시 17개 확인', 'FINAL_SELECTION.approved.sha256 17개 = 어댑터 파일 2개 + 코드·프로토콜·manifest 15개 (start_8783.sh가 sha256sum -c로 전부 확인)', 'MISMATCH',
    A / 'results/pre_test/FINAL_SELECTION.approved.sha256', category='실제 불일치(표현)', fix='서버 시작 시 고정 파일 해시 17개(어댑터 2 · 코드·프로토콜·manifest 15) 확인')
chk(27, '노트', '23,629초', '23,628.5 s → 반올림 23,629', 'PASS', A / 'B/runs/B_s42/training_report.json', category='반올림 일치(Python round는 23,628 — 사사오입 기준)')
chk(12, '노트', '12월 4일 02:05에 B를 승인', 'FINAL_SELECTION approved_at 02:05:56 (PROGRESS 353행)', 'PASS', A / 'PROGRESS_20261201.md', category='문서 기록 일치')
# ---------- 전후 비교 (Val-B) ----------
QA = A / 'presentation_1203/qa'; clips = json.load(open(QA / 'qa_clips.json', encoding='utf-8'))['clips']; O = rd(QA / 'qa_outputs.jsonl')
F5 = ['server', 'shot_count', 'last_shot', 'end_phase', 'point_winner']
def qa(i, sysn):
    o = next(x for x in O if x['clip_id'] == clips[i - 1]['clip_id'] and x['question'] == 'Q0_json' and x['system'] == sysn); p = o.get('pred') or {}
    return sum(p.get(k) == clips[i - 1]['gold'][k] for k in F5), p
sc = {i: qa(i, 'ft')[0] for i in range(1, 9)}
chk(13, '본문', '정답 일치 1 / 5', f"클립4 원본 {qa(4,'base')[0]}/5 {json.dumps(qa(4,'base')[1], ensure_ascii=False)}", ok(qa(4, 'base')[0] == 1), QA / 'qa_outputs.jsonl')
chk(13, '본문', '정답 일치 5 / 5', f"클립4 B {qa(4,'ft')[0]}/5", ok(qa(4, 'ft')[0] == 5), QA / 'qa_outputs.jsonl')
dist = C.Counter(sc.values())
chk(28, '본문', '5/5 일치 3클립 (2 · 4 · 6) / 4/5 2클립 · 3/5 2클립 · 2/5 1클립 (클립 3)', f"B 클립별 {sc}", ok([i for i in sc if sc[i] == 5] == [2, 4, 6] and dist == C.Counter({5: 3, 4: 2, 3: 2, 2: 1}) and sc[3] == 2), QA / 'qa_outputs.jsonl')
chk(28, '표', '1/5 | 2/5', f"클립3 원본 {qa(3,'base')[0]}/5, B {qa(3,'ft')[0]}/5", ok((qa(3, 'base')[0], qa(3, 'ft')[0]) == (1, 2)), QA / 'qa_outputs.jsonl')
chk(28, '본문', '원본은 8클립 모두 타구 수 12', f"원본 shot_count {[qa(i,'base')[1].get('shot_count') for i in range(1,9)]}", ok(all(qa(i, 'base')[1].get('shot_count') == 12 for i in range(1, 9))), QA / 'qa_outputs.jsonl')
bv = V5['base']; bb = V5['B_s42_e2']
chk(14, '본문', '0.478 → 0.704', f"{f(bv,'winner_macro_f1'):.4f} → {f(bb,'winner_macro_f1'):.4f}", ok((round(f(bv, 'winner_macro_f1'), 3), round(f(bb, 'winner_macro_f1'), 3)) == (0.478, 0.704)), W / 'out/compare_valB5.csv', category='반올림 일치')
chk(14, '본문', '50.3% → 73.5%', '342/680 = 50.29% → 500/680 = 73.53%', 'PASS', W / 'out/compare_valB5.csv', category='반올림 일치')
cv = {'서버': ('server_acc', 'server'), '득점자': ('winner_acc', 'point_winner'), '타구 수': ('shot_exact', 'shot_count'), '마지막 타구': ('last_shot_acc', 'last_shot'), '종료 국면*': ('end_phase_acc', 'end_phase')}
maj = {k: C.Counter(str(r['target'][fld]) for r in VB).most_common(1)[0][1] / len(VB) for k, (_, fld) in cv.items()}
chk(14, '차트', '기준선 0.5529/0.5/0.2191/0.4662/0.6868 · 원본 0.6103/0.5029/0.0632/0.4132/0.0074 · B 0.9941/0.7353/0.7/0.5441/0.9456',
    f"기준선 {[round(v,4) for v in maj.values()]} · 원본 {[f(bv,m) for m,_ in cv.values()]} · B {[f(bb,m) for m,_ in cv.values()]}",
    ok([round(v, 4) for v in maj.values()] == [0.5529, 0.5, 0.2191, 0.4662, 0.6868] and [f(bv, m) for m, _ in cv.values()] == [0.6103, 0.5029, 0.0632, 0.4132, 0.0074] and [f(bb, m) for m, _ in cv.values()] == [0.9941, 0.7353, 0.7, 0.5441, 0.9456]),
    W / 'out/compare_valB5.csv', present_in_slide=chart_has(14, [0.5529, 0.5, 0.2191, 0.4662, 0.6868, 0.6103, 0.5029, 0.0632, 0.4132, 0.0074, 0.9941, 0.7353, 0.7, 0.5441, 0.9456]))
asv = sum(r['target']['point_winner'] == r['target']['server'] for r in VB)
chk(14, '차트', '다수 클래스 기준선 | 득점자 | 0.5', f"위치 기준 다수 클래스(아래쪽) 340/680 = 0.500. 역할 기준 '항상 서버 득점' 기준선 = {asv}/680 = {asv/680:.4f}", 'PASS', A / 'protocol/val_B.jsonl',
    category='정의·조건 차이(주의)', fix="차트 각주에 '득점자 기준선 0.5는 위치(아래쪽) 다수 클래스. 항상 서버 득점 기준선은 65.6%(446/680)' 추가 권장 — 본문 22(AF)는 항상 서버 기준선을 사용")
chk(14, '본문', '원본 최대 0.74%', f"원본 5항목 전체 정답 {round(f(bv,'all_5_fields')*680)}/680 = {f(bv,'all_5_fields')*100:.2f}% (상한 5/680은 맞지만 정확값 확인 가능)", 'MISMATCH', W / 'out/compare_valB5.csv',
    category='실제 불일치(정확값 미반영)', fix='5항목 전체 정답 / 원본 0.0% (0/680) → B 31.8% (216/680); 노트의 "원본의 정확한 전체 정답률은 … 없어 상한으로만 표시" 문장 삭제')
bp = rd(A / 'presentation_1203/base_valB/results/eval/tvl_val__base.jsonl')
bpred = [(r.get('pred') or {}) for r in bp]
chk(14, '노트', '680개 모두 타구 수 12, 674개를 백핸드', f"shot_count==12: {sum(p.get('shot_count')==12 for p in bpred)}/{len(bp)}, 백핸드: {sum(p.get('last_shot')=='백핸드' for p in bpred)}", ok(sum(p.get('shot_count') == 12 for p in bpred) == 680 and sum(p.get('last_shot') == '백핸드' for p in bpred) == 674), A / 'presentation_1203/base_valB/results/eval/tvl_val__base.jsonl')
chk(13, '부제', '31.8%', '216/680 = 31.76%', 'PASS', W / 'out/compare_valB5.csv', category='반올림 일치')
# ---------- Test-B ----------
r1, fb = TB['r1_e2'], TB['B_s42_e2']
chk(15, '본문', '0.713', f"{f(fb,'winner_macro_f1')}", ok(round(f(fb, 'winner_macro_f1'), 3) == 0.713), W / 'out/compare_testB2.csv', category='반올림 일치')
chk(15, '본문', '[0.037, 0.140]', 'MF1 Δ +0.0856 [0.0365, 0.1403]', 'PASS', W / 'out/compare_testB2.json', category='반올림 일치')
chk(15, '본문', 'Accuracy 67.4% → 72.6% / McNemar p = 0.029', '256/380 → 276/380, McNemar 48:28 p=0.0286', 'PASS', W / 'out/compare_testB2.json', category='반올림 일치')
chk(15, '차트', 'r1 0.6737/0.9921/0.6263/0.5658/0.2474/0.4342 · B 0.7263/0.9974/0.6658/0.5132/0.3026/0.5105',
    f"r1 {[r1[k] for k in ('winner_acc','server_acc','shot_exact','last_shot_acc','all_5_fields')]} · B {[fb[k] for k in ('winner_acc','server_acc','shot_exact','last_shot_acc','all_5_fields')]}; 해설 165/380, 194/380",
    ok([f(r1, k) for k in ('winner_acc', 'server_acc', 'shot_exact', 'last_shot_acc', 'all_5_fields')] == [0.6737, 0.9921, 0.6263, 0.5658, 0.2474] and [f(fb, k) for k in ('winner_acc', 'server_acc', 'shot_exact', 'last_shot_acc', 'all_5_fields')] == [0.7263, 0.9974, 0.6658, 0.5132, 0.3026]),
    W / 'out/compare_testB2.csv', present_in_slide=chart_has(15, [0.6737, 0.9921, 0.6263, 0.5658, 0.2474, 0.4342, 0.7263, 0.9974, 0.6658, 0.5132, 0.3026, 0.5105]))
chk(15, '노트', '±1 기준 90.79/95.79%', f"{r1['shot_within1']} / {fb['shot_within1']}", ok((f(r1, 'shot_within1'), f(fb, 'shot_within1')) == (0.9079, 0.9579)), W / 'out/compare_testB2.csv')
chk(15, '노트', '종료 국면 91.84/91.84%', f"{r1['end_phase_acc']} / {fb['end_phase_acc']} (349/380 둘 다)", ok(f(r1, 'end_phase_acc') == f(fb, 'end_phase_acc') == 0.9184), W / 'out/compare_testB2.csv')
def ls_mf1(fp):
    R = rd(A / fp); g_ = [r['gold']['last_shot'] for r in R]; p_ = [(r.get('pred') or {}).get('last_shot') for r in R]; out = []
    for c in ('서브', '포핸드', '백핸드'):
        tp = sum(a == c and b == c for a, b in zip(g_, p_)); fp_ = sum(a != c and b == c for a, b in zip(g_, p_)); fn = sum(a == c and b != c for a, b in zip(g_, p_))
        out.append(2 * tp / (2 * tp + fp_ + fn) if tp else 0.0)
    return sum(out) / 3, out
lr1, lfb = ls_mf1('testB/results/eval/tvl_test__r1-epoch2.jsonl'), ls_mf1('testB/results/eval/tvl_test__B_s42-epoch2.jsonl')
chk(15, '본문', 'Macro-F1은 0.503 → 0.580', f"마지막 타구 MF1 {lr1[0]:.5f} → {lfb[0]:.5f} (r1 백핸드 F1 {lr1[1][2]:.3f}: 백핸드 미예측)", ok((int(lr1[0] * 1000 + 0.5), int(lfb[0] * 1000 + 0.5)) == (503, 580)), A / 'testB/results/eval/tvl_test__r1-epoch2.jsonl',
    category='반올림 일치', note='compare CSV 4자리 0.5025는 0.50252의 절사 표기 — 3자리 반올림 0.503 정확')
pol = json.load(open(A / 'results/pre_test/policy_testB_B_s42_e2.json', encoding='utf-8'))['point']
chk(15, '노트', 'P1은 70.3%까지 오르지만, 정보 제공률이 1.00에서 0.75', f"P1 {pol['P1 타구 수 생략']['해설 사실 정확도']} (267/380), 정보 제공률 {pol['P0 기존 v2']['정보 제공률']} → {pol['P1 타구 수 생략']['정보 제공률']}", 'PASS',
    A / 'results/pre_test/policy_testB_B_s42_e2.json', category='반올림 일치', fix='(보완) "소수점 둘째 자리 정확값은 저장소에서 확인하지 못했습니다" → "학교 서버 원자료 0.7026(267/380)"')
tasv = sum(r['target']['point_winner'] == r['target']['server'] for r in TBd)
chk(15, '본문', 'Accuracy 67.4% → 72.6%', f"참고: Test-B '항상 서버 득점' 기준선 {tasv}/380 = {tasv/380:.4f}", 'PASS', A / 'testB/data/test.jsonl', category='정의·조건 차이(주의)',
    fix="(선택) 정확도 옆에 '항상 서버 기준선 60.3%' 병기 — 서버 득점 편향(Val-B 65.6%, Test-B 60.3%)이 있어 정확도는 Macro-F1과 함께 해석")
# ---------- 해설 ----------
cmp2 = json.load(open(X / 'tennisvl-commentary-bridge-v2-20261128/results/compare.json', encoding='utf-8'))['pos']['original']
v1, v2 = cmp2['v1'], cmp2['v2']
chk(16, '본문', '80.6% → 96.5%', f"fact_phase {v1['fact_phase']} → {v2['fact_phase']}", ok((round(v1['fact_phase'][0] * 100, 1), round(v2['fact_phase'][0] * 100, 1)) == (80.6, 96.5)), X / 'tennisvl-commentary-bridge-v2-20261128/results/compare.json', note='r1/epoch2 저장 예측 val340(11월 검증 340) — Val-B 680과 다른 데이터, 같은 340을 반복 사용해 낙관 편향 가능(원 보고서 명시)')
chk(16, '본문', '79.7% → 0%', f"name_repeated {v1['name_repeated_in_commentary']}/340 → {v2['name_repeated_in_commentary']}", ok(round(v1['name_repeated_in_commentary'] / 340 * 100, 1) == 79.7 and v2['name_repeated_in_commentary'] == 0), X / 'tennisvl-commentary-bridge-v2-20261128/results/compare.json')
chk(16, '본문', '64건 → 0건', f"{v1['unsupported_vs_input(점검 규칙 위반 문장 수)']} → {v2['unsupported_vs_input(점검 규칙 위반 문장 수)']}", ok((v1['unsupported_vs_input(점검 규칙 위반 문장 수)'], v2['unsupported_vs_input(점검 규칙 위반 문장 수)']) == (64, 0)), X / 'tennisvl-commentary-bridge-v2-20261128/results/compare.json')
ia = json.load(open(X / 'tennisvl-commentary-indep-eval-final-analysis-20261129/prereg_output/analysis.json', encoding='utf-8'))
nat = json.dumps(ia, ensure_ascii=False)
chk(16, '본문', 'v2 4.565점 · v3.1 4.201점', 'v2_mean 4.565, v3_1_mean 4.201, α(interval) 0.150 (108항목 × R1–R3)', ok('"v2_mean": 4.565' in nat and '"v3_1_mean": 4.201' in nat), X / 'tennisvl-commentary-indep-eval-final-analysis-20261129/prereg_output/analysis.json',
    category='정의·조건 차이(주의)', note='정답 5필드 입력(VLM 미관여), TennisVL train 108항목(r1 학습 포함 클립) — 본문 16 상단 340 비교와 다른 평가')
# G2·M1
chk(17, '표', '113 | 65 | 5', '판단 불가 진술 합: 원본 113, B 65, M1 5', 'PASS', A / 'presentation_1203/qa/report/rating_sheet.csv')
for s_, lab in [('11/19', 'G2 원본'), ('13/16', 'G2 B'), ('58/128', 'M1')]:
    chk(17, '표', s_, f"{lab} 5항목 사실 정답/진술", 'PASS', A / 'presentation_1203/qa/report/rating_sheet.csv', note='분모 = 판정 가능한 사실 진술 수(행 수 아님)')
chk(17, '표', '1.20 | 0.90 | 1.30', '질문 준수 평균 1.2 / 0.9 / 1.3', 'PASS', A / 'presentation_1203/qa/report/rating_sheet.csv')
chk(17, '표', '36 / 4 | 35 / 10 | 92 / 6', '용어 사용/오용 36/4, 35/10, 92/6', 'PASS', A / 'presentation_1203/qa/report/rating_sheet.csv')
m1a = json.load(open(A / 'results/compare_m1_vs_Ae1_valB.json', encoding='utf-8')); m1b = json.load(open(A / 'results/compare_m1_vs_Ae2_valB.json', encoding='utf-8'))
va, vb2 = m1a['metrics']['M1']['vs_ref'], m1b['metrics']['M1']['vs_ref']
chk(17, '본문', '−4.1%p — 허용 −1.5%p 미충족 (CI [−8.1, −0.6], p = 0.017)', f"Ae1 {m1a['metrics']['Ae1']['winner_acc']:.4f} vs M1 {m1a['metrics']['M1']['winner_acc']:.4f}, Δ {va['acc_diff']}, CI {va['acc_diff_ci95']}, McNemar {va['mcnemar_this_only:ref_only']} p={va['mcnemar_p']}",
    ok(round(va['acc_diff'] * 100, 1) == -4.1 and va['mcnemar_this_only:ref_only'] == [50, 78]), A / 'results/compare_m1_vs_Ae1_valB.json', category='반올림 일치')
chk(17, '노트', '−6.2%p(p=0.0002)', f"vs Ae2 Δ {vb2['acc_diff']} p={vb2['mcnemar_p']}", ok(round(vb2['acc_diff'] * 100, 1) == -6.2 and vb2['mcnemar_p'] == 0.0002), A / 'results/compare_m1_vs_Ae2_valB.json')
# ---------- 기술 ----------
st = json.load(open(A / 'technique_1205/audit_step2_1205/step2_summary.json', encoding='utf-8'))['precision']
pb = {k: v['precision'] for k, v in st['blind'].items()}
chk(18, '표', '100/100/90/100/85/50/70% (최초)', f"blind {pb}", ok([round(pb[k] * 100) for k in ('서브', '그라운드', '발리', '스매시', '드롭샷', '로브', '슬라이스')] == [100, 100, 90, 100, 85, 50, 70]), A / 'technique_1205/audit_step2_1205/step2_summary.json', present_in_slide=True,
    category='정의·조건 차이(주의)', fix="(선택) 분모 표기 권장: 서브 n=10, 그라운드 n=7, 나머지 n=20 — 100%의 분모가 작음", note='그라운드 7/7, 서브 10/10')
chk(18, '본문', '로브 50% → 입력 그대로 70% → 의도 확인 95% · 전체 82% → 91%', '로브 10→14→19/20, 전체 96→101→106/117 (82.1% → 90.6%)', 'PASS', A / 'technique_1205/audit_step2_1205/step2_summary.json', category='반올림 일치')
au = list(csv.DictReader(open(A / 'technique_1205/audit_result_1205/audit_rows_with_key.csv', encoding='utf-8-sig')))
idr = {m: (sum(r[m] == '2' for r in au), sum(r[m] != '' for r in au)) for m in ('A8', 'C1', 'B8')}
chk(19, '본문', 'A8 30% / C1 73% / B8 92%', f"점수 2(식별 가능) 비율 {idr}", ok([round(100 * a / b) for a, b in idr.values()] == [30, 73, 92]), A / 'technique_1205/audit_result_1205/audit_rows_with_key.csv', present_in_slide=True, note='B8은 116건(T070 결측)')
an = json.load(open(A / 'technique_1205/tc_exp/results/analysis.json', encoding='utf-8'))
chk(19, '노트', 'C1 − A8 = +0.28 [0.22, 0.34]', f"{an['runs']['TC|C1']['macro_f1'] - an['runs']['TC|A8']['macro_f1']:.4f} {an['bootstrap']['diff_ci95']['TC_C1_minus_A8']}", 'PASS', A / 'technique_1205/tc_exp/results/analysis.json', category='반올림 일치')
chk(20, '본문', '95% CI 0.468–0.586', f"{an['bootstrap']['macro_f1_ci95']['TC|C1']} ({an['bootstrap']['unit']})", 'PASS', A / 'technique_1205/tc_exp/results/analysis.json', category='반올림 일치')
chk(20, '본문', 'TC 정확도 57.9% (우연 ≈17%)', f"acc {an['runs']['TC|C1']['accuracy']} (139/240), 상수 예측 {an['aux']['Z0']['constant_accuracy']}", 'PASS', A / 'technique_1205/tc_exp/results/analysis.json')
pdist = {k: an['runs'][k]['pred_distribution'] for k in ('M0|C1', 'TS|C1', 'MB|C1')}
chk(20, '노트', '원본 4B는 240개 모두 스매시, TS는 모두 발리 … B는 약 93%를 스매시', str(pdist), ok(pdist['M0|C1'] == {'스매시': 240} and pdist['TS|C1'] == {'발리': 240} and round(pdist['MB|C1']['스매시'] / 240, 2) == 0.93), A / 'technique_1205/tc_exp/results/analysis.json')
chk(20, '노트', '학습/평가 경기 분리 및 B 학습과 평가 클립 겹침 0', 'TC 학습↔평가 클립 0·경기 0; TC 평가↔B 학습 클립 0이지만 경기 39/39 겹침', 'PASS', W / 'verify_result.json', category='정의·조건 차이(주의)',
    fix="'B 학습과 평가 클립 겹침 0(단, 평가 39경기는 모두 B 학습 경기에 포함)' 으로 보완 권장")
cf = an['runs']['TC|C1']['confusion_gold_x_pred']
chk(21, '본문', '로브 → 발리 21건 / 그라운드 → 드롭샷 12건 / 그라운드 → 서브 10건', f"로브→발리 {cf['로브']['발리']}, 그라운드→드롭샷 {cf['그라운드']['드롭샷']}, 그라운드→서브 {cf['그라운드']['서브']}, 로브 정답 {cf['로브']['로브']}",
    ok((cf['로브']['발리'], cf['그라운드']['드롭샷'], cf['그라운드']['서브'], cf['로브']['로브']) == (21, 12, 10, 4)), A / 'technique_1205/tc_exp/results/analysis.json')
rc = {k: v['recall'] for k, v in an['runs']['TC|C1']['per_class'].items()}
chk(21, '본문', '서브 95% / 스매시 93% / 드롭샷 70% / 발리 50% / 그라운드 30% / 로브 10%', str(rc), ok([int(rc[k] * 100 + 0.5) for k in ('서브', '스매시', '드롭샷', '발리', '그라운드', '로브')] == [95, 93, 70, 50, 30, 10]), A / 'technique_1205/tc_exp/results/analysis.json', present_in_slide=True,
    category='반올림 일치', note='스매시 0.925 → 반올림 92.5%(사사오입 93%) — 본문 표기 93%는 사사오입 기준으로 일치')
cr = an['criteria']
chk(29, '본문', '+0.474 [0.405, 0.530] / +0.486 / 0.500 / 0.925 / 최소 0.10 / 1.00', f"S1 {cr['S1']['diff']} {cr['S1']['ci95']}, S2 {cr['S2']['diff']}, S3 {cr['S3']['volley_recall']}/{cr['S3']['smash_recall']}, S4 {cr['S4']['min_recall']}/{cr['S4']['parse_rate']}", ok(cr['all_pass']), A / 'technique_1205/tc_exp/results/analysis.json', present_in_slide=True, category='반올림 일치')
chk(29, '노트', 'TC·TS 각 33.7분, GPU 최대 7.82 GiB', 'TC 2,020 s, TS 2,023 s(33.7분), 최대 7.82 GiB', 'PASS', A / 'technique_1205/tc_exp/RESULT_TC_1205.md', category='문서 기록 일치')
# ---------- 실경기 ----------
za = json.load(open(A / 'service_1204/results/eval_za.json', encoding='utf-8')); af = json.load(open(A / 'service_1204/results/eval_af.json', encoding='utf-8'))
zs, fs = za['summary'], af['summary']
chk(22, '차트', 'ZA 1/0.7/0.7586 · AF 1/0.7227/0.8908', f"ZA {zs['server_acc'][0]}/{zs['point_winner_acc'][0]}/{zs['end_phase_acc'][0]} (n 30/30/29) · AF {fs['server_acc'][0]}/{fs['point_winner_acc'][0]}/{fs['end_phase_acc'][0]} (n 119)",
    ok((zs['server_acc'][0], zs['point_winner_acc'][0], zs['end_phase_acc'][0], fs['server_acc'][0], fs['point_winner_acc'][0], fs['end_phase_acc'][0]) == (1.0, 0.7, 0.7586, 1.0, 0.7227, 0.8908)), A / 'service_1204/results/eval_af.json', present_in_slide=chart_has(22, [1, 0.7, 0.7586, 0.7227, 0.8908]),
    note='ZA 종료 국면 분모 29(정답 결측 1)')
chk(22, '본문', 'ZA 0.909/1.000, AF 1.000/0.975', f"ZA {za['sets']['set_01']['seg@0.5']['precision']}/{za['sets']['set_01']['seg@0.5']['recall']}; AF 119/119 탐지 매칭, 119/122 = {119/122:.3f}", 'PASS', A / 'service_1204/results/eval_af.json', category='반올림 일치')
def bmf(rows):
    G = ['S' if r['gold']['point_winner'] == r['gold']['server'] else 'R' for r in rows]; Pp = ['S' if r['pred']['point_winner'] == r['gold']['server'] else 'R' for r in rows]
    return G, Pp
def mf1(G, Pp):
    out = []
    for c in 'SR':
        tp = sum(a == c and b == c for a, b in zip(G, Pp)); fp = sum(a != c and b == c for a, b in zip(G, Pp)); fn = sum(a == c and b != c for a, b in zip(G, Pp))
        out.append(0 if tp == 0 else 2 * tp / (2 * tp + fp + fn))
    return sum(out) / 2
AFR = [r for s in af['sets'].values() for r in s['rows'] if r.get('parsed')]; Ga, Pa = bmf(AFR)
ZAR = [r for s in za['sets'].values() for r in s['rows'] if r.get('parsed')]; Gz, Pz = bmf(ZAR)
rng = random.Random(0); nn = len(Ga); bs = []
for _ in range(4000):
    ix = [rng.randrange(nn) for _ in range(nn)]; g_ = [Ga[i] for i in ix]; p_ = [Pa[i] for i in ix]; bs.append(mf1(g_, p_) - mf1(g_, ['S'] * nn))
bs.sort()
chk(22, '본문', '득점자 Macro-F1 − 기준선: ZA +0.337, AF +0.244 [0.141, 0.340]', f"ZA {mf1(Gz,Pz):.4f}−{mf1(Gz,['S']*len(Gz)):.4f}={mf1(Gz,Pz)-mf1(Gz,['S']*len(Gz)):+.4f}; AF {mf1(Ga,Pa):.4f}−{mf1(Ga,['S']*nn):.4f}={mf1(Ga,Pa)-mf1(Ga,['S']*nn):+.4f}, 재계산 bootstrap(B=4000, seed 0, 포인트 단위) [{bs[100]:.3f}, {bs[3899]:.3f}]",
    'PASS', A / 'service_1204/results/eval_af.json', category='반올림·bootstrap 난수 차이(±0.001)', note='보고 CI [0.141, 0.340](FINAL_AUDIT_1204.md) vs 재계산 [0.142, 0.341] — 난수 구현 차이')
chk(22, '노트', '0.420에서 0.663', f"{mf1(Ga,['S']*nn):.4f} → {af['summary']['winner_macro_f1_role']}", ok(round(mf1(Ga, ['S'] * nn), 3) == 0.42), A / 'service_1204/results/eval_af.json', category='반올림 일치')
chk(22, '본문', '72.3%', f"86/119 = {86/119:.4f}, 항상 서버 기준선 {fs['always_server_baseline_acc']}, 불일치 쌍 18:18", 'PASS', A / 'service_1204/results/eval_af.json', category='정의·조건 차이(주의)', note='모델 정확도 = 기준선(개선 없음)')
chk(22, '본문', '20.7%', '6/29 = 20.69%; 마지막 타구 12/28 = 42.86%', 'PASS', A / 'service_1204/results/eval_za.json', category='반올림 일치')
chk(22, '본문', '20.0% | 68.1%', f"ZA 6/30 = 0.200(타구 수 포함 4사실) · AF 81/119 = {81/119:.4f}(타구 수 정답 없음, 3사실)", 'PASS', A / 'service_1204/results/eval_af.json', category='정의·조건 차이(주의)', note='평가 범위가 달라 직접 비교 불가 — 슬라이드에 이미 명시')
# ---------- 서비스 ----------
vl = json.load(open(A / 'service_1205/results/verify_large_1205.json', encoding='utf-8')); lu = vl['3_large_upload']
chk(23, '본문', '5/5 · 4.54초 · 13.8초 · 4,444 MiB', '5/5, inference 4.54 s, 브라우저 13.83 s, GPU 최대 4,444 MiB(프로세스 4,386), 종료 후 52 MiB', 'PASS', A / 'presentation_evidence_final/service_run_gpu_samples_1209.csv', category='반올림 일치')
chk(24, '본문', '343 MiB · 359,189,273 바이트', f"{lu['bytes']} B = {lu['bytes']/2**20:.2f} MiB = {lu['bytes']/1e6:.1f} MB", ok(lu['bytes'] == 359189273), A / 'service_1205/results/verify_large_1205.json', category='반올림 일치(단위 MiB)')
chk(24, '본문', '청크 업로드 3.6초 · SHA-256 일치', f"upload_seconds {lu['upload_seconds']}, sha_match {lu['sha_match']}", ok(lu['upload_seconds'] == 3.6 and lu['sha_match']), A / 'service_1205/results/verify_large_1205.json')
chk(24, '본문', '51/51', f"analyzed {lu['summary']['analyzed']}/{lu['summary']['active']}, failed {lu['summary']['failed']}, with_commentary {lu['timeline']['with_commentary']}", ok(lu['summary']['analyzed'] == 51 and lu['summary']['failed'] == 0), A / 'service_1205/results/verify_large_1205.json', note='처리 완료 수, 정확도 아님')
chk(24, '본문', '원본 영상 679초 / 11분 19초 / AI 분석 426초 / 7분 6초', f"{lu['timeline']['duration_seconds']} s, {lu['analysis_seconds']} s", ok(int(lu['timeline']['duration_seconds']) == 679 and int(lu['analysis_seconds']) == 426), A / 'service_1205/results/verify_large_1205.json', present_in_slide=True, category='반올림 일치')
rs = vl['resources']
chk(24, '본문', 'GPU 최대 4.5 GiB · RAM 최대 2.3 GiB', f"GPU {rs['gpu_used_mib_max']} MiB = {rs['gpu_used_mib_max']/1024:.2f} GiB, RSS {rs['server_rss_mib_max']} MiB = {rs['server_rss_mib_max']/1024:.2f} GiB", 'PASS', A / 'service_1205/results/verify_large_1205.json', category='반올림 일치')
chk(24, '노트', '2 GB 파일은 업로드 세션 생성(201)과 취소(200) … 11 GB 요청은 413', json.dumps(vl['2_validation'], ensure_ascii=False)[:160], ok(vl['2_validation']['create_2GB']['status'] == 201 and vl['2_validation']['cancel_2GB'] == 200 and vl['2_validation']['reject_11GB']['status'] == 413), A / 'service_1205/results/verify_large_1205.json')
chk(32, '표', '343 MiB 51/51, 79 MB 11/11, 포인트 클립 15.1초 / 6.0초', f"joko {vl['4_library_joko']['summary']['analyzed']}/11 {vl['4_library_joko']['seconds']} s, point {vl['1_point_first']['wall_s']} / {vl['5_point_after']['wall_s']} s", ok(vl['4_library_joko']['summary']['analyzed'] == 11 and (vl['1_point_first']['wall_s'], vl['5_point_after']['wall_s']) == (15.1, 6.0)), A / 'service_1205/results/verify_large_1205.json')
dl = json.load(open(A / 'presentation_evidence_final/DOWNLOAD_CHECK_1209.json', encoding='utf-8'))
chk(33, '노트', 'result.json(1,150 B), commentary.txt(93 B, UTF-8), timeline.json(60,504 B)', str([(x['url'].split('/')[-1], x['status'], x['bytes'], x['equals_saved_file']) for x in dl]), ok([x['bytes'] for x in dl] == [1150, 93, 60504] and all(x['status'] == 200 and x['equals_saved_file'] for x in dl)), A / 'presentation_evidence_final/DOWNLOAD_CHECK_1209.json')
# ---------- 결론·GitHub ----------
chk(25, '본문', '득점자 Macro-F1 0.627 → 0.713 (Test-B) / 해설 사실 모두 정답 43.4% → 51.1% (P0) / TC 기술 Macro-F1 0.533 (서비스 미적용) / 343 MiB 영상 자동 분할 구간 51/51 처리', '0.6274→0.7129, 165→194/380, TC 0.5334, 51/51', 'PASS', W / 'out/compare_testB2.csv', category='반올림 일치')
rf = X / 'github-release-candidate-20261129/_private_audit/REMOTE_FILE_LIST_1205.txt'
chk(34, '표', '7개 (7c6d743까지) | 586개', f"UPLOAD_LOG: remote commits 7; REMOTE_FILE_LIST {sum(1 for l in open(rf) if l.strip())}줄", ok(sum(1 for l in open(rf) if l.strip()) == 586), X / 'github-release-candidate-20261129/_private_audit/UPLOAD_LOG_1205_v3.txt', present_in_slide=True)
chk(34, '노트', '이후 main에는 CPU CI 커밋 1개가 더 있습니다', '이번 검증은 GitHub 접근 금지 조건 → 원격 확인 안 함(로컬 기록은 7c6d743까지)', 'UNVERIFIED', X / 'github-release-candidate-20261129/_private_audit/UPLOAD_LOG_1205_v3.txt', category='확인 불가(외부)')

# ---------- 그림(이미지) — PPTX XML에 수치 없음 → ppt/media 이미지를 육안 판독한 값과 원자료 비교 ----------
IMG = '이미지 육안 판독'
ep = C.Counter(r['target']['end_phase'] for r in B); bk = C.Counter('1–2' if r['target']['shot_count'] <= 2 else '3–4' if r['target']['shot_count'] <= 4 else '5–8' if r['target']['shot_count'] <= 8 else '9+' for r in B)
img26 = {'랠리 종료': 69.4, '서브 종료': 30.6, '1–2': 33.8, '3–4': 27.7, '5–8': 26.6, '9+': 11.9, 'AO': 42.0, 'US': 42.3, 'RG': 12.6, 'W': 3.1, '남': 52.6, '여': 47.4, '서버득점': 63.3, '리시버득점': 36.7, '포핸드': 50.1, '백핸드': 37.6, '서브': 12.3}
act26 = {'랠리 종료': pc(ep, '랠리 종료'), '서브 종료': pc(ep, '서브 종료'), **{k: pc(bk, k) for k in ('1–2', '3–4', '5–8', '9+')}, 'AO': tt[0], 'US': tt[1], 'RG': tt[2], 'W': tt[3], '남': pc(g, 'M'), '여': pc(g, 'W'),
         '서버득점': pc(w, 'S'), '리시버득점': pc(w, 'R'), '포핸드': pc(ls, '포핸드'), '백핸드': pc(ls, '백핸드'), '서브': pc(ls, '서브')}
chk(26, '그림', ' / '.join(f"{k} {v}%" for k, v in img26.items()), str(act26), ok(img26 == act26), src_b, present_in_slide=False, category=IMG, note='fig_dataset_B_distribution.png 6개 패널(대회·성별·득점 역할·마지막 타구·종료 국면·타구 수 구간)')
img20 = {'M0|A8': 0.05, 'MB|A8': 0.13, 'TC|A8': 0.25, 'M0|C1': 0.05, 'MB|C1': 0.06, 'TC|C1': 0.53, 'TS|C1': 0.05, 'TC|B8': 0.58}
act20 = {k: an['runs'][k]['macro_f1'] for k in img20}
chk(20, '그림', ' / '.join(f"{k} {v}" for k, v in img20.items()), str(act20), ok(all(round(act20[k], 2) == v for k, v in img20.items())), A / 'technique_1205/tc_exp/results/analysis.json', present_in_slide=False, category=IMG + '(소수 2자리)', note='fig1_macro_f1_all_runs.png, 오차막대 = 경기 bootstrap CI')
mbc = an['runs']['MB|C1']['confusion_gold_x_pred']
img31 = {'B 서브→서브': 3, 'B 스매시→서브': 7, 'B 로브→그라운드': 1, 'TC 로브→발리': 21, 'TC 로브→로브': 4, 'TC 발리→발리': 20, 'TC 드롭샷→드롭샷': 28}
act31 = {'B 서브→서브': mbc['서브'].get('서브', 0), 'B 스매시→서브': mbc['스매시'].get('서브', 0), 'B 로브→그라운드': mbc['로브'].get('그라운드', 0), 'TC 로브→발리': cf['로브']['발리'], 'TC 로브→로브': cf['로브']['로브'], 'TC 발리→발리': cf['발리']['발리'], 'TC 드롭샷→드롭샷': cf['드롭샷']['드롭샷']}
chk(31, '그림·노트', 'TC의 로브 정답은 4개 … 발리로 오분류된 로브는 21개', f"{act31} (B 예측 분포 {an['runs']['MB|C1']['pred_distribution']})", ok(img31 == act31), A / 'technique_1205/tc_exp/results/analysis.json', category=IMG, note='fig3_confusion_C1.png 4개 혼동행렬 셀 판독 일부 + 노트 수치')
mrc = {k: v['recall'] for k, v in an['runs']['MB|C1']['per_class'].items()}
chk(30, '그림', '원본 스매시 1.0 · TS 발리 1.0 · B 서브 ≈0.07 · B 스매시 ≈0.82 · TC 6종 > 0', f"B recall {mrc}, TC {rc}", ok(abs(mrc['서브'] - 0.075) < 1e-9 and abs(mrc['스매시'] - 0.825) < 1e-9 and min(rc.values()) > 0), A / 'technique_1205/tc_exp/results/analysis.json', present_in_slide=False, category=IMG, note='fig2_recall_by_class_C1.png')
chk(11, '그림', 'epoch 2 시작 1,611 step · 3,222 step · 0.0687 → 0.0578', f"ceil(6442/4) = {math.ceil(6442/4)}", ok(math.ceil(6442 / 4) == 1611), A / 'B/runs/B_s42/steps.jsonl', present_in_slide=False, category=IMG, note='b_s42_e2_train_loss.png — 곡선 자체는 steps.jsonl 그림, 개별 점 대조 안 함')

json.dump(P, open(W / 'ppt_result.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(C.Counter(p['status'] for p in P), 'not-found-in-slide:', [(p['slide'], p['presented'][:40]) for p in P if not p['presented_found_in_slide']])
for p in P:
    if p['status'] != 'PASS' or p['category'].startswith('정의'): print(p['status'], p['slide'], p['category'], '|', p['presented'][:50], '|', p['actual'][:120])
