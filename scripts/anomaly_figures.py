"""Charts from verification outputs and saved summaries only."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image
from scripts.anomaly_audit import OUT, ROOT, h, pd, get, table, preserved

def generate():
    folder=OUT/'plots'
    folder.mkdir()
    plt.rcParams.update({'axes.spines.top':False,'axes.spines.right':False,'font.size':10,'axes.grid':True,'grid.alpha':.2})
    colors=['#12667a','#bb502d','#665ba4']
    inventory=[]
    def plot(name,title,source,note,xlabel,ylabel):
        f,a=plt.subplots(figsize=(9,4.6))
        f.suptitle(title,x=.12,ha='left',fontweight='bold',fontsize=14,color='#163252')
        a.set_title(source,loc='left',fontsize=9)
        yield a
        a.set(xlabel=xlabel,ylabel=ylabel)
        f.text(.12,.025,note,fontsize=9)
        f.tight_layout(rect=(.03,.07,.98,.98))
        path=folder/(name+'.png')
        f.savefig(path,dpi=125)
        plt.close(f)
        with Image.open(path) as im: im.verify()
        inventory.append(dict(file=path.name,title=title,source=source,interpretation=note))
    points=get('validation_scatter')
    for m,color in zip(h.IDS,colors):
        z=points[points.model==m]
        for a in plot(m,m+'  |  Restored score compared with original','Validation • every 80th finite score • primary available',
                      'All finite scores agree exactly in the full replay. Display points overlap.','Original score','Restored score'):
            a.plot(z.original,z.original,color='#b6c4cd',lw=3)
            a.scatter(z.original,z.restored,s=8,color=color)
    def bars(name,title,source,note,v,unit):
        for a in plot(name,title,source,note,'Detector',unit):
            if isinstance(v,pd.Series):
                bars=a.bar(v.index,v,color=colors)
                a.bar_label(bars,fmt='%.4g')
                a.margins(y=.18)
            else:
                v.plot.bar(ax=a,rot=0,color=colors)
                a.legend()
    score=get('score_parity').set_index('model')
    bars('errors','Absolute score error','Full validation • primary and diagnostic share the same scores',
        'Every error is zero. Both the maximum and mean are zero for each detector.',score.max_error,'Maximum absolute error')
    seq=get('batch_sequential_parity')
    chunk=get('chunked_alert_parity')
    for name,title,df in [('single','Single-row replay',seq),('chunks','All chunk sizes',chunk)]:
        bars(name,title,'Synthetic and validation fixtures • active flags and decisions',
            'All rows agree. Bounded fixtures do not establish live feature parity.',
            df.groupby('model').apply(lambda z:100*(1-(z.alert_changes+z.decision_changes).sum()/z.rows.sum()),include_groups=False),'Agreement (%)')
    trace=get('alert_state_transition_tests').query("fixture=='synthetic' and model=='Global'")
    for a in plot('timeline','Qualification and interruption','Synthetic Global • primary • the same transitions occurred for IF-C and PCA-C',
                  '30 s qualifies. Missing rows at 50 and 170 s interrupt activity. Segment changes at 130 s.','Elapsed clock time (s)','Exceedance duration (s)'):
        for color,(state,z) in zip(colors,trace.groupby('state')):
            a.scatter(z.seconds,z.elapsed.fillna(-4),s=64,color=color,label=state)
        a.axhline(30,ls='--',color='gray')
        a.set_yticks([-4,0,10,20,30,40],['Missing','0','10','20','30','40'])
        a.legend(loc='center right')
    from src.anomaly_alerts import AlertStream
    demo=h.read(OUT/'synthetic_example.json')['rows'][0]
    stream=AlertStream('Global','fixture')
    times=[0,10,20,30,51,61,71,81]
    elapsed=[stream.update(dict(demo,timestamp=(pd.Timestamp('2000-01-01')+pd.Timedelta(seconds=i)).isoformat()),'fixture')['elapsed_exceedance_seconds'] for i in times]
    h.check(elapsed==[0,10,20,30]*2,'gap reset')
    for a in plot('gap','Continuity across a recording gap','Synthetic Global • primary • constant score above cutoff',
                  'A 21-second gap resets an active run. The first new sample starts at zero.','Time (s)','Exceedance duration (s)'):
        for i in [0,4]:a.plot(times[i:i+4],elapsed[i:i+4],'-o',color=colors[0])
        a.axvspan(30,51,color=colors[1],alpha=.15)
        a.axhline(30,color='gray',ls='--')
    b=get('computational_benchmark')
    src='Validation inputs • warm process • one machine • median, excludes streaming'
    bars('size','Registered file sizes','Original local files • immutable references','The forest is the largest. File size does not measure process memory.',
         get('serialization_verification').set_index('model').bytes,'Artifact bytes')
    for op,title,note in [('fresh_load','Fresh engine construction','Includes verification and deserialization. OS caches may be warm.'),
                          ('one','One model-ready observation','IF-C has the highest median latency. Transport is excluded.')]:
        bars(op,title,src,note,b[b.operation==op].set_index('model').median_s*1000,'Milliseconds')
    rates=b[b.operation=='batch'].pivot(index='model',columns='n',values='rows_per_s')
    bars('throughput','Throughput for 2,048 rows',src,'Global leads in this workload. Scoring includes output records.',rates[2048],'Rows/s')
    bars('scaling','Batch size and throughput',src,'Larger batches amortize request overhead. Legend gives rows per call.',rates,'Rows/s')
    comp=preserved('aligned_validation_test_comparison')
    comp=comp[comp.scenario=='primary_full']
    for metric,title,unit,note in [('roc_auc','ROC area','Area','All three ranking areas rose. Points overlap in time.'),
        ('average_precision','Average precision','AP','PCA-C has the highest recorded F4 AP. Event evidence is sparse.'),
        ('lead_seconds','First matched lead','Seconds','IF-C activated earliest in each period. Lead does not measure duration.'),
        ('Unmatched_episodes_per_monitored_day','Review workload','Unmatched / monitored day','Global has the lowest F4 burden. Unmatched alerts need review.')]:
        bars(metric,title,'Saved Step 15 comparison • primary available • one eligible event per period',note,
            comp[comp.metric==metric].set_index('model')[['validation','test']],unit)
    val=pd.read_csv(ROOT/h.MC/'matched_episode_details.csv').query("scenario=='primary_full'").groupby('model').post_seconds.max()
    test=preserved('candidate_assessment').set_index('model').longest_s
    bars('duration','Longest matched activity','Saved Step 14 and 15 summaries • primary available • F3 and F4',
         'IF-C peaked at 30 seconds on F4. No F4 match sustained five minutes.',
         pd.DataFrame(dict(validation=val,test=test)),'Seconds after activation')
    table('figure_index',inventory)

if __name__=='__main__':
    generate()
