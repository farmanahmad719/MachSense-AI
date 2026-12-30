"""Grouped diagnostic plots, no inference."""
import numpy as np
import pandas as pd
from matplotlib.figure import Figure
from matplotlib.lines import Line2D
from scripts.operational_review import OP,LOCAL,confirm
COLORS={'LR':'#1b639c','RF':'#ca5529','XGB':'#008575'}
ORDER=[f'{a} {k}/{w}' for a in COLORS for k in 'AB' for w in 'UB']

def save(fig,folder,name):
    (folder/'plots').mkdir(exist_ok=True)
    fig.savefig(folder/'plots'/(name+'.png'),dpi=155,facecolor='white')

def heat(d,fields,title,folder,name):
    fig=Figure(figsize=(13,4.45*len(fields)+.9),layout='constrained')
    fig.suptitle(title,fontsize=15)
    axes=fig.subplots(len(fields),1,squeeze=False).ravel()
    z=d.assign(row='F'+(d.fold+1).astype(str)+' · '+d.hours.astype(str)+'h',
        col=d.algorithm+' '+d.configuration+'/'+d.weight)
    for ax,(field,label,mult,fmt) in zip(axes,fields):
        matrix=z.pivot(index='row',columns='col',values=field).loc[[f'F{i} · {h}h' for i in [2,3] for h in [1,6,12,24]],ORDER]*mult
        v=matrix.to_numpy(float)
        im=ax.imshow(v,aspect='auto',cmap='viridis' if np.nanmin(v)>=0 else 'coolwarm')
        if np.nanmin(v)<0:
            lim=np.nanmax(abs(v));im.set_clim(-lim,lim)
        for (i,j),n in np.ndenumerate(v):
            rgba=im.cmap(im.norm(n))
            ink='white' if np.isfinite(n) and np.dot(rgba[:3],[.3,.6,.1])<.52 else '#182431'
            ax.text(j,i,format(n,fmt) if np.isfinite(n) else 'NA',ha='center',va='center',fontsize=8,color=ink)
        ax.set(xticks=range(12),xticklabels=ORDER,yticks=range(8),yticklabels=matrix.index,title=label)
        ax.tick_params(labelsize=9)
        ax.axhline(3.5,color='white')
        for x in [3.5,7.5]:ax.axvline(x,color='white')
    fig.supxlabel('Evaluation event · horizon     |     Algorithm · feature set / weight (U unweighted, B balanced)',fontsize=10)
    save(fig,folder,name)

def scatter(d,x,y,xlabel,ylabel,folder,name,front=False):
    fig=Figure(figsize=(14,7),layout='constrained')
    axes=fig.subplots(2,4)
    for (i,h),g in d.groupby(['fold','hours']):
        ax=axes[i-1,[1,6,12,24].index(h)]
        for r in g.itertuples():
            if not np.isfinite(getattr(r,y)):continue
            ax.scatter(getattr(r,x),getattr(r,y),marker='o' if r.configuration=='A' else '^',
                edgecolor=COLORS[r.algorithm],facecolor=COLORS[r.algorithm] if r.weight=='B' else 'none',s=46)
            if front and r.front:
                ax.scatter(getattr(r,x),getattr(r,y),marker='s',s=110,facecolor='none',edgecolor='black')
        if not g[y].notna().any():ax.text(.5,.5,'No defined lead',ha='center',transform=ax.transAxes)
        ax.set_title(f'F{i+1} · {h}h · one event')
        ax.grid(alpha=.2)
        ax.tick_params(labelsize=8)
    fig.supxlabel(xlabel)
    fig.supylabel(ylabel)
    fig.suptitle('Blue LR    •    Orange RF    •    Green XGB    |    Circle A, triangle B    |    Filled balanced, open unweighted'+('    |    Square = frontier' if front else ''),fontsize=11)
    save(fig,folder,name)

def timeline(g,i,h,thresholds):
    fig=Figure(figsize=(15,10),layout='constrained')
    axes=fig.subplots(3,4)
    fig.suptitle(f'F{i+1} · {h}h native warning window   |   teal score · dashed threshold · orange raw · purple active · ▼ activation · grey unavailable',fontsize=13)
    for r in g.itertuples():
        ax=axes.flat[ORDER.index(f'{r.algorithm} {r.configuration}/{r.weight}')]
        with np.load(LOCAL/(r.id+'.npz')) as z:
            x,s,a,raw,activation,seg=[z[p] for p in ['minutes','score','active','raw','activation','segment']]
        gaps=np.flatnonzero((np.diff(x)>20/60)|(seg[1:]!=seg[:-1]))+1
        for j in gaps:ax.axvspan(x[j-1],x[j],color='#ced5df',alpha=.65)
        ax.plot(np.insert(x,gaps,np.nan),np.insert(s,gaps,np.nan),lw=.6,color='#197c80')
        for v,c,marker,size in [(raw,'#e88421','.',9),(a,'#6b32b4','s',12),(activation,'black','v',32)]:
            ax.scatter(x[v],s[v],c=c,s=size,marker=marker,zorder=4)
        ax.scatter(x[~np.isfinite(s)],np.zeros(np.isnan(s).sum()),transform=ax.get_xaxis_transform(),marker='|',c='grey')
        t=thresholds[r.id]['threshold']
        ax.axhline(t,lw=1,ls='--',color='#b34228')
        ax.axvline(0,lw=1,color='black')
        lead=f'{r.lead_min:.2f}m' if pd.notna(r.lead_min) else 'NA'
        ax.set_title(f'{r.algorithm} {r.configuration}/{r.weight} · T {t:.4g} · lead {lead}',fontsize=10)
        ax.set_xlim(-60*h,h)
        ax.tick_params(labelsize=8)
    fig.supxlabel('Minutes relative to documented onset at 0 · feature set / weight (U plain, B balanced)')
    fig.supylabel('Native score · independent panel scales')
    save(fig,OP,f'F{i+1}_{h}h')

if __name__=='__main__':
    d=pd.read_csv(OP/'operational_metrics.csv').merge(pd.read_csv(OP/'point_metrics.csv'),validate='1:1')
    t=pd.read_csv(OP/'threshold_summary.csv')
    n=d[d.support=='native'].merge(t[['id','rate','tie_share']],on='id')
    n=n.merge(d[d.support=='common'][['id','warning_fraction','days']].rename(columns={'warning_fraction':'shared','days':'common_days'}),on='id')
    for name,fields in {
        'training':[('rate','Training-normal exceedance (%)',100,'.4f'),('tie_share','Training-normal threshold equality (%)',100,'.3f')],
        'decisions':[('normal_rate','Evaluation-normal exceedance (%)',100,'.3f'),('event_recall','Covered event detected (1) or missed (0)',1,'.0f')],
        'workload':[('workload','Unmatched episodes per monitored day',1,'.2f'),('lead_min','First matched activation lead (minutes)',1,'.2f')],
        'coverage':[('days','Native days',1,'.3f'),('common_days','Common days',1,'.3f'),('warning_fraction','Native warning coverage (%)',100,'.3f'),('shared','Common warning coverage (%)',100,'.3f')],
        'sustained':[('active_before_s','Cumulative observed active seconds',1,'.0f'),('longest_s','Longest continuous active seconds',1,'.0f')],
        'episodes':[(k,k.capitalize()+' episodes',1,'.0f') for k in ['matched','unmatched','unevaluable']]
    }.items():heat(n,fields,'Development folds · native unless labelled common',OP,name)
    scatter(n,'ap','workload','Average precision','Unmatched episodes / monitored day',OP,'ranking')
    for (i,h),g in n.groupby(['fold','hours']):timeline(g,i,h,confirm()['rows'])
