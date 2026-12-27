from lib import *
d=nyc();v=valid(d);A=v[v.finarr];D=v[v.dispo=='83']
print('final arrest all',d.finarr.sum(),'valid',len(A),'miss%.4f'%A.miss.mean(),'| deaths',len(D),'miss%.4f'%D.miss.mean(),'never recog %.4f'%(~D.finarr).mean())
f=lambda n,r:print(f"{n:42s} {r['ratio']:.3f} ({r['lo']:.3f}-{r['hi']:.3f}) n={r['n']} exp={r['exposed']}")
f('PRIMARY final arrest',ratio(A));f('deaths, initial code only',ratio(D));f('deaths final arrest',ratio(D[D.finarr]))
D2=D.assign(ever=D.finarr);f('deaths upgraded vs recognised',ratio(D[D.finarr|(D.miss==0)]));f('deaths never upgraded vs recognised',ratio(D[~D.finarr|(D.miss==0)]))
for k in ['unconscious','unknown','breathing','other medical','injury or other']:f('ini '+k,ratio(A[A.ini.isin([k,'arrest'])]));f('  deaths '+k,ratio(D[D.ini.isin([k,'arrest'])]))
for s in range(1,8):f(f'initial severity {s}',ratio(A[(A.miss==0)|(A.sev==s)]))
for t in ['disp','trav']:f('component '+t,ratio(A,t))
for lo,hi in [(2005,2012),(2013,2019),(2020,2020),(2021,2026)]:q=A[A.y.between(lo,hi)];f(f'{lo}-{hi}',ratio(q));f(f'  deaths {lo}-{hi}',ratio(D[D.y.between(lo,hi)]))
print('median',A.groupby('miss')[['resp','disp','trav']].median().to_dict(),'deaths',D.groupby('miss')[['resp','disp','trav']].median().to_dict())
print('miss by yr',A.groupby('y').miss.mean().round(3).to_dict());print('deaths',D.groupby('y').miss.mean().round(3).to_dict());print('never',D.groupby('y').finarr.apply(lambda x:1-x.mean()).round(3).to_dict())
print('sev of arrest-coded',A[A.miss==0].sev.value_counts().to_dict());print('UNC sev',A[A.ini=='unconscious'].sev.value_counts().to_dict())
print('held',A.groupby('miss').held_indicator.apply(lambda x:(x=='Y').mean()).to_dict())
