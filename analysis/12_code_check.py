"""Sensitivity: Part A was retrieved with ARREST, ARREFC and ARREFT only. Repeats the main model on a retrieval with all six arrest codes. usage: 12_code_check.py <pickle of the wider retrieval>"""
import json,sys
from lib import *
a=pd.read_pickle(sys.argv[1]);old=set(nyc().incident_id);b=pd.concat([pd.read_csv(f,low_memory=False,dtype={'zipcode':str}) for f in glob.glob('data/nyc83/*.csv')])
for d in(a,b):d['incident_disposition_code']=d.incident_disposition_code.astype(str)
d=prep(pd.concat([a.drop(columns=['t','y']),b[[c for c in a.columns if c in b.columns]]]).drop_duplicates('incident_id'));d=d[d.finarr];v=valid(d)
R=dict(wide=ratio(v),late_share=float(v.miss.mean()),missed=int((~d.incident_id.isin(old)).sum()),missed_analysed=int((~v.incident_id.isin(old)).sum()))
json.dump(R,open('hasil/code_check.json','w'),indent=1);print(R)
