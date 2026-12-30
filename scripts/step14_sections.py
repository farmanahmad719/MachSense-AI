from scripts.review_sections import append
sections=[
('Formal comparison · source lock','Verify the input manifest.',"""import hashlib
lock = record('research_decision')['step13']
prior = folder.parents[1] / 'operational_evaluation/v1/artifact_integrity_manifest.json'
assert hashlib.sha256(prior.read_bytes()).hexdigest() == lock
print(lock)""",'All comparisons use the same sealed evidence. No threshold changed.'),
('Decision matrix','Check population counts.',"""native = table('decision_matrix')
shared = table('common_matrix')
print(native.id.nunique(), shared.id.nunique())
figure('heatmap')""",'Each family contributes four variants per event and horizon. Rows reuse one event within each fold.'),
('References','Compare AP gains and detections.',"""print(pd.crosstab(native.rank_gain,native.detected).to_string())
figure('gain')""",'Twelve gains produced no matched warning. Nineteen detections occurred below prevalence.'),
('Paired contrasts','Hold all other coordinates fixed.',"""pairs = table('paired_comparisons')
print(pairs.groupby(['support','axis']).size().to_string())
figure('features')
figure('weights')""",'Shared timestamps remove evaluation availability differences. Training populations and class costs still differ.'),
('Transfer','Inspect changes between the two events.',"""print(native.groupby(['event','algorithm']).agg(hits=('detected','sum'), median_workload=('workload','median')).round(2).to_string())
figure('transfer')""",'No native run detected F2. A new evaluation event and additional training history coincide on fold 2.'),
('Pareto membership','Separate general and conditional comparisons.',"""fronts = table('pareto_analysis')
print(fronts.groupby('support')[['front','conditional_front']].sum().to_string())
figure('pareto')""",'Frontiers are local to comparable populations. Missing lead stays undefined and excludes only conditional comparison.'),
('Industrial requirements','Identify unresolved acceptance questions.',"""print(table('acceptance_criteria_assessment')[['criterion','status']].to_string(index=False))
figure('lead')""",'Even the lowest workload among hits requires a maintenance capacity assessment. No acceptance limit was supplied.'),
('Observed limitations','Count ranking and continuity failures.',"""modes = table('failure_mode_analysis')
print(modes[['dominant99','raw_without_activation','isolated_only']].sum().to_string())""",'Ties and failed persistence are observed. Regime shifts and recovery effects need independent evidence.'),
('Horizon and cost','Review sensitivity and stored resource measurements.',"""figure('families')
figure('cost')""",'Longer horizons change the label and exposure. Resource measurements describe original offline batches.'),
('Research decision','Check selection status.',"""print(record('research_decision')['status'], record('research_decision')['selection'])""",'No production candidate was selected. Frontier membership is descriptive.'),
('Verification','Check the comparison suite.',"""print((folder/'automated_tests.txt').read_text().split('---')[-1].strip())""",'Tests cover pairing, missing objectives and dominance. Historical evidence passed verification.'),
('Comparison evidence','List the comparison tables.',"""print(sorted(f.name for f in folder.glob('*.csv')))""",'The [formal comparison](../CODEX_NOTEBOOK_06_STEP_14_REPORT.md) preserves all configurations. Independent reliability remains unresolved.')]
if __name__=='__main__':append(14,sections)
