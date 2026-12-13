import numpy as np, wave
SR=44100; D=67.6; n=int(SR*D); t=np.arange(n)/SR
out=np.zeros(n)
rng=np.random.default_rng(3)
def env(a,b,fi=.3,fo=.5):
    e=np.clip((t-a)/fi,0,1)*np.clip((b-t)/fo,0,1); return e
# tension pad: minor chord drones, slow swell, pulse
pad=np.zeros(n)
for f,amp in [(55,.5),(65.4,.3),(82.4,.35),(110,.2),(130.8,.12)]:
    pad+=amp*np.sin(2*np.pi*f*t+np.sin(2*np.pi*.1*t)*2)
pulse=.6+.4*np.abs(np.sin(np.pi*t*1.2))**4
out+=pad*pulse*.05*np.clip(t/1.5,0,1)*np.clip((D-t)/1.5,0,1)
# heartbeat-ish kick every beat 34.9-48.8 (upbeat rules section) -> softer clicks
def kick(at,amp=.5):
    i=int(at*SR); L=int(.25*SR); tt=np.arange(L)/SR
    k=np.sin(2*np.pi*(50+90*np.exp(-tt*30))*tt)*np.exp(-tt*12)*amp
    e=min(n,i+L); out[i:e]+=k[:e-i]
for b in np.arange(0,D-1,.75): kick(b,.25 if b<34.9 or b>48.8 else .35)
# rumble
br=np.cumsum(rng.standard_normal(n)); br-=np.convolve(br,np.ones(2000)/2000,'same'); br/=np.abs(br).max()+1e-9
rum=(env(5.4,8.2,.4,.6)+env(20.7,26.0,.6,.8)*1.2)
out+=br*rum*.55
# whoosh on cuts
cuts=[1.17,3.5,5.4,8.2,10.52,13.6,16.52,19.2,20.72,23.41,26.04,29.08,32.44,34.92,41.65,48.88,53.12,59.16,64.16]
wn=rng.standard_normal(n)
for c in cuts:
    i=int((c-.25)*SR); L=int(.4*SR); tt=np.arange(L)/SR
    w=wn[i:i+L]*np.sin(np.pi*tt/.4)**2*.12
    # crude lowpass
    w=np.convolve(w,np.ones(8)/8,'same'); out[i:i+L]+=w
# pops for chick drops
for a in [37.0,39.8,42.25,42.37,42.49,42.61]+[45.55+k*.1 for k in range(10)]:
    i=int(a*SR); L=int(.12*SR); tt=np.arange(L)/SR
    p=np.sin(2*np.pi*(500+2500*tt/.12)*tt)*np.exp(-tt*25)*.35
    out[i:i+L]+=p
# dings on rows
for a in [36.86,39.68,41.65,45.12]:
    i=int(a*SR); L=int(.6*SR); tt=np.arange(L)/SR
    d=(np.sin(2*np.pi*1318*tt)+.5*np.sin(2*np.pi*1975*tt))*np.exp(-tt*6)*.18
    out[i:i+L]+=d
# timer impact at 26.04 and title hit at 0
for a in [0.02,26.04]:
    i=int(a*SR); L=int(1.2*SR); tt=np.arange(L)/SR
    out[i:i+L]+=(np.sin(2*np.pi*(40+60*np.exp(-tt*8))*tt)*np.exp(-tt*3)*.7+wn[:L]*np.exp(-tt*20)*.15)
# ticks during timer 29-34.9
for a in np.arange(29.08,34.9,1.0):
    i=int(a*SR); L=int(.03*SR); out[i:i+L]+=wn[:L]*np.exp(-np.arange(L)/SR*200)*.3
out=np.tanh(out*1.2)*.8
s=(out*32767).astype(np.int16)
with wave.open('sfx.wav','w') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(s.tobytes())
