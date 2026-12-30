"""Step 14. Compare sealed evidence only."""
from itertools import combinations
import numpy as np
import pandas as pd
from scripts.review_sections import verify_seal
from scripts.operational_freeze import OP,FORM,ROOT,BASE,SPEC,read,digest,write,require
from scripts.operational_plots import heat,scatter,save,COLORS
from matplotlib.figure import Figure

KEY=['algorithm','fold','hours','configuration','weight']
MEASURES=['ap','prevalence','lift','ratio','auc','precision','recall','event_recall','episode_precision','lead_min',
          'longest_s','active_before_s','workload','days','warning_fraction','normal_rate','coverage','bytes','train_s','throughput']
def matrix():
    r=pd.read_csv(BASE/'ranking_comparison/v1/comparison.csv')
    p=pd.read_csv(OP/'point_metrics.csv')
    o=pd.read_csv(OP/'operational_metrics.csv')
    t=pd.read_csv(OP/'threshold_summary.csv')
    d=o.merge(p,on=['id','support']+KEY,validate='1:1').merge(
        r[['id','train_n','train_pos','train_events','bytes','train_s','throughput','score_s']],on='id',validate='m:1').merge(
        t[['id','threshold','tie_share','rate','modal_share']],on='id',validate='m:1')
    require(len(d)==192 and d.groupby('support').id.nunique().to_dict()=={'common':96,'native':96}
        and not d.duplicated(KEY+['support']).any(),'grid')
    require((d.scored==d.tp+d.fp+d.fn+d.tn).all() and (d.episodes==d.matched+d.unmatched+d.unevaluable).all(),'denominator')
    d['population']=np.where(d.support=='native',d.configuration,'intersection')
    d['rank_gain']=d.lift>1e-12
    d['gain_without_detection']=d.rank_gain & d.detected.eq(0)
    return d.sort_values(['support']+KEY).reset_index(drop=True)

def relative(a,b):
    return (b-a)/a.where(a>0)

def paired(d):
    chunks=[]
    for field in KEY:
        idx=['support']+[x for x in KEY if x!=field]
        for left,right in combinations(sorted(d[field].unique()),2):
            a,b=[d[d[field]==val].set_index(idx).sort_index() for val in [left,right]]
            require(a.index.is_unique and a.index.equals(b.index),'pairing')
            delta=b[MEASURES]-a[MEASURES]
            frac=relative(a[MEASURES],b[MEASURES])
            delta=delta.add_prefix('delta_').join(frac.add_prefix('relative_'))
            delta['axis']=field
            delta['left_id']=a.id
            delta['right_id']=b.id
            delta['contrast']=str(right)+' minus '+str(left)
            delta['same_evaluation_rows']=False if field in ['hours','fold'] else ((a.population==b.population))
            chunks.append(delta.reset_index())
    return pd.concat(chunks,ignore_index=True)

def frontier(g,directions):
    v=g[list(directions)].to_numpy(dtype=float)*np.array(list(directions.values()))
    good=np.isfinite(v).all(axis=1)
    values=[]
    for i,row in enumerate(v):
        dominates=good & (v>=row).all(axis=1) & (v>row).any(axis=1)
        values.append((not dominates.any(),','.join(g.id[dominates])) if good[i] else (None,'incomplete'))
    return pd.DataFrame(values,index=g.index,columns=['front','dominated_by'])

def pareto(d):
    rule=read(FORM/'objectives.json')
    rows=[]
    for _,g in d.groupby(rule['groups']):
        require(g.scored.nunique()==1 and g.exposure_s.nunique()==1,'incompatible populations')
        a=g.join(frontier(g,rule['primary']))
        b=g[g.detected==1]
        a=a.join(frontier(b,rule['conditional_detected_only']).add_prefix('conditional_'))
        a.loc[a.detected==0,'conditional_dominated_by']='undefined lead on miss'
        rows.append(a)
    return pd.concat(rows).sort_index()

def benchmark(d):
    base=pd.read_csv(SPEC/'naive_baseline_comparison.csv')
    cols=['constant_ap','constant_roc_auc','accuracy','precision','recall','specificity','f1','balanced_accuracy','episodes','matched','unmatched','unmatched_per_day','event_recall','episode_precision','lead_seconds','days','train_prevalence']
    b=d.copy()
    b['refset']=np.where(b.support=='common','B',b.configuration)
    b=b.merge(base.rename(columns={'configuration':'refset',**{x:'ref_'+x for x in cols}})[['fold','hours','refset']+['ref_'+x for x in cols]],on=['fold','hours','refset'],validate='m:1')
    np.testing.assert_allclose(b.days,b.ref_days)
    np.testing.assert_allclose(b.prevalence,b.ref_constant_ap)
    b['ref_train_prevalence']=b.train_pos/b.train_n
    b['delta_accuracy']=b.accuracy-b.ref_accuracy
    b['delta_event_recall']=b.event_recall-b.ref_event_recall
    b['delta_workload']=b.workload-b.ref_unmatched_per_day
    b['delta_auc']=b.auc-b.ref_constant_roc_auc
    return b

def generate():
    verify_seal(OP)
    d=matrix()
    n=d[d.support=='native']
    c=d[d.support=='common']
    pairs=paired(d)
    f=pareto(d)
    for name,df in [('decision_matrix',n),('common_matrix',c),('paired_comparisons',pairs),
                    ('event_transfer_analysis',pairs[pairs.axis=='fold']),('benchmark_comparison',benchmark(d)),('pareto_analysis',f)]:
        df.to_csv(FORM/(name+'.csv'),index=False)
    anomaly=pd.read_csv(ROOT/'reports/model_comparison/operational_comparison.csv').query("scenario=='primary_full'")
    require(len(anomaly)==8,'context')
    anomaly.to_csv(FORM/'anomaly_context.csv',index=False)
    diag=pd.read_csv(BASE/'steps_10_12/v1/scores.csv')
    modes=n[['id','event','lift','detected','ties','unavailable','window_raw','matched','longest_s','rate','normal_rate']].merge(diag[['id','mode_share']],on='id')
    modes['dominant99']=modes.mode_share>=.99
    modes['raw_without_activation']=(modes.window_raw>0)&(modes.detected==0)
    modes['rate_shift']=modes.normal_rate-modes.rate
    modes['isolated_only']=(modes.detected==1)&(modes.longest_s==0)
    modes.to_csv(FORM/'failure_mode_analysis.csv',index=False)
    write(FORM/'research_decision.json',dict(status='INSUFFICIENT_INDEPENDENT_EVIDENCE',selection=None,
        step13=digest(OP/'artifact_integrity_manifest.json'),objectives=digest(FORM/'objectives.json'),
        candidates=len(n),production_approved=False))
    plots(n,c,pairs,f)
    verify_seal(OP)

def plots(n,c,pairs,f):
    heat(c,[('detected','Shared timestamps · 1 detected, 0 missed',1,'.0f')],'One covered event per run',FORM,'detection')
    grouped=n.groupby(['algorithm','fold','hours']).agg(hits=('detected','sum'),load=('workload','median')).reset_index()
    fig=Figure(figsize=(10,5),layout='constrained')
    for ax,field,title in zip(fig.subplots(2,1),['hits','load'],['Detections / four variants','Median unmatched episodes per day']):
        m=grouped.pivot(index='algorithm',columns=['fold','hours'],values=field)
        ax.imshow(m,aspect='auto',cmap='Blues',alpha=.55)
        for (i,j),value in np.ndenumerate(m.values):ax.text(j,i,f'{value:.2f}',ha='center',va='center')
        ax.set(yticks=range(3),yticklabels=m.index,xticks=range(8),xticklabels=[f'F{i+1} · {h}h' for i,h in m.columns],title=title)
    fig.suptitle('Native populations · one event per fold')
    save(fig,FORM,'heatmap')
    heat(n,[('lift','AP minus prevalence',1,'.4f'),('event_recall','Detection, one covered event per run',1,'.0f')],'Native ranking and event matrix',FORM,'matrix')
    heat(n,[('coverage','Scored / eligible (%)',100,'.3f'),('days','Monitored days',1,'.3f'),('warning_fraction','Warning coverage (%)',100,'.2f')],'Native availability',FORM,'coverage')
    heat(n,[('bytes','Bundle KiB',1/1024,'.1f'),('throughput','Thousand rows per second',.001,'.0f'),('train_s','Training seconds',1,'.2f')],'Historical measurements',FORM,'cost')
    scatter(n,'lift','detected','AP minus prevalence','Detected (one event)',FORM,'gain')
    scatter(n,'workload','lead_min','Unmatched episodes / day','Lead among detections (minutes)',FORM,'lead')
    scatter(f[f.support=='common'],'workload','longest_s','Unmatched episodes / day · common support','Longest active seconds · four-objective projection',FORM,'pareto',True)
    for field,name in [('configuration','features'),('weight','weights'),('fold','transfer')]:
        sub=pairs[(pairs.axis==field)&(pairs.support=='common')]
        fig=Figure(figsize=(12,6),layout='constrained')
        axes=fig.subplots(2,2)
        for ax,(metric,label) in zip(axes.flat,[('lift','AP lift'),('event_recall','Event recall'),('workload','Unmatched / day'),('longest_s','Longest seconds')]):
            for j,(alg,g) in enumerate(sub.groupby('algorithm')):
                g=g.sort_values(['hours','left_id'])
                ax.scatter(np.arange(len(g))+j*.16,g['delta_'+metric],label=alg,color=COLORS[alg],alpha=.75)
            ax.axhline(0,color='grey',lw=.8)
            ax.set(xticks=[1.6,5.6,9.6,13.6],xticklabels=['1h','6h','12h','24h'],title=label)
        axes[0,0].legend(fontsize=8)
        fig.suptitle({'configuration':'Temporal minus raw','weight':'Unweighted minus balanced','fold':'F3 minus F2 · different histories and outcomes'}[field]+' · shared A/B rows within fold and horizon')
        save(fig,FORM,name)
    fig=Figure(figsize=(12,6),layout='constrained')
    axes=fig.subplots(2,3)
    for i in [1,2]:
        for ax,(metric,label) in zip(axes[i-1],[('detected','Detections / 4 variants'),('workload','Median unmatched / day'),('lift','Median AP lift')]):
            for alg,g in n[n.fold==i].groupby('algorithm'):
                b=g.groupby('hours')[metric]
                ax.plot(range(4),b.sum() if metric=='detected' else b.median(),'.-',label=alg,color=COLORS[alg])
            ax.set(xticks=range(4),xticklabels=['1h','6h','12h','24h'],title=f'F{i+1} · {label}')
    axes[0,0].legend()
    fig.suptitle('Family and horizon sensitivity · one event per row, native support')
    save(fig,FORM,'families')

if __name__=='__main__':generate()

