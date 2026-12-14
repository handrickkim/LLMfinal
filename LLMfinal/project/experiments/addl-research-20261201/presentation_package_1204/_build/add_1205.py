"""12-05 추가분 복사(원본 수정 없음). 09 기술 실험, 10 블라인드 평가 결과, 11 서비스 재검수. 있으면 거부. SOURCES_1205.tsv, SHA256SUMS_1205 생성."""
import hashlib, shutil, sys
from pathlib import Path
P = Path(__file__).resolve().parents[1]; A = P.parent; T = A / 'technique_1205'; Q = A / 'presentation_1203/qa'
M = {
 '09_technique_tc/01_label_audit': [T / 'LABEL_DEFINITIONS_1205.md', T / 'audit_result_1205/AUDIT_RESULT_1205.md', T / 'audit_result_1205/fig1_label_agreement_by_technique.png',
     T / 'audit_result_1205/fig2_confusion_meta_vs_seen.png', T / 'audit_result_1205/fig3_identifiability_by_method.png', T / 'audit_result_1205/audit_summary.json',
     T / 'audit_step2_1205/FINAL_APPROVAL_REPORT_1205.md', T / 'audit_step2_1205/DESIGN_CHANGES_1205.md', T / 'audit_step2_1205/step2_summary.json'],
 '09_technique_tc/02_frame_sampling': [T / 'FRAME_SAMPLING_COMPARISON_1205.md', T / 'compare/compare_summary.json', T / 'EXPERIMENT_DESIGN_1205.md'],
 '09_technique_tc/03_tc_ts_result': [T / 'tc_exp/RESULT_TC_1205.md', T / 'tc_exp/PREREG_TC.md', T / 'tc_exp/results/analysis.json', T / 'tc_exp/results/pilot_gate.json',
     T / 'tc_exp/results/eval/eval_meta.json', T / 'tc_exp/figures/fig1_macro_f1_all_runs.png', T / 'tc_exp/figures/fig2_recall_by_class_C1.png', T / 'tc_exp/figures/fig3_confusion_C1.png',
     (T / 'tc_exp/TC/runs/TC/training_report.json', 'TC_training_report.json'), (T / 'tc_exp/TS/runs/TS/training_report.json', 'TS_training_report.json')],
 '10_blind_rating': [Q / 'RATING_RESULT_1205.md', Q / 'report/rating_result.md', Q / 'report/rating_result.json', Q / 'report_m1/rating_result_m1.md', Q / 'report_m1/rating_result_m1.json',
     Q / 'rating_result_supplement_1205.json'],
 '11_service_1205': [A / 'service_1205/SERVICE_DEMO_GUIDE_1205.md', A / 'service_1205/results/smoke_1205.json']}
for d in M:
    if (P / d.split('/')[0]).exists() and d.split('/')[0] != '09_technique_tc': sys.exit(f'{d} 이미 있음')
if (P / '09_technique_tc').exists(): sys.exit('09_technique_tc 이미 있음')
src = []
for d, fs in M.items():
    (P / d).mkdir(parents=True)
    for f in fs:
        f, name = (f if isinstance(f, tuple) else (f, f.name))
        shutil.copy2(f, P / d / name); src.append((f'{d}/{name}', str(f)))
        assert hashlib.sha256((P / d / name).read_bytes()).hexdigest() == hashlib.sha256(f.read_bytes()).hexdigest()
(P / 'SOURCES_1205.tsv').write_text('copy\tsource\n' + ''.join(f'{a}\t{b}\n' for a, b in src))
print(len(src), 'files copied')
