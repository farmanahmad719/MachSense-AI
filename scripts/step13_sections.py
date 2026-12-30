from scripts.review_sections import append
sections=[
('Operational evaluation · approval','Check the recorded authority and frozen policy.',"""import hashlib
approval = record('approval')
assert hashlib.sha256((root / approval['policy']).read_bytes()).hexdigest() == approval['sha256']
print(approval['sha256'], record('evaluation_configuration')['environment']['python'])""",'Approval covers two development folds. Held-out access remains locked.'),
('Experiment registry','Check the full grid.',"""t = table('threshold_summary')
assert t.id.nunique() == len(t) == 96
print(pd.crosstab(t.algorithm, t.hours).to_string())""",'Each family contributes eight runs per horizon. Each identifier specifies the training fold.'),
('Populations','Inspect the restored eligible training populations.',"""pop = pd.DataFrame(record('training_access')['populations'])
print(pop.pivot(index=['fold','hours'],columns='configuration',values='ready').to_string())""",'Temporal features require continuous history. Exclusions break the stream.'),
('Frozen scoring','Check training-score availability and precision.',"""print(t.groupby('algorithm').agg(types=('dtype','unique'), nonfinite=('nonfinite','sum')).to_string())""",'Zero scores remain valid. No parameters were refitted.'),
('Thresholds','Check the locked registry and realized exceedances.',"""assert hashlib.sha256((folder/'threshold_registry.json').read_bytes()).hexdigest() == record('evaluation_configuration')['registry_sha256']
print(t.groupby('algorithm')[['rate','tie_share']].agg(['min','max']).round(6).to_string())
figure('training')""",'Strict equality excludes tied scores. The realized reference budget varies by configuration.'),
('Replay','Check timestamp-aligned saved scores.',"""runs = record('score_replay_verification')['runs']
print(sum(r['native_verified'] and r['common_verified'] for r in runs.values()), 'verified arrays')""",'All arrays aligned to reconstructed timestamps and labels. Segment IDs come from the processed histories.'),
('Point decisions','Inspect native confusion counts for the F3 one-hour forests.',"""p = table('point_metrics').query("support=='native'")
print(p.query("algorithm=='RF' and fold==2 and hours==1")[['id','tp','fp','tn','fn','precision','recall','f1']].round(4).to_string(index=False))
figure('decisions')""",'Raw positive rows can be isolated. Point precision measures a different denominator from episode precision.'),
('Persistence','Separate raw and persistent rows.',"""print(p.groupby('fold')[['raw_n','active_n']].sum().to_string())""",'Counts reuse observations across configurations. Activation begins at the first observation after at least 30 continuous seconds.'),
('Episodes','Examine reset causes and observed lengths.',"""episodes = table('episode_evaluation').query("support=='native'")
print(episodes.groupby('termination').duration_s.agg(['count','median','max']).to_string())""",'An isolated activation contributes zero observed seconds. Gaps and unavailable rows end continuity.'),
('Exposure','Compare warning coverage and monitored days.',"""o = table('operational_metrics').query("support=='native'")
print(o.groupby(['event','hours'])[['days','warning_fraction']].min().round(5).to_string())
figure('coverage')""",'Every event window had positive but partial exposure. Sensor availability is only a proxy for log maturity.'),
('Matching','Count episode statuses per evaluation event.',"""print(o.groupby('event')[['matched','unmatched','unevaluable']].sum().to_string())""",'Multiple activations may match one event. An unmatched episode is not a verified physical false alarm.'),
('Operational outcomes','Compare lead and sustained activity.',"""print(o.groupby(['event','hours']).agg(hits=('detected','sum'), longest_s=('longest_s','max'), median_load=('workload','median')).round(3).to_string())
figure('workload')
figure('sustained')""",'F2 received no matched activation. Seven F3 detections had no observed active interval beyond activation.'),
('Shared support','Rebuild persistence after aligning timestamps and inspect changes.',"""c = table('common_support_metrics')
print(c.filter(regex='lost_|delta_').agg(['min','max']).round(5).to_string())""",'Common support changed workload for 38 configurations. Detection and defined lead times were unchanged.'),
('One-hour cases','Inspect the late forest rankings against actual activations.',"""print(o.query("algorithm=='RF' and hours==1")[['id','window_raw','matched','lead_min','longest_s','workload']].round(3).to_string(index=False))
figure('F2_1h')
figure('F3_1h')""",'Both unweighted forests warned on F3. Their longest uninterrupted spans were 129 and 89 seconds.'),
('Ranking and workload','Examine the cost of different rankings.',"""figure('ranking')""",'Higher AP provides no workload guarantee. Each panel describes only one event.'),
('Regression checks','Read the persisted test result.',"""print((folder/'automated_tests.txt').read_text().split('---')[-1].strip())""",'Boundary and regression checks passed. These checks validate implementation behavior only.'),
('Step 13 evidence','Locate the saved evaluation files.',"""print(sorted(f.name for f in folder.glob('*.csv')))""",'The [operational report](../CODEX_NOTEBOOK_06_STEP_13_REPORT.md) documents denominators and limitations. The next comparison uses frozen results.')]
if __name__=='__main__':append(13,sections)
