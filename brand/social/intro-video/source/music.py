# Original synthesized track, 96 bpm, 29 s
import numpy as np, wave
SR=44100;B=.625;T=29.0;N=int(T*SR);L=np.zeros(N);R=np.zeros(N);rng=np.random.default_rng(4)
def add(s,t,g,pan=0.):
  i=int(t*SR)
  if i>=N:return
  s=s[:N-i];L[i:i+len(s)]+=s*g*(1-max(pan,0));R[i:i+len(s)]+=s*g*(1+min(pan,0))
f=lambda m:440*2**((m-69)/12)
def pluck(m,d=1.4):
  t=np.arange(int(d*SR))/SR;w=2*np.pi*f(m)*t
  return (np.sin(w)+.45*np.sin(2*w)*np.exp(-5*t)+.25*np.sin(3*w)*np.exp(-9*t)+.12*np.sin(4.01*w)*np.exp(-16*t))*np.exp(-3.6*t)*np.minimum(t/.003,1)
def pad(m,d):
  t=np.arange(int(d*SR))/SR;e=np.minimum(t/.5,1)*np.minimum((d-t)/.5,1)
  return sum(np.sin(2*np.pi*f(m)*k*(1+x)*t)/k**1.8 for k in(1,2,3) for x in(-.002,.002))*e
def kick():
  t=np.arange(int(.35*SR))/SR;return np.sin(2*np.pi*(48*t+70*(1-np.exp(-28*t))/28))*np.exp(-9*t)
def noise(d,k,hp=True):
  t=np.arange(int(d*SR))/SR;n=rng.standard_normal(len(t));n=np.diff(n,prepend=0) if hp else n;return n*np.exp(-k*t)
def riser(d):
  t=np.arange(int(d*SR))/SR;return np.diff(rng.standard_normal(len(t)),prepend=0)*(t/d)**3
C=[(50,[62,66,69,74]),(47,[59,62,66,71]),(43,[59,62,67,71]),(45,[61,64,69,73])] # D Bm G A
bar=4*B
for b in range(12):
  t0=b*bar;r,ch=C[b%4] if b<10 else C[0]
  if b==10: r,ch=C[0]
  if t0>=T:break
  for m in ch[:3]:add(pad(m-12 if m>66 else m,min(bar+.4,T-t0)),t0,.028,.2*(-1)**m)
  if b<10:
    pat=[0,1,2,3,2,1,3,2]
    for i,p in enumerate(pat):
      g=.13 if i%2==0 else .085
      add(pluck(ch[p]+(12 if i in(3,6) else 0)),t0+i*B/2,g,.35*(-1)**i)
      add(pluck(ch[p]+(12 if i in(3,6) else 0)),t0+i*B/2+B*.75,g*.22,-.5*(-1)**i)
  t=np.arange(int(B*1.6*SR))/SR
  bass=(np.sin(2*np.pi*f(r-12)*t)+.3*np.sin(4*np.pi*f(r-12)*t))*np.exp(-1.6*t)*np.minimum(t/.01,1)*np.minimum((t[-1]-t)/.05,1)
  if 1<=b<10:
    for q in(0,1.5,2.5) :add(bass,t0+q*B,.17)
    for q in(0,2):add(kick(),t0+q*B,.42)
    for q in(1,3):add(noise(.16,26),t0+q*B,.045)
    for q in range(8):add(noise(.05,85),t0+q*B/2+(.02 if q%2 else 0),.018 if q%2 else .028,.3)
for e in(2.5,10,15,22.5,25):add(riser(.9),e-.9,.035)
for i,m in enumerate([62,66,69,74,78,81]):add(pluck(m,3.2),25+i*.09,.15,(-.3+.12*i))
add(kick(),25,.5)
x=np.stack([L,R],1);t=np.arange(N)/SR
x*=(np.minimum(t/.05,1)*np.clip((T-t)/1.6,0,1))[:,None];x=np.tanh(x*1.5);x*=.82/np.abs(x).max()
w=wave.open('music.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype('<i2').tobytes());w.close()
