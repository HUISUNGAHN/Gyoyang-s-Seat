# The open data set drops rests inside triplets, so parts run ahead of the bar lines. Every bar here has four beats and each note knows
# its bar, so find the shift per bar (a multiple of 1/6 beat that only grows) that puts every note back inside its bar and on the grid.
import json,glob,collections
R=480;d=json.load(open(glob.glob('/root/w/pdmx/PDMX/data/*/*/QmQEkW*.json')[0]));U=80  # 1/6 beat
DEF=[]
near=lambda x,g:abs(x/g-round(x/g))*g<=3
tot=0
for t in d['tracks']:
    by=collections.defaultdict(list)
    for n in t['notes']: by[n['measure']].append(n)
    M=range(1,331);trip=lambda m:any(not near(n['duration'],60) for n in by.get(m,[]))
    lo=min(n['time']-(n['measure']-1)*4*R for n in t['notes']);S=[-k*U for k in range(0,int(-lo/U)+2)]
    def emit(m,s):
        c=0
        for n in by.get(m,[]):
            x=n['time']-(m-1)*4*R-s
            if x<-4 or x>=4*R-4: c+=6
            elif x+n['duration']>4*R+8 and n['duration']<=4*R: c+=1.5
            if near(n['duration'],240) and not near(x,240): c+=1
            elif not near(x,80) and not near(x,60): c+=1
        return c
    best={s:(0 if s==0 else 1e9) for s in S};back=[]
    for m in M:
        pc=min((v,s) for s,v in best.items());nb={};bk={};run=(1e9,None)
        chg=1 if m>1 and trip(m-1) else (2.5 if m>1 and not by.get(m-1) else 5)
        for s in S: # decreasing order: run holds the best over larger-or-equal shifts
            o=(best[s],s);c=(run[0]+chg,run[1]);b=min(o,c,key=lambda q:q[0]);nb[s]=b[0]+emit(m,s);bk[s]=b[1]
            if best[s]<run[0]: run=o
        best=nb;back.append(bk)
    s=min(best,key=best.get);cost=best[s];path={}
    for m in reversed(M): path[m]=s;s=back[m-1][s]
    DEF.append({m:path[m]-path[m+1] for m in range(1,330) if path[m]!=path[m+1]})
    bad=0
    for n in t['notes']:
        n['time']-=path[n['measure']]
        if emit(n['measure'],0): pass
    bad=sum(1 for m in M if any(not(-4<=n['time']-(m-1)*4*R<4*R) for n in by.get(m,[])))
    print(t['name'],'final shift',round(path[330]/R,2),'cost',round(cost,1),'bars outside',bad,'changes',sum(path[m]!=path[m+1] for m in range(1,330)))
last=0
json.dump(d,open('/root/w/pdmx/rachfix.json','w'))
# consonance per track before/after
def cons(d):
    G=[collections.defaultdict(set) for _ in d['tracks']]
    for i,t in enumerate(d['tracks']):
        for n in t['notes']:
            for b in range(round(n['time']/80),max(round(n['time']/80)+1,round((n['time']+n['duration'])/80))): G[i][b].add(n['pitch']%12)
    o=[]
    for i in range(8):
        c=k=0
        for b,p in G[i].items():
            u=set().union(*(G[j].get(b,set()) for j in range(8) if j!=i))
            if u:
                for x in p: k+=1;c+=bool({(x+z)%12 for z in(1,11)}&u)
        o.append(round(c/k,3))
    return o
BASE=json.loads(json.dumps(d))
# a dropped rest can sit in the middle of a bar: try each place and keep the one that fits the other parts best
def grid(skip,m):
    g=collections.defaultdict(set)
    for i,t in enumerate(d['tracks']):
        if i==skip: continue
        for n in B[i].get(m,[]):
            for b in range(round(n['time']/80),max(round(n['time']/80)+1,round((n['time']+n['duration'])/80))): g[b].add(n['pitch']%12)
    return g
B=[]
for t in d['tracks']:
    q=collections.defaultdict(list)
    for n in t['notes']: q[n['measure']].append(n)
    B.append(q)
moved=0
for rnd in range(2):
    for i,t in enumerate(d['tracks']):
        for m,D in DEF[i].items():
            ns=B[i].get(m,[])
            if len(ns)<2 or D>4*R: continue
            g=grid(i,m);on=sorted({n['time'] for n in ns});t0=[n['time'] for n in ns];best=(1e9,None)
            if ns[0].get('mv'): continue
            for cut in [None]+on[1:]:
                sc=0 if cut is None else .4
                for n,x in zip(ns,t0):
                    y=x+(D if cut is not None and x>=cut else 0)
                    if y+n['duration']>m*4*R+8: sc+=3
                    for b in range(round(y/80),max(round(y/80)+1,round((y+n['duration'])/80))):
                        u=g.get(b,());
                        if u: sc+=(.25 if {(n['pitch']+1)%12,(n['pitch']-1)%12}&set(u) else 0)-(.15 if n['pitch']%12 in u else 0)
                if sc<best[0]: best=(sc,cut)
            if best[1] is not None:
                moved+=1
                for n in ns:
                    n['mv']=1
                    if n['time']>=best[1]: n['time']+=D
print('rests put back inside a bar',moved)
bl={b['measure']:b['time'] for b in d['barlines']}
for x in d['tempos']: x['time']=(x['measure']-1)*4*R+min(4*R-1,max(0,x['time']-bl.get(x['measure'],x['time'])))
json.dump(d,open('/root/w/pdmx/rachfix.json','w'))
print('shift only',cons(BASE));print('semitone clashes before',cons(json.load(open(glob.glob('/root/w/pdmx/PDMX/data/*/*/QmQEkW*.json')[0]))));print('after ',cons(d))
T=[(b['time']/R,b['measure']) for b in d['barlines']]
print([(round(x['time']/R,1),x['measure'],round(x['qpm'])) for x in d['tempos']][-30:] if 'measure' in d['tempos'][0] else d['tempos'][0])
