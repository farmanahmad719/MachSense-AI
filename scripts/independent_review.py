"""Metadata-only prospective planning. No inference, model or data loaders."""
import json,hashlib
from matplotlib.figure import Figure
from matplotlib.patches import FancyBboxPatch
from scripts.review_sections import IND,FORM,OP,ROOT,read,write,require,digest,verify_seal
from scripts.operational_plots import save

STATUS='PENDING_INDEPENDENT_DATA_AND_HUMAN_APPROVAL'
UNRESOLVED=['minimum_actionable_warning','maximum_unmatched_workload','required_detection',
    'minimum_monitoring_availability','missed_failure_cost','inspection_cost',
    'response_procedure','log_reporting_guarantee','safety_responsibility']
PROHIBITED=['heldout_access','training','selection','calibration','adaptation','operational_use','deployment','new_data_access']
def classification(isolated,approved,exposed):
    return 'ELIGIBLE_FOR_SEPARATE_REVIEW' if isolated and approved and not exposed else 'INDEPENDENT_VALIDATION_NOT_AVAILABLE'

def protocol():
    return dict(version='1.0',status=STATUS,decision=classification(False,False,True),
        provenance=dict(project='MachSense AI / MetroPT-3',base_commit='832b1e3a1a61107c7544adbed7f9fa0a47cd3d71',
            step13=digest(OP/'artifact_integrity_manifest.json'),step14=digest(FORM/'artifact_integrity_manifest.json')),
        historical_exposure=['F1 training','F2 evaluation then training','F3 development evaluation',
            'earlier broad EDA','separate historical anomaly review of final event'],
        unresolved={k:None for k in UNRESOLVED},heldout_access=False,
        authorized=['metadata_review','protocol_design'],prohibited=PROHIBITED,
        future_data=dict(collected=False,source='new isolated asset or future chronological period',
            required=['custodian and provenance','asset IDs','units and sensor schema','clock synchronization and receipt times',
              'sampling and missingness','maintenance log completeness and gaps','adjudicated onset and release times',
              'independent event and asset counts','regime and intervention history']),
        freeze=['model ID, version and digest','ordered features, units and preprocessing hashes','training-only threshold and reference digest',
                'score direction and missing policy','horizons and eligibility','episode policy','metrics, uncertainty and acceptance criteria','code and runtime'],
        evaluation=dict(horizons_hours=[1,6,12,24],maturity='t+H < B and t+H <= verified log end, no gaps',
            reference='frozen training-normal Q0.99 linear, strict >',persistence_s=30,max_gap_s=20,
            resets=['unavailable','segment','asset','partition','non-exceedance','excessive gap'],
            matching='earliest covered event in (activation, activation+H], activation never backdated',
            metrics=['ranking','point confusion','coverage','event recall','episode precision','lead','sustained span','unmatched per monitored day','latency']),
        human_approval=['asset owner and data custodian','maintenance lead','independent evaluator','safety authority'],
        audit=['immutable access ledger','freeze before unblinding','input and output SHA-256 manifests','independent reproduction'])

def canonical(p):
    return (json.dumps(p,sort_keys=True,separators=(',',':'),allow_nan=False,ensure_ascii=False)+'\n').encode()

def validate(p):
    expected=protocol()
    require(canonical(p)==canonical(expected),'unapproved protocol content')
    return True

def verify_protocol():
    p=IND/'prospective_evaluation_protocol.json'
    require(p.read_bytes()==canonical(read(p)) and digest(p)==(IND/'protocol.sha256').read_text().strip(),'digest')
    return validate(read(p))

def diagram(name,title,items,concept=False):
    fig=Figure(figsize=(12,4),layout='constrained')
    ax=fig.subplots()
    ax.axis('off')
    ax.set(xlim=(0,len(items)),ylim=(0,1))
    ax.text(.03,.9,title,fontsize=16,weight='bold',color='#19334a')
    ax.text(.03,.8,'PROPOSED ONLY   /   separate approval required' if concept else 'HISTORICAL METADATA   /   no final-partition access',color='#846023' if concept else '#14665c',fontsize=10)
    for j,(label,body) in enumerate(items):
        ax.add_patch(FancyBboxPatch((j+.045,.12),.88,.52,boxstyle='round,pad=0.015',fc='#f9eee0' if concept else '#e1f1f0',ec='none'))
        ax.text(j+.105,.52,f'{j+1:02}   {label}',fontsize=11,weight='bold',color='#133d52')
        ax.text(j+.105,.39,body,va='top',fontsize=10,linespacing=1.45)
        if j<len(items)-1:ax.annotate('',xy=(j+1.045,.36),xytext=(j+.925,.36),arrowprops=dict(arrowstyle='->'))
    save(fig,IND,name)

def figures():
    diagram('history','Historical exposure by chronological partition',[
        ('Feb–Apr','F1 supplies training\nfor both folds.'),('May','F2 evaluated first,\nthen used for training.'),
        ('Jun–Jul 10','F3 evaluated in\nthe second fold.'),('Final partition','Prior EDA and anomaly\nreview limit novelty.\nSupervised lock remains.')])
    diagram('prospective','Future validation sequence',[
        ('Preregister','Appoint custodian.\nAgree limits and costs.'),('Freeze','Sign artifacts and\nrestrict access.'),('Observe','Shadow new assets or\nperiods. Log outages.'),('Adjudicate','Wait for verified logs.\nReview once. Audit.')],True)
    diagram('readiness','Evidence required to advance · current ceiling is stage 2',[
        ('Research','Exploratory rankings\nand fixed policies.'),('Offline','Current evidence\nReproducible replay.'),('Independent','Missing isolated assets\nor later event cohorts.'),('Operational','Missing field trials,\nresponse plan and\nsafety acceptance.')],True)
    for name,title,cols,rows,values,labels in [
        ('support','Documented development events · F2 is reused',['Fold 1 train','Fold 1 evaluation','Fold 2 train','Fold 2 evaluation'],['F1','F2','F3'],[[1,0,1,0],[0,1,1,0],[0,0,0,1]],['—','Used']),
        ('gaps','Evidence availability · qualitative review',['Offline replay','Independent study','Field acceptance'],['Artifact reproduction','Documented events','Actionable duration','Owner workload limit','Safety approval'],[[2,0,0],[1,0,0],[0,0,0],[0,0,0],[0,0,0]],['Missing','Limited','Verified'])]:
        fig=Figure(figsize=(10,4),layout='constrained')
        ax=fig.subplots()
        ax.imshow(values,cmap='GnBu',aspect='auto',alpha=.6)
        for i,row in enumerate(values):
            for j,v in enumerate(row):ax.text(j,i,labels[v],ha='center',va='center')
        ax.set(xticks=range(len(cols)),xticklabels=cols,yticks=range(len(rows)),yticklabels=rows,title=title)
        save(fig,IND,name)

if __name__=='__main__':
    for folder in [OP,FORM]:verify_seal(folder)
    IND.mkdir(parents=True,exist_ok=True)
    data=protocol()
    validate(data)
    p=IND/'prospective_evaluation_protocol.json'
    with p.open('xb') as f:f.write(canonical(data))
    with (IND/'protocol.sha256').open('x') as f:f.write(digest(p))
    verify_protocol()
    write(IND/'readiness_assessment.json',dict(scope='all 96 development configurations',research_artifacts=True,
        maximum_supported='REPRODUCIBLE_OFFLINE_CANDIDATE',independently_validated=False,
        operationally_validated=False,production_approved=False,heldout_access=False,status=STATUS))
    figures()
    print(data['decision'],digest(p))
