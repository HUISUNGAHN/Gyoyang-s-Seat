import csv,pickle,subprocess
csv.field_size_limit(10**9)
def good(i): return len(i)==13 and i.isdigit() and i[:5] in('97889','97911') and sum(int(x)*(3 if k%2 else 1) for k,x in enumerate(i))%10==0
A={};al=set();bad=0;rows=0
p=subprocess.Popen(['zcat','/root/w/nlk/train.csv.gz'],stdout=subprocess.PIPE,text=True,encoding='utf-8',errors='replace',bufsize=1<<22)
for r in csv.reader(p.stdout):
    if len(r)<8: continue
    rows+=1;i=r[0]
    if not r[2].strip(): continue
    if not i[:5] in('97889','97911'): al.add(i);continue
    if not good(i): bad+=1;continue
    o=A.get(i)
    if o is None: A[i]=[r[2].strip(),r[3].strip(),r[4].strip(),r[1].strip()[:12]]
    else:
        for k,x in((0,r[2]),(1,r[3]),(2,r[4]),(3,r[1][:12])):
            if not o[k]: o[k]=x.strip()
print('korean',len(A),'badcheck',bad,'other-prefix',len(al),'rows',rows)
import statistics as st
print('bytes',sum(len((v[0]+v[1]+v[2]).encode())+28 for v in A.values())/1e6,'capped',sum(len((v[0][:80]+v[1][:60]+v[2][:20]).encode())+28 for v in A.values())/1e6)
print(sum(len(v[0])>80 for v in A.values()),sum(len(v[1])>60 for v in A.values()))
pickle.dump(A,open('/root/w/nlk/A.pkl','wb'),-1)
