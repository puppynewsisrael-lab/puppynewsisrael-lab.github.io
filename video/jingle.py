# Original upbeat jingle for "חדשות הכלבלב": news-style brass sting, bouncy groove bed, slide-change chimes, outro.
# Usage: python3 jingle.py <total_seconds> <comma-separated transition times>  -> soundtrack.wav
import math, wave, struct, sys, random
random.seed(7)
SR=32000
total=float(sys.argv[1]) if len(sys.argv)>1 else 38.8
trans=[float(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 and sys.argv[2] else []
N=int(SR*(total+0.6)); buf=[0.0]*N
def f(n): return 440*2**((n-69)/12)
TW=2*math.pi
def add(t,dur,freq,amp,kind):
    s=int(t*SR); L=int(dur*SR)
    for i in range(L):
        j=s+i
        if j>=N or j<0: break
        x=i/SR; att=min(1,x/0.003); rel=min(1,(dur-x)/0.02)
        if kind=='brass':   # bright saw-ish stab
            env=min(1,x/0.015)*math.exp(-x*2.5)
            v=sum(math.sin(TW*freq*h*x)/h for h in range(1,7))*0.6*env*(1+0.15*math.sin(TW*5.5*x))
        elif kind=='pluck':  # bright staccato marimba/xylo
            v=math.sin(TW*freq*x)*math.exp(-x*14)+0.35*math.sin(TW*freq*3.9*x)*math.exp(-x*40)
        elif kind=='bell':
            v=math.sin(TW*freq*x)*math.exp(-x*4)+0.3*math.sin(TW*freq*2.76*x)*math.exp(-x*8)
        elif kind=='bass':   # bouncy short bass
            v=(math.sin(TW*freq*x)+0.35*math.sin(TW*2*freq*x)+0.1*math.sin(TW*3*freq*x))*math.exp(-x*9)
        elif kind=='kick':
            v=math.sin(TW*(50+90*math.exp(-x*35))*x)*math.exp(-x*14)
        elif kind=='clap':
            v=(random.random()*2-1)*(math.exp(-x*28)+0.5*math.exp(-max(0,x-0.012)*30)*(x>0.012))
        elif kind=='hat':
            v=(random.random()*2-1)*math.exp(-x*90)
        elif kind=='shaker':
            v=(random.random()*2-1)*math.sin(math.pi*min(1,x/dur))
        buf[j]+=v*amp*att*rel
B=60/132; E=B/2; S=B/4
def drums(t,end,amp=1.0):
    bar=0
    while t<end:
        for b in range(4):
            tb=t+b*B
            if tb>=end: break
            if b in (0,2): add(tb,0.35,0,0.55*amp,'kick')
            if b==2: add(tb+E+S,0.3,0,0.25*amp,'kick')
            if b in (1,3): add(tb,0.25,0,0.22*amp,'clap')
            for k in range(2): add(tb+k*E,0.05,0,(0.07 if k else 0.05)*amp,'hat')
            add(tb+S,0.08,0,0.03*amp,'shaker'); add(tb+3*S,0.08,0,0.03*amp,'shaker')
        t+=4*B; bar+=1
# ---------- INTRO (~3s): "ta-da-da-DAA!" brass + drum fill
hits=[(0,72,E*0.8),(E,72,E*0.8),(2*E,76,E*0.8),(3*E,79,B*0.9),(5*E,77,E*0.8),(6*E,79,E*0.8),(7*E,84,B*2.2)]
for t,n,d in hits:
    for iv in (0,-5,-8) if d>B else (0,-5):
        add(t,d,f(n+iv),0.13,'brass')
    add(t,0.4,f(n+12),0.10,'pluck')
for k in range(4): add(5*E+k*S,0.2,0,0.12+0.03*k,'clap')
t0=7*E
add(t0,0.4,0,0.7,'kick'); add(t0,0.3,0,0.3,'clap'); add(t0,1.6,f(36),0.35,'bass')
add(t0+B*1.5,0.4,f(91),0.13,'bell'); add(t0+B*2,0.4,f(96),0.13,'bell')   # playful "bark-bark" bells
# ---------- BED: bouncy I-vi-IV-V groove in C
start=t0+B*2.5; end=total-3.0
prog=[(48,[60,64,67,72]),(45,[57,60,64,69]),(41,[57,60,65,69]),(43,[59,62,67,71])]
mel=[0,2,1,3, 2,None,3,1, 0,2,3,None, 1,3,2,None]  # syncopated 16th-ish pattern indices (per 8th)
t=start; bar=0
drums(start,end,0.9)
while t<end:
    root,ch=prog[bar%4]
    for k,(off,o) in enumerate([(0,0),(E,12),(B+E,0),(2*B,0),(2*B+E,12),(3*B,7),(3*B+E,12)]):
        if t+off<end: add(t+off,0.22,f(root+o),0.30,'bass')
    for k in range(8):
        idx=mel[(k+(bar%2)*8)%16]
        if idx is None: continue
        tt=t+k*E
        if tt<end: add(tt,0.3,f(ch[idx]+12),0.12 if k%2==0 else 0.09,'pluck')
    # offbeat brass chord stabs on "and" of 2 and 4
    for off in (B+E,3*B+E):
        if t+off<end:
            for n in ch[:3]: add(t+off,0.12,f(n),0.035,'brass')
    t+=4*B; bar+=1
# ---------- slide-change sparkle
for x in trans:
    for k,n in enumerate((84,88,91,96)): add(x+k*0.05,0.5,f(n),0.06,'bell')
# ---------- OUTRO: brass "ta-da!" + final hit
o=total-2.8
for t,n,d in [(0,79,E*0.8),(E,77,E*0.8),(2*E,76,E*0.8),(3*E,84,1.9)]:
    for iv in (0,-5,-8) if d>B else (0,):
        add(o+t,d,f(n+iv),0.14,'brass')
    add(o+t,0.4,f(n+12),0.1,'pluck')
add(o+3*E,0.4,0,0.7,'kick'); add(o+3*E,0.3,0,0.3,'clap'); add(o+3*E,1.6,f(36),0.35,'bass')
add(o+3*E+B*1.5,0.6,f(96),0.12,'bell')
peak=max(abs(v) for v in buf) or 1
w=wave.open('soundtrack.wav','w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
fr=bytearray()
for i,v in enumerate(buf[:int(SR*total)]):
    g=min(1,(total-i/SR)/0.25)
    fr+=struct.pack('<h',int(max(-1,min(1,v/peak*0.9*g))*32000))
w.writeframes(bytes(fr)); w.close()
