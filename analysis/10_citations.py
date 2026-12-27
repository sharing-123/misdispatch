import requests,json,html,time
D=dict(berdowski='10.1161/CIRCULATIONAHA.108.768325',viereck='10.1186/s13049-017-0350-8',drennan='10.1016/j.resuscitation.2020.11.025',mapp='10.1017/S1049023X19005077',syvaoja='10.1111/aas.13051',hiltunen='10.1097/MEJ.0000000000000151',strobe='10.1016/S0140-6736(07)61602-X',record='10.1371/journal.pmed.1001885',holmen='10.1161/JAHA.120.017048',burger='10.3238/arztebl.2018.0541',kurz='10.1161/CIR.0000000000000744',hsia='10.1001/jamanetworkopen.2018.5202',cameron='10.3368/jhr.50.2.317',bohm='10.1186/s13049-018-0528-8',blomberg='10.1001/jamanetworkopen.2020.32320',crabb='10.1016/j.ajem.2022.01.068',lai='10.1001/jamacardio.2020.2488',andrew='10.1111/1742-6723.13181',watkins='10.1186/s13049-020-00823-9')
def pm(t):
    r=requests.get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi",params=dict(db="pubmed",id=t,retmode="json"),timeout=30).json()["result"][t];return next((a["value"] for a in r["articleids"] if a["idtype"]=="doi"),None)
D['yamamoto']=pm('41965529');time.sleep(1);D['joshi']=pm('40513857')
S={}
for k,d in D.items():
    for i in range(4):
        r=requests.get("https://api.crossref.org/works/"+d,timeout=40)
        if r.ok:break
        time.sleep(2)
    if not r.ok:print(k,d,'FAIL',r.status_code);continue
    m=r.json()['message'];S[k]=dict(doi=d,title=html.unescape(m['title'][0]).replace('\n',' '),journal=html.unescape((m.get('short-container-title')or m.get('container-title')or[''])[0]),year=m['issued']['date-parts'][0][0],vol=m.get('volume'),no=m.get('issue'),page=m.get('page')or m.get('article-number'),authors=[(a.get('family') or a.get('name'),a.get('given','')) for a in m.get('author',[])])
    print(k,S[k]['year'],S[k]['authors'][:1],S[k]['title'][:95],'|',S[k]['journal'],S[k]['vol'],S[k]['page'],'| updates',[u.get('type') for u in m.get('updated-by',[])])
json.dump(S,open('hasil/citations.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
