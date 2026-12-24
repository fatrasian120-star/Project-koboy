import numpy as np, wave, os
H=os.path.dirname(os.path.abspath(__file__)); R=44100; rng=np.random.default_rng(3)
w=wave.open(os.path.join(H,"audio/kabayan.wav")); v=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float)/32768
N=max(len(v),int(50.6*R)); fx=np.zeros(N)
def T(d): return np.arange(int(d*R))/R
def put(at,sig,g):
    i=int(at*R); n=min(len(sig),N-i)
    if n>0: fx[i:i+n]+=sig[:n]*g
def noise(d,k):  # low-passed noise
    x=rng.standard_normal(int(d*R)); return np.convolve(x,np.ones(k)/k,"same")
def env(d,a=.01,p=2.0): t=T(d); return np.minimum(1,t/a)*np.clip(1-t/d,0,1)**p
def tone(d,f0,f1=None,vib=0):
    t=T(d); f=np.linspace(f0,f1 or f0,len(t))+vib*np.sin(2*np.pi*7*t); return np.sin(2*np.pi*np.cumsum(f)/R)
def snore(at): d=1.3; put(at,noise(d,60)*np.sin(np.pi*T(d)/d)**2*(1+.8*np.sign(np.sin(2*np.pi*28*T(d)))),.5)
def step(at): put(at,noise(.09,25)*env(.09,.002,3),.5)
def chirp(at):
    for k in range(3): put(at+k*.13,tone(.09,3000,4300)*env(.09,.01,1),.05)
def cluck(at):
    for k in range(2): put(at+k*.16,tone(.08,700,420)*env(.08,.005,2),.09)
def boing(at): put(at,tone(.5,180,620,60)*env(.5,.01,1.5),.22)
def whoosh(at,d=.45): put(at,noise(d,8)*np.sin(np.pi*T(d)/d)**3,.22)
def ting(at):
    for f,g in ((1760,.2),(2637,.12),(3520,.07)): put(at,tone(1.1,f)*env(1.1,.002,3),g)
def splash(at): put(at,noise(.8,4)*env(.8,.004,3),.5); put(at,tone(.25,320,90)*env(.25,.005,2),.25)
def creak(at,d=.7): put(at,np.sign(tone(d,70,130,18))*noise(d,6)*np.sin(np.pi*T(d)/d),.25)
def plak(at): put(at,noise(.16,2)*env(.16,.001,4),.8); put(at,tone(.12,190,80)*env(.12,.001,2),.4)
for t in (.3,2.0,3.7,33.9,35.4): snore(t)
for t in (.8,4.4,9.9,13.4,21.6,33.4,49.2): chirp(t)
for t in (5.4,12.2,37.0): cluck(t)
boing(6.95); whoosh(5.05)
for t in np.arange(9.9,13.0,.5): step(t)
for t in np.arange(13.2,16.0,.62): step(t)
put(13.6,tone(1.9,500,700,40)*env(1.9,.2,.6),.035)   # snail squeak
creak(18.3); creak(19.3,.9)
for t in (20.25,20.4): boing(t) if t<20.3 else None
put(20.25,noise(.35,30)*env(.35,.002,2),1.6); put(20.25,tone(.3,120,45)*env(.3,.002,2),.8); put(20.4,tone(.25,95,50)*env(.25,.002,2),.45)
whoosh(21.3); ting(23.55)
a=int(26.2*R); b=int(33.3*R); water=noise((b-a)/R,14)*(1+.5*np.sin(2*np.pi*.9*T((b-a)/R))); put(26.2,water*np.minimum(1,np.minimum(T((b-a)/R),(b-a)/R-T((b-a)/R))*3),.09)
put(49.1,noise(1.5,14),.07)
splash(31.75); whoosh(31.15)
boing(39.25); whoosh(36.55)
whoosh(47.55,.32); plak(47.85); plak(47.87)
mix=np.zeros(N); mix[:len(v)]+=v
mix+=fx*.55; mix/=max(1,np.abs(mix).max()/.97)
o=wave.open(os.path.join(H,"audio/mix.wav"),"w"); o.setnchannels(1); o.setsampwidth(2); o.setframerate(R); o.writeframes((mix*32767).astype(np.int16).tobytes())
