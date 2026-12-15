import json, wave, subprocess, numpy as np
EP='/home/claude/ep3'; SR=48000
ep=json.load(open(f'{EP}/episode.json')); T=json.load(open(f'{EP}/times.json'))
TOT=max(s['end'] for s in ep['shots']); N=int(TOT*SR)+SR
S=lambda n:T[n][0]; E=lambda n:T[n][1]
def rd(p):
    raw=subprocess.run(['ffmpeg','-v','error','-i',p,'-f','s16le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout
    return np.frombuffer(raw,'<i2').astype(np.float32)/32768
voice=np.zeros(N,np.float32)
for ln in ep['lines']:
    if ln['speaker']=='off': continue
    a=rd(f"{EP}/proc/{ln['id']}.wav"); i=int(ln['start']*SR); voice[i:i+len(a)]+=a
music=np.zeros(N,np.float32); sfx=np.zeros(N,np.float32)
tt=lambda n: np.arange(n)/SR
def note(f,d,amp,env_a=0.01,env_d=3.0,harm=0.3):
    t=tt(int(d*SR)); e=np.minimum(1,t/env_a)*np.exp(-t*env_d)
    return amp*e*(np.sin(2*np.pi*f*t)+harm*np.sin(4*np.pi*f*t))
def put(buf,t0,a):
    i=int(t0*SR); j=min(len(buf),i+len(a)); buf[i:j]+=a[:j-i]
mf=lambda m:440*2**((m-69)/12)
def pad(t0,t1,prog,root,bpm,amp=0.05,pluck=True):
    bar=60/bpm*4; t=t0; bi=0
    while t<t1:
        ch=prog[bi%len(prog)]; d=min(bar+0.6,t1-t+0.3)
        for k in ch:
            n=int(d*SR); x=tt(n); e=np.minimum(1,x/0.6)*np.minimum(1,np.maximum(0,(d-x))/0.6)
            put(music,t,amp*e*(np.sin(2*np.pi*mf(root+k)*x)+0.25*np.sin(4*np.pi*mf(root+k)*x)))
        if pluck:
            for s in range(4):
                ts=t+s*bar/4
                if ts<t1-0.2: put(music,ts,note(mf(root+12+ch[s%3]),1.2,0.045,0.005,4))
        t+=bar; bi+=1
    # fade edges
    for a,b in ((t0,t0+0.5),(t1-0.6,t1)):
        i,j=int(a*SR),int(b*SR); r=np.linspace(0,1,j-i) if a==t0 else np.linspace(1,0,j-i)
        music[i:j]*=r
    music[int(t1*SR):int((t1+1)*SR)]=0
def wedding(t0,t1):
    bpm=126; beat=60/bpm; t=t0; k=0
    mel=[0,4,7,9,7,4,2,4,5,4,2,0,2,4,7,4]
    while t<t1:
        # doira: low thump + slap
        put(music,t,note(80,0.25,0.5,0.002,18,0)); 
        n=int(0.08*SR); put(music,t+beat/2,0.18*np.random.RandomState(k).randn(n)*np.exp(-tt(n)*40))
        put(music,t,note(mf(62+mel[k%16]),beat*0.95,0.16,0.005,2.5,0.6))
        put(music,t+beat/2,note(mf(62+mel[(k*3+2)%16]),beat*0.45,0.1,0.005,4,0.6))
        t+=beat; k+=1
    music[int(t1*SR):int((t1+0.3)*SR)]=0
def click(t0,amp=0.35):
    n=int(0.03*SR); put(sfx,t0,amp*np.random.RandomState(int(t0*100)).randn(n)*np.exp(-tt(n)*150)+note(2400,0.03,amp*0.5,0.001,120,0))
def dum(t0,amp=0.9):
    t=tt(int(1.6*SR)); f=55*np.exp(-t*0.6); put(sfx,t0,amp*np.exp(-t*2.2)*np.sin(2*np.pi*np.cumsum(f)/SR))
def ding(t0): put(sfx,t0,note(1568,1.0,0.25,0.002,5,0.1)+note(2093,1.0,0.15,0.002,5,0.1))
def knock(t0):
    t=tt(int(0.25*SR)); put(sfx,t0,0.8*np.exp(-t*30)*np.sin(2*np.pi*110*t)+0.25*np.random.RandomState(7).randn(len(t))*np.exp(-t*60))
def whoosh(t0,d=0.5):
    n=int(d*SR); x=np.random.RandomState(3).randn(n); e=np.sin(np.pi*tt(n)/d)
    k=np.ones(30)/30; put(sfx,t0,0.12*np.convolve(x,k,'same')*e)
def scratch(t0,d):
    n=int(d*SR); x=np.random.RandomState(11).randn(n); e=0.5+0.5*np.sin(2*np.pi*7*tt(n)); put(sfx,t0,0.03*x*e)
def birds(t0,t1):
    rs=np.random.RandomState(5); t=t0+0.4
    while t<t1-0.6:
        f=rs.uniform(2800,4200); n=int(0.12*SR); x=tt(n)
        put(sfx,t,0.05*np.sin(2*np.pi*(f+1500*x/0.12)*x)*np.sin(np.pi*x/0.12))
        put(sfx,t+0.16,0.04*np.sin(2*np.pi*(f*1.1-1200*x/0.12)*x)*np.sin(np.pi*x/0.12))
        t+=rs.uniform(0.9,2.0)
WARM=([[0,4,7],[9,12,16],[5,9,12],[7,11,14]],50,72); SAD=([[0,3,7],[8,12,15],[3,7,10],[10,14,17]],45,64)
TENSE=([[0,3,6],[1,4,7],[0,3,6],[-1,3,6]],40,84)

def crickets(t0,t1,amp=0.035):
    rs=np.random.RandomState(9); t=t0+0.2
    while t<t1-0.4:
        for j in range(3):
            n=int(0.045*SR); x=tt(n)
            put(sfx,t+j*0.07,amp*np.sin(2*np.pi*4300*x)*np.sin(np.pi*x/0.045))
        t+=rs.uniform(0.6,1.1)
def chirp(t0):
    n=int(0.25*SR); x=tt(n); put(sfx,t0,0.22*np.sin(2*np.pi*(900+1600*x/0.25)*x)*np.exp(-x*6))
def ring(t0,t1):
    t=t0
    while t<t1-0.3:
        for j in range(6):
            put(sfx,t+j*0.07,note(1320 if j%2 else 1760,0.06,0.12,0.002,30,0))
        t+=1.2
def blub(t0):
    n=int(0.18*SR); x=tt(n); put(sfx,t0,0.25*np.sin(2*np.pi*(180+500*x/0.18)*x)*np.exp(-x*20))
def engine(t0,t1):
    n=int((t1-t0)*SR); x=tt(n); e=np.minimum(1,x/0.3)*np.clip((t1-t0-x)/1.2,0,1)
    put(sfx,t0,0.12*e*(np.sin(2*np.pi*48*x)+0.5*np.sign(np.sin(2*np.pi*24*x)))*0.6)
# hook
birds(0,E('gone'))
pad(S('din'),S('cnt'),*WARM,amp=0.035)
dum(E('l2')+0.05,0.6); ding(E('l2')+0.2)
for k in range(10): click(S('cnt')+k*0.06,0.25)
dum(S('cnt')+0.6); dum(S('cnt')+0.85,0.4)
for k in range(8): click(S('cnt')+0.9+k*0.1,0.2)
chirp(S('l3')+2.4)
# pain: consent
pad(S('din2'),S('nur1in')-0.2,*WARM,amp=0.03,pluck=False)
pad(E('nur1out')+0.1,E('gag')-1.9,*WARM,amp=0.035)
for k in range(6): ding(E('l11')+0.1+k*0.28)
pad(S('l12')-0.3,E('painend'),*TENSE,amp=0.028)
whoosh(S('unroll'),0.9); scratch(S('unroll'),1.1)
for k in range(4): ding(S('insta')+0.5+k*0.5)
# solution: smeta
pad(S('kit'),S('ghost'),*WARM,amp=0.04)
pad(E('ghost'),E('tip'),*WARM,amp=0.035)
for lid in ('l20','l22','l24','l30','l32','l34'): whoosh(E(lid)+0.05,0.4)
whoosh(E('l26')+0.05,0.3); whoosh(E('mouth')-0.9,0.6)
for k in range(10): click(S('calc')+0.1+k*0.09,0.25)
dum(S('ghost')+0.1)
for k in range(6): click(S('ghost')+0.3+k*0.07,0.2)
pad(S('walk'),E('walk2'),*SAD,amp=0.035,pluck=False)
dum(S('end3')); pad(S('end3')+0.2,E('end3')-0.1,*SAD,amp=0.04,pluck=False)
# 4-qism opening
pad(S('rec')+0.1,E('cnt4'),*TENSE,amp=0.03,pluck=False)
for k in range(8): click(E('l52')+0.2+k*0.07,0.25)
dum(E('l52')+0.8,0.5)
# nur: night ayvon (no music on the cards)
crickets(S('night'),E('smile'),0.03)
pad(S('night'),S('nur2in')-0.2,*SAD,amp=0.028,pluck=False)
pad(E('nur2out')+0.1,S('nur3in')-0.2,*SAD,amp=0.028,pluck=False)
pad(E('nur3out')+0.1,E('smile'),*WARM,amp=0.03,pluck=False)
for k in range(2): scratch(S('pen')+0.7+k*0.2,0.2)
scratch(S('pen')+1.4,0.5)
# cliff
birds(S('morning'),S('turn'))
pad(S('morning'),S('turn'),*WARM,amp=0.035)
wedding(S('turn')+0.4,S('l49')+0.2)
dum(S('freeze2')); whoosh(S('freeze2')+0.7,0.5)
pad(S('freeze2')+0.3,S('end'),*TENSE,amp=0.03,pluck=False)
for k in range(10): click(S('qcnt')+k*0.1,0.25)
dum(S('qcnt')+1.0,0.5)
dum(S('end')); pad(S('end')+0.2,E('end'),*SAD,amp=0.04,pluck=False)
env=np.abs(voice); k=int(0.25*SR); env=np.convolve(env,np.ones(k)/k,'same'); env=np.clip(env/0.02,0,1)
out=voice*1.0+music*(1-0.72*env)*0.7+sfx
out=out[:int(TOT*SR)]
out=out/max(1e-6,np.abs(out).max())*0.89
w=wave.open(f'{EP}/mix_pre.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out*32767).astype('<i2').tobytes()); w.close()
print('mix', TOT)
