from scripts.review_sections import append
sections=[
('Independent evaluation · exposure','Review historical exposure without opening the final partition.',"""protocol = record('prospective_evaluation_protocol')
print(protocol['historical_exposure'])
figure('history')""",'A chronological holdout can have prior exposure. Anomaly authorization does not transfer.'),
('Event support','Count distinct development events.',"""events = table('event_support_summary')
print(events.to_string(index=False))
figure('support')""",'F2 changes roles across folds. Adjacent readings share failure trajectories.'),
('Feasibility','Check access and independence status.',"""print(protocol['decision'], 'held-out access', protocol['heldout_access'])""",'No independently isolated study was supplied. The supervised holdout stays locked.'),
('Future validation','Inspect the proposed sequence.',"""print(protocol['future_data']['required'])
figure('prospective')""",'These are future requirements. No collection or access is implied.'),
('Development design','Inspect the required freeze.',"""print(*protocol['freeze'],sep='\\n')""",'Future development needs event-aware expanding windows. Separate calibration and future testing require additional independent data.'),
('Uncertainty','Check independent support before interval estimation.',"""print('Development events:', events.unique_development_event.sum())
print('Isolated prospective sample supplied:', protocol['future_data']['collected'])""",'Point dependence prevents row-based confidence intervals. Asset and event replication remain necessary.'),
('Owner acceptance','List unresolved criteria.',"""print(*protocol['unresolved'].items(),sep='\\n')""",'Maintenance and safety teams must supply these requirements. The percentile reference does not set an industrial limit.'),
('Readiness','Inspect the supported classification.',"""print(record('readiness_assessment')['maximum_supported'])
figure('readiness')""",'Offline reproduction is supported. Independent and field validation remain unavailable.'),
('Protocol integrity','Check the exact prospective protocol bytes.',"""import hashlib
fingerprint = hashlib.sha256((folder/'prospective_evaluation_protocol.json').read_bytes()).hexdigest()
assert fingerprint == (folder/'protocol.sha256').read_text().strip()
print(fingerprint)""",'The digest identifies the proposed design. It grants no access.'),
('Evidence gaps','Map missing evidence to owners.',"""print(table('evidence_gap_matrix')[['domain','required_owner']].to_string(index=False))
figure('gaps')""",'Log guarantees and intervention requirements remain unresolved. Conceptual stages do not represent completed trials.'),
('Verification','Read the independence test results.',"""print((folder/'automated_tests.txt').read_text().split('---')[-1].strip())""",'The protocol rejects accidental authorization changes. Previous evidence remains sealed.'),
('Mentor review','Confirm the stopping point.',"""print(protocol['status'])
print('Production approved:', record('readiness_assessment')['production_approved'])""",'Stop after Step 15. See the [independence report](../CODEX_NOTEBOOK_06_STEP_15_REPORT.md) and [combined review](../CODEX_NOTEBOOK_06_STEPS_13_15_COMPLETE_REPORT.md).')]
if __name__=='__main__':append(15,sections)
