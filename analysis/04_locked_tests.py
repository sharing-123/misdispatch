"""Part B. Run once per test, after the OSF registration is submitted. usage: 04_locked_tests.py download|B1|B2|B3|B4"""
import sys,os,json,requests,concurrent.futures as cf
from lib import *
from scipy.stats import norm
N="https://data.cityofnewyork.us/resource/76xm-jjuj.csv";F="https://data.sf.gov/resource/nuek-vuh3.csv"
C="incident_id,incident_datetime,initial_call_type,initial_severity_level_code,final_call_type,dispatch_response_seconds_qy,incident_response_seconds_qy,incident_travel_tm_seconds_qy,valid_incident_rspns_time_indc,incident_disposition_code,borough,zipcode,held_indicator,reopen_indicator,transfer_indicator"
CH={'CHOKE','CHOKFC','CHOKRF'};q=lambda s:",".join(f"'{x}'" for x in sorted(s))
def get(u,o,sel,where,order):
    if os.path.exists(o):return
    t=[];off=0;L=50000
    while True:
        for k in range(6):
            try:
                r=requests.get(u,params={"$select":sel,"$where":where,"$order":order,"$limit":L,"$offset":off},timeout=300);r.raise_for_status();break
            except requests.RequestException:
                if k==5:raise
        b=r.text.splitlines(True);t+=b if off==0 else b[1:]
        if len(b)-1<L:break
        off+=L
    open(o+".tmp","w",encoding="utf8",newline="").write("".join(t));os.replace(o+".tmp",o)
def download():
    for x in('b1','b2','b3'):os.makedirs(f'data/locked/{x}',exist_ok=True)
    J=[]
    for y in range(2005,2027):
        w=f"incident_datetime between '{y}-01-01T00:00:00' and '{min(f'{y}-12-31T23:59:59','2026-09-30T23:59:59')}'"
        J.append((N,f"data/locked/b1/{y}.csv",C,w+f" AND final_call_type in({q(CH)})","incident_id"))
        J.append((N,f"data/locked/b2/{y}.csv",C,w+f" AND initial_call_type in({q(UNC-{'T-UNC'})})","incident_id"))
        J.append((F,f"data/locked/b3/{y}.csv","incident_number,original_priority,final_priority,received_dttm,on_scene_dttm,unit_type,zipcode_of_incident",f"call_final_disposition='Code 3 Transport' AND received_dttm between '{y}-01-01T00:00:00' and '{y}-12-31T23:59:59'","incident_number"))
    with cf.ThreadPoolExecutor(7) as x:list(x.map(lambda a:get(*a),J))
rd=lambda k:pd.concat([pd.read_csv(f,low_memory=False,dtype={'zipcode':str,'zipcode_of_incident':str,'incident_disposition_code':str,'original_priority':str,'final_priority':str}) for f in sorted(glob.glob(f'data/locked/{k}/*.csv'))])
def out(n,d,x):
    r=ratio(d,x=x);b=np.log(r['ratio']);se=(np.log(r['hi'])-np.log(r['lo']))/3.92;r['p']=float(2*norm.sf(abs(b/se)));r['confirmed']=bool(r['lo']>1)
    r['median_ref'],r['median_exp']=map(float,d.groupby(x).resp.median());r['over8_ref'],r['over8_exp']=map(float,d.groupby(x).resp.apply(lambda s:(s>480).mean()))
    f=f'hasil/locked_{n}.json';assert not os.path.exists(f),'already run';json.dump(r,open(f,'w'),indent=1);print(n,r)
def B1():
    d=valid(prep(rd('b1')));d['x']=(d.sev>1).astype(int);out('B1',d,'x')
def B2():
    u=valid(prep(rd('b2')));a=valid(nyc());a=a[a.initial_call_type.isin(ARR)];d=pd.concat([u,a]).drop_duplicates('incident_id');d['x']=(d.ini=='unconscious').astype(int);out('B2',d,'x')
def sf(d):
    for c in('received_dttm','on_scene_dttm'):d[c]=pd.to_datetime(d[c])
    z=d.sort_values('received_dttm',kind='stable').groupby('incident_number').agg(op=('original_priority','first'),fp=('final_priority','max'),r=('received_dttm','min'),o=('on_scene_dttm','min'),zipcode=('zipcode_of_incident','first'))
    z['resp']=(z.o-z.r).dt.total_seconds();z=z[z.resp.between(20,3600)&z.zipcode.notna()];z['y']=z.r.dt.year;z['g']=z.zipcode+'_'+z.y.astype(str)+'_'+(z.r.dt.hour//4).astype(str);return z
def B3():
    z=sf(rd('b3'));z=z[(z.fp=='3')&z.op.isin(['2','3','E'])].copy();z['x']=(z.op=='2').astype(int);out('B3',z,'x')
def B4():
    os.makedirs('data/locked/b4',exist_ok=True);get(N,'data/locked/b4/q4.csv',C,f"incident_datetime>='2026-10-01T00:00:00' AND final_call_type in({q(ARR)})","incident_id")
    d=rd('b4')
    if len(d)==0:print('B4 not released yet');os.remove('data/locked/b4/q4.csv');return
    out('B4',valid(prep(d)),'miss')
if __name__=='__main__':{'download':download,'B1':B1,'B2':B2,'B3':B3,'B4':B4}[sys.argv[1]]()
