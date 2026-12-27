"""Robustness for Part B (declared), ecological analysis (declared), calls per arrest (exploratory). usage: 07_robust.py B1|B2|B3|eco|ppv"""
import sys,json
from lib import *
from importlib import import_module
m=import_module('04_locked_tests');k=sys.argv[1];R={}
def fam(d,H):
    d=d.assign(one='1',yy=d.y.astype(str),zy=d.zipcode+d.y.astype(str),zmh=d.zipcode+H.dt.strftime('%Y%m')+(H.dt.hour//4).astype(str))
    for n,g in dict(none='one',year='yy',zip_year='zy',zip_month_block='zmh').items():R[n]=ratio(d,x='x',g=g)
    lo,hi=d.resp.quantile([.01,.99]);R['winsor']=ratio(d.assign(resp=d.resp.clip(lo,hi)),x='x');md=d.groupby('x').resp.median();R['median_diff_s']=float(md[1]-md[0])
if k=='B1':
    r=m.prep(m.rd('b1'));d=valid(r);d['x']=(d.sev>1)*1;fam(d,d.t);R['raw']=len(r)
    for a,b in[(2005,2012),(2013,2019),(2021,2026)]:R[f'{a}-{b}']=ratio(d[d.y.between(a,b)],x='x')
    R['first_codes']=d[d.x==1].initial_call_type.value_counts().head(8).to_dict()
if k=='B2':
    r=m.prep(m.rd('b2'));u=valid(r);a=valid(nyc());a=a[a.initial_call_type.isin(ARR)];d=pd.concat([u,a]).drop_duplicates('incident_id');d['x']=(d.ini=='unconscious')*1;fam(d,d.t);R['raw']=len(r)
    R['unc_total']=int(d.x.sum());R['unc_final_arrest']=int((d[d.x==1].finarr).sum());R['unc_died']=int((d[d.x==1].dispo=='83').sum());R['arrest_first_total']=int((d.x==0).sum())
if k=='B3':
    z=m.sf(m.rd('b3'));R['raw']=len(z);z=z[(z.fp=='3')&z.op.isin(['2','3','E'])].copy();z['x']=(z.op=='2')*1;fam(z,z.r)
    for e in['3','E']:R['vs_'+e]=ratio(z[z.op.isin(['2',e])],x='x')
if k=='eco':
    A=valid(nyc());A=A[A.finarr];c=pd.read_csv('data/acs_zcta.csv',dtype={'zipcode':str});z=A.groupby('zipcode').agg(n=('miss','size'),late=('miss','mean'),med=('resp','median'),boro=('borough',lambda s:s.mode()[0])).reset_index();z=z[z.n>=300].merge(c,on='zipcode')
    import statsmodels.formula.api as s
    z['pov10']=z.poverty*10;z['lep10']=z.lep*10;z['late_pp']=z.late*100
    for n,f in{'poverty':'late_pp~pov10','lep':'late_pp~lep10','both_boro':'late_pp~pov10+lep10+C(boro)'}.items():
        q=s.wls(f,z,weights=z.n).fit(cov_type='HC3');R[n]={v:[float(q.params[v]),*map(float,q.conf_int().loc[v])] for v in('pov10','lep10') if v in q.params}
    R['zips']=len(z);R['spread']=z.late.quantile([.05,.5,.95]).round(4).tolist();z.drop(columns=['pov10','lep10']).to_csv('hasil/zip_acs.csv',index=False)
if k=='ppv':
    import requests
    b="https://data.cityofnewyork.us/resource/76xm-jjuj.json";w="incident_datetime between '2021-01-01T00:00:00' and '2026-09-30T23:59:59'"
    q=lambda x:{r['initial_call_type']:int(r['n']) for r in requests.get(b,params={'$select':'initial_call_type,count(*) as n','$where':x,'$group':'initial_call_type','$limit':500},timeout=300).json()}
    a=q(w);f=q(w+" AND final_call_type in('ARREST','ARREFC','ARREFT','ARSTFC')");t=pd.DataFrame({'calls':a,'arrests':f}).fillna(0).astype(int);t['calls_per_arrest']=t.calls/t.arrests.clip(1);t.sort_values('arrests',ascending=False).query('arrests>=30').to_csv('hasil/calls_per_arrest.csv');print(t.sort_values('arrests',ascending=False).head(12).round(1).to_string());print(t.calls.sum(),t.arrests.sum());sys.exit()
json.dump(R,open(f'hasil/robust_{k}.json','w'),indent=1,default=float)
for a,b in R.items():print(a,f"{b['ratio']:.3f} ({b['lo']:.3f}-{b['hi']:.3f}) x={b['exposed']}/{b['n']}" if isinstance(b,dict) and 'ratio' in b else b)
