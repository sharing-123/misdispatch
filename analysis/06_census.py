"""ACS five-year ZCTA estimates through Census Reporter (public, no key). Poverty B17001, limited English households C16002."""
import requests,pandas as pd,sys,time
Z=[z for z in pd.read_csv('hasil/zip.csv' if len(sys.argv)<2 else sys.argv[1],dtype={'zipcode':str}).zipcode if z.startswith('1') and len(z)==5]
out=[];rel=None
for i in range(0,len(Z),60):
    r=requests.get("https://api.censusreporter.org/1.0/data/show/latest",params=dict(table_ids="B17001,C16002,B01003",geo_ids=",".join("86000US"+z for z in Z[i:i+60])),timeout=60,headers={"User-Agent":"misdispatch-research/0.1"})
    if not r.ok:print(r.status_code,r.text[:200]);continue
    j=r.json();rel=j["release"]["name"]
    for g,t in j["data"].items():
        p=t["B17001"]["estimate"];l=t["C16002"]["estimate"]
        if not p["B17001001"] or not l["C16002001"]:continue
        out.append(dict(zipcode=g[-5:],pop=t["B01003"]["estimate"]["B01003001"],poverty=p["B17001002"]/p["B17001001"],lep=sum(l[k] for k in("C16002004","C16002007","C16002010","C16002013"))/l["C16002001"]))
    time.sleep(1)
d=pd.DataFrame(out).assign(release=rel);d.to_csv('data/acs_zcta.csv',index=False);print(rel,len(Z),len(d),d.describe().round(3).to_string())
