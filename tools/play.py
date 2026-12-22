# Builds one MIDI file per piece from the open scores (Mutopia Project CC0, PDMX CC0) and plays it with a sound font.
import json,glob,random,sys,subprocess,mido
P='/root/w/pdmx/PDMX/data/*/*/'
L='/root/w/ly/'
R=480
def js(pat,ped=0,scale=1,tempo=None,prog=None,vol=None):
    d=json.load(open(pat if pat[0]=='/' else glob.glob(P+pat+'*.json')[0]));f=R/d['resolution'];tr=[]
    T=[(int(t['time']*f),t['qpm']*scale) for t in d['tempos']] if not tempo else tempo
    for k,t in enumerate(d['tracks']):
        dy=sorted((int(a['time']*f),a['annotation'].get('velocity') or 64) for a in t['annotations'] if a['annotation']['name']=='Dynamic' and a['annotation'].get('velocity'))
        ns=[]
        for n in t['notes']:
            s=int(n['time']*f);v=64
            pr=[x for x in dy if x[0]<=s];nx=[x for x in dy if x[0]>s][:1]
            if pr:
                v=pr[-1][1]
                if nx and nx[0][0]-s<R*4 and nx[0][1]!=v: v=v+(nx[0][1]-v)*(1-(nx[0][0]-s)/(R*4))*.7
            elif dy: v=dy[0][1]
            ns.append((s,max(60,int(n['duration']*f)),n['pitch'],v))
        tr.append((prog[k] if prog else t['program'],ns,(vol or {}).get(k,100)))
    return tr,T
def ly(path,prog,T,vol=None,sh={}):
    m=mido.MidiFile(L+path);f=R/m.ticks_per_beat;tr=[];k=0
    for t in m.tracks:
        now=0;on={};ns=[]
        for e in t:
            now+=e.time
            if e.type=='note_on' and e.velocity: on.setdefault(e.note,[]).append((now,e.velocity))
            elif e.type in('note_on','note_off') and on.get(e.note):
                s,v=on[e.note].pop(0);ns.append((int(s*f),max(40,int((now-s)*f)),e.note+sh.get(k,0),v))
        if ns: tr.append((prog[k] if k<len(prog) else prog[-1],ns,(vol or {}).get(k,100)));k+=1
    return tr,T
def write(name,trT,pedal=None):
    tr,T=trT;random.seed(7);m=mido.MidiFile(ticks_per_beat=R);c=mido.MidiTrack();m.tracks.append(c);last=0
    for s,q in sorted(T): c.append(mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(q),time=s-last));last=s
    end=max(s+d for _,ns,_ in tr for s,d,_,_ in ns);ch=0
    for i,(p,ns,vol) in enumerate(tr):
        if ch==9: ch=10
        pan=64 if len(tr)<3 else int(28+72*i/(len(tr)-1));ev=[(0,0,('program_change',dict(program=p))),(0,1,('control_change',dict(control=7,value=vol))),(0,1,('control_change',dict(control=10,value=pan))),(0,1,('control_change',dict(control=91,value=60)))]
        for s,d,n,v in ns:
            s2=max(0,s+random.randint(-4,4));v2=max(20,min(120,int(v*.85+14+random.randint(-4,4))))
            ev+=[(s2,3,('note_on',dict(note=n,velocity=v2))),(s2+d-6,2,('note_off',dict(note=n,velocity=0)))]
        if pedal and p==0:
            for s in range(0,end,pedal): ev+=[(s+30,1,('control_change',dict(control=64,value=100))),(s+pedal-12,1,('control_change',dict(control=64,value=0)))]
        ev.sort(key=lambda x:x[:2]);t=mido.MidiTrack();m.tracks.append(t);last=0
        for s,_,(ty,kw) in ev: t.append(mido.Message(ty,channel=ch,time=s-last,**kw));last=s
        ch+=1
    m.save(f'/root/w/audio/{name}.mid');json.dump([[n[:3] for n in ns] for _,ns,_ in tr],open(f'/tmp/{name}.notes','w'));print(name,'tracks',len(tr),'notes',sum(len(x[1]) for x in tr),'beats',end/R,'sec',round(m.length),flush=True)
def swan():
    tr,_=js('QmPEf',vol={0:122,1:78});p,ns,v=tr[0]
    # the six-beat opening rest of the cello was stored as four beats
    tr[0]=(p,[(s+2*R,d,n,min(127,x+18)) for s,d,n,x in ns],v)
    return tr,[(0,62),(146*R,56),(154*R,48)]
B=R*2 # one 2/4 bar
def fermata(bars,base,slow): 
    o=[(0,base)]
    for b in bars: o+=[((b-1)*B,slow),(b*B,base)]
    return o
S={
'beethoven5':lambda:write('beethoven5',ly('b5/Symphony5_1-m.midi',[73,68,71,70,60,56,47,48,48,48,42,43],fermata([2,5,21,24,126,129,145,148],196,75),{5:85,6:95},{11:-12})),
'beethoven7':lambda:write('beethoven7',ly('b7/Symphony7_2.midi',[73,68,71,70,60,56,47,48,48,48,42,43],[(0,72)],{5:85},{2:-12,4:-12,5:-7,11:-12})),
'clair':lambda:write('clair',ly('cl/debussy_Ste_Bergamesq_Clair-m.midi',[0],[(0,66),(int(26*4.5*R),80),(int(42*4.5*R),74),(int(50*4.5*R),64)]),int(1.5*R)),
'bach':lambda:write('bach',ly('ba/bwv1007.midi',[42],[(0,72),(41*4*R,56)])),
'mozart':lambda:write('mozart',js('QmbUn1',scale=.78,vol={6:122,**{k:78 for k in range(12) if k!=6}})),
'nocturne':lambda:write('nocturne',ly('no/n.midi',[0,0],[(0,64),(int(216*R),50)]),int(1.5*R)),
'swan':lambda:write('swan',swan(),R*3),
'waltz':lambda:write('waltz',js('/root/w/pdmx/waltzfix.json',prog=[73,48,71],vol={0:95,1:120,2:100})),
'rach':lambda:write('rach',js('/root/w/pdmx/rachfix.json',vol={7:120,0:95,1:85})),
}
S[sys.argv[1]]()
subprocess.run(['fluidsynth','-ni','-g','0.6','-r','44100','-F',f'/root/w/audio/{sys.argv[1]}.wav','/usr/share/sounds/sf3/MuseScore_General_Full.sf3',f'/root/w/audio/{sys.argv[1]}.mid'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
