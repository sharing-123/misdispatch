"""PubMed + Europe PMC + OpenAlex search log. Writes hasil/literature.json, prints counts and titles."""
import requests,json,re,time,xml.etree.ElementTree as E
b="https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
Q={"P1":'(dispatch OR dispatcher OR telecommunicator OR "call handler" OR "call taker") AND (recognition OR recognized OR unrecognized OR recognised OR unrecognised OR identification) AND "cardiac arrest" AND ("response time" OR "response interval" OR arrival OR delay)',
"P2":'("EMS Incident Dispatch Data" OR "NYC Open Data" OR "FDNY") AND ("cardiac arrest" OR ambulance)',
"P3":'(dispatch OR dispatcher OR telecommunicator) AND "cardiac arrest" AND recognition AND (trend OR trends OR temporal OR years) AND (sensitivity OR unrecognized OR "not recognized")',
"P4":'(undertriage OR "under-triage" OR misclassified OR upgraded OR upgrade) AND dispatch AND "cardiac arrest"',
"P5":'("San Francisco" OR Toronto) AND dispatch AND "cardiac arrest" AND ("fire department" OR "open data" OR priority)',
"P6":'dispatch AND "cardiac arrest" AND recognition AND ("systematic review"[pt] OR "meta-analysis"[pt])'}
log={};ids={}
for k,q in Q.items():
    r=requests.get(b+"esearch.fcgi",params=dict(db="pubmed",term=q,retmax=200,retmode="json"),timeout=40).json()["esearchresult"];log[k]=dict(q=q,n=int(r["count"]));
    for i in r["idlist"]:ids.setdefault(i,[]).append(k)
    time.sleep(.5)
I=list(ids);A=[]
for s in range(0,len(I),100):
    x=E.fromstring(requests.post(b+"efetch.fcgi",data=dict(db="pubmed",id=",".join(I[s:s+100]),retmode="xml"),timeout=90).content)
    for a in x.findall("PubmedArticle"):
        ab=" ".join("".join(t.itertext()) for t in a.findall(".//AbstractText"));y=a.findtext(".//PubDate/Year") or (a.findtext(".//MedlineDate")or"")[:4]
        A.append(dict(pmid=a.findtext(".//PMID"),y=y,t="".join(a.find(".//ArticleTitle").itertext()),j=a.findtext(".//ISOAbbreviation"),au=a.findtext(".//Author/LastName"),doi=next((d.text for d in a.findall(".//ArticleIdList/ArticleId") if d.get("IdType")=="doi"),None),ab=ab))
    time.sleep(.5)
for k,q in {"E1":'"cardiac arrest" AND (dispatcher OR dispatch) AND (unrecognised OR unrecognized) AND ("response time" OR "arrival")',"E2":'"EMS Incident Dispatch Data"',"E3":'"data.cityofnewyork.us" AND "cardiac arrest"'}.items():
    r=requests.get("https://www.ebi.ac.uk/europepmc/webservices/rest/search",params=dict(query=q,format="json",pageSize=25),timeout=40).json();log[k]=dict(q=q,n=r["hitCount"],top=[(z.get("pmid"),z.get("title"),z.get("pubYear")) for z in r["resultList"]["result"]])
for k,q in {"O1":"New York EMS incident dispatch open data cardiac arrest call type","O2":"dispatcher unrecognized cardiac arrest ambulance response time delay"}.items():
    r=requests.get("https://api.openalex.org/works",params=dict(search=q,per_page=15),timeout=40).json();log[k]=dict(q=q,n=r["meta"]["count"],top=[(z["doi"],z["title"],z["publication_year"]) for z in r["results"]])
json.dump(dict(log=log,articles=A),open("hasil/literature.json","w",encoding="utf8"),ensure_ascii=False,indent=1)
for k,v in log.items():
    print(k,v["n"]);[print("    ",str(t)[:150]) for t in v.get("top",[])[:8]]
S=[a for a in A if re.search("dispatch|telecomm|call.?(hand|tak)|emergency call",a["t"],re.I) and re.search("recogn|identif|unrecog|detect|triage|sensitiv|accura",a["t"]+a["ab"][:300],re.I)]
print(len(A),len(S))
for a in sorted(S,key=lambda a:a["y"],reverse=True)[:75]:print(a["pmid"],a["y"],a["au"],"|",a["t"][:125])
