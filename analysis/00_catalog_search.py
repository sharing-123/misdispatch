"""Search open-data catalogues for dispatch tables holding both an initial and a final/clinical code. Metadata only."""
import requests,re,json,concurrent.futures as cf
Q=["EMS incidents","EMS dispatch","ambulance response","fire calls for service","emergency medical services incidents","911 calls medical","fire department incidents","computer aided dispatch medical","cardiac arrest","ambulance calls","paramedic","fire incidents response times","initial call type final call type","dispatch complaint primary impression"]
out={}
def soc(q):
    r=[]
    for off in (0,100):
        try:r+=requests.get("https://api.us.socrata.com/api/catalog/v1",params=dict(q=q,only="datasets",limit=100,offset=off),timeout=40).json()["results"]
        except Exception as e:print("soc",q,e)
    return r
with cf.ThreadPoolExecutor(6) as x:
    for q,rs in zip(Q,x.map(soc,Q)):
        for r in rs:
            a=r["resource"];out[r["permalink"]]=(r["metadata"]["domain"],a["name"],a["columns_field_name"],a.get("page_views",{}).get("page_views_total"))
print("socrata datasets",len(out));hits=[]
for k,(d,n,c,v) in out.items():
    s=" ".join(c).lower()
    ini=re.search(r"(initial|original|orig_|dispatch\w*(complaint|reason|nature|type|code|determ)|complaint|emd|reported_by_dispatch|init_)",s)
    fin=re.search(r"(final|impression|actual|close\w*(type|code)|nfirs|found|cardiac|disposition)",s)
    med=re.search(r"(ems|medic|ambul|fire|911|dispatch|rescue)",(n+" "+s).lower())
    t=re.search(r"(arriv|scene|respon)",s)
    if ini and fin and med and t:hits.append((d,n,k,[x for x in c if re.search(r"init|orig|final|complaint|impress|nature|emd|type|cardiac",x.lower())][:12]))
for h in sorted(hits):print(h[0],"|",h[1][:70],"|",h[2],"|",h[3])
json.dump(hits,open("hasil/catalog_socrata.json","w"),indent=1)
