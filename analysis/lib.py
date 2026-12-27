import numpy as np,pandas as pd,glob
ARR={'ARREST','ARREFC','ARREFT','ARRERF','ARSTFC','T-ARST'}
base=lambda c:c
UNC={'UNC','UNCFC','UNCFT','UNCRF','T-UNC'}
UNK={'UNKNOW','T-UNKN','OTHER','T-OTHR','T-TEXT'}
BR={'DIFFBR','DIFFFC','DIFFFT','DIFFRF','T-DFBR','CARDBR','CDBRFC','CDBRFT','CDBRRF','T-CDBR','RESPIR','RESPFC','RESPFT','RESPRF','RESCUE','CHOKE','CHOKFC','CHOKRF','ASTHMA','ASTHMB','ASTHMC','ASTHMP','ASTHFC','ASTHFT','ASTHRF','T-ASTH'}
MED={'CARD','CARDFC','CARDFT','CARDRF','T-CARD','SICK','SICKFC','SICKFT','SICKRF','T-SICK','SICMIN','SICMFC','SICMFT','SICMRF','SICPED','PEDFC','PEDFT','PEDRF','ALTMEN','ALTMFC','ALTMFT','ALTMRF','ALMNFC','T-ALTM','SEIZR','SEIZFC','SEIZFT','SEIZRF','STATEP','STATFC','STATFT','STATRF','T-STEP','CVA','CVAC','CVACFC','CVACFT','CVACRF','CVAFC','CVARF','T-CVAC','DRUG','DRUGFC','DRUGFT','DRUGRF','ANAPH','ANAPFC','ANAPFT','ANAPRF','INBLED','INBLFC','INBLFT','INBLRF','T-INBL','ABDPN','ABDPFC','ABDPFT','ABDPRF','ABDFC','T-ABDP','DIALYS','HEAT','COLD','HYPTN','MEDRXN','MEDRFC','MEDRFT','MEDRRF'}
def grp(s):
    m={**{c:'arrest' for c in ARR},**{c:'unconscious' for c in UNC},**{c:'unknown' for c in UNK},**{c:'breathing' for c in BR},**{c:'other medical' for c in MED}}
    return s.map(m).fillna('injury or other')
def fe(y,x,g,c):
    """y on x with fixed effects g and cluster-robust (CR1) SE by c."""
    d=pd.DataFrame({'y':np.asarray(y,float),'x':np.asarray(x,float),'g':np.asarray(g),'c':np.asarray(c)}).dropna()
    k=d.groupby('g',observed=True)[['y','x']].transform('mean');X=d.x-k.x;Y=d.y-k.y;S=(X**2).sum()
    b=(X*Y).sum()/S;u=(X*(Y-b*X)).groupby(d.c).sum();G=len(u);se=np.sqrt((u**2).sum()*G/(G-1))/S
    return dict(b=b,se=se,lo=b-1.96*se,hi=b+1.96*se,n=len(d),exposed=int(d.x.sum()),informative=int((X!=0).sum()),clusters=G)
def ratio(d,t='resp',x='miss',g='g',c='zipcode'):
    d=d[d[t]>0];r=fe(np.log(d[t].clip(1,7200)),d[x],d[g],d[c]);return dict(ratio=float(np.exp(r['b'])),lo=float(np.exp(r['lo'])),hi=float(np.exp(r['hi'])),**{k:r[k] for k in('n','exposed','informative','clusters')})
def prep(d):
    d=d.copy();d['t']=pd.to_datetime(d.incident_datetime);d['y']=d.t.dt.year;d['H']=d.t.dt.hour;d['h4']=d.H//4
    d['ini']=grp(d.initial_call_type);d['miss']=(d.ini!='arrest').astype(int);d['finarr']=d.final_call_type.isin(ARR)
    d=d.rename(columns={'incident_response_seconds_qy':'resp','dispatch_response_seconds_qy':'disp','incident_travel_tm_seconds_qy':'trav','initial_severity_level_code':'sev','incident_disposition_code':'dispo'})
    d['zipcode']=d.zipcode.astype(str).str.replace('.0','',regex=False);d['g']=d.zipcode+'_'+d.y.astype(str)+'_'+d.h4.astype(str)
    return d
def nyc():
    a=pd.read_pickle('../data/nyc/nyc.pkl').drop(columns=['t','y']);b=pd.concat([pd.read_csv(f,low_memory=False,dtype={'zipcode':str}) for f in glob.glob('data/nyc83/*.csv')]);b['incident_disposition_code']=b.incident_disposition_code.astype(str)
    d=pd.concat([a,b[[c for c in a.columns if c in b.columns]]]).drop_duplicates('incident_id');return prep(d)
def valid(d):
    return d[(d.valid_incident_rspns_time_indc=='Y')&(d.reopen_indicator!='Y')&(d.transfer_indicator!='Y')&d.resp.between(1,7200)&~d.zipcode.isin(['nan','None',''])]
