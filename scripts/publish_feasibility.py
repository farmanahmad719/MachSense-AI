"""Build Step 1 review materials from aggregate tables."""
from scripts.failure_feasibility import *
import scripts.failure_feasibility as feasibility
from scripts.notebook06_archive import ROOT, verify
import shutil
import tempfile

if __name__ != '__main__' or Path.cwd().resolve() != ROOT:
    raise RuntimeError('Run as a module from the repository root')
verify()
# Publish a fresh standalone reproduction bundle, never into frozen evidence.
export = Path(tempfile.mkdtemp(prefix='step1-', dir=ROOT / 'reports/failure_prediction'))
original = D
D = export / original
shutil.copytree(original, D, ignore=shutil.ignore_patterns('artifact_integrity_manifest.json'))
feasibility.D = D

import xml.etree.ElementTree as ET
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as dates
import nbformat as nb

read=lambda n: pd.read_csv(D/(n+'.csv'))
write=lambda p,s: Path(p).write_text(s,encoding='utf8')
z=read('horizon_feasibility')
s=read('event_support_summary')
ev=read('event_inventory')
f=read('proposed_temporal_folds')
v=read('historical_verification')
assert v.match.all()
env=json.loads((D/'environment.json').read_bytes())
tests=table('automated_test_summary',[dict(suite=c.get('classname'),status='skipped' if c.find('skipped') is not None else 'failed' if len(c) else 'passed') for c in ET.parse(D/'tests.xml').iter('testcase')])
tests=table('automated_test_summary',pd.crosstab(tests.suite,tests.status).reindex(columns=['passed','failed','skipped'],fill_value=0).reset_index())
assert not tests.failed.sum()
colors=['#11587a','#c04d25','#198475']
plt.rcParams.update({'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.axisbelow':True,'font.size':11,'text.color':'#153449','axes.labelcolor':'#153449'})
figdir=D/'figures'
figdir.mkdir(exist_ok=True)
captions=[]
def start():
    global fig,ax
    fig,ax=plt.subplots(figsize=(9,4.2),layout='constrained')
    ax.grid(axis='y',color='#e2e8ed')
def save(title,note):
    ax.set_title(title,loc='left',weight='bold',fontsize=15,pad=16)
    name=f'figures/{len(captions)+1:02}.png'
    fig.savefig(D/name,dpi=220)
    plt.close(fig)
    captions.append((title,name,note))
def bars(w,label,fmt):
    start()
    w.plot.bar(ax=ax,color=colors,rot=0,width=.75)
    ax.legend(frameon=False,ncol=3,loc='upper left',bbox_to_anchor=(0,1.03))
    ax.set(xlabel='Prediction horizon (hours)',ylabel=label,ylim=(0,w.max().max()*1.32))
    for bar in ax.containers: ax.bar_label(bar,fmt=fmt,padding=2,fontsize=9)
def span(y,l,r,color):
    ax.barh(y,(T(r)-T(l)).total_seconds()/86400,left=dates.date2num(T(l)),height=.34,color=color)
def calendar():
    ax.xaxis_date()
    ax.xaxis.set_major_locator(dates.MonthLocator())
    ax.xaxis.set_major_formatter(dates.DateFormatter('%d %b'))
    ax.set_xlabel('2020  /  calendar time')
    ax.grid(axis='x',alpha=.22)
start()
for i,(a,b) in enumerate([('2020-02-01','2020-06-01'),('2020-06-01','2020-07-11')]):
    span(1-i,a,b,colors[i])
for e in ev.iloc[:3].itertuples():
    y=int(e.partition=='train')
    ax.scatter(T(e.start),y,color='black',marker='D',zorder=5)
    ax.annotate(e.event_id,(T(e.start),y),xytext=(0,16),textcoords='offset points',ha='center')
ax.set(yticks=[0,1],yticklabels=['Validation','Training'],ylim=(-.5,1.6))
calendar()
save('Three documented onsets in development','Bars follow configured split dates. Diamonds locate saved onsets. F2 and F3 straddle June 1, so calendar separation alone gives little evidence of transfer. Bars include outages. F4 stays off the chart.')
for field,factor,title,label,fmt,note in [
('prevalence',100,'Positive prevalence rises with horizon','Eligible rows (%)','%.3f','Positive divided by known targets. Validation exceeds training throughout, making split-specific ranking baselines essential. These are time-sample proportions, sensitive to recording density.'),
('positive',1,'Longer windows add rows around the same failures','Positive rows','%.0f','Counts sum saved ones. Training grows from 661 to 13,767, increasing row support while event diversity stays fixed. Consecutive rows share a label source.'),
]:
    bars(z.pivot(index='hours',columns='split',values=field)*factor,label,fmt)
    save(title,note)
bars(s.pivot(index='Expected_hours',columns='Event',values='positive').rename_axis('hours'),'Positive rows','%.0f')
save('One event supplies every validation positive','Group positive rows by nearest qualifying onset. F2 contributes more than F1 at every horizon, so row weighting favors F2. Different sample cadence and gaps prevent interpreting this as severity.')
bars(z.pivot(index='hours',columns='split',values='imbalance'),'Negatives per positive','%.1f')
save('The one-hour target has the steepest imbalance','Known zeros divided by ones. Training has about 1,278 negatives per positive at one hour, explaining why accuracy rewards silence. Ratios cannot establish alert workload.')
bars(s.pivot(index='Expected_hours',columns='Event',values='Coverage_pct'),'Eligible window time (%)','%.2f')
save('Day-ahead windows lose hours of training history','Sum eligible interval intersections and divide by nominal duration. F1 and F2 lose roughly four and three-and-a-half hours at 24 h. This limits observable lead time. Rounding can hide seconds and feature availability may reduce coverage further.')
start()
for i,r in enumerate(f.drop_duplicates('eval_event').itertuples()):
    span(1-i,r.train_start,r.evaluation_start,colors[0])
    span(1-i,r.evaluation_start,r.evaluation_end,colors[1])
ax.set(yticks=[0,1],yticklabels=['F1 + F2 → F3','F1 → F2'])
calendar()
save('Expanding training history (blue) and evaluation (orange)','Intervals come from proposed calendar cuts. Both evaluation blocks contain a different event, enabling a forward check. Training periods overlap and the horizon purge is smaller than this scale.')
start()
for i,k in enumerate(H):
    ax.barh(i,30-k,left=-30,color=colors[0],height=.54)
    ax.barh(i,k,left=-k,color=colors[1],height=.54)
    ax.barh(i,6,left=0,color=colors[2],height=.54)
ax.axvline(0,color='black')
ax.set(yticks=range(4),yticklabels=[str(k)+' h' for k in H],xlabel='Hours from evaluation start   /   blue eligible · orange removed · green evaluation')
save('Synthetic boundary example  |  exclude the last H hours','Subtract H from a hypothetical cut at zero. Orange starts at equality, preventing a training outcome from reaching evaluation. Longer horizons cost more time. Actual row losses depend on gaps and prior masks.')
start()
counts=read('feature_leakage_audit').decision.value_counts().sort_values()
ax.barh(counts.index,counts,color=colors[0])
ax.bar_label(ax.containers[0],padding=4)
ax.set_xlabel('Registry and policy entries')
save('Feature decisions before fold-specific checks','Count each unique audit name once, including policy examples. Causal candidates dominate, but their selection and reference history still need review. Counts do not measure independent information.')
start()
ax.grid(False)
ax.axis('off')
matrix=[[f'{r.hours} h',f'{r.events_train} / {r.events_validation}',f'{r.min_coverage_pct_train:.2f}%', 'Explore only','Defer'] for r in read('feasibility_decision_matrix').itertuples()]
grid=ax.table(cellText=matrix,colLabels=['Horizon','Events T / V','Min train cover','Modeling','Calibration'],cellLoc='center',bbox=[0,.08,1,.88])
for (i,j),cell in grid.get_celld().items():
    cell.set_edgecolor('white')
    cell.set_facecolor('#153449' if not i else '#ffe4cd' if j==4 or (i,j)==(4,2) else '#e2f1f2')
    if not i: cell.get_text().set_color('white')
save('Feasibility by horizon  |  approval pending','Count contributing training and validation events and take minimum training coverage. Every row has two and one events, respectively. That supports a pipeline experiment only. Judgments reflect evidence limits and do not predict performance.')
md=lambda x:x.to_markdown(index=False,floatfmt='.7g')
metrics="""Use the same scored, eligible rows for numerator and denominator. Report missing predictions and coverage separately, including comparisons on common support. Keep undefined ratios missing.

- **Ranking**. Sweep score cutoffs to trace precision against recall. Average precision is Σ(Pᵢ × ΔRᵢ) in increasing recall order, with equal scores grouped. Compare with that split's prevalence. ROC-AUC is Pr(score⁺ > score⁻) + ½ Pr(tie) over positive-negative pairs. Require both classes for comparative ranking. Many negatives can hide a costly absolute false alarm count.
- **Point decisions**. At a predeclared cutoff before persistence, TP and FP count predicted positives with true labels one and zero. FN and TN count predicted negatives with labels one and zero. Precision = TP/(TP+FP), recall = TP/(TP+FN), specificity = TN/(TN+FP), F1 = 2TP/(2TP+FP+FN), balanced accuracy = (recall+specificity)/2. F1 ignores true negatives. Accuracy alone conceals total failure to warn.
- **Probabilities**. For n valid forecasts pᵢ, Brier = Σ(pᵢ−yᵢ)²/n. Log loss = −Σ[yᵢ ln pᵢ + (1−yᵢ) ln(1−pᵢ)]/n with zero-weight terms zero and a confidently wrong endpoint infinite. Report only for genuine probabilities. Both measure predictive loss, neither alone establishes calibration. One validation onset cannot support independent risk bins or calibration fitting.
- **Operations**. Event recall = distinct detected events / events with positive warning coverage. Also report all documented events and zero-coverage misses separately. Episode precision = matched / (matched + unmatched evaluable episodes). Lead = onset minus first matched activation, undefined for misses. Exposure days = summed clipped monitored interval seconds / 86,400. Workload = unmatched evaluable episodes / exposure days. Repeated alerts can increase episode counts without improving event recall. Report raw counts, coverage and lead per event alongside rates."""
rules=dict(
    objective='Forecast a documented onset in (t,t+H] for H in 1, 6, 12, 24 hours. Only use existing nonmissing labels, outside inclusive active intervals, t+H < split end and t+H ≤ verified log end. Unknown coverage requires abstention. Historical endpoint is provisional.',
    design='From February 1, 2020 expand to May 1 then June 1 at midnight. Evaluate May and then June 1 through July 11 exclusive. Use the May cut to place a full calendar block between evaluation start and F2 while leaving F1 in training. The June cut reproduces the historical split. Report separately. Neither cut establishes independent performance.',
    purge='Fit on rows strictly earlier than cut minus H. Keep each onset, warning interval and active episode together. End evaluation labels strictly before the next cut. Drop a fold if either class or the evaluation event is absent. Reset temporal state at cuts and gaps, require fresh history and report warm-up losses. No extra fixed embargo proposed because training never follows evaluation. Extend exclusion for measured reporting delays or unresolved maintenance recovery before use.',
    inputs='Use only approved as-of sensors and trailing features. Fit imputation, scaling, redundancy filtering, selection, state references and any future estimator solely on the mature training portion of each fold. Freeze before evaluation. Exclude targets, identifiers, timestamps, future or post-event information, unresolved missingness and anomaly scores. Recheck both class counts and monitoring after feature masks.',
    operations='Reuse src/evaluate.py with horizon H. At a fixed approved cutoff require 30 s continuous exceedance. Reset on non-exceedance, missing score, segment change or gap over 20 s. Use activation time, never backdate. Match once to earliest covered onset in (activation, activation+H]. Exclude immature activations. Keep repeated episodes and count each event once. Compare common and native coverage.',
    metrics=metrics,
    restrictions='Step 1 permits no fitting, tuning, calibration, resampling, anomaly changes or later data access. Any follow-up requires a separate decision. Predeclare horizons, costs, action lead requirements and cutoff before evaluating. Do not optimize on F3 or choose a winner from these folds.',
    independence='Notebooks 01–02 explored the broader record. Step 15 exposed aspects of F4 for Global, IF-C and PCA-C only. The later split is locked and historically exposed. Require independently verified maintenance coverage and new prospectively isolated periods or assets with multiple separated episodes across operating regimes, frozen protocol and independent authorization before reliability claims.')
status='PENDING_HUMAN_APPROVAL'
dump('proposed_evaluation_protocol.json',dict(status=status,heldout_locked=True,horizons_hours=H,folds=f.to_dict('records'),**rules))
protocol='# Supervised evaluation draft\n\n**'+status+'**\n\n'+'\n\n'.join('## '+k.title()+'\n\n'+v for k,v in rules.items())+'\n\n'+md(f)
write(D/'proposed_evaluation_protocol.md',protocol)
qa="""What outcome is being forecast?|A future documented onset within H hours. An active failure is already underway, so treating it as a warning rewards late detection and gives a misleading estimate of intervention time.
How does onset matching work?|Descending onset order lets a nearer future event overwrite a farther one. If two warnings overlap, the binary result stays one and attribution goes to the nearest future onset. Real development onsets are more than 24 hours apart.
Why exclude equality at a split?|A failure exactly at the next partition start belongs to that partition. A label ending there would reveal its outcome during training. Equality is acceptable at an inclusive verified log endpoint.
What is unknown about negative labels?|A sensor record can continue after maintenance reporting stops. Missing incidents would turn apparent negatives into false negatives in the documentation. Verify log continuity before interpreting absolute risks.
Why will row accuracy mislead management?|At one hour a silent rule gets about 99.92% training accuracy while detecting zero events. Show missed failures, lead times and alert burden together so the operating trade-off is visible.
Why use elapsed time for coverage?|F1 has 298 one-hour positives and F2 has 363, yet both windows are almost fully covered. Sampling density changes counts. Sum adjacent valid elapsed intervals and exclude outages.
Why are shorter labels audited separately?|The 24-hour maturity mask discards late observations that still have fully observed short outcomes. Restricting every horizon to that mask would alter exposure, prevalence and selection near the boundary.
What makes random cross-validation leak?|Adjacent rows can share almost all rolling inputs and the same future failure. A random fold can reward recognition of a local trajectory. Forward cuts preserve the direction of deployment.
What can the first fold establish?|F1 supplies the only positive training episode. Testing against F2 can reveal a broken pipeline or a failure to transfer, but cannot estimate variability across failure modes.
Why must feature selection be repeated?|A correlation screen on all historical training data includes May behavior. Even without labels, it encodes evaluation distribution in the F1 model. Repeat the screen inside each allowed training window.
Why defer anomaly scores?|A detector or threshold informed by later records leaks information backwards. Future work would need chronological out-of-fold training scores and a fixed scoring contract for subsequent periods.
Can weighting solve the scarcity?|Weights change the objective and sampling changes row frequency. Neither adds new failure mechanisms. Heavy weighting can make the estimator memorize a single pre-failure trajectory.
How does average precision differ from ROC-AUC?|AP weights precision by gained recall and depends on positive prevalence. ROC-AUC measures pair ordering. A small false positive fraction over many normal hours may still create excessive workload.
Why does a persistent alert need its activation time?|A qualifying run can only be recognized after the required duration has elapsed. Backdating to its first sample exaggerates lead time and can credit a warning that only matured after onset.
Why report event recall and episode precision together?|One matched activation can detect the sole validation event. Many unmatched episodes could accompany it. Event recall alone conceals that operational cost.
Can Brier loss justify a calibrated risk score?|An almost always low forecast can have low mean squared error under rare outcomes. Evidence of calibration requires repeated independent outcomes across risk levels and comparable exposure.
What would justify deployment review?|Collect new separated failures and normal exposure, verify log completeness and freeze decisions before prospective evaluation. Check performance across assets and regimes against pre-agreed maintenance response times and alert costs."""
write(export/'CODEX_NOTEBOOK_06_STEP_01_INTERVIEW_PREP.md','# Notebook 06 · Step 1 interview preparation\n\n'+'\n\n'.join(f'## {i}. '+line.replace('|','\n\n') for i,line in enumerate(qa.splitlines(),1)))
base=original.as_posix()+'/'
def section(n):
    return md(read(n))
summary="""**Recommendation — permit exploratory pipeline work only after approval. Defer probability calibration, reliability claims and deployment at all four horizons.** Two training episodes and one validation episode can expose a broken forecasting workflow. With one covered validation event, event recall can only be zero or one. Even distinct documented episodes may share a cause or asset history. Their statistical independence is unverified."""
target="""Anomaly detection flags deviations from a reference distribution. Failure detection identifies a current fault. Failure prediction forecasts an onset. Remaining useful life estimates time until failure, often with censoring. A probability forecast estimates conditional risk given information available at t. A ranking score alone has no guaranteed probability meaning.

Notebook 03 assigns the next strictly future onset by descending overwrite, then tests 0 < time to onset ≤ H. Thus y = 1 for any f in (t,t+H], zero only for a fully observable window without a qualifying documented onset. The full-window mask overrides even known positives. Active [start,end] rows are unavailable because intervention would already be late. The nearest event wins overlapping windows. No historical labels changed.

Notebook 03 masks t+H ≥ B at partition boundary B, and t+H > max sensor timestamp at record end. The saved split report gives 2020-09-01 03:59:50 as that endpoint. The mathematical requirement t+H ≤ G refers to inclusive maintenance coverage. The implementation substitutes the sensor endpoint and has no independent log-gap mask. Reproduction assumes continuous documentation to that proxy. If G or local log coverage is unknown, real risk labels remain unverified. Recording gaps reduce observation time without proving missing maintenance records. Final censoring was checked in code and synthetic tests only."""
temporal="""Compare valid adjacent rows in the same segment at most 20 seconds apart. Pearson correlation of TP2 with the previous reading exceeds 0.94 in both partitions. COMP changes count adjacent unequal switch values, a proxy for operating transitions. Breaks count all excluded adjacent pairs. Adjacent positive pairs share near-identical context, for example 659 pairs among 661 one-hour training positives. Rolling windows reuse measurements, and transitions or outages can mimic precursors. Random splits and shuffled folds would distribute the same episode across both sides. Avoid row-independent confidence intervals."""
features="""The availability and family files cover 814 names despite the reduction report's 856. The missing family is lag features. The selected registry contributes 33 lag names and the redundancy report another nine, consistent with 42 lag checks in final_temporal_causality_summary.csv. Keep this provenance discrepancy open. The reduction summary removes 11 low-availability and 318 redundant columns to reach 527. A historical selection flag never grants fold approval.

The audit combines those 856 names with registry metadata and explicit policy examples. Notebook 04's temporal reports support original measurements available at decision time, positive past lags, trailing rolling and robust statistics, backward changes, recursive past-only EWM, digital transitions and contemporaneous interactions as candidates. Require segment resets, warm-up, valid denominators and actual arrival by t. Reject centered windows and backfill. State deviations, support and reference frequencies require fold-specific training estimates. Investigate state duration and count resets. Missingness and gap flags may encode outages or maintenance practices. Require as-of availability and stability checks. No mixed-partition feature files were loaded or independently replayed.

Prohibit failure_label, all four failure_within_* columns, failure_event_id, next_failure_event_id, time_to_failure and its hours variant, future sensors, future statistics and post-failure information. Keep timestamp, segment_id and dataset_split as metadata. Defer anomaly scores pending chronological out-of-fold generation. A selected registry based on the full training period can leak May structure into the earlier fold."""
results="""Each row uses one partition and one horizon. Eligible = nonmissing saved targets, positive = ones, negative = zeros, unavailable = partition total minus eligible. Prevalence = positive / eligible. Imbalance = negative / positive. Always-negative accuracy = negative / eligible. Ratios are fractions except explicitly marked percentages. Weighting, removing negatives or replicating positives changes row influence without increasing independent event support.

At 1 h, 661 training positives offer the shortest response window and the most severe imbalance. At 6 h, 3,969 positives offer longer lead with nearly complete coverage. At 12 h, 7,939 positives retain similar coverage. At 24 h, 13,767 positives include much more distant history but both training windows lose substantial time. Longer lead may help scheduling, yet the required intervention time is unknown. Keep all four as exploratory hypotheses and flag 24 h for coverage sensitivity. No empirical winner."""
support="""Duration is end minus onset. Hours from split start measure calendar opportunity only. F4 timing comes exclusively from saved event metadata. Its observed coverage remains locked. For F1–F3, assign positive rows to the nearest future onset. Use src/evaluate.py on eligible timestamps. Intersect adjacent same-segment intervals ≤20 seconds with [onset−H,onset) and the maturity limit. Sum seconds / 3,600 for hours, divide by H for coverage, subtract from H and multiply by 60 for missing minutes. Monitored and observed hours coincide here because inputs are already masked. First and last refer to positive samples. Excluding isolated endpoints can lose seconds even in dense windows. These estimates precede any feature or scoring losses."""
checks="""Compare active masks with the event intervals, saved nullable targets with an independent interval calculation including missingness, and positive event IDs with nearest onset. Unavailable counts equal active plus nonactive boundary exclusions. Compare each longer target with the preceding shorter target on their known intersection. The first horizon has no predecessor. Zero inversions imply the full chain on common support. No discrepancy was found conditional on the endpoint assumption."""
folds="""Training starts February 1. Fit timestamps must precede exclusive_maturity_cut. Evaluation runs from evaluation_start inclusive to evaluation_end exclusive with the same maturity rule. Counts come from the corresponding existing split targets after masking. Purged_nonmissing counts additional discarded known labels. The June cut already has historical masking. The May cut removes 29 rows at both 1 and 6 hours because the intervening period contributes no extra known samples. Both classes survive. The initial draft accidentally reused validation counts for the June training side. The corrected generator asserts the June fit and evaluation counts against their respective partition totals. These are label-level feasibility checks only."""
integrity=f"""Branch feature/state-aware-anomaly-detection at {env['git'][1].strip()}. Pre-existing changes include the Step 14 report and untracked historical audit documents. No Git changes were staged. Notebook 06 began as a zero-byte placeholder between completed 01–05 and later evaluation and explainability notebooks. See environment.json for inventory, working status during generation and dependency versions. The audit used Anaconda Python 3.13.5 and {env['packages']}. The default Python 3.12.4 lacked pytest.

The audit used configs/preprocessing_config.json, saved split and event tables, registry reports and Notebook 03 source. Only processed train and validation columns were read for row analysis. Model-ready schema metadata shows just 24 h on 838,521 and 262,665 rows respectively. Processed data has all four horizons on 856,832 and 287,137 rows. Matching 24 h counts alone cannot prove row identity. Raw, combined, test and mixed feature datasets were excluded.

All {len(v)} SHA-256 comparisons matched, including configurations and artifacts for Global, State, IF-A/B/C and PCA-A/B/C and entries in both Step 15 manifests and the Step 16 manifest. Counts include repeated paths across manifests. Historical reports were hashed as bytes. No later observations or label files were opened. The before and final inventories compare notebooks 01–05, configurations, source Python files, models and historical reports. This tests local consistency, without an external signature or independent chain of custody. No detector changes, supervised fitting, threshold search, calibration, resampling or dataset regeneration occurred."""
testnote="""202 passed, 0 failed, 98 skipped. The isolated suite passed 26 checks. Existing suites passed 176. Three suites require fitting anomaly detectors during setup and were skipped. Python file access beneath repository data was blocked during tests and pandas and Arrow parquet readers were disabled. Existing synthetic mock tests do not grant real data access. See tests.xml for cases. This guard covers the exercised Python paths and is not an OS sandbox."""
sections=[('1.1 · Scope and integrity',integrity),('1.2 · Forecast definition',target),('1.3 · Documented history',support+'\n\n'+md(ev)),('1.4 · Warning support',md(s)),('1.5 · Target verification',checks+'\n\n'+section('target_quality_summary')),('1.6 · Imbalance',results+'\n\n'+md(z)),('1.7 · Temporal dependence',temporal+'\n\n'+section('dependency')),('1.8 · Proposed forward checks',folds+'\n\n'+md(f)),('1.9 · Feature eligibility',features+'\n\n'+md(read('feature_leakage_audit').decision.value_counts().reset_index())),('1.10 · Evaluation',metrics),('1.11 · Figures','\n\n'.join(f'### {title}\n\n![{title}]({base}{name})\n\n{note}' for title,name,note in captions)),('1.12 · Guarded regression',testnote+'\n\n'+md(tests)),('1.13 · Decision',summary+'\n\n'+md(read('feasibility_decision_matrix')[['hours','eligible_train','eligible_validation','events_train','events_validation','min_coverage_pct_train','min_coverage_pct_validation']])+'\n\n[Full decision matrix]('+base+'feasibility_decision_matrix.csv)'),('1.14 · Draft protocol',status+'\n\n'+'\n\n'.join(v for k,v in rules.items() if k!='metrics')),('1.15 · Reproduction',f"""[Versioned evidence]({base}) · [Protocol]({base}proposed_evaluation_protocol.md) · [Integrity]({base}artifact_integrity_manifest.json) · [Interview preparation](CODEX_NOTEBOOK_06_STEP_01_INTERVIEW_PREP.md)

This standalone reproduction bundle uses verified Step 1 summaries. Preserve the original manifests and active notebook. Run python -B -m scripts.publish_feasibility from the repository root for a new export.""")]
report=export/'CODEX_NOTEBOOK_06_STEP_01_REPORT.md'
write(report,'# MachSense AI · Notebook 06 · Step 1\n\n'+summary+'\n\n**'+status+'**\n\n'+'\n\n'.join('## '+a+'\n\n'+b for a,b in sections))
book=nb.v4.new_notebook()
cells=book.cells
cells.append(nb.v4.new_markdown_cell('# Notebook 06 · Step 1 · Failure prediction feasibility\n\n'+summary))
def code(x): cells.append(nb.v4.new_code_cell(x))
code(f"""from pathlib import Path
import json
import pandas as pd
from IPython.display import display, Image
root = Path.cwd()
if root.name == 'notebooks':
    root = root.parent
folder = root / '{base}'
def read(name):
    return pd.read_csv(folder / (name + '.csv'))
assert read('historical_verification').match.all()
display(json.loads((folder/'schemas.json').read_text()))""")
for i,(title,body) in enumerate(sections,1):
    cells.append(nb.v4.new_markdown_cell('## '+title+'\n\n'+(body.split('\n\n|')[0] if i!=11 else 'Development evidence only.').replace(']('+base,'](../'+base).replace('](CODEX_','](../CODEX_')))
    if i==11:
        for label,file,note in captions:
            code(f"display(Image(filename=str(folder / '{file}'), width=800))")
            cells.append(nb.v4.new_markdown_cell(note))
    if i in [5,6,8,9,12,13]:
        code({5:"q = read('target_quality_summary')\nassert not q[['active_errors','label_errors','id_errors','inversions']].any().any()\ndisplay(q)",6:"z = read('horizon_feasibility')\nassert (z.eligible == z.positive + z.negative).all()\ndisplay(z)",8:"f = read('proposed_temporal_folds')\nassert f.separate.all()\ndisplay(f)",9:"display(read('feature_leakage_audit').decision.value_counts())",12:"display(read('automated_test_summary'))",13:"display(read('feasibility_decision_matrix'))"}[i])
book.metadata.kernelspec=dict(name='python3',display_name='Python 3',language='python')
for i,c in enumerate(cells): c.id=f'audit-{i:02}'
# Execute the aggregate-only review in an isolated namespace in this interpreter.
from IPython.core.interactiveshell import InteractiveShell
from IPython.utils.capture import capture_output
shell=InteractiveShell.instance()
namespace={}
for j,cell in enumerate((c for c in cells if c.cell_type=='code'),1):
    with capture_output() as output:
        exec(compile(cell.source,'Notebook06','exec'),namespace)
    cell.execution_count=j
    for item in output.outputs:
        cell.outputs.append(nb.v4.new_output('display_data',data=item.data,metadata=item.metadata))
    assert cell.outputs and not output.stderr, (j,output.stderr)
notebook=export/'notebooks/06_failure_prediction.ipynb'
notebook.parent.mkdir()
with notebook.open('x',encoding='utf8') as stream:
    nb.write(book,stream)
nb.validate(nb.read(notebook,as_version=4))
snap=history()
assert snap==json.loads((D/'before.json').read_bytes())
files=[p for p in D.rglob('*') if p.is_file() and p.name!='artifact_integrity_manifest.json']+[notebook,*export.glob('CODEX_NOTEBOOK_06_STEP_01*.md'),*Path('scripts').glob('*feasibility.py')]
dump('artifact_integrity_manifest.json',dict(algorithm='SHA256',unchanged_history=len(snap),historical_checks=len(v),mismatches=0,baseline='before.json',outputs_except_self={p.relative_to(export).as_posix():digest(p) for p in files if p.is_relative_to(export)}, generator_sources={p.as_posix():digest(p) for p in files if not p.is_relative_to(export)}))
print(export)
print(len(cells),len(files),len(snap))

