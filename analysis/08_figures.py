import json,pandas as pd,numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
plt.rcParams.update({'font.family':'Arial','font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.titlesize':10,'axes.titleweight':'bold','axes.titlelocation':'left','savefig.dpi':300,'pdf.fonttype':42})
R=json.load(open('hasil/part_a.json'));L={k:json.load(open(f'hasil/locked_{k}.json')) for k in('B1','B2','B3')};A,W,G='#B7791F','#7B1E3A','#6b7280'
def save(f,n):f.tight_layout();f.savefig(f'naskah/gambar/{n}.png');f.savefig(f'naskah/gambar/{n}.pdf');plt.close(f)
# 1
f,a=plt.subplots(1,2,figsize=(7.4,3.2));q=pd.read_csv('hasil/quantiles.csv');y=pd.read_csv('hasil/yearly.csv')
a[0].plot(q.arrest_first/60,q.q*100,c=A,lw=2,label='Coded as arrest at once');a[0].plot(q.late/60,q.q*100,c=W,lw=2,label='First coded as something else');a[0].axvline(8,c=G,lw=.8,ls=':');a[0].set(xlim=(0,20),ylim=(0,100),xlabel='Minutes since the incident was created',ylabel='Incidents with a unit on scene (%)',title='A');a[0].text(8.2,6,'8 min',color=G,fontsize=8);a[0].legend(frameon=False,fontsize=8,loc=(.36,.28))
a[1].plot(y.year,y.late*100,c=W,lw=2,marker='o',ms=3,label='Final arrest code');a[1].plot(y.year,y.deaths_late*100,c=A,lw=1.6,marker='s',ms=3,label='Pronounced dead on scene');a[1].plot(y.year,y.deaths_never*100,c=G,lw=1.4,marker='^',ms=3,label='Pronounced dead, never coded arrest');a[1].set(ylim=(0,45),xlabel='Year',ylabel='First coded as something else (%)',title='B');a[1].legend(frameon=False,fontsize=7.5,loc=(.03,.40));save(f,'Figure1')
def forest(ax,rows,xl):
    for i,(l,r,c) in enumerate(rows[::-1]):
        if r is None:ax.text(xl[0],i,l,fontsize=8.5,fontweight='bold',va='center',ha='right',transform=ax.get_yaxis_transform() if 0 else ax.transData);continue
        ax.plot([r['lo'],r['hi']],[i,i],c=c,lw=1.8);ax.plot(r['ratio'],i,'o',c=c,ms=5);ax.text(xl[1],i,f"{r['ratio']:.2f} ({r['lo']:.2f}–{r['hi']:.2f})",va='center',ha='left',fontsize=8)
    ax.axvline(1,c=G,lw=.8);ax.set_yticks(range(len(rows)),[l if r else '' for l,r,c in rows[::-1]]);ax.set_xlim(*xl);ax.set_ylim(-.6,len(rows)-.4);ax.set_xscale('log');t=[1,1.2,1.4,1.6,1.8];ax.set_xticks([k for k in t if k<xl[1]],[f'{k:g}' for k in t if k<xl[1]]);ax.minorticks_off();ax.tick_params(axis='y',length=0);ax.set_xlabel('Ratio of response times (95% CI)')
f,a=plt.subplots(1,2,figsize=(7.4,3.1))
forest(a[0],[(f'Severity {s}',R[f'sev:{s}'],W if s>1 else A) for s in range(1,8)],(.97,1.95));a[0].set_title('A')
forest(a[1],[('Unconscious',R['group:unconscious'],W),('Unknown problem',R['group:unknown'],W),('Breathing, choking',R['group:breathing'],W),('Other medical',R['group:other medical'],W),('Injury or other',R['group:injury or other'],W),('All but unconscious',R['no_unc'],G),('All late-coded',R['main'],G)],(.97,1.75));a[1].set_title('B');save(f,'Figure2')
f,a=plt.subplots(figsize=(6.6,3))
forest(a,[('New York, final arrest code (seen)',R['main'],G),('New York, pronounced dead (seen)',R['deaths'],G),('San Francisco, dead on scene (seen)',R['sf:2'],G),('B1  New York, choking',L['B1'],W),('B2  New York, unconscious at the start',L['B2'],W),('B3  San Francisco, emergency transport',L['B3'],W)],(.97,1.95));save(f,'Figure3')
f,a=plt.subplots(1,2,figsize=(7.4,3));h=pd.read_csv('hasil/hourly.csv');a[0].plot(h.H,h.late*100,c=W,lw=2,marker='o',ms=3);a[0].set(ylim=(20,40),xticks=range(0,24,4),xlabel='Hour of day',ylabel='First coded as something else (%)',title='A')
c=pd.read_csv('hasil/calls_per_arrest.csv',index_col=0);N=dict(UNC='Unconscious',UNKNOW='Unknown',DIFFBR='Difficulty breathing',STATEP='Status epilepticus',CARDBR='Chest pain, breathing',CARD='Cardiac condition',INJURY='Injury');c=c.loc[list(N)].sort_values('calls_per_arrest');a[1].barh([N[i] for i in c.index][::-1],c.calls_per_arrest[::-1],color=A,height=.6)
for i,v in enumerate(c.calls_per_arrest[::-1]):a[1].text(v+8,i,f'{v:.0f}',va='center',fontsize=8)
a[1].set(xlabel='Calls for each arrest found, 2021 to 2026',title='B',xlim=(0,880));save(f,'Figure4')
