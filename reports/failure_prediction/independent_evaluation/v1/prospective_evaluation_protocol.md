# Prospective protocol v1 · PENDING_INDEPENDENT_DATA_AND_HUMAN_APPROVAL

This design grants no data access. [Canonical JSON](prospective_evaluation_protocol.json) · [Digest](protocol.sha256) · [Acceptance form](operational_acceptance_template.md)

## Before collection or unblinding

Obtain independent written access permission and appoint a data custodian. Register assets, site, operating envelope, source systems, acquisition dates, units, calibrations, maintenance practices and reporting delays. Separate future assets or later periods from design data. Record exclusions before outcomes. Check duplicates and overlapping intervals across assets. Keep the current final partition locked.

Define each failure type, onset source, uncertain onset handling, maintenance start and verified release timestamp. Adjudicate duplicates and recurrent failures consistently. Record interventions that could prevent a failure. Require complete maintenance reporting through each outcome window and explicit coverage gaps. Never infer reporting completeness from sensor uptime. Plan independent event and asset support around required precision, anticipated rates, clustering, follow-up and the owner’s loss tolerance.

Freeze exactly identified models, input order, transformations, versions, training references, thresholds, abstention policy, software and analysis code. Sign SHA-256 manifests and the acceptance form before exposure. Name each intended 1, 6, 12 or 24-hour target and multiplicity policy in advance. Disable automatic updates and restrict outcome access until maturity.

## Shadow monitoring and evaluation

Use event and receipt timestamps on synchronized clocks. Record latency, drift, duplicate handling, sampling cadence and sensor dropouts. Define allowed lateness before the trial. Use only measurements available at decision time. Preserve missing scores and reason codes. Keep retrospective exclusions separate from live actions. Start with supervised shadow logging without automatic control.

Apply the frozen training-negative linear 99th percentile with strict exceedance and the original higher-first direction. Require 30 continuous seconds, adjacent gaps ≤20 seconds, no backdating. Reset on asset, split or segment change, unavailable or non-exceeding values and excess gaps. Log episode starts, active intervals and cessation. Record delayed messages and actual operator actions.

Evaluate a row only with verified outcomes through t+H and t+H strictly before partition end. Measure adjacent valid exposure, warning-window intersection and active spans. Match a mature episode once to the earliest eligible onset in (activation, activation+H]. Count each covered event once. Report zero and partial coverage separately, AP versus prevalence, ROC area, point confusion counts, event recall, episode precision, lead, sustained duration, unmatched episodes per monitored day and latency. Review unmatched episodes with maintenance staff before attribution.

Report by asset, regime, event and horizon with prespecified uncertainty methods. Preserve abstentions and weak results. Have an independent reviewer reproduce the evidence from immutable manifests, access logs and the frozen code. Decide against the owner’s preregistered conditions once. Any change requires a new version and fresh data.

## Future development outside the isolated trial

Use earlier assets or periods for expanding-window splits grouped by complete event windows. Purge immature boundaries. Tune only in inner chronological folds, measure transfer in untouched outer folds and reserve a different period for any future probability mapping and its verification. Hold out entire assets to study transfer. Track sensor, prevalence and workload drift over time without automatic adaptation. A failed study cannot become a development set and remain an independent test.
