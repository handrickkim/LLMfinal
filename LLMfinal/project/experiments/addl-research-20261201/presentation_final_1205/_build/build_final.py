"""FINAL_PRESENTATION_PACKAGE_1205 구성(CPU, 복사만). 원본은 읽기만 한다. 출력 폴더나 ZIP이 있으면 거부.
- 같은 내용(SHA-256 동일) 파일은 한 번만 넣고 DUPLICATES.tsv 에 기록.
- 제외: 모델 가중치, 영상, 프레임, probe 캐시, 가상환경, 블라인드 판정 대응표·판정표, 방송/TennisVL 프레임 포함 화면."""
_WS = __import__('os').environ.get('TENNIS_WORKSPACE', '/path/to/workspace')  # public copy: was a server absolute path
import csv, difflib, hashlib, json, shutil, sys, zipfile
from pathlib import Path

T = Path(_WS + '/tennis-commentary'); X = T / 'experiments'; A = X / 'addl-research-20261201'
PK = A / 'presentation_package_1204'; HERE = Path(__file__).resolve().parents[1]
NAME = 'FINAL_PRESENTATION_PACKAGE_1205'; OUT = HERE / NAME; ZIP = HERE / f'{NAME}.zip'
if OUT.exists() or ZIP.exists(): sys.exit('이미 있음')
BAN_EXT = {'.mp4', '.mov', '.mkv', '.webm', '.m4v', '.safetensors', '.bin', '.pt', '.pth', '.npz', '.npy', '.ckpt'}
SVC = A / 'service_1205'; VE = X / 'presentation-visual-evidence-20261129'; EV = X / 'tennis-commentary-final-presentation-evidence-20261129'
GH = X / 'github-release-candidate-20261129/tennis-ai-commentary/docs'; TQ = A / 'technique_1205'; Q8 = X / 'qwen8b-prep-20261202'
NEW = HERE / '_new'

M = []  # (dest, src)
def add(dest, *srcs):
    for s in srcs: M.append((f'{dest}/{Path(s).name}', Path(s)))
def tree(dest, d):
    for p in sorted(Path(d).rglob('*')):
        if p.is_file(): M.append((f'{dest}/{p.relative_to(d)}', p))

# 01 요약·결론
add('01_summary', PK / 'FINAL_PRESENTATION_SUMMARY_1205.md', NEW / 'LIMITATIONS_AND_CONCLUSION.md', *[PK / '01_evidence' / f for f in
    ('PRESENTATION_EVIDENCE_1204.md', 'PRESENTATION_FLOW_1204.md', 'PRESENTATION_REQUIREMENTS.md', 'FINAL_AUDIT_1204.md')])
# 02 타임라인
add('02_timeline', NEW / 'RESEARCH_TIMELINE_1117_1205.md', A / 'PROGRESS_20261201.md', GH / 'research/timeline.md', GH / 'research/timeline.csv')
M.append(('02_timeline/MASTER_TIMELINE_INTEGRATED_1129.md', X / 'tennis-commentary-codex-history-20261129/MASTER_TIMELINE_INTEGRATED.md'))
# 03 초기 모델·데이터
add('03_early_model_data/1129_evidence', *[EV / f for f in ('01_PROJECT_OVERVIEW.md', '02_MODEL_SELECTION.md', '03_DATASET_AND_TRAINING.md', '05_COMMENTARY_SYSTEM.md', '07_ERROR_CASES.md', 'UNVERIFIED_ITEMS.md')])
add('03_early_model_data/research_history', *[GH / 'research' / f for f in ('dataset_history.md', 'experiment_history.md', 'labeling_history.md', 'model_selection.md', 'decisions.md', 'failures_and_fixes.md')])
tree('03_early_model_data/dataset_1204', PK / '03_dataset')
add('03_early_model_data/dataset_1204', A / 'DATA_PERMISSION_INQUIRY_DRAFT.md', A / 'PLAN_REVISED_20261201.md')
# 04 학습 설정·Loss
add('04_training', *[PK / '04_training' / f for f in ('config.json', 'training_report.json', 'PROTOCOL.md', 'RUN_B.md')])
add('04_training/loss_figures', PK / '02_figures/existing/b_s42_e2_train_loss.png', PK / '02_figures/existing/m1_train_loss.png')
add('05_model_results/scale_valB', *sorted((PK / '02_figures/existing').glob('scale_valB*')))
add('04_training/loss_figures', *[VE / '01_r1_train_loss' / f for f in ('r1_train_loss_ko.png', 'r1_train_loss_en.png', 'r1_train_loss_1558_steps.csv')])
# 05 모델별 결과·공식 선정·test-B
add('05_model_results', *[PK / '04_training' / f for f in ('three_model_comparison.csv', 'THREE_MODEL_COMPARISON.md', 'FINAL_SELECTION.json', 'FINAL_SELECTION.md')],
    *[A / 'results/pre_test' / f for f in ('DECISIONS_1203.md', 'B_s43_REPORT.md', 'COMMENTARY_POLICY_FREEZE.md', 'FINAL_SELECTION.approved.sha256')])
tree('05_model_results', PK / '05_model_results'); tree('05_model_results/answers_before_after', PK / '06_answers_before_after')
add('05_model_results/figures', *[PK / '02_figures/new' / f for f in ('fig_g1_valB_before_after.png', 'fig_testB_r1_vs_final.png', 'fig_dataset_B_distribution.png')], PK / '02_figures/FIGURES.md')
# 06 M1·8B
add('06_M1_8B/M1', PK / '04_training/M1_PREREG.md', PK / '04_training/m1_eval.md', PK / '04_training/m1_eval.json')
add('06_M1_8B/8B', Q8 / 'PLAN_8B.md', *[Q8 / 'results' / f for f in ('FEASIBILITY_8B_REPORT.md', 'feasibility_summary.json', 'infer_8b.json', 'train_probe_8b.json')])
# 07 ZA·AF
tree('07_service_ZA_AF', PK / '07_service')
add('07_service_ZA_AF/figures', PK / '02_figures/new/fig_service_winner_vs_baseline.png', PK / '02_figures/new/fig_service_metric_counts.png')
# 08 인간 평가
tree('08_human_eval/blind_rating_1205', PK / '10_blind_rating')
add('08_human_eval/earlier_1128_1129', EV / '06_HUMAN_EVALUATION.md', X / 'tennis-commentary-full-forensic-history-20261129/HUMAN_EVALUATION_HISTORY.md')
# 10 프레임 비교
tree('10_frame_sampling_A8_B8_C1', PK / '09_technique_tc/02_frame_sampling')
add('10_frame_sampling_A8_B8_C1', TQ / 'audit_result_1205/fig3_identifiability_by_method.png')
# 09 기술 라벨 검수(117 + 21)
tree('09_label_audit_117_21', PK / '09_technique_tc/01_label_audit')
add('09_label_audit_117_21', TQ / 'audit_result_1205/step2_targets_21.csv', TQ / 'review_web/STEP2_GUIDE_21.md', TQ / 'TECHNIQUE_FEASIBILITY_1205.md')
# 11 TC/TS
tree('11_tc_ts_S1S4_nogo', PK / '09_technique_tc/03_tc_ts_result')
# 12 웹 서비스·ImportError·343MB
add('12_web_service', NEW / 'WEB_SERVICE_ARCHITECTURE_1205.md', PK / '11_service_1205/SERVICE_DEMO_GUIDE_1205.md', PK / '11_service_1205/smoke_1205.json')
add('12_web_service/import_error_fix', SVC / 'FIX_IMPORT_ERROR_1205.md')
for j in ('8c0f372e4b65', '0f8925d1e948', '4dc92b8e6f5d', 'b97104a94cc7', '6832d62ce05d'):
    for f in ('job.json', 'error.txt'): M.append((f'12_web_service/import_error_fix/failed_jobs/{j}/{f}', SVC / 'demo_jobs/jobs' / j / f))
add('12_web_service/verify_343MB', SVC / 'results/verify_large_1205.json', SVC / 'scripts/verify_large_1205.py')
J = SVC / 'demo_jobs/jobs/5a6266c0e1e3'
for f in ('job.json', 'segments.json', 'timeline.json'): M.append((f'12_web_service/verify_343MB/job_5a6266c0e1e3/{f}', J / f))
tree('12_web_service/verify_343MB/job_5a6266c0e1e3/point_results', J / 'point_results')
# 13 시각 자료·캡처(영상·프레임 없는 것만)
tree('13_visuals/figures_1204', PK / '02_figures/new')
for r in csv.DictReader(open(VE / 'MANIFEST.csv', encoding='utf-8-sig')):
    f = r['file']
    if r['contains_broadcast_or_tennisvl_video'].startswith('아니오') and not f.endswith('_original.png') and not f.startswith('01_'):
        M.append((f'13_visuals/visual_evidence_1129/{f}', VE / f))
add('13_visuals/visual_evidence_1129', VE / 'README.md', VE / 'MANIFEST.csv')
# 14 참고문헌
add('14_references', NEW / 'REFERENCES.md')
# 99 부록(RAG 탐색, 12-04 패키지 원 README)
tree('99_appendix/rag_exploration', PK / '08_rag_exploration')
add('99_appendix/package_1204_readme', PK / '00_README.md', PK / '00_README_1205_ADDENDUM.md')

# 복사
seen, rows, dups = {}, [], []
for dest, src in M:
    if not src.is_file(): sys.exit(f'없음: {src}')
    if src.suffix.lower() in BAN_EXT: sys.exit(f'제외 확장자: {src}')
    h = hashlib.sha256(src.read_bytes()).hexdigest()
    if h in seen: dups.append((dest, seen[h], str(src))); continue
    seen[h] = dest; o = OUT / dest; o.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(src, o); rows.append((dest, str(src), h, src.stat().st_size))
# 수정 전후 diff(ImportError)
IW = T / 'inference-web-20261201'
d = ''.join(difflib.unified_diff((IW / 'backups_1205/match_analysis.py.before_import_fix').read_text().splitlines(True), (IW / 'match_analysis.py').read_text().splitlines(True),
                                 'match_analysis.py (수정 전)', 'match_analysis.py (12-05 수정 후)'))
p = OUT / '12_web_service/import_error_fix/match_analysis_fix.diff'; p.write_text(d); rows.append((str(p.relative_to(OUT)), '생성: 백업과 현재 파일 diff', hashlib.sha256(d.encode()).hexdigest(), len(d.encode())))
with open(OUT / 'SOURCES.tsv', 'w') as f:
    f.write('package_path\tsource\tsha256\tbytes\n'); [f.write('\t'.join(map(str, r)) + '\n') for r in rows]
with open(OUT / 'DUPLICATES.tsv', 'w') as f:
    f.write('skipped_path\tkept_as\tsource\n'); [f.write('\t'.join(r) + '\n') for r in dups]
print(json.dumps({'files': len(rows), 'duplicates_skipped': len(dups), 'bytes': sum(r[3] for r in rows)}))
