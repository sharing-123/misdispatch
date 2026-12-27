"""Part A, descriptive. Writes hasil/part_a.json and tidy CSVs (aggregates only)."""
import json,sys
from lib import *
d=nyc();v=valid(d);A=v[v.finarr].copy();D=v[v.dispo=='83'].copy();R={}
def add(k,x,**kw):
    r=ratio(x,**kw);r['med0'],r['med1']=map(float,x.groupby('miss').resp.median());R[k]=r
f=d[d.finarr];R['flow']=dict(final_arrest=len(f),valid_flag_no=int((f.valid_incident_rspns_time_indc!='Y').sum()),reopened=int((f.reopen_indicator=='Y').sum()),transfer=int((f.transfer_indicator=='Y').sum()),analysed=len(A),late=int(A.miss.sum()),late_share=float(A.miss.mean()),late_share_all=float(f.miss.mean()),deaths=len(D),deaths_late=int(D.miss.sum()),deaths_never=int((~D.finarr).sum()),zips=int(A.zipcode.nunique()),deaths_all=int((d.dispo=='83').sum()))
add('main',A);add('deaths',D);add('deaths_never',D[~D.finarr|(D.miss==0)]);add('deaths_upgraded',D[D.finarr|(D.miss==0)])
def risk(x):
    r=fe((x.resp>480)*1.,x.miss,x.g,x.zipcode);q=fe(x.resp,x.miss,x.g,x.zipcode);return dict(over8_0=float((x[x.miss==0].resp>480).mean()),over8_1=float((x[x.miss==1].resp>480).mean()),rd=r['b'],rd_lo=r['lo'],rd_hi=r['hi'],sec=q['b'],sec_lo=q['lo'],sec_hi=q['hi'])
R['risk_main']=risk(A);R['risk_deaths']=risk(D);R['risk_recent']=risk(A[A.y>=2021])
for g in ['unconscious','unknown','breathing','other medical','injury or other']:
    add('group:'+g,A[A.ini.isin([g,'arrest'])]);add('dgroup:'+g,D[D.ini.isin([g,'arrest'])]);R['group:'+g]['share']=float((A.ini==g).mean())
add('no_unc',A[A.ini!='unconscious']);add('no_injury',A[A.ini!='injury or other']);add('deaths_no_unc',D[D.ini!='unconscious'])
for s in range(1,9):
    x=A[(A.miss==0)|(A.sev==s)]
    if (x.miss==1).sum()>50:add(f'sev:{s}',x)
z=A[(A.miss==1)&(A.sev==1)];R['sev1_codes']=z.initial_call_type.value_counts().head(8).to_dict()
add('disp',A,t='disp');add('trav',A,t='trav')
q=fe(A.disp,A.miss,A.g,A.zipcode);R['disp']['sec']=q['b'];q=fe(A.trav,A.miss,A.g,A.zipcode);R['trav']['sec']=q['b']
R['held']={str(k):float(x) for k,x in A.groupby('miss').held_indicator.apply(lambda s:(s=='Y').mean()).items()}
for n,(a,b) in {'2005-2012':(2005,2012),'2013-2019':(2013,2019),'2020':(2020,2020),'2021-2026':(2021,2026)}.items():add('per:'+n,A[A.y.between(a,b)]);add('dper:'+n,D[D.y.between(a,b)])
w=A.t.dt.dayofweek>=5;add('weekend',A[w]);add('weekday',A[~w])
for n,m in {'winter':(12,1,2),'spring':(3,4,5),'summer':(6,7,8),'autumn':(9,10,11)}.items():add('season:'+n,A[A.t.dt.month.isin(m)])
for b in ['BRONX','BROOKLYN','MANHATTAN','QUEENS','RICHMOND / STATEN ISLAND']:add('boro:'+b,A[A.borough==b]);R['boro:'+b]['share']=float(A[A.borough==b].miss.mean())
for h in range(6):add(f'h4:{h}',A[A.h4==h])
Ai=A.assign(one='1',yy=A.y.astype(str),zy=A.zipcode+A.y.astype(str),zmh=A.zipcode+A.t.dt.strftime('%Y%m')+A.h4.astype(str),lz=A.zipcode+'_'+A.y.astype(str)+'_'+A.H.astype(str))
for n,g in dict(none='one',year='yy',zip_year='zy',zip_year_hour='lz',zip_month_block='zmh').items():add('fe:'+n,Ai,g=g)
lo,hi=A.resp.quantile([.01,.99]);add('winsor',A.assign(resp=A.resp.clip(lo,hi)))
# trend
for n,x in(('A',A),('D',D)):
    r=fe(x.miss,x.y,x.zipcode+'_'+x.h4.astype(str),x.zipcode);R['trend_'+n]=dict(pp_per_decade=r['b']*1000,lo=r['lo']*1000,hi=r['hi']*1000)
    x2=x[x.y!=2020];r=fe(x2.miss,x2.y,x2.zipcode+'_'+x2.h4.astype(str),x2.zipcode);R['trend_'+n+'_no2020']=dict(pp_per_decade=r['b']*1000,lo=r['lo']*1000,hi=r['hi']*1000)
r=fe(D[~D.finarr|D.finarr].assign(nv=(~D.finarr)*1).nv,D.y,D.zipcode+'_'+D.h4.astype(str),D.zipcode);R['trend_never']=dict(pp_per_decade=r['b']*1000,lo=r['lo']*1000,hi=r['hi']*1000)
Y=[]
for y,x in A.groupby('y'):
    rr=ratio(x);dd=D[D.y==y];Y.append(dict(year=y,n=len(x),late=x.miss.mean(),ratio=rr['ratio'],lo=rr['lo'],hi=rr['hi'],med0=x[x.miss==0].resp.median(),med1=x[x.miss==1].resp.median(),over8_0=(x[x.miss==0].resp>480).mean(),over8_1=(x[x.miss==1].resp>480).mean(),deaths=len(dd),deaths_late=dd.miss.mean(),deaths_never=1-dd.finarr.mean()))
pd.DataFrame(Y).to_csv('hasil/yearly.csv',index=False)
A.groupby('H').agg(n=('miss','size'),late=('miss','mean')).to_csv('hasil/hourly.csv')
qs=np.arange(.01,1,.01);pd.DataFrame({'q':qs,'arrest_first':A[A.miss==0].resp.quantile(qs).values,'late':A[A.miss==1].resp.quantile(qs).values}).to_csv('hasil/quantiles.csv',index=False)
c=A[A.miss==1].groupby('initial_call_type').agg(n=('resp','size'),median=('resp','median'),sev=('sev',lambda s:s.mode()[0])).sort_values('n',ascending=False);c['share_of_all']=c.n/len(A);c[c.n>=100].to_csv('hasil/first_codes.csv')
Z=A.groupby('zipcode').agg(n=('miss','size'),late=('miss','mean'),med=('resp','median'),boro=('borough',lambda s:s.mode()[0]));Z[Z.n>=300].to_csv('hasil/zip.csv')
T=A.assign(per=np.where(A.miss==1,'late','arrest first')).groupby('per');t1=T.agg(n=('resp','size'),resp_med=('resp','median'),q1=('resp',lambda s:s.quantile(.25)),q3=('resp',lambda s:s.quantile(.75)),disp_med=('disp','median'),trav_med=('trav','median'),over8=('resp',lambda s:(s>480).mean()),night=('H',lambda h:(h<6).mean()),weekend=('t',lambda s:(s.dt.dayofweek>=5).mean()),died=('dispo',lambda s:(s=='83').mean()),transported=('dispo',lambda s:s.isin(['82','94']).mean()),unfounded=('dispo',lambda s:s.isin(['90','96','87']).mean()))
for b in ['BRONX','BROOKLYN','MANHATTAN','QUEENS','RICHMOND / STATEN ISLAND']:t1['b_'+b]=T.borough.apply(lambda s:(s==b).mean())
t1.T.to_csv('hasil/table1.csv')
# San Francisco
from importlib import import_module
m=import_module('04_locked_tests');s=pd.read_csv('../data/sf/me.csv',low_memory=False,dtype=str);z=m.sf(s);z['yy']=z.y;z['zy']=z.zipcode+'_'+z.y.astype(str)
R['sf_flow']={'incidents':len(z),'by':{f'{a}->{b}':int(n) for (a,b),n in z.groupby(['op','fp']).size().items()}}
for k in ['2','3','A','B','C']:
    x=z[(z.fp=='3')&z.op.isin([k,'E'])].copy();x['miss']=(x.op==k)*1
    if x.miss.sum()>=30:add(f'sf:{k}',x,g='yy');add(f'sf_zip:{k}',x,g='zy');R[f'sf:{k}']['years']=[int(x[x.miss==1].y.min()),int(x[x.miss==1].y.max())]
json.dump(R,open('hasil/part_a.json','w'),indent=1,default=float)
for k,r in R.items():
    if 'ratio' in r:print(f"{k:26s}{r['ratio']:.3f} ({r['lo']:.3f}-{r['hi']:.3f}) n={r['n']} x={r['exposed']} med {r['med0']:.0f}/{r['med1']:.0f}")
    else:print(k,{a:(round(b,4) if isinstance(b,float) else b) for a,b in r.items()} if isinstance(r,dict) else r)
