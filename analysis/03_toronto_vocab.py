"""Pre-freeze look at Toronto: MARGINAL vocabularies only. No cross-tabulation, no time field is read."""
import zipfile,re,collections,sys
z=zipfile.ZipFile(sys.argv[1]);assert z.testzip() is None
for i in z.infolist():
    C={t:collections.Counter() for t in('EVENT_TYPE','EVENT_TYPE_CD','RESPONSE_TYPE')};tail=b''
    with z.open(i) as f:
        while b:=f.read(1<<24):
            b=tail+b;k=b.rfind(b'</INCIDENT>')+11;tail=b[k:]
            for t in C:C[t].update(re.findall(rb'<%s>([^<]*)<'%t.encode(),b[:k]))
    print(i.filename)
    for t,c in C.items():print(t,len(c),[(a.decode('latin1'),n) for a,n in c.most_common(45)])
