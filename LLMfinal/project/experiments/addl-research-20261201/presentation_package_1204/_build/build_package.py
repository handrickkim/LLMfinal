"""발표 자료용 폴더 구성(12-04, CPU, 읽기만). 기존 결과는 복사만 하고 수정하지 않는다. 신규 추론 없음.
- 그래프는 기존 결과 파일 값으로만 그린다(값은 FIGURES.md에 표로 함께 기록).
- 제외: 블라인드 판정 대응표(rating_key*), 판정표·판정 화면, 모델 표시가 붙은 G2 Q1–Q5 답변, 방송 영상·프레임.
실행: $TENNIS_WORKSPACE/tennis-vlm-env/bin/python -I -B _build/build_package.py  (출력 폴더가 이미 채워져 있으면 중단)"""
import csv, hashlib, json, shutil
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager

A = Path(__file__).resolve().parents[2]; X = A.parent; O = A / 'presentation_package_1204'
FIGS_ONLY = (O / '01_evidence').exists()  # 이미 구성됨 → 원본 복사·06·SOURCES는 건너뛰고 신규 그래프만 다시 그림

COPY = {
    '01_evidence': ['presentation_1203/PRESENTATION_EVIDENCE_1204.md', 'presentation_1203/PRESENTATION_FLOW_1204.md', 'presentation_1203/PRESENTATION_REQUIREMENTS.md'],
    '02_figures/existing': ['presentation_1203/figs/b_s42_e2_train_loss.png', 'presentation_1203/figs/m1_train_loss.png'] + [f'results/scale/valB/{f}' for f in (
        'fig1_scale_acc_f1.png', 'fig2_seed_variation.png', 'fig3_loss_vs_val.png', 'fig4_winner_confusion.png', 'fig5_forehand_backhand.png', 'fig6_step_matched.png', 'fig7_five_fields.png', 'fig8_time.png', 'summary.md')],
    '03_dataset': ['presentation_1203/DATASET_DESIGN_RATIONALE.md', 'DATA_TERMS.md', 'results/pre_test/DATA_DISTRIBUTION.md', 'results/pre_test/data_distribution.json',
                   'B/plan/B_distribution_vs_A.json', 'B/data/split.json', 'results/pre_test/LEAK_CHECK.md', 'results/pre_test/leak_check.json',
                   '../tennis-commentary-final-presentation-evidence-20261129/03_DATASET_AND_TRAINING.md'],
    '04_training': ['B/runs/B_s42/config.json', 'B/runs/B_s42/training_report.json', 'B/RUN_B.md', 'protocol/PROTOCOL.md', 'results/pre_test/FINAL_SELECTION.md',
                    'results/pre_test/FINAL_SELECTION.json', 'results/pre_test/THREE_MODEL_COMPARISON.md', 'results/pre_test/three_model_comparison.csv',
                    'multitask_1203/M1_PREREG.md', 'multitask_1203/results/m1_eval.md', 'multitask_1203/results/m1_eval.json'],
    '05_model_results': ['presentation_1203/results/ftba_valB.md', 'presentation_1203/results/ftba_valB.json', 'results/compare_ftba_valB.csv',
                         'presentation_1203/results/ftba_val340_base_vs_A_s42_e2.md', 'presentation_1203/FT_BEFORE_AFTER.md',
                         'results/pre_test/TESTB_FINAL_REPORT.md', 'results/pre_test/TESTB_EXPOSURE_NOTE_1203.md', 'results/compare_testB_final.csv', 'results/compare_testB_final.json',
                         'g0/results/G0_REPORT.md', 'g0/results/g0_analysis.json'],
    '07_service': ['service_1204/SERVICE_VALIDATION_1204.md', 'service_1204/FINAL_SUMMARY_1204.md', 'service_1204/results/eval_za.md', 'service_1204/results/eval_za.json',
                   'service_1204/results/eval_af.md', 'service_1204/results/eval_af.json', 'service_1204/results/integration_result.json', 'service_1204/results/parity_result.json',
                   'service_1204/results/hash_check.json', 'service_1204/results/za_rehearsal/rehearsal_result.json', 'service_1204/results/za_rehearsal/progress.jsonl',
                   'service_1204/af/run_meta.json'],
}
O.mkdir(exist_ok=True); src_log = []
for d, fs in ({} if FIGS_ONLY else COPY).items():
    (O / d).mkdir(parents=True, exist_ok=True)
    for f in fs:
        s = (A / f).resolve(); name = s.name if d != '02_figures/existing' or 'scale' not in f else 'scale_valB_' + s.name
        shutil.copy2(s, O / d / name); src_log.append((f'{d}/{name}', str(s)))

# ---------- 06: 파인튜닝 전후 답변 원문(Q0 JSON만; Q1–Q5는 블라인드 판정 대상이라 제외) ----------
(O / '06_answers_before_after').mkdir(exist_ok=True)
QA = A / 'presentation_1203/qa'
clips = json.loads((QA / 'qa_clips.json').read_text())['clips']; outs = [json.loads(l) for l in open(QA / 'qa_outputs.jsonl')]
L = ['# 파인튜닝 전후 실제 답변 원문 — Q0(JSON 5항목), G2 대표 8클립', '',
     '- 출처: `presentation_1203/qa/qa_outputs.jsonl`(12-04 저장된 실제 생성, 원본 Qwen3-VL-4B = base, 최종 B_s42_e2 = ft), 정답 `qa_clips.json`. **저장 결과이며 실시간 추론 아님.**',
     '- 같은 입력: PROMPT5, variable16 프레임, greedy 64 토큰.',
     '- **Q1–Q5(자유형 답변)는 포함하지 않았다.** 사람 블라인드 판정(G2 80행·M1 40행) 대상이라 모델 표시가 붙은 원문은 대응표와 같은 정보다. 판정 완료 후 `qa_outputs.jsonl`에서 추가한다.',
     '- Q0은 판정 대상이 아니다(판정표는 Q1–Q5만).', '']
for i, c in enumerate(clips, 1):
    L += [f'## 클립 {i} ({c["stratum"]})', '', f'- 정답: `{json.dumps(c["gold"], ensure_ascii=False)}`']
    for sysname, lab in (('base', '원본(파인튜닝 전)'), ('ft', '최종(파인튜닝 후)')):
        r = [r for r in outs if r['clip_id'] == c['clip_id'] and r['question'] == 'Q0_json' and r['system'] == sysname][0]
        L.append(f'- {lab}: `{r["output"]}` (토큰 {r.get("generated_tokens")}, 한도 도달 {r.get("reached_token_limit")})')
    L.append('')
(O / '06_answers_before_after/Q0_JSON_BEFORE_AFTER.md').write_text('\n'.join(L))
src_log.append(('06_answers_before_after/Q0_JSON_BEFORE_AFTER.md', 'qa_outputs.jsonl Q0 + qa_clips.json gold (생성)'))
it = json.loads((A / 'service_1204/results/integration_result.json').read_text())
(O / '06_answers_before_after/SERVICE_REAL_OUTPUT_EXAMPLES.json').write_text(json.dumps(it, ensure_ascii=False, indent=1))
src_log.append(('06_answers_before_after/SERVICE_REAL_OUTPUT_EXAMPLES.json', 'service_1204/results/integration_result.json (실시간 추론 12-04 08:34, 학습 클립 → 성능 근거 아님)'))

# ---------- 02: 신규 그래프(기존 결과 값만) ----------
fp = [f for f in font_manager.findSystemFonts() if 'NotoSansCJK-Regular' in f]
if fp: font_manager.fontManager.addfont(fp[0]); plt.rcParams['font.family'] = font_manager.FontProperties(fname=fp[0]).get_name()
BLUE, ORANGE, GRAY, INK, MUTED = '#2a78d6', '#eb6834', '#9b9a94', '#1f1f1e', '#6b6a64'
plt.rcParams.update({'axes.edgecolor': '#c9c8c2', 'axes.labelcolor': INK, 'xtick.color': MUTED, 'ytick.color': MUTED, 'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.grid': True, 'grid.color': '#e6e5e0', 'grid.linewidth': 0.8, 'axes.axisbelow': True, 'figure.dpi': 150})
F = O / '02_figures/new'; F.mkdir(parents=True, exist_ok=True); FT = ['# 신규 그래프 데이터 표 (그래프와 같은 값, 출처 포함)', '']


def bars(ax, cats, series, ymax=1.0, fmt='{:.2f}'):
    w = 0.8 / len(series)
    for k, (lab, vals, col) in enumerate(series):
        xs = [i + (k - (len(series) - 1) / 2) * w for i in range(len(cats))]
        b = ax.bar(xs, vals, w * 0.92, color=col, label=lab)
        for x, v in zip(xs, vals): ax.text(x, v + ymax * 0.015, fmt.format(v), ha='center', va='bottom', fontsize=7.5, color=INK)
    ax.set_xticks(range(len(cats))); ax.set_xticklabels(cats); ax.set_ylim(0, ymax * 1.1); ax.grid(axis='x', visible=False)


# F1 G1 val-B
g1 = json.loads((A / 'presentation_1203/results/ftba_valB.json').read_text())['fields']
keys = [('server', '서버'), ('point_winner', '득점자'), ('shot_count', '타구 수'), ('last_shot', '마지막 타구'), ('end_phase', '종료 국면*')]
S = [('다수 클래스 기준선', [g1[k]['majority_baseline']['acc'] for k, _ in keys], GRAY), ('원본 Qwen3-VL-4B', [g1[k]['base']['acc'] for k, _ in keys], ORANGE),
     ('최종 B_s42_e2', [g1[k]['ft']['acc'] for k, _ in keys], BLUE)]
fig, ax = plt.subplots(figsize=(8, 4)); bars(ax, [n for _, n in keys], S); ax.set_ylabel('정확도'); ax.legend(frameon=False, fontsize=8, ncol=3, loc='upper center', bbox_to_anchor=(0.5, 1.12))
ax.set_title('G1 파인튜닝 전후 5항목 정확도 (val-B 680클립·17경기)', fontsize=11, pad=26)
fig.text(0.01, 0.01, '*원본 종료 국면 0.007은 허용 어휘 밖 출력(형식 붕괴) 영향. 인식 향상은 최종 − 다수 기준선으로 해석. 출처 presentation_1203/results/ftba_valB.json', fontsize=6.5, color=MUTED)
fig.tight_layout(rect=(0, 0.04, 1, 1)); fig.savefig(F / 'fig_g1_valB_before_after.png'); plt.close(fig)
FT += ['## fig_g1_valB_before_after.png (val-B n=680, 정확도)', '', '| 항목 | 다수 기준선 | 원본 | 최종 |', '|---|---|---|---|'] + [f'| {n} | {S[0][1][i]} | {S[1][1][i]} | {S[2][1][i]} |' for i, (_, n) in enumerate(keys)] + ['']

# F2 test-B
tb = {r['system']: r for r in csv.DictReader(open(A / 'results/compare_testB_final.csv', encoding='utf-8-sig'))}
tk = [('winner_macro_f1', '득점자 MF1'), ('winner_acc', '득점자 Acc'), ('server_acc', '서버'), ('shot_exact', '타구 수'), ('last_shot_macro_f1', '마지막 타구 MF1'), ('all_5_fields', '5항목 전부')]
S = [('기준 r1_e2', [float(tb['r1_e2'][k]) for k, _ in tk], ORANGE), ('최종 B_s42_e2', [float(tb['B_s42_e2'][k]) for k, _ in tk], BLUE)]
fig, ax = plt.subplots(figsize=(8, 4)); bars(ax, [n for _, n in tk], S); ax.legend(frameon=False, fontsize=8, ncol=2, loc='upper center', bbox_to_anchor=(0.5, 1.12))
ax.set_title('test-B 최종 1회 평가 (380클립·19경기)', fontsize=11, pad=26)
fig.text(0.01, 0.01, '득점자 MF1 차 +0.086 [0.037, 0.140], McNemar p=0.029. 노출 가능성 기록 TESTB_EXPOSURE_NOTE_1203.md. 출처 results/compare_testB_final.csv', fontsize=6.5, color=MUTED)
fig.tight_layout(rect=(0, 0.04, 1, 1)); fig.savefig(F / 'fig_testB_r1_vs_final.png'); plt.close(fig)
FT += ['## fig_testB_r1_vs_final.png (test-B n=380)', '', '| 지표 | r1_e2 | B_s42_e2 |', '|---|---|---|'] + [f'| {n} | {S[0][1][i]} | {S[1][1][i]} |' for i, (_, n) in enumerate(tk)] + ['']

# F3/F4 서비스(ZA·AF) — eval json 행에서 직접 계산
def rows(w):
    d = json.loads((A / f'service_1204/results/eval_{w}.json').read_text()); return [r for S_ in d['sets'].values() for r in S_['rows']]
def mf1(g, p):
    f = []
    for c in (True, False):
        tp = sum(a == c and b == c for a, b in zip(g, p)); fp = sum(a != c and b == c for a, b in zip(g, p)); fn = sum(a == c and b != c for a, b in zip(g, p))
        f.append(2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else 0.0)
    return sum(f) / 2
vals = {}
for w in ('za', 'af'):
    R = rows(w); g = [r['gold']['point_winner'] == r['gold']['server'] for r in R]; p = [r['pred']['point_winner'] == r['pred']['server'] for r in R]
    vals[w] = dict(n=len(R), acc=sum(a == b for a, b in zip(g, p)) / len(R), base_acc=sum(g) / len(R), mf1=mf1(g, p), base_mf1=mf1(g, [True] * len(g)))
fig, axs = plt.subplots(1, 2, figsize=(8, 3.6), sharey=True)
for ax, w, t in ((axs[0], 'za', f'ZA 1세트 (n={vals["za"]["n"]}, 개발용)'), (axs[1], 'af', f'AF 3세트 (n={vals["af"]["n"]}, 외부 보조)')):
    v = vals[w]; bars(ax, ['득점자 Acc', '득점자 Macro-F1'], [('항상 서버 득점 기준선', [v['base_acc'], v['base_mf1']], GRAY), ('최종 B_s42_e2', [v['acc'], v['mf1']], BLUE)], fmt='{:.3f}'); ax.set_title(t, fontsize=10)
h, l = axs[0].get_legend_handles_labels(); fig.legend(h, l, frameon=False, fontsize=8, ncol=2, loc='upper center', bbox_to_anchor=(0.5, 0.93))
fig.suptitle('전체 경기 영상에서 득점자 판단 — 기준선 비교', fontsize=11, y=0.99)
fig.text(0.01, 0.01, 'AF: Acc는 기준선과 같음(0.723, 차 0.000 [−0.101, 0.101]), MF1은 +0.244 [0.141, 0.340]. ZA: Acc +0.200, MF1 +0.337. 포인트 단위 bootstrap 4000회.', fontsize=6.5, color=MUTED)
fig.tight_layout(rect=(0, 0.05, 1, 0.86)); fig.savefig(F / 'fig_service_winner_vs_baseline.png'); plt.close(fig)
FT += ['## fig_service_winner_vs_baseline.png', '', '| 세트 | n | 기준선 Acc | 모델 Acc | 기준선 MF1 | 모델 MF1 |', '|---|---|---|---|---|---|'] + \
      [f'| {w.upper()} | {v["n"]} | {v["base_acc"]:.4f} | {v["acc"]:.4f} | {v["base_mf1"]:.4f} | {v["mf1"]:.4f} |' for w, v in vals.items()] + ['']

cnt = []  # (라벨, 맞음, 틀림, 분모)
for w, nm in (('za', 'ZA'), ('af', 'AF')):
    R = rows(w)
    for k, gk, lab in (('server_ok', 'server', '서버'), ('point_winner_ok', 'point_winner', '득점자'), ('end_phase_ok', 'end_phase', '종료 국면'), ('shot_count_ok', 'shot_count', '타구 수'), ('last_shot_ok', 'last_shot', '마지막 타구')):
        ev = [r for r in R if k in r and r['gold'].get(gk) is not None]
        if ev: ok = sum(bool(r[k]) for r in ev); cnt.append((f'{nm} {lab}', ok, len(ev) - ok, len(ev)))
    ok = sum(r['judge']['sev'] == 'none' for r in R); cnt.append((f'{nm} 해설 사실(P0)' + ('†' if w == 'af' else ''), ok, len(R) - ok, len(R)))
fig, ax = plt.subplots(figsize=(8, 4.6)); y = list(range(len(cnt)))[::-1]
for yy, (lab, ok, bad, n) in zip(y, cnt):
    ax.barh(yy, ok / n, color=BLUE, height=0.62); ax.barh(yy, bad / n, left=ok / n, color=ORANGE, height=0.62)
    ax.text(1.01, yy, f'{ok}/{n} = {ok / n:.3f}', va='center', fontsize=7.5, color=INK)
ax.set_yticks(y); ax.set_yticklabels([c[0] for c in cnt], fontsize=8); ax.set_xlim(0, 1); ax.grid(axis='y', visible=False)
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=BLUE, label='맞음'), Patch(color=ORANGE, label='틀림')], frameon=False, fontsize=8, ncol=2, loc='upper center', bbox_to_anchor=(0.5, 1.09))
ax.set_title('전체 경기 영상 결과 — 지표별 맞음/틀림과 분모', fontsize=11, pad=22)
fig.text(0.01, 0.01, '†AF 해설은 서버·득점자·종료 국면만 판정(타구 수 정답 없음, 116건 판정 불가) = 부분 검증. AF 분모는 검출된 119(누락 3 제외). 출처 service_1204/results/eval_{za,af}.json', fontsize=6.5, color=MUTED)
fig.tight_layout(rect=(0, 0.04, 0.93, 1)); fig.savefig(F / 'fig_service_metric_counts.png'); plt.close(fig)
FT += ['## fig_service_metric_counts.png', '', '| 지표 | 맞음 | 틀림 | 분모 |', '|---|---|---|---|'] + [f'| {a} | {b} | {c} | {d} |' for a, b, c, d in cnt] + ['']

# F5 B 데이터 분포
dd = json.loads((A / 'results/pre_test/data_distribution.json').read_text())['B']
tr = [json.loads(l) for l in open(A / 'B/data/train.jsonl')]
tour = {'AO': 0, 'US Open': 0, 'Roland Garros': 0, 'Wimbledon': 0}; gen = {'남자': 0, '여자': 0}
for r in tr:
    i = r['clip_id']; gen['남자' if i.split('-')[1] == 'M' else '여자'] += 1
    tour['AO' if 'Australian' in i else 'US Open' if 'US_Open' in i else 'Roland Garros' if ('Roland' in i or 'French' in i) else 'Wimbledon'] += 1
N = len(tr); assert N == dd['n'] == 6442
panels = [('대회', tour), ('성별', gen), ('득점 역할', {k: v[0] for k, v in dd['winner_role'].items()}), ('마지막 타구', {k: v[0] for k, v in dd['last_shot'].items()}),
          ('종료 국면', {k: v[0] for k, v in dd['end_phase'].items()}), ('타구 수 구간', {k: v[0] for k, v in dd['shot_bins'].items()})]
fig, axs = plt.subplots(2, 3, figsize=(9, 5))
for ax, (t, m) in zip(axs.flat, panels):
    ks = list(m); vs = [m[k] / N * 100 for k in ks]; ax.bar(range(len(ks)), vs, color=BLUE, width=0.6)
    for i, v in enumerate(vs): ax.text(i, v + 1.5, f'{v:.1f}%', ha='center', fontsize=7.5, color=INK)
    ax.set_xticks(range(len(ks))); ax.set_xticklabels([k.replace('Roland ', 'Roland\n') for k in ks], fontsize=7.5); ax.set_ylim(0, 105); ax.set_title(t, fontsize=10); ax.grid(axis='x', visible=False)
fig.suptitle(f'최종 학습 데이터 B 구성 ({N:,}클립·{dd["matches"]}경기)', fontsize=11)
fig.text(0.01, 0.01, '출처: results/pre_test/data_distribution.json(B), 대회·성별은 B/data/train.jsonl 클립 ID에서 재계산(sha256 77a1e946… 일치).', fontsize=6.5, color=MUTED)
fig.tight_layout(rect=(0, 0.04, 1, 0.96)); fig.savefig(F / 'fig_dataset_B_distribution.png'); plt.close(fig)
FT += [f'## fig_dataset_B_distribution.png (n={N})', ''] + [f'- {t}: ' + ', '.join(f'{k} {v} ({v / N * 100:.1f}%)' for k, v in m.items()) for t, m in panels] + ['']
(O / '02_figures/FIGURES.md').write_text('\n'.join(FT))
json.dump({'n': N, 'tournament': tour, 'gender': gen, 'source': 'B/data/train.jsonl clip_id', 'train_sha256_prefix': hashlib.sha256(open(A / 'B/data/train.jsonl', 'rb').read()).hexdigest()[:12]},
          open(O / '03_dataset/B_tournament_gender.json', 'w'), ensure_ascii=False, indent=1)

# 출처 목록 + 해시
if not FIGS_ONLY:
 with open(O / 'SOURCES.tsv', 'w') as f:
    f.write('package_path\tsource\n'); [f.write(f'{a}\t{b}\n') for a, b in src_log]
print('ok', len(src_log))
