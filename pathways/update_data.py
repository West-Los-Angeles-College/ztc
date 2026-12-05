import csv,json,collections,re,sys
from pathlib import Path
import openpyxl
from scipy.optimize import milp,Bounds,LinearConstraint
from scipy.sparse import lil_matrix
import numpy as np
p=Path(__file__).resolve().parent
load=lambda n:json.loads((p/(n+'.json')).read_text())
def save(n,d): (p/(n+'.json')).write_text(json.dumps(d,ensure_ascii=False,indent=2))
def norm(s):
 s=re.sub(r'\s+',' ',str(s).strip().upper()).replace('&CS','& CS'); a=s.rsplit(' ',1); return a[0]+' '+a[1].zfill(3) if len(a)==2 and a[1].isdigit() else s
cross=load('ccn_crosswalk')
def code(s): return cross.get(norm(s),norm(s))
w=openpyxl.load_workbook(sys.argv[1],read_only=True,data_only=True); rows=list(w.active.values); seen=set(); terms=collections.defaultdict(set); recent=collections.defaultdict(set); sections=[]
for r in rows[1:]:
 y,season,t,div,sub,num,sec,enr,typ,mode,dual=r
 if not sub or num is None: continue
 c=code(f'{sub} {num}'); k=(t,c,sec,typ)
 if k in seen:continue
 seen.add(k); sections.append([y,t,c,sec,typ,mode,enr,div,dual])
 if typ=='Credit - Degree Applicable':
  terms[c].add(t)
  if y=='2026-2027':recent[c].add(t)
with (p/'course_sections.csv').open('w') as f:
 wr=csv.writer(f);wr.writerow(['Academic year','Term','Course','Section','Credit status','Modality','Enrollment','Division','Dual enrollment']);wr.writerows(sections)
programs=load('programs'); req=load('requirements'); maps=load('pathways'); by=collections.defaultdict(set)
for x in req:
 c=code(x['Course']); ts=sorted(terms[c]); x['Historical evidence']='Observed' if ts else 'Not observed';x['Terms']='; '.join(ts) or None;x['2026–2027 terms']=sorted(recent[c]);by[x['Program code']].add(c)
for a in programs:
 cs=by[a['Program code']]; gaps=sorted(c for c in cs if not terms[c]);a.update({'Options':len(cs),'Observed':len(cs)-len(gaps),'Not observed':len(gaps),'Option coverage':(len(cs)-len(gaps))/len(cs) if cs else None,'Unobserved codes':'; '.join(gaps) or None,'Screening status':'All extracted options observed' if cs and not gaps else 'Partial or no evidence','gaps':gaps})
# Preserve the previously selected major alternatives only, not GE certification.
for a in programs:
 if a['Program code'] in ['W031010G','W043667G']:
  m=next((m for m in maps if m['name'].upper() in a['Catalog heading'].upper()),None)
  if m:a['gaps']=sorted({code(x['code']) for s in m['semesters'] for x in s if x['role'].startswith('Major') and not terms[code(x['code'])]})
ps=[a for a in programs if a['Options']]; cs=sorted(set().union(*(set(a['gaps']) for a in ps)));ix={c:i for i,c in enumerate(cs)};n=len(cs);m=len(ps);pairs=[(ix[c],n+j) for j,a in enumerate(ps) for c in a['gaps']];A=lil_matrix((len(pairs)+1,n+m))
for k,(i,j) in enumerate(pairs):A[k,i]=-1;A[k,j]=1
A[-1,:n]=1;results=[]
for b in [0,1,3,5,10,20]:
 sol=milp(np.r_[np.full(n,.001),-np.ones(m)],integrality=np.ones(n+m),bounds=Bounds(0,1),constraints=LinearConstraint(A.tocsr(),-np.inf,np.r_[np.zeros(len(pairs)),b]),options={'time_limit':15})
 if sol.x is None:raise RuntimeError(sol.message)
 chosen=[c for i,c in enumerate(cs) if sol.x[i]>.5]; unlocked=[a['Catalog heading'] for a in ps if set(a['gaps'])<=set(chosen)];results.append(dict(budget=b,conversions=chosen,programs=unlocked,count=len(unlocked),optimal=sol.status==0))
for a in maps:
 for i,s in enumerate(a['semesters']):
  for x in s:
   c=code(x['code']);x.update(terms=sorted(terms[c]),historical=bool(terms[c]),season_match=any(t.startswith('Fall' if i%2==0 else 'Spring') for t in terms[c]),recent_terms=sorted(recent[c]))
for k,v in [('programs',programs),('requirements',req),('pathways',maps),('optimization',results)]:save(k,v)
with (p/'conversion_scenarios.csv').open('w') as f:
 wr=csv.writer(f);wr.writerow(['Budget','Proxy program count','Solver optimal','Conversions','Programs']);wr.writerows([[a['budget'],a['count'],a['optimal'],'; '.join(a['conversions']),'; '.join(a['programs'])] for a in results])
with (p/'pathway_courses.csv').open('w') as f:
 wr=csv.writer(f);wr.writerow(['Program','Award','Semester','Course','Units','Requirement','Reported terms','2026–2027 terms','Season match']);wr.writerows([[a['name'],a['award'],i+1,x['code'],x['units'],x['role'],'; '.join(x['terms']),'; '.join(x['recent_terms']),x['season_match']] for a in maps for i,s in enumerate(a['semesters']) for x in s])
print('unique sections',len(sections),'credit',sum(x[4]=='Credit - Degree Applicable' for x in sections),'credit codes',sum(bool(v) for v in terms.values()));print([(r['budget'],r['count'],r['optimal']) for r in results]);print([(a['name'],sum(x['historical'] for s in a['semesters'] for x in s),sum(len(s) for s in a['semesters'])) for a in maps])
