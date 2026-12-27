"""Resumable ranged download, TLS verified. usage: dl.py URL OUT [connections<=8]"""
import sys,os,time,requests,concurrent.futures as c
u,o,n=sys.argv[1],sys.argv[2],min(8,int(sys.argv[3]) if len(sys.argv)>3 else 6)
H={"User-Agent":"Mozilla/5.0"};S=2**18
r=requests.get(u,headers={**H,"Range":"bytes=0-0"},timeout=60);tot=int(r.headers["Content-Range"].split("/")[1])
d=o+".parts";os.makedirs(d,exist_ok=True)
P=[(i,a,min(a+S,tot)-1) for i,a in enumerate(range(0,tot,S))]
def g(p):
    f=f"{d}/{p[0]}"
    if os.path.exists(f) and os.path.getsize(f)==p[2]-p[1]+1:return 1
    for k in range(12):
        try:
            r=requests.get(u,headers={**H,"Range":f"bytes={p[1]}-{p[2]}"},timeout=(15,120))
            if r.status_code==206 and len(r.content)==p[2]-p[1]+1:open(f,"wb").write(r.content);return 1
        except requests.RequestException:pass
        time.sleep(2+k)
    return 0
with c.ThreadPoolExecutor(n) as x:ok=list(x.map(g,P))
if not all(ok):sys.exit(f"incomplete {sum(ok)}/{len(P)}")
with open(o,"wb") as f:
    for p in P:f.write(open(f"{d}/{p[0]}","rb").read())
assert os.path.getsize(o)==tot
import shutil;shutil.rmtree(d);print("done",o,tot)
