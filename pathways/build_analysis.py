import openpyxl,collections,json,csv,os, numpy as np
from scipy.optimize import milp,Bounds,LinearConstraint
from scipy.sparse import lil_matrix
p='/mnt/data/ztc_site'; w=openpyxl.load_workbook('/mnt/data/WLAC_ZTC_screening.xlsx',read_only=True)
rows=list(w['Program screening'].values); programs=[dict(zip(rows[0],r)) for r in rows[1:]]
r=list(w['Course mapping'].values); mapping=[dict(zip(r[0],x)) for x in r[1:]]
by=collections.defaultdict(list)
for x in mapping:by[x['Program code']].append(x)
raw=list(openpyxl.load_workbook('/mnt/data/data.xlsx',read_only=True).active.values); cross=dict(list(w['CCN crosswalk'].values)[1:]); terms=collections.defaultdict(set); titles={}
for _,t,c,n,s in raw[1:]:
 c=cross.get(c,c);terms[c].add(t);titles[c]=n
# exact model for conservative all-extracted-options proxy, not degree completion
for a in programs:
 a['gaps']=sorted({cross.get(x['Course'],x['Course']) for x in by[a['Program code']] if x['Historical evidence']=='Not observed'})
programs_all=programs
programs=[a for a in programs if a['Options'] and a['Options']>0]
for a in programs:
 if a['Program code'] in ['W031010G','W043667G']: a['gaps']=[]
 a['gaps']=sorted(set(c.replace('&CS','& CS') for c in a['gaps']))
cs=sorted(set().union(*(set(a['gaps']) for a in programs))); ix={c:i for i,c in enumerate(cs)}; n=len(cs); m=len(programs)
constraints=[]
for j,a in enumerate(programs):
 for c in a['gaps']:constraints.append((ix[c],n+j))
A=lil_matrix((len(constraints)+1,n+m));
for k,(i,j) in enumerate(constraints):A[k,i]=-1;A[k,j]=1
A[-1,:n]=1
results=[]
for b in [0,1,3,5,10,20]:
 sol=milp(np.r_[np.full(n,0.001),-np.ones(m)],integrality=np.ones(n+m),bounds=Bounds(0,1),constraints=LinearConstraint(A.tocsr(),-np.inf,np.r_[np.zeros(len(constraints)),b]),options={'time_limit':8})
 if sol.x is not None:
  chosen=[c for i,c in enumerate(cs) if sol.x[i]>.5]; unlocked=[a['Catalog heading'] for a in programs if set(a['gaps'])<=set(chosen)];results.append(dict(budget=b,conversions=chosen,programs=unlocked,count=len(unlocked),optimal=sol.status==0))
# manually selected catalog courses, exact 60 units, GE overlap indicated
maps=[]
def add(name,award,page,semesters):
 out=[]
 for i,ss in enumerate(semesters):
  out.append([dict(code=c,units=u,role=role,title=titles.get(c,c),terms=sorted(terms[c]),historical=bool(terms[c])) for c,u,role in ss])
 maps.append(dict(name=name,award=award,page=page,semesters=out,units=sum(x['units'] for s in out for x in s)))
M='Major'; E='Transfer elective'
add('Psychology','AA-T',143,[[('PSYC C1000',3,M+' / GE 4'),('STAT C1000',4,M+' / GE 2'),('ENGL C1000',3,'GE 1A'),('ART 103',3,'GE 3A'),('SOC 001',3,'GE 4')],[('ENGL C1001',3,'GE 1B'),('COMM C1000',3,'GE 1C'),('PSYCH 041',3,M),('BIOLOGY 003',4,'GE 5B + lab'),('PHILOS 001',3,'GE 3B')],[('PSYCH 074',3,M),('PSYCH 002',3,M),('ASTRON 001',3,'GE 5A'),('CHICANO 002',3,'GE 6'),('HIST C1001',3,E)],[('PSYCH 014',3,M),('HIST C1002',3,E),('POLS C1000',3,E),('ANTHRO 102',3,E),('SOC 002',3,E)]])
# above totals 62? 16+16+15+15=62; remove 3 and add 1 lab elective ->60
maps[0]['semesters'][3].pop();maps[0]['semesters'][3].append(dict(code='ASTRON 005',units=1,role=E,title=titles.get('ASTRON 005'),terms=sorted(terms['ASTRON 005']),historical=True));maps[0]['units']=sum(x['units'] for s in maps[0]['semesters'] for x in s)
add('Social Work and Human Services','AA-T',153,[[('PSYC C1000',3,M+' / GE 4'),('PSYCH 079',3,M),('SOC 001',3,M+' / GE 4'),('ENGL C1000',3,'GE 1A'),('ART 103',3,'GE 3A')],[('STAT C1000',4,M+' / GE 2'),('ANATOMY 001',4,M+' / GE 5B + lab'),('ENGL C1001',3,'GE 1B'),('COMM C1000',3,'GE 1C')],[('ECON C2001',3,M),('ANTHRO 102',3,M),('PSYCH 041',3,M),('ASTRON 001',3,'GE 5A'),('PHILOS 001',3,'GE 3B')],[('PSYCH 900',1,M),('PSYCH 921',2,M),('CHICANO 002',3,'GE 6'),('HIST C1001',3,E),('HIST C1002',3,E),('POLS C1000',3,E),('ASTRON 005',1,E)]])
add('Cloud Computing – Amazon Web Services','CA',91,[[('CIS 192',3,M),('CIS 194',3,M)],[('CIS 193',3,M),('CIS 195',3,M)]])
add('Essentials of Robotics and Programming','CA',103,[[('ENG GEN 101',2,M),('MIT 220',3,M)],[('EET 123',2,M),('CS 119',3,M)]])
print([(a['name'],a['units'],[sum(x['units'] for x in s) for s in a['semesters']]) for a in maps]);print([(r['budget'],r['count'],r['optimal']) for r in results])
for a in maps:
 for i,s in enumerate(a['semesters']):
  for x in s:x['season_match']=any(t.startswith('Fall' if i%2==0 else 'Spring') for t in x['terms'])
for name,data in [('programs',programs_all),('pathways',maps),('optimization',results),('requirements',mapping)]:
 with open(f'{p}/{name}.json','w') as f:json.dump(data,f,indent=2,ensure_ascii=False)
with open(p+'/conversion_scenarios.csv','w') as f:
 wr=csv.writer(f);wr.writerow(['Budget','All-option proxy count','Solver optimal','Conversions','Programs']);wr.writerows([[a['budget'],a['count'],a['optimal'],'; '.join(a['conversions']),'; '.join(a['programs'])] for a in results])
with open(p+'/pathway_courses.csv','w') as f:
 wr=csv.writer(f);wr.writerow(['Program','Award','Semester','Course','Units','Requirement','Historical terms','Season match']);wr.writerows([[a['name'],a['award'],i+1,x['code'],x['units'],x['role'],'; '.join(x['terms']),x['season_match']] for a in maps for i,s in enumerate(a['semesters']) for x in s])
