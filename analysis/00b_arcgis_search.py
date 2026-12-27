"""ArcGIS Online / Hub search for EMS/fire layers with both an initial and a final code. Metadata only."""
import requests,re,json,concurrent.futures as cf
Q=["EMS incidents","EMS calls for service","fire rescue calls for service","ambulance incidents","911 medical calls","fire EMS incidents dispatch","cardiac arrest incidents","fire department calls initial final type","emergency medical dispatch"]
items={}
def s(q):
    r=[]
    for st in (1,):
        try:r+=requests.get("https://www.arcgis.com/sharing/rest/search",params=dict(q=f'({q}) AND (type:"Feature Service" OR type:"CSV" OR type:"Table")',num=100,start=st,f="json"),timeout=30).json().get("results",[])
        except Exception:pass
    return r
with cf.ThreadPoolExecutor(8) as x:
    for rs in x.map(s,Q):
        for i in rs:items[i["id"]]=i
print("items",len(items))
def lay(i):
    if not i.get("url"):return []
    o=[]
    try:
        b=requests.get(i["url"]+"/layers",params=dict(f="json"),timeout=(4,7)).json()
        for l in b.get("layers",[])+b.get("tables",[]):
            c=[f["name"]+("/"+f.get("alias","") if f.get("alias")!=f["name"] else "") for f in l.get("fields",[])]
            t=" ".join(c).lower()
            if re.search(r"init|orig|determ|emd|complaint|nature|problem|dispatch\w*(type|code)",t) and re.search(r"final|impression|cardiac|closed?_?(type|code)|nfirs|sit\w*found|actual",t) and re.search(r"arriv|scene|respon",t):
                o.append((i["title"],i["owner"],i["url"],l["id"],[x for x in c if re.search(r"init|orig|determ|emd|complaint|nature|problem|final|impress|cardiac|type|code|found|actual",x.lower())][:14]))
    except Exception:pass
    return o
H=[]
with cf.ThreadPoolExecutor(40) as x:
    for o in x.map(lay,items.values()):H+=o
for h in H:print("|".join(map(str,h))[:420])
json.dump(H,open("hasil/catalog_arcgis.json","w"),indent=1)
