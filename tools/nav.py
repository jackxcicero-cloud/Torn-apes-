"""Finds walking routes for the computer grubs. usage: python room.py TEX OUT 0, then python tools/nav.py OUT/warehouse_plan.json NAME [starts]"""
import json,math,sys
P=json.load(open(sys.argv[1])); name=sys.argv[2]; want=int(sys.argv[3]) if len(sys.argv)>3 else 0; C=P['cols']; solid=[c for c in C if len(c)<7]; floor=[c for c in C if len(c)>6]
def ground(x,y,z): return z<.05 or any(c[0]<=x<=c[1] and c[2]<=y<=c[3] and abs(c[5]-z)<.02 for c in floor)
def free(x,y,z,r):
    if not all(ground(x+a*r*.7,y+b*r*.7,z) for a,b in((0,0),(1,0),(-1,0),(0,1),(0,-1))): return False
    if any(c[0]-r<x<c[1]+r and c[2]-r<y<c[3]+r and c[4]<z+1.5 and c[5]>z+.2 for c in solid): return False
    return not any(c[0]-r*.5<x<c[1]+r*.5 and c[2]-r*.5<y<c[3]+r*.5 and c[4]<z+1.3 and c[5]>z+.05 for c in floor)
def seg(a,b,r):
    if abs(a[2]-b[2])>.05: return False
    n=max(1,int(math.dist(a,b)/.1)); return all(free(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n,a[2],r) for i in range(n+1))
R=P['navr']; cand=[]
for a,b,c,d,z in R:
    x=a+.5
    while x<b-.45:
        y=c+.5
        while y<d-.45:
            m=0
            for r in(.4,.6,.8,1,1.3):
                if free(x,y,z,r): m=r
                else: break
            if m: cand.append((m,(x*7.31+y*3.17)%1,x,y,z))
            y+=.25
        x+=.25
cand.sort(key=lambda q:(-q[0],q[1])); N=[]
for m,_,x,y,z in cand:                                # places to start a round, with room for two
    if len(N)<want and m>=.8 and all(math.dist((x,y),n[:2])+abs(z-n[2])>4.2 for n in N) and abs(y)<8: N.append((x,y,z))
starts=len(N); N+=[tuple(d) for d in P['navd']]; doors=len(N); E=[]
for s in P['navs']:
    i=len(N); N+=[tuple(p) for p in s]; E+=[(i+k,i+k+1) for k in range(len(s)-1)]
print('blocked doors',[N[i] for i in range(starts,doors) if not free(*N[i],.38)],'blocked stair ends',[(tuple(round(v,1) for v in p)) for s in P['navs'] for p in(s[0],s[-1]) if not free(*p,.38)])
for m,_,x,y,z in cand:
    if all(n[2]!=z or math.dist((x,y),n[:2])>2.1 for n in N): N.append((x,y,z))
E+=[(i,j) for i in range(len(N)) for j in range(i+1,len(N)) if (i,j) not in E and math.dist(N[i],N[j])<6 and seg(N[i],N[j],.36)]
up=list(range(len(N)))
def top(i):
    while up[i]!=i: i=up[i]
    return i
for a,b in E: up[top(a)]=top(b)
for m,_,x,y,z in cand:                                # extra corners that join places which cannot see each other
    if len({top(i) for i in range(len(N))})==1: break
    o=[i for i in range(len(N)) if abs(N[i][2]-z)<.05 and math.dist(N[i][:2],(x,y))<5.5]
    if len({top(i) for i in o})<2: continue
    o=[i for i in o if seg((x,y,z),N[i],.36)]
    if len({top(i) for i in o})>1:
        k=len(N); N.append((x,y,z)); up.append(k); E+=[(i,k) for i in o]
        for i in o: up[top(i)]=top(k)
adj=lambda i:{(b if a==i else a) for a,b in E if i in(a,b)}
for e in sorted(E,key=lambda e:-math.dist(N[e[0]],N[e[1]])):
    if N[e[0]][2]==N[e[1]][2] and any(math.dist(N[e[0]],N[k])+math.dist(N[k],N[e[1]])<math.dist(N[e[0]],N[e[1]])*1.12 for k in adj(e[0])&adj(e[1])): E.remove(e)
best=set()
for s in range(len(N)):
    if s in best: continue
    seen={s};q=[s]
    while q:
        for k in adj(q.pop()):
            if k not in seen: seen.add(k); q.append(k)
    if len(seen)>len(best): best=seen
bad=[i for i in range(len(N)) if i not in best]; print('nodes',len(N),'edges',len(E),'cut off',[(i,tuple(round(v,1) for v in N[i])) for i in bad])
keep=[i for i in range(len(N)) if i in best]; ix={i:k for k,i in enumerate(keep)}; starts=sum(i<starts for i in keep); doors=sum(i<doors for i in keep)-starts
f=lambda v:int(v) if v==int(v) else v
node=lambda n:[f(round(n[0],2)),f(round(-n[1],2) or 0)]+([f(round(n[2],2))] if n[2]>.05 else [])
js=f'NAV.{name} = new Nav({json.dumps([node(N[i]) for i in keep])},\n  {json.dumps([[ix[a],ix[b]] for a,b in E if a in ix and b in ix])});\nNAV.{name}.starts = {starts}; NAV.{name}.doors = {doors};'
open(sys.argv[1].replace('_plan.json','_nav.js'),'w').write(js)
