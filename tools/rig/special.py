"""Rig riêng cho vai không phải dáng người: Cầu Đồng Bộ (NV13), khủng long (VT08), bé trong nôi bay (VT26)."""
import sys,json
from build import *
def load(n,cut=()):
    im=cv2.imread(str(CACHE/f'cast/{n}.png'),-1);H,W=im.shape[0]//4,im.shape[1]//4;m=1 if W>700 else 2;h,w=H*m,W*m;A4=im[...,3].astype(np.float32)/255
    for q in cut:A4[poly(A4.shape,q,4)]=0
    A=cv2.resize(A4,(w,h),interpolation=cv2.INTER_AREA);rgb4=im[...,2::-1].copy();col=cv2.resize(rgb4,(w,h),interpolation=cv2.INTER_AREA)
    cn,cl,cs,_=cv2.connectedComponentsWithStats((A>.2).astype(np.uint8),connectivity=8);k=cs[:,4]>400*m;k[0]=False;A=np.where(dil(k[cl],2),A,0)
    D=cv2.resize(np.load(CACHE/f'cast/{n}.npz')['depth'],(w,h),interpolation=cv2.INTER_CUBIC);fg=A>.5;D=(D-np.percentile(D[fg],1))/(np.percentile(D[fg],99)-np.percentile(D[fg],1))
    yy,xx=np.mgrid[0:h,0:w].astype(np.float32);return H,W,m,A4,A,rgb4,col,D,np.stack([xx,yy],-1)/m
def detail(D,A,size,m):
    fg=A>.5;b=cv2.GaussianBlur(D*fg,(0,0),size*1.3*m)/np.maximum(cv2.GaussianBlur(fg.astype(np.float32),(0,0),size*1.3*m),.05);hp=(D-b)*cv2.GaussianBlur(ero(fg,2).astype(np.float32),(0,0),2*m);return hp*size/max(np.percentile(np.abs(hp[fg]),97),1e-3)
def finish(n,loai,W,H,cx,foot,top,bones,par,J,WR,**k):
    c=lambda p:[round(float(p[0]-cx),2),round(float(foot-p[1]),2)]
    rig=dict(id=n,loai=loai,cao=round(float(foot-top),1),kho=[W,H],goc=[cx,foot],xuong=bones,cha=[bones.index(par[b]) if b in par else -1 for b in bones],khop={b:[*c(J[b]),J[b][2]] for b in bones},cuoi={},co=[0,0],**k)
    fd=json.loads((ROOT/'rig/find.json').read_text()).get(n,{}).get('face')
    if fd:rig['mat']=fd
    WR.close(rig)
def bridge():
    n='NV13';H,W,m,A4,A,rgb4,col,D,pt=load(n);foot=351;cx=419;mir=lambda q:[(838-x,y) for x,y in q]
    fu=[(97,221),(103,203),(122,195),(143,203),(148,221),(143,240),(124,272),(100,268),(72,279),(70,262)];ff=[(67,292),(74,274),(87,267),(100,271),(114,276),(145,305),(155,310),(158,322),(173,327),(173,347),(165,354),(38,354),(29,346),(31,324),(48,317),(55,307),(66,305)]
    bu=[(158,214),(213,214),(210,232),(180,264),(160,257),(140,262),(139,250)];bf=[(130,285),(133,274),(140,262),(150,256),(163,262),(178,264),(200,288),(207,293),(208,300),(229,305),(230,326),(222,332),(172,332),(173,326),(158,318),(150,305)]
    parts={'BLu':bu,'BLf':bf,'BRu':mir(bu),'BRf':mir(bf),'FLu':fu,'FLf':ff,'FRu':mir(fu),'FRf':mir(ff)};M={k:poly(A.shape,q,m)&(A>.02) for k,q in parts.items()}
    for s in 'LR':
        M['F'+s+'u']&=~M['F'+s+'f'];M['B'+s+'u']&=~(M['F'+s+'u']|M['F'+s+'f']|M['B'+s+'f']);M['B'+s+'f']&=~(M['F'+s+'f']|M['F'+s+'u'])
    front=M['FLu']|M['FRu']|M['FLf']|M['FRf'];backs=M['BLu']|M['BLf']|M['BRu']|M['BRf'];legs=front|backs
    edge=np.zeros(A.shape,bool)                                            # đáy cầu bị chân trước che
    for q in([(24,196),(240,196),(240,214),(160,218),(120,226),(60,231),(24,222)],):edge|=poly(A.shape,q,m)|poly(A.shape,mir(q),m)
    df=(front|(M['BLu']|M['BRu'])&(pt[...,1]<216))&edge;base=bleed(col,A);und=lama(base,dil(df,3).astype(np.uint8));da=np.where(legs&~df,0,A);da=np.maximum(da,df.astype(np.float32))
    bones=['root','deck','deckL','deckR','face','hat','legFL','footFL','legFR','footFR','legBL','footBL','legBR','footBR','ropeL','ropeR'];par=dict(deck='root',deckL='deck',deckR='deck',face='deck',hat='deck',ropeL='face',ropeR='face')
    for s in('FL','FR','BL','BR'):par['leg'+s]='deck'+s[1];par['foot'+s]='leg'+s
    J=dict(root=(419,351,0),deck=(419,215,0),deckL=(260,205,0),deckR=(578,205,0),face=(419,180,30),hat=(419,146,20),ropeL=(366,190,40),ropeR=(472,190,40),legFL=(122,221,46),footFL=(87,292,52),legFR=(716,221,46),footFR=(751,292,52),legBL=(187,222,-46),footBL=(148,276,-50),legBR=(651,222,-46),footBR=(690,276,-50))
    WR=Writer(n,lambda p:(p-P(cx,0))*P(1,-1)+P(0,foot),rgb4,A4,m,True);det=detail(D,A,5,m);B=lambda b:bones.index(b)
    def add(name,a,src,fl,z,flat,wt,g=5.5):
        W8=np.zeros((*A.shape,len(bones)),np.float32)
        for b,v in wt.items():W8[...,B(b)]=v
        th=inflate(a>.5)*flat;WR.add(name,a,src,fl,z+th+det*(.5 if fl is not None else 1),z-th,W8,np.zeros(A.shape),g,.8)
    x=pt[...,0]
    for s in('BL','BR'):add('leg'+s,A*dil(M[s+'u'],1),base,None,-46,.9,{'leg'+s:1});add('foot'+s,A*dil(M[s+'f'],1),base,None,-50,.8,{'foot'+s:1})
    l=smooth(330,130,x);r=smooth(508,708,x);add('deck',da,und,df,0,.55,{'deckL':l,'deckR':r,'deck':1-l-r},6)
    for s in('FL','FR'):add('leg'+s,A*dil(M[s+'u'],1),base,None,46,.9,{'leg'+s:1});add('foot'+s,A*dil(M[s+'f'],1),base,None,52,.8,{'foot'+s:1})
    # mặt màn hình riêng để vẽ mắt LED
    scr=poly(A.shape,[(366,176),(369,165),(378,159),(460,159),(470,165),(474,176),(474,184),(470,194),(460,200),(378,200),(369,194),(366,184)],m);fa=soft_(scr);dk=np.full_like(col,0);dk[:]=(6,12,20);th=inflate(da>.5)*.55
    W8=np.zeros((*A.shape,len(bones)),np.float32);W8[...,B('face')]=1;WR.add('led',fa,dk,scr,th+7,th-30,W8,np.zeros(A.shape),5,1.5)
    finish(n,'cau',W,H,cx,foot,116,bones,par,J,WR,led=dict(lop='led',vung=[366,159,474,200],mat=[[393,181,11],[447,181,11]],mieng=[420,192,9],den=1))
def soft_(m_):return cv2.GaussianBlur(m_.astype(np.float32),(0,0),.8)
def dino():
    n='VT08';H,W,m,A4,A,rgb4,col,D,pt=load(n,[[(226,15),(264,15),(264,46),(238,48),(226,44)],[(-5,-5),(212,-5),(212,34),(168,42),(150,50),(-5,50)]]);foot=497;cx=205;ps=dict(
     tail=[(294,352),(327,362),(390,405),(398,447),(360,490),(349,471),(303,452),(282,452),(261,423),(267,399),(288,387)],
     armR=[(98,151),(113,113),(138,83),(153,60),(170,53),(188,58),(186,80),(163,108),(151,152),(166,178),(182,234),(158,244),(126,214),(105,189)],
     armL=[(228,49),(246,47),(269,63),(299,95),(328,127),(324,158),(312,189),(287,226),(274,226),(287,181),(293,145),(287,115),(266,91),(249,77),(231,67)],
     head=[(170,50),(205,34),(234,43),(236,68),(262,90),(290,118),(293,165),(287,200),(262,213),(232,214),(205,206),(180,191),(160,166),(151,140),(157,110),(176,86)])
    M={k:poly(A.shape,q,m)&(A>.02) for k,q in ps.items()};M['head']&=~(M['armR']|M['armL']);M['body']=(A>.02)&~(M['tail']|M['armR']|M['armL']|M['head']);M=derim(M,m*1.6,('head','armR','armL','tail','body'));body=M['body'];base=bleed(col,A)
    fill=((M['head']&poly(A.shape,[(176,175),(290,170),(290,230),(176,230)],m))|(M['armR']&poly(A.shape,[(150,190),(200,190),(200,250),(140,250)],m))|(M['armL']&poly(A.shape,[(250,180),(300,180),(300,240),(250,240)],m)))
    und=lama(base,dil(fill,3*m).astype(np.uint8));hf=M['armR']|M['armL'];hfill=hf&poly(A.shape,[(152,75),(200,45),(250,45),(292,110),(292,190),(170,190),(154,150)],m);hu=lama(base,dil(hfill,3*m).astype(np.uint8))
    tf=(body&poly(A.shape,[(262,380),(320,360),(320,470),(262,470)],m));tu=lama(base,dil(tf,3*m).astype(np.uint8))
    bones=['root','pelvis','spine','chest','neck','head','jaw','armR','foreR','handR','armL','foreL','handL','tail1','tail2','tail3','propR','propL'];par=dict(pelvis='root',spine='pelvis',chest='spine',neck='chest',head='neck',jaw='head',armR='chest',foreR='armR',handR='foreR',armL='chest',foreL='armL',handL='foreL',tail1='pelvis',tail2='tail1',tail3='tail2',propR='handR',propL='handL')
    J=dict(root=(205,497,0),pelvis=(200,430,0),spine=(212,350,0),chest=(222,280,0),neck=(222,232,10),head=(222,195,15),jaw=(235,170,30),armR=(166,232,30),foreR=(113,168,20),handR=(152,84,40),armL=(282,216,20),foreL=(316,138,15),handL=(262,72,35),tail1=(285,425,-40),tail2=(340,385,-30),tail3=(390,440,-10),propR=(170,60,45),propL=(243,55,40))
    WR=Writer(n,lambda p:(p-P(cx,0))*P(1,-1)+P(0,foot),rgb4,A4,m,False);det=detail(D,A,9,m);B=lambda b:bones.index(b);q=pt
    def seqw(js,bs,r):
        o=np.zeros((*A.shape,len(bones)),np.float32);dd=np.stack([seg(q,P(*js[i]),P(*js[i+1]))[0]+0 for i in range(len(js)-1)]);wt=np.exp(-(dd/r)**2/2)+1e-6;wt/=wt.sum(0)
        for i,b in enumerate(bs):o[...,B(b)]+=wt[i]
        return o
    def add(name,a,src,fl,z,flat,W8,g=3.4,loose=None):th=inflate(a>.5)/m*flat;WR.add(name,a,src,fl,z+th+det*(1.3 if name=='head' else .8),z-th*.9,W8,np.zeros(A.shape) if loose is None else loose,g)
    add('tail',np.maximum(A*soft_(dil(M['tail'],3)),(tf*1.)),tu,tf,-40,.7,seqw([J['tail1'][:2],J['tail2'][:2],J['tail3'][:2],(352,480)],['tail1','tail2','tail3'],22))
    y=q[...,1];W8=np.zeros((*A.shape,len(bones)),np.float32);a1,a2,a3=smooth(400,330,y),smooth(320,265,y),smooth(250,205,y);W8[...,B('root')]=smooth(330,420,y)*.85*(1-0);W8[...,B('pelvis')]=(1-a1)*(1-W8[...,B('root')]);W8[...,B('spine')]=a1*(1-a2);W8[...,B('chest')]=a2*(1-a3);W8[...,B('neck')]=a3
    add('body',np.maximum(A*soft_(dil(body,3)),fill*1.),und,fill,0,.6,W8)
    W8=np.zeros((*A.shape,len(bones)),np.float32);ne=smooth(185,212,y);W8[...,B('head')]=1-ne*.7;W8[...,B('neck')]=ne*.7;add('head',np.maximum(A*soft_(dil(M['head'],3)),hfill*1.),hu,hfill,22,.75,W8,2.6)
    for s in 'RL':add('arm'+s,A*soft_(dil(M['arm'+s],2)),base,None,34 if s=='R' else 24,.9,seqw([J['arm'+s][:2],J['fore'+s][:2],J['hand'+s][:2],J['prop'+s][:2]],['arm'+s,'fore'+s,'hand'+s],13))
    finish(n,'khunglong',W,H,cx,foot,38,bones,par,J,WR)
def pod():
    n='VT26';H,W,m,A4,A,rgb4,col,D,pt=load(n,[[(0,413),(327,413),(327,505),(0,505)]]);foot=413;cx=180;ps=dict(head=[(112,150),(128,130),(150,116),(172,122),(190,140),(210,160),(219,190),(214,212),(200,224),(178,230),(150,227),(124,218),(112,190)],handR=[(168,218),(185,214),(197,224),(194,241),(170,240)],handL=[(202,214),(222,209),(232,222),(226,234),(204,234)])
    M={k:poly(A.shape,q,m)&(A>.02) for k,q in ps.items()};M['head']&=~(M['handR']|M['handL']);al=M['head']|M['handR']|M['handL'];base=bleed(col,A);und=lama(base,dil(al,4*m).astype(np.uint8));hh_=M['handR']|M['handL'];hu=lama(base,dil(hh_,2*m).astype(np.uint8))
    bones=['root','pod','head','handR','handL','propR','propL','jaw'];par=dict(pod='root',head='pod',handR='pod',handL='pod',propR='handR',propL='handL',jaw='head');J=dict(root=(180,413,0),pod=(180,300,0),head=(165,218,20),handR=(182,236,40),handL=(216,230,38),propR=(182,222,45),propL=(216,216,45),jaw=(175,205,40))
    WR=Writer(n,lambda p:(p-P(cx,0))*P(1,-1)+P(0,foot),rgb4,A4,m,False);det=detail(D,A,10,m);B=lambda b:bones.index(b)
    def add(name,a,src,fl,z,flat,b,g):W8=np.zeros((*A.shape,len(bones)),np.float32);W8[...,B(b)]=1;th=inflate(a>.5)/m*flat;WR.add(name,a,src,fl,z+th+det*(.9 if fl is None else .4),z-th,W8,np.zeros(A.shape),g)
    add('pod',np.where(al,1,A),und,dil(al,3*m),0,.45,'pod',4);add('head',A*soft_(dil(M['head'],3)),base,None,36,.7,'head',2.4)
    for s in 'RL':add('hand'+s,A*soft_(dil(M['hand'+s],1)),base,None,58,.8,'hand'+s,2.2)
    finish(n,'noi',W,H,cx,foot,80,bones,par,J,WR)
if __name__=='__main__':
    for n in sys.argv[1:] or ['NV13','VT08','VT26']:dict(NV13=bridge,VT08=dino,VT26=pod)[n]()
