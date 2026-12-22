# Same repair as rach_fix.py for a score with repeats: put every part back on the shared 3/4 bar lines.
import json,glob,collections
R=480;d=json.load(open(glob.glob('/root/w/pdmx/PDMX/data/*/*/QmSyFi*.json')[0]));BAR=3*R
L=sorted((b['time'],b['measure']) for b in d['barlines']);occ=collections.defaultdict(list)
for i,(t,k) in enumerate(L): occ[k].append(i)
near=lambda x,g:abs(x/g-round(x/g))*g<=3
S=[k*20 for k in range(-40,31)]
for t in d['tracks']:
    by=collections.defaultdict(list)
    for n in t['notes']: by[min(occ[n['measure']],key=lambda i:abs(n['time']-L[i][0]-BAR/2))].append(n)
    def emit(i,s):
        c=0
        for n in by.get(i,[]):
            x=n['time']-L[i][0]-s
            if x<-4 or x>=BAR-4: c+=6
            elif x+n['duration']>BAR+8 and n['duration']<=BAR: c+=1.5
            if near(n['duration'],240) and not near(x,240): c+=1
            elif not near(x,40): c+=.6
        return c
    best={s:abs(s)/20 for s in S};back=[]
    for i in range(len(L)):
        g=min(best,key=best.get);nb={};bk={}
        for s in S:
            b=min((best[s],s),(best[g]+1.5,g));nb[s]=b[0]+emit(i,s);bk[s]=b[1]
        best=nb;back.append(bk)
    s=min(best,key=best.get);c=best[s];path=[0]*len(L)
    for i in reversed(range(len(L))): path[i]=s;s=back[i][s]
    for i,ns in by.items():
        for n in ns: n['time']=max(0,n['time']-path[i])
    print(t['name'],'cost',round(c,1),'end shift',path[-1]/R,'steps',[(L[i][1],path[i]/R) for i in range(1,len(L)) if path[i]!=path[i-1]][:20])
json.dump(d,open('/root/w/pdmx/waltzfix.json','w'))
G=[collections.defaultdict(set) for _ in d['tracks']]
for i,t in enumerate(d['tracks']):
    for n in t['notes']:
        for b in range(round(n['time']/80),max(round(n['time']/80)+1,round((n['time']+n['duration'])/80))): G[i][b].add(n['pitch']%12)
for q in range(0,1047,120):
    c=k=0
    for i in range(3):
        for b in range(q*6,q*6+720):
            p=G[i].get(b,());u=set().union(*(G[j].get(b,set()) for j in range(3) if j!=i))
            if u:
                for x in p:k+=1;c+=bool({(x+1)%12,(x+11)%12}&u)
    print(q,round(c/max(k,1),3),end=' ')
print([(round(t['time']/R),round(t['qpm'])) for t in d['tempos']])
