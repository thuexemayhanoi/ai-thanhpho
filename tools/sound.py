"""Original nonmusical sound cues. Run from the repository root with NumPy + SciPy."""
from pathlib import Path
from scipy import signal as sig
import io, wave, json, hashlib, sys
import numpy as np
SR=24000
P=np.pi
def synth(n):
    rng=np.random.default_rng(4312+n)
    un=rng.uniform
    a=np.zeros(9*SR)
    end=0
    def add(s,d,f,b=0,v=.4,tail=None,attack=.004,mod=0,rate=0,bend=0):
        # Resonator, sliding oscillator or filtered stochastic pressure burst
        nonlocal end
        start=round(SR*s)
        l=min(round(SR*d),len(a)-start)
        if l<=0: return
        end=max(end,start+l)
        t=np.arange(l)/SR
        env=np.minimum(1,t/attack)*np.minimum(1,(d-t)/min(.04,d/3))
        env*=np.exp(-t/tail) if tail else np.sin(P*t/d)**.75
        if b:
            lo=max(25,f-b/2)
            hi=min(SR*.48,f+b/2)
            z=sig.sosfilt(sig.butter(2,[lo,hi],fs=SR,btype='band',output='sos'),rng.standard_normal(l))
            z=z/(np.std(z)+1e-9)*.37
        else:
            z=np.sin(2*P*(f*t+.5*bend*t*t/d)+mod*np.sin(2*P*rate*t))
        a[start:start+l]+=v*env*z
    def hit(s,f=160,v=1,d=.25,m=0):
        add(s,.052,2200,3600,v,.008,.0006)
        add(s,.115,310,490,v,.022,.001)
        for ratio,gain in zip(([1,2.76,5.4,8.93] if m else [1,1.61,2.27,3.14]),[.6,.28,.15,.1]):
            if f*ratio<10200:add(s,d,f*ratio,0,v*gain,d/(4+ratio*.6),.001)
    def sk(s,d,f=3200,v=.4):
        for _ in range(max(4,int(78*d))):
            add(s+un(0,d),un(.016,.09),f*un(.65,1.4),f*.9,v*un(.15,1),.02,.002)
    def motor(s,d,f,rate,level):
        for k in range(1,7):
            add(s,d,k*f,0,level/k**.82,None,.02,k*.75,rate,k*f*.35)
        add(s,d,220,350,level*1.1)
    def crowd(s,d,count,v,kind):
        for j in range(count):
            st=s+un(0,d)
            hz=un(112,274)
            for i in range(3 if kind=='laugh' else 1):
                du=un(.1,.19) if kind=='laugh' else un(.3,.68)
                for k in range(1,7):
                    add(st+i*.19,du,hz*k,0,v/(2+abs(4-k)),None,.02,1.3*k,un(3,6),k*hz*(.49 if kind=='oh' else un(-.32,.12)))
                add(st+i*.19,du,850,1340,v)
    if n in (1,18,19,49,64):
        add(0,5,128,189,.23)
        add(0,5,582,1040,.13)
        if n in (1,49):
            crowd(.03,4.1,65,.13,'talk')
            for t in un(0,4.5,13):hit(t,un(1200,2500),.1,.25,1)
        if n in (19,49,64):
            for t in un(0,4.3,38):add(t,un(.15,.62),un(450,2000),800,.08)
            for t in un(0,4.4,23):add(t,.05,un(350,800),0,.036,bend=380)
        if n in (18,64):
            motor(.14,4,75 if n==18 else 49,13,.18)
            if n==18:
                for t in [.5,.64,3.25]:add(t,.13,2640,0,.06,bend=620)
            else:hit(2.5,86,.1,1.7,1)
    elif n in (2,59):
        for k in range(6):
            t=.04+k*(.234 if n==2 else .47)
            if n==59:add(t,.18,750,0,.14,bend=-280)
            hit(t+.11,un(76,104),1,.25,n==59)
            hit(t+.16,358,.3,.12,1)
            sk(t+.12,.07,1700,.23)
    elif n in (3,12,23,28,60):
        for i in range({3:4,12:11,23:15,28:1,60:9}[n]):
            t=.03+i*{3:.19,12:.105,23:.13,28:.2,60:.115}[n]
            sk(t,un(.07,.27),{3:3100,12:2700,23:5600,28:1400,60:4100}[n])
            if n==12:hit(t+.045,370,.22,.14)
            if n==28:add(t,.53,360,670,.88)
            if n==60:add(t,.087,2000,720,.125,mod=4,rate=13)
        if n==23:add(0,2.3,1200,2360,.23)
    elif n in (4,6,14,15,25,43,54):
        for t,f,g in {4:[(.11,112,1),(.156,256,.23)],6:[(.01,510,.46),(.14,285,.82),(.175,830,.33)],14:[(.02,204,.9),(.08,1415,.48),(.25,85,.48)],15:[(.03,870,.8),(.16,875,.72),(.24,880,.63)],25:[(.05,348,1),(.081,615,.35)],43:[(.017,648,.7),(.087,912,.45)],54:[(.01,492,.28),(.22,395,.9)]}[n]:hit(t,f,g,.35 if n!=14 else .72,n in [6,14,15])
        if n==4:sk(.012,.09,1380,.23)
        if n==54:
            add(.187,.127,235,0,.6,bend=570)
            add(.23,.25,1250,2190,.6,.065)
    elif n in (5,11,13,22,61):
        f,d,v,sw={5:(820,1.12,1,3150),11:(142,2.4,.78,675),13:(650,.6,.12,-459),22:(1230,.38,.41,625),61:(450,.59,.16,-390)}[n]
        for k in [1,1.024,1.995]:add(0,d,f*k,0,v/k,None,.013,1.6,un(7,18),k*sw)
        for i in range(6):add(d*i/9,d/3,250+(6-i)*f*.72,f*2,.64)
        if n==11:motor(.1,2.4,62,3,.72)
        if n==13:sk(.16,.2,4200,.36)
    elif n in (7,9,20,27,37,46,55):
        d,r,f={7:(1.9,12,123),9:(1.54,19,350),20:(2.1,6,92),27:(1.15,4,150),37:(3.6,5,184),46:(1.34,25,710),55:(2.5,2,460)}[n]
        for k in range(int(d*r)):
            t=k/r
            hit(t,f*un(.84,1.16),un(.15,.43),.11 if n in (7,9,46) else .68,n!=7)
        if n!=55:motor(0,d*.97,55 if n!=46 else 342,r,.27)
        if n in (9,20,27,37):hit(d,77,1,.73,1)
        if n in (27,37,46):add(.03,d,860 if n==37 else 470,0,.16,None,.02,2.5,11,-302)
        if n in (46,55):sk(.08,d*.83,4200,.18)
    elif n in (8,29,30,36):
        if n==30:
            add(0,1.42,600,950,.57)
            add(.2,.99,172,0,.12,None,.02,2,6,-85)
        else:
            crowd(0,1.18 if n==29 else .43,21 if n!=36 else 4,.26,'laugh' if n==29 else 'oh' if n==8 else 'talk')
            if n==36:sk(.05,1,4950,.45)
    elif n in (10,16,17,39,58):
        if n==10:
            for k in range(4):hit(.103*k,85,.6)
            motor(.24,2.3,78,27,.55)
            motor(.85,1.46,104,28,.38)
        if n==16:
            for t in [.07,.36,.87,1.09,1.63]:
                hit(t,61,1,.45)
                motor(t,.3,64,22,.66)
        if n==17:
            for k in range(1,10):add(.04,1.86,k*114,0,.5/np.sqrt(k),None,.22,3.2*k,28,-k*67)
            add(.23,1.42,300,522,1)
        if n==39:
            motor(0,3.4,64,21,.26)
            add(0,3.4,770,1480,.83)
            add(.1,3.1,940,0,.14,bend=1430)
        if n==58:
            for i in range(19):add(.067*i,.137,335+105*np.sin(i*.2),0,.26,None,.01,4,34,-28)
            hit(1.32,174,.6)
    elif n in (21,26,31,33,38,44,47,48,62):
        f,d,b,count={21:(260,.26,660,1),26:(1238,1.1,2,1),31:(720,.65,3,4),33:(3040,.85,-54,1),38:(480,.4,886,3),44:(151,.22,-15,2),47:(859,1.82,0,1),48:(1435,.18,27,7),62:(966,.75,-889,1)}[n]
        for i in range(count):
            t=.026+i*d*(.64 if n==31 else 1.18)
            for k in ([1,1.034] if n==33 else [1,2.34,3.86]):
                add(t,d,f*k,0,.5/k,d*.22 if n in [26,31,47] else None,.006,.42 if n not in (33,44,48) else 2.7,24,b*k)
        if n==21:sk(0,.2,4500,.16)
        if n==33:add(.035,.8,3450,1810,.3)
        if n==62:hit(.7,120,.4)
    elif n in (24,50,51,53):
        d={24:2.7,50:2.12,51:1.94,53:1.21}[n]
        if n==51:add(.025,d,4450,7650,.9)
        if n==24:
            for t in (0,.93,1.82):add(t,.91,435,720,.59)
        for i in range({24:33,50:86,51:265,53:16}[n]):
            t=un(.02,d-.04)
            if n==53:t=.29*(i//4)+un(0,.06)
            if n!=51:add(t,un(.026,.08),un(220,745),0,un(.07,.3),.019,.002,0,0,un(116,644))
            add(t,.05,un(1100,4600),1850,.45,.009,.001)
    elif n in (32,34,35,45,52,56,57):
        seq={32:[.02,.64,1.09,1.41,1.63],34:un(.02,2,92),35:[.01,.51,1.01,1.51],45:np.cumsum(un(.056,.176,13)),52:[.017,.137,.49],56:[.03],57:[.02,.33,.51,.626,.709,.772]}[n]
        for i,t in enumerate(seq):
            if n==34:
                add(t,.12,un(950,2100),1500,un(.38,.72),.023,.001)
                add(t,.05,3200,5200,.41,.01,.001)
            else:
                f={32:112,35:1050+(i%2)*170,45:un(310,571),52:un(1430,1850),56:1174,57:2440}[n]
                hit(t,f,.73**i if n in (32,57) else .55,{32:.32,35:.075,45:.094,52:.54,56:2.28,57:.36}[n],n in [52,56,57])
                if n==32:add(t,.15,168,0,.31*.7**i,.046,.002,bend=-71)
    elif n in (40,41,42,63):
        if n==42:
            for t in un(.01,.81,32):add(t,.046,3510,6500,.92,.007,.0004)
            add(.05,.8,100,0,.2,None,.004,1.7,96)
        else:
            for i in range(7):
                f={40:510,41:112,63:272}[n]*un(.51,1.13)
                add(i*.29,un(.5,2.75),f,1.58*f,.57)
            if n==41:hit(.125,52,.72,1.51)
            if n==63:add(.14,3.45,156,0,.16,None,.25,.5,3,-33)
    else:raise ValueError(n)
    out=a[:end].copy()
    out-=out.mean()
    out=np.pad(out,(192,round(.14*SR)))
    for t,g in [(.032,.085),(.067,.049),(.101,.024)]:
        shift=round(t*SR)
        out[shift:]+=g*out[:-shift]
    return np.rint(out/np.max(abs(out))*22935).astype('<i2')

def main():
    root=Path('audio')
    master=json.loads((root/'index.json').read_text())
    root.mkdir(exist_ok=True)
    index={}

    for i in range(1,65):
        key=f'AT{i:02}'
        if master[key]['source']=='Sound':
            index[key]=master[key]
            assert hashlib.sha256((root/(key+'.wav')).read_bytes()).hexdigest()==index[key]['sha256']
            continue
        raw=synth(i)
        assert len(raw)>2400 and np.max(np.abs(raw))<32767 and np.std(raw)>240
        dest=io.BytesIO()
        with wave.open(dest,'wb') as wav:
            wav.setparams((1,2,SR,0,'NONE','NONE'))
            wav.writeframes(raw.tobytes())
        clip=dest.getvalue()
        index[key]=dict(size=len(clip),duration=round(len(raw)/SR,3),sha256=hashlib.sha256(clip).hexdigest(),source="tools/sound.py")
        (root/(key+'.wav')).write_bytes(clip)
    assert len(set(x['sha256'] for x in index.values()))==64

    (root/'index.json').write_text(json.dumps(index,indent=1)+'\n')
    print(sum(x["size"] for x in index.values()),'bytes /',sum(x['duration'] for x in index.values()),'seconds')
if __name__=='__main__':main()
