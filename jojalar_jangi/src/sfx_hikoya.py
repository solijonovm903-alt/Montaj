import numpy as np, wave
SR=44100; D=34.7; n=int(SR*D); t=np.arange(n)/SR
out=np.zeros(n); rng=np.random.default_rng(5); wn=rng.standard_normal(n)
def add(at,sig):
    i=int(at*SR); e=min(n,i+len(sig)); out[i:e]+=sig[:e-i]
def tt(L): return np.arange(int(L*SR))/SR
# light playful melody 0-6.2 (pentatonic plucks)
notes=[523,587,659,784,880,784,659,587]
for k,b in enumerate(list(np.arange(0,6.2,.3))+list(np.arange(31.5-.3*8,D,.3))):
    x=tt(.35); f=notes[k%8]; add(b,(np.sin(2*np.pi*f*x)+.3*np.sin(4*np.pi*f*x))*np.exp(-x*9)*.12)
# giggles 3-6
for b in np.arange(3.0,6.0,.17):
    x=tt(.1); f=900+300*rng.random(); add(b,np.sin(2*np.pi*f*x*(1+x*3))*np.exp(-x*30)*.08)
# danger: low drone + heartbeat from 6.2 to 21.8
pad=sum(a*np.sin(2*np.pi*f*t) for f,a in [(55,.5),(58.3,.35),(82.4,.25)])
m=np.clip((t-6.2)/1,0,1)*np.clip((21.8-t)/.8,0,1)
out+=pad*m*.07
def beat(at,a):
    x=tt(.3); add(at,np.sin(2*np.pi*(45+70*np.exp(-x*25))*x)*np.exp(-x*10)*a)
for b in np.arange(6.4,21.6,.8): beat(b,.45); beat(b+.22,.3)
# fox stomps
for b in list(np.arange(6.3,10,.45))+list(np.arange(15.0,16.2,.3)): x=tt(.4); add(b,np.sin(2*np.pi*(35+40*np.exp(-x*20))*x)*np.exp(-x*8)*.5+wn[:len(x)]*np.exp(-x*40)*.05)
# sting at fox reveal & "qochmadi"
for a,f in [(6.22,110),(16.36,220)]:
    x=tt(1.6); add(a,(np.sin(2*np.pi*f*x)+np.sin(2*np.pi*f*1.5*x)*.6+np.sin(2*np.pi*f*2*x)*.4)*np.exp(-x*2)*.18)
# running scatter
x=tt(1.2); add(8.82,wn[:len(x)]*np.exp(-x*3)*.06)
# hopeful upbeat from 21.8: chords + kick
prog=[(262,330,392),(220,262,330),(175,220,262),(196,247,294)]
for k,b in enumerate(np.arange(21.8,31.0,1.6)):
    x=tt(1.7); ch=prog[k%4]; add(b,sum(np.sin(2*np.pi*f*x) for f in ch)*np.minimum(1,x*8)*np.exp(-x*1.2)*.06)
for b in np.arange(21.8,31.2,.4):
    x=tt(.25); add(b,np.sin(2*np.pi*(50+80*np.exp(-x*30))*x)*np.exp(-x*12)*.35)
# pops and dings
for a in [22.3,24.6]+[27.25+k*.1 for k in range(10)]:
    x=tt(.12); add(a,np.sin(2*np.pi*(500+2500*x/.12)*x)*np.exp(-x*25)*.35)
for a in [21.84,24.21,26.16]:
    x=tt(.6); add(a,(np.sin(2*np.pi*1318*x)+.5*np.sin(2*np.pi*1975*x))*np.exp(-x*6)*.18)
# whooshes on cuts
for c in [2.62,6.22,8.82,10.05,11.64,14.94,16.36,18.16,21.84,29.0,31.5,34.5]:
    L=int(.4*SR); i=int((c-.25)*SR); w=np.convolve(wn[i:i+L]*np.sin(np.pi*np.arange(L)/L)**2*.1,np.ones(8)/8,'same'); out[i:i+L]+=w
out=np.tanh(out*1.2)*.8
with wave.open('sfx_hikoya.wav','w') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes())
