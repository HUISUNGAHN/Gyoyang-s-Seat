import pickle,re,json,os,shutil,gzip,base64
# gzip kept as base64 text: every visitor can load .txt, but not every one can load .gz
out=lambda p,t:open(p.replace('.json','.txt'),'wb').write(base64.b64encode(gzip.compress(t.encode(),9,mtime=0)))
# Titles, authors and publishers are kept exactly as the National Library writes them; only runs of blanks are joined.
A=pickle.load(open('/root/w/nlk/A.pkl','rb'))
KR=re.compile('[^0-9a-z\uac00-\ud7a3\u3131-\u318e\u4e00-\u9fff]');key=lambda s:KR.sub('',s.lower())
LP=re.compile(r'^\s*[(（\[][^)）\]]*[)）\]]\s*');tkey=lambda s:key(LP.sub('',s)) or key(s)
sp=lambda s:re.sub(r'\s+',' ',s).strip()
cut=lambda s,n:s if len(s)<=n else s[:n-1]+'…'
L=[];skip=0
for i,v in A.items():
    t=cut(sp(v[0]),100);vol=sp(v[3])
    if vol and re.fullmatch(r'\d{1,3}',vol) and not re.search(r'(?<!\d)0*'+vol+r'(?!\d)',t): t+=' '+vol
    k=tkey(t)
    if not k: skip+=1;continue
    L.append((k,t,cut(sp(v[1]),70),cut(sp(v[2]),30),i))
L.sort()
D='/root/w/page/nlk';shutil.rmtree(D,ignore_errors=True);os.makedirs(D)
ix=dict(n=len(L),t=[],i=[]);N=[];cur=[];sz=0
def flush():
    global cur,sz
    if not cur:return
    n=len(ix['t']);ix['t'].append(cur[0][0]);out(f'{D}/t{n}.json','[\n'+',\n'.join(json.dumps(x[1:],ensure_ascii=False,separators=(',',':')) for x in cur)+'\n]');N.extend((x[4],n) for x in cur);cur=[];sz=0
for x in L:
    cur.append(x);sz+=len(''.join(x[1:]).encode())+14
    if sz>2_400_000:flush()
flush();N.sort()
for k in range(0,len(N),84000):
    p=N[k:k+84000];n=len(ix['i']);ix['i'].append(p[0][0]);out(f'{D}/i{n}.json','[\n'+',\n'.join(f'["{a}",{b}]' for a,b in p)+'\n]')
json.dump(ix,open(D+'/index.json','w'),ensure_ascii=False,separators=(',',':'))
print(ix['n'],len(ix['t']),len(ix['i']),'skip',skip)
