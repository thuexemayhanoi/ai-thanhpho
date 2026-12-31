"""Dựng rig 2.5D có khối từ một ảnh gốc: phân vùng, tách lớp, vá phần bị che (LaMa, Apache-2.0),
phồng khối, gán trọng số cho 28 xương, xuất texture webp + lưới nhị phân cho engine/.
  python tools/rig/build.py NV01 NV02 ...      (không tham số: tất cả vai hình người)"""
import sys,json,time
import numpy as np,cv2
from PIL import Image
from scipy import sparse
from scipy.sparse.linalg import spsolve
from scipy.ndimage import distance_transform_edt as edt
from skimage.graph import MCP_Geometric
from prep import ROOT,CACHE,ort,bleed
from joints import JOINTS,OPT,POLY
BONES=['root','pelvis','spine','chest','neck','head','clavR','armR','foreR','handR','finR','clavL','armL','foreL','handL','finL',
       'thighR','shinR','footR','toeR','thighL','shinL','footL','toeL','jaw','propR','propL','extra','extraR','extraL']
PAR=dict(pelvis='root',spine='pelvis',chest='spine',neck='chest',head='neck',clavR='chest',armR='clavR',foreR='armR',handR='foreR',finR='handR',
 clavL='chest',armL='clavL',foreL='armL',handL='foreL',finL='handL',thighR='pelvis',shinR='thighR',footR='shinR',toeR='footR',
 thighL='pelvis',shinL='thighL',footL='shinL',toeL='footL',jaw='head',propR='handR',propL='handL',extra='chest',extraR='chest',extraL='chest')
BI={b:i for i,b in enumerate(BONES)}
P=lambda *a:np.array(a,np.float32)
def smooth(a,b,x):
    t=np.clip((x-a)/(b-a+1e-9),0,1);return t*t*(3-2*t)
def seg(p,a,b):
    """khoảng cách và tham số chiếu của các điểm p lên đoạn ab"""
    d=b-a;t=((p-a)@d)/max(d@d,1e-6);c=a+np.clip(t,0,1)[...,None]*d;return np.linalg.norm(p-c,axis=-1),t
def inflate(m,k=2):
    """Phồng khối: giải Poisson trong mặt nạ rồi lấy căn, cho tiết diện gần tròn."""
    h,w=m.shape;s=cv2.resize(m.astype(np.float32),(max(2,w//k),max(2,h//k)),interpolation=cv2.INTER_AREA)>.5
    s[[0,-1]]=0;s[:,[0,-1]]=0;idx=-np.ones(s.shape,int);n=int(s.sum())
    if n<9:return np.zeros((h,w),np.float32)
    idx[s]=np.arange(n);yy,xx=np.where(s);R,C,V=[np.arange(n)],[np.arange(n)],[np.full(n,4.)]
    for dy,dx in((0,1),(1,0),(0,-1),(-1,0)):
        j=idx[yy+dy,xx+dx];ok=j>=0;R.append(np.where(ok)[0]);C.append(j[ok]);V.append(np.full(ok.sum(),-1.))
    A=sparse.csr_matrix((np.concatenate(V),(np.concatenate(R),np.concatenate(C))),(n,n))
    u=spsolve(A.tocsc(),np.full(n,2.));o=np.zeros(s.shape,np.float32);o[s]=np.sqrt(np.maximum(u,0))*k
    o=cv2.resize(o,(w,h),interpolation=cv2.INTER_LINEAR);return cv2.GaussianBlur(o,(0,0),2.6)*.6+cv2.GaussianBlur(o,(0,0),5)*.4
def lama(rgb,mask):
    """Vá ảnh: cắt quanh vùng vá, đưa về 512, trả lại đúng cỡ."""
    if mask.sum()<30:return rgb
    ys,xs=np.where(mask>0);pad=40;H,W=mask.shape
    y0,y1,x0,x1=max(0,ys.min()-pad),min(H,ys.max()+pad),max(0,xs.min()-pad),min(W,xs.max()+pad)
    s=max(y1-y0,x1-x0);cy,cx=(y0+y1)//2,(x0+x1)//2
    sq=np.zeros((s,s,3),np.uint8);mk=np.zeros((s,s),np.uint8);oy,ox=cy-s//2,cx-s//2
    a0,a1,b0,b1=max(0,oy),min(H,oy+s),max(0,ox),min(W,ox+s)
    sq[a0-oy:a1-oy,b0-ox:b1-ox]=rgb[a0:a1,b0:b1];mk[a0-oy:a1-oy,b0-ox:b1-ox]=mask[a0:a1,b0:b1]
    i=cv2.resize(sq,(512,512),interpolation=cv2.INTER_AREA).astype(np.float32).transpose(2,0,1)[None]/255
    m=(cv2.resize(mk,(512,512),interpolation=cv2.INTER_LINEAR)>.2).astype(np.float32)[None,None]
    e=ort('lama.onnx');r=e.run(None,{e.get_inputs()[0].name:i,e.get_inputs()[1].name:m})[0][0].transpose(1,2,0)
    r=cv2.resize(np.clip(r,0,255 if r.max()>2 else 1),(s,s),interpolation=cv2.INTER_CUBIC);r=r if r.max()>2 else r*255
    o=rgb.copy();sub=r[a0-oy:a1-oy,b0-ox:b1-ox];w=cv2.GaussianBlur((mask[a0:a1,b0:b1]>0).astype(np.float32),(0,0),1.2)[...,None]
    w=np.maximum(w,(mask[a0:a1,b0:b1]>0)[...,None]);o[a0:a1,b0:b1]=np.clip(o[a0:a1,b0:b1]*(1-w)+sub*w,0,255);return o
def dil(m,r):return cv2.dilate(m.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*int(r)+1,)*2))>0
def ero(m,r):return cv2.erode(m.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*int(r)+1,)*2))>0
def poly(sh,pts,m):
    o=np.zeros(sh,np.uint8);cv2.fillPoly(o,[np.round(np.array(pts)*m).astype(np.int32)],1);return o>0
def derim(LB,m,body=('HEAD','TORSO','ARMR','ARML','LEGR','LEGL')):
    """Mép viền mảnh hay bị hút về thân: trả về đúng bộ phận nằm sát nó nhất."""
    core={k:dil(ero(LB[k],2.6*m),3.2*m)&LB[k] for k in body if k in LB};un=np.any(list(core.values()),0);ks=list(core);ln=np.zeros(un.shape,int)
    for i,k in enumerate(ks):ln[core[k]]=i
    d,ii=edt(~un,return_indices=True);own=ln[ii[0],ii[1]]
    for i,k in enumerate(ks):
        sl=LB[k]&~core[k]&(d<14*m)
        for j,q in enumerate(ks):
            if j!=i:
                mv=sl&(own==j);LB[k]=LB[k]&~mv;LB[q]=LB[q]|mv
    return LB
def hull(mask):
    c=np.argwhere(mask)[:,::-1].astype(np.int32)
    o=np.zeros(mask.shape,np.uint8)
    if len(c)>3:cv2.fillConvexPoly(o,cv2.convexHull(c),1)
    return o>0
class Writer:
    """Ghi các lớp (texture + lưới) của một rig."""
    def __init__(s,n,cen,rgb4,A4,m,big):s.out=ROOT/'rig'/n;s.out.mkdir(parents=True,exist_ok=True);s.blob=b'';s.meta=[];s.cen=cen;s.rgb4=rgb4;s.A4=A4;s.m=m;s.big=big
    def add(s,name,a,src,filled,front,backz,W8,loose,g,ts4=None):
        blob,meta,m,cen,rgb4,A4,out=s.blob,s.meta,s.m,s.cen,s.rgb4,s.A4,s.out;h,w=a.shape
        ys,xs=np.where(a>.02);pad=3*m;x0,x1,y0,y1=max(0,xs.min()-pad),min(w,xs.max()+pad+1),max(0,ys.min()-pad),min(h,ys.max()+pad+1);gw,gh=int(np.ceil((x1-x0)/m/g))+1,int(np.ceil((y1-y0)/m/g))+1
        gxs=np.minimum(x0+np.arange(gw)*g*m,x1-1);gys=np.minimum(y0+np.arange(gh)*g*m,y1-1);GX,GY=np.meshgrid(gxs,gys)
        near=cv2.dilate((a>.03).astype(np.uint8),np.ones((int(2*g*m+1),)*2));sm=lambda z:cv2.remap(z.astype(np.float32),GX.astype(np.float32),GY.astype(np.float32),cv2.INTER_LINEAR)
        on=sm(near.astype(np.float32))>.5;vi=-np.ones(on.shape,int);vi[on]=np.arange(on.sum())
        zf=cv2.GaussianBlur(front.astype(np.float32),(0,0),.8*m);zn=cv2.GaussianBlur(front.astype(np.float32),(0,0),2.4*m);nx,ny=cv2.Sobel(zn,cv2.CV_32F,1,0,scale=1/8)*m,cv2.Sobel(zn,cv2.CV_32F,0,1,scale=1/8)*m
        N3=np.stack([-nx,ny,np.ones_like(nx)],-1);N3/=np.linalg.norm(N3,axis=-1,keepdims=True)
        ww=np.stack([sm(W8[...,i])[on] for i in range(W8.shape[2])],-1);top=np.argsort(-ww,1)[:,:4];tw=np.take_along_axis(ww,top,1);s0=tw.sum(1,keepdims=True);tw=np.where(s0>1e-4,tw/np.maximum(s0,1e-4),P(1,0,0,0));q8=np.round(tw*255);q8[:,0]+=255-q8.sum(1)
        px,py=GX[on]/m,GY[on]/m;pos=cen(np.stack([px,py],-1));V=np.zeros(on.sum(),dtype=[('p','<i2',4),('n','i1',4),('b','u1',4),('w','u1',4),('uv','<u2',2)])
        V['p'][:,0]=np.round(pos[:,0]*16);V['p'][:,1]=np.round(pos[:,1]*16);V['p'][:,2]=np.round(sm(zf)[on]*16);V['p'][:,3]=np.round(sm(backz)[on]*16)
        V['n'][:,:3]=np.round(np.stack([sm(N3[...,i])[on] for i in range(3)],-1)*127);V['n'][:,3]=np.round(sm(loose)[on]*127);V['b']=top;V['w']=np.clip(q8,0,255)
        V['uv'][:,0]=np.round((GX[on]-x0)/(x1-x0)*65535);V['uv'][:,1]=np.round((GY[on]-y0)/(y1-y0)*65535)
        a_,b_,c_,d_=vi[:-1,:-1],vi[:-1,1:],vi[1:,:-1],vi[1:,1:];ok=(a_>=0)&(b_>=0)&(c_>=0)&(d_>=0);I=np.concatenate([np.stack([a_[ok],c_[ok],b_[ok]],1),np.stack([b_[ok],c_[ok],d_[ok]],1)]).astype('<u2')
        # ảnh lớp
        k=4/m;X0,X1,Y0,Y1=int(x0*k),int(x1*k),int(y0*k),int(y1*k);al=cv2.resize(a,(w*4//m,h*4//m),interpolation=cv2.INTER_LINEAR)[Y0:Y1,X0:X1]
        s4=cv2.resize(src,(w*4//m,h*4//m),interpolation=cv2.INTER_CUBIC)[Y0:Y1,X0:X1].astype(np.float32);r4=rgb4[Y0:Y1,X0:X1].astype(np.float32);A_=A4[Y0:Y1,X0:X1]
        if filled is None:c4=r4;al=np.minimum(al*1.15,1)*np.where(al>.02,A_,0) if True else al
        else:
            f4=cv2.resize(cv2.GaussianBlur(dil(filled,2*m).astype(np.float32),(0,0),1.*m),(w*4//m,h*4//m))[Y0:Y1,X0:X1][...,None];c4=r4*(1-f4)+s4*f4;al=np.where(f4[...,0]>.5,al,np.minimum(al*1.15,1)*A_)
        ts4=ts4 or(1 if name=='head' else .62 if s.big else .9);tw_,th_=int((X1-X0)*ts4),int((Y1-Y0)*ts4)
        c4=bleed(np.clip(c4,0,255).astype(np.uint8),al);tex=np.dstack([cv2.resize(c4,(tw_,th_),interpolation=cv2.INTER_AREA),cv2.resize((np.clip(al,0,1)*255).astype(np.uint8),(tw_,th_),interpolation=cv2.INTER_AREA)])
        Image.fromarray(tex,'RGBA').save(out/f'{name}.webp',quality=88,method=4,exact=True)
        meta.append(dict(ten=name,anh=f'{name}.webp',vung=[round(float(v)/m,2) for v in(x0,y0,x1,y1)],v=len(V),i=int(I.size),o=len(blob)));vb=V.tobytes();blob+=vb+b'\0'*(-len(vb)%4);ib=I.tobytes();meta[-1]['oi']=len(blob);blob+=ib+b'\0'*(-len(ib)%4)
        s.blob=blob
    def close(s,rig):
        (s.out/'mesh.bin').write_bytes(s.blob);rig['lop']=s.meta;(s.out/'rig.json').write_text(json.dumps(rig,ensure_ascii=False,separators=(',',':')))
        for f in s.out.glob('*.webp'):
            if f.name not in [l['anh'] for l in s.meta]:f.unlink()
        print(rig['id'],[l['ten'] for l in s.meta],sum(l['v'] for l in s.meta),'đỉnh',round(len(s.blob)/1e3),'KB',flush=True)
def build(n,dbg=None):
    t0=time.time();J={k:P(*v) for k,v in JOINTS[n].items()};O=OPT.get(n,{})
    im=cv2.imread(str(CACHE/f'cast/{n}.png'),-1);rgb4=im[...,2::-1].copy();A4=im[...,3].astype(np.float32)/255
    H,W=im.shape[0]//4,im.shape[1]//4;m=1 if H>700 else 2;h,w=H*m,W*m;bh=max(J['TR'][1],J['TL'][1])-J['T'][1]
    A=cv2.resize(A4,(w,h),interpolation=cv2.INTER_AREA);col=cv2.resize(rgb4,(w,h),interpolation=cv2.INTER_AREA)
    # bỏ mảnh rời trùng màu nền
    cn,cl,cs,_=cv2.connectedComponentsWithStats((A>.25).astype(np.uint8),connectivity=8);main=1+cs[1:,4].argmax()
    orig=np.asarray(Image.open(ROOT/f'art/cast/{n}.webp').convert('RGB'));bgc=np.median(orig[:12].reshape(-1,3),0)
    for i in range(1,cn):
        if i!=main and (np.linalg.norm(col[cl==i].mean(0)-bgc)<38 or cs[i,4]<25*m*m):A[cl==i]=0
    ol=cv2.resize(orig,(w,h),interpolation=cv2.INTER_LINEAR).astype(np.float32);rim=np.concatenate([ol[:,:5*m],ol[:,-5*m:]],1);Bv=cv2.GaussianBlur(np.median(rim,1)[:,None],(1,0),0,sigmaY=9) if False else np.median(rim,1)[:,None]
    like=(np.linalg.norm(ol-Bv,axis=2)<11).astype(np.uint8);_,fl=cv2.connectedComponents(like,connectivity=4);bd=np.unique(np.concatenate([fl[:,0],fl[:,-1],fl[0]]));bd=bd[bd>0];A[ero(np.isin(fl,bd),1)]=0   # nền thật nối ra mép ảnh
    A[dil(A>.25,3)==0]=0;A4=A4*(cv2.resize(A,(w*4//m,h*4//m),interpolation=cv2.INTER_LINEAR)>.02)
    D=cv2.resize(np.load(CACHE/f'cast/{n}.npz')['depth'],(w,h),interpolation=cv2.INTER_CUBIC);fg=A>.5
    D=(D-np.percentile(D[fg],1))/(np.percentile(D[fg],99)-np.percentile(D[fg],1))
    yy,xx=np.mgrid[0:h,0:w].astype(np.float32);pt=np.stack([xx,yy],-1)/m   # tọa độ đơn vị ảnh gốc
    pel=(J['HR']+J['HL'])/2;sw=np.linalg.norm(J['SR']-J['SL']);hh=np.linalg.norm(J['T']-J['C']);up=(J['N']-pel)
    # ---- phân vùng bằng khoảng cách trắc địa, đi qua mép độ sâu tốn thêm
    gx,gy=cv2.Sobel(D,cv2.CV_32F,1,0),cv2.Sobel(D,cv2.CV_32F,0,1);edge=np.clip(np.hypot(gx,gy)*m*4-.12,0,2.5)
    cost=np.where(A>.3,1+7*edge,np.inf).astype(np.float64)
    def ray(a,b,lo,hi):
        d=(b-a)/max(np.linalg.norm(b-a),1e-3);nrm=P(-d[1],d[0]);r=[]
        for t in np.linspace(.15,.9,8):
            q=a+(b-a)*t;s=[]
            for sg in(-1,1):
                k=1
                while k<hi:
                    x,y=(q+nrm*sg*k)*m;x,y=int(x),int(y)
                    if not(0<=x<w and 0<=y<h) or A[y,x]<.4 or edge[y,x]>.8:break
                    k+=1
                s.append(k)
            r.append(min(s))
        return float(np.clip(np.median(r),lo,hi))
    ar={s:[ray(J['S'+s],J['E'+s],.03*bh,.075*bh),ray(J['E'+s],J['W'+s],.025*bh,.07*bh)] for s in 'RL'}
    lg=O.get('leg');lr={s:([ray(J['H'+s],J['K'+s],.045*bh,.1*bh),ray(J['K'+s],J['A'+s],.03*bh,.075*bh)] if not lg else [lg[0],lg[1]]) for s in 'RL'}
    hw=.42*hh;lines={
     'HEAD':([(J['T']*.55+J['C']*.45,J['C']*.88+J['T']*.12)],hw),
     'TORSO':([(J['N'],pel),(J['SR']*.72+J['SL']*.28,J['SL']*.72+J['SR']*.28),(J['HR'],J['HL'])],.27*sw+.02*bh),
     **{'ARM'+s:([(J['S'+s],J['E'+s]),(J['E'+s],J['W'+s]),(J['W'+s],J['F'+s])],np.mean(ar[s])) for s in 'RL'},
     **{'LEG'+s:([(J['H'+s]*.75+J['K'+s]*.25,J['K'+s]),(J['K'+s],J['A'+s]),(J['A'+s],J['T'+s])],np.mean(lr[s])) for s in 'RL'}}
    names=list(lines);dist=[]
    for L in names:
        sd=np.zeros((h,w),np.uint8)
        for a,b in lines[L][0]:cv2.line(sd,tuple(int(v) for v in a*m),tuple(int(v) for v in b*m),1,1)
        st=np.argwhere((sd>0)&(A>.3))
        if len(st)==0:dist.append(np.full((h,w),1e12));continue
        g=MCP_Geometric(cost,fully_connected=True).find_costs(st.tolist())[0];dist.append(np.where(np.isfinite(g)&(A>.3),g,1e12)/m/lines[L][1])
    dist=np.stack(dist);lab=dist.argmin(0);LB={L:(lab==i)&(A>.02)&(dist.min(0)<1e8) for i,L in enumerate(names)}
    stray=(A>.02)&~np.any(list(LB.values()),0)                       # mảnh rời: gán theo vai gần nhất
    if stray.any():
        ii=edt(~np.any(list(LB.values()),0),return_distances=True,return_indices=True);cl_=(ii[0]<6*m)&stray;own=lab[ii[1][0],ii[1][1]]
        for i,L in enumerate(names):LB[L]|=cl_&(own==i)
        stray&=~cl_
        ed=np.stack([np.min([seg(pt,a,b)[0] for a,b in lines[L][0]],0)/lines[L][1] for L in names]).argmin(0)
        for i,L in enumerate(names):LB[L]|=stray&(ed==i)
    LB=derim(LB,m);hipy=pel[1];LB['LOOSE']=np.zeros((h,w),bool);LB['BACK']=np.zeros((h,w),bool);LB['PROPR']=np.zeros((h,w),bool);LB['PROPL']=np.zeros((h,w),bool)
    if O.get('coat'):
        cap=np.zeros((h,w),bool)
        for s in 'RL':
            for (a,b),r0,r1 in(((J['H'+s],J['K'+s]),lg[0],lg[1]),((J['K'+s],J['A'+s]),lg[1],lg[2]),((J['A'+s],J['T'+s]),lg[2]*1.25,lg[2]*1.7)):
                d,t=seg(pt,a,b);cap|=d<(r0+(r1-r0)*np.clip(t,0,1))
        an=min(J['AR'][1],J['AL'][1])+.015*bh;low=(pt[...,1]>hipy+.02*bh)&(pt[...,1]<an)&~cap
        for s in 'RL':LB['LOOSE']|=LB['LEG'+s]&low;LB['LEG'+s]&=~low
        lo2=(pt[...,1]>hipy)&LB['TORSO']&~cap;LB['LOOSE']|=lo2;LB['TORSO']&=~lo2
    for L,pts in POLY.get(n,[]):
        q=poly((h,w),pts,m)&(A>.02)
        for k in LB:LB[k]&=~q
        LB[L]|=q
    LB=derim(LB,m)
    if dbg is not None:
        C={'HEAD':(255,80,80),'TORSO':(80,255,80),'ARMR':(80,80,255),'ARML':(255,255,60),'LEGR':(60,255,255),'LEGL':(255,60,255),'LOOSE':(255,160,40),'BACK':(160,90,255),'PROPR':(255,255,255),'PROPL':(255,255,255)}
        v=col.astype(np.float32)*A[...,None]
        for k,c in C.items():v[LB[k]]=v[LB[k]]*.45+np.array(c)*.55
        dbg.append((n,cv2.resize(v.astype(np.uint8),(int(W*700/H),700),interpolation=cv2.INTER_AREA)))
        if '--label' in sys.argv:return
    arms=LB['ARMR']|LB['ARML']|LB['PROPR']|LB['PROPL'];legs=LB['LEGR']|LB['LEGL'];ov=.007*bh*m
    # ---- phần bị che
    th=hull(LB['TORSO']&(pt[...,1]<hipy+.05*bh)&(pt[...,1]>J['N'][1]))
    quad=poly((h,w),[J['SR']+P(-.02*sw,-.02*bh),J['N']+P(-.1*sw,-.02*bh),J['N']+P(.1*sw,-.02*bh),J['SL']+P(.02*sw,-.02*bh),J['HL']+P(.09*sw,.05*bh),J['HR']+P(-.09*sw,.05*bh)],m)
    legcap=np.zeros((h,w),bool)
    for s in 'RL':
        for a,b,r0,r1 in((J['H'+s],J['K'+s],lr[s][0],lr[s][1]),(J['K'+s],J['A'+s],lr[s][1],lr[s][1]*.8)):
            d,t=seg(pt,a,b);legcap|=d<(r0+(r1-r0)*np.clip(t,0,1))*.92
    fill=arms&(A>.3)&((th&quad)|(quad&ero(arms,1))|legcap);nw=.24*hh
    neck=poly((h,w),[J['N']+P(-nw*1.25,.03*bh),J['C']+P(-nw,-.16*hh),J['C']+P(nw,-.16*hh),J['N']+P(nw*1.25,.03*bh)],m)
    nfill=(LB['HEAD']&(neck|(quad&(pt[...,1]>J['N'][1]))))
    base=bleed(col,A);und=lama(base,dil(fill|nfill,2.5*m).astype(np.uint8)) if (fill|nfill).any() else base
    pr_=dil(LB['PROPR']|LB['PROPL'],.6*m);body=LB['TORSO']|legs;ba=np.maximum(A*(dil(body,ov)&~pr_),(fill|nfill).astype(np.float32))
    ba=np.where(dil(LB['LOOSE'],1)&~dil(body,ov*.6),0,ba)
    Ls=[]                                                             # (tên, alpha bản đồ, nguồn màu, bước lưới, tỉ lệ ảnh, phẳng)
    def soft(mask):return cv2.GaussianBlur(mask.astype(np.float32),(0,0),.8*m)
    if O.get('coat') or LB['LOOSE'].any():
        lo=LB['LOOSE'];cf=(legs|LB['PROPL']|LB['PROPR'])&hull(lo&(pt[...,1]>hipy))&(pt[...,1]>hipy-.02*bh)
        ys=pt[...,1];rowmax=np.zeros(h);
        for y in range(h):
            q=np.where(lo[y])[0];rowmax[y]=len(q)
        cb=np.where(lo.any(0),h-1-lo[::-1].argmax(0),-1).astype(float);cx_=np.where(cb>=hipy*m)[0]     # mép dưới áo, nội suy qua chỗ chân che
        if len(cx_)>3:cbi=cv2.GaussianBlur(np.interp(np.arange(w),cx_,cb[cx_]).astype(np.float32)[None],(0,0),5*m)[0];cf&=np.arange(h)[:,None]<(cbi-.012*bh*m)[None]
        cf&=(rowmax>.05*w)[:,None];und2=lama(base,dil(cf,2*m).astype(np.uint8)) if cf.any() else base
        Ls.append(['cloth',np.maximum(A*soft(dil(lo,ov)&~pr_),cf.astype(np.float32)),und2,cf,1.,.10])
    if LB['BACK'].any():Ls.append(['back',A*soft(dil(LB['BACK'],1)),base,None,1.,.12])
    if O.get('skirt'):
        hem=O['skirt'];sk=(LB['TORSO']|legs)&(pt[...,1]<hem);lg2=legs&(pt[...,1]>=hem-1)
        lo3=lg2|(legcap&(pt[...,1]>hem-.16*bh)&(pt[...,1]<hem+1));ext=col.copy();row=int(min(h-2,(hem+3)*m))
        for y in range(int((hem-.16*bh)*m),row):ext[y]=col[row+ (row-y)%max(1,int(.02*bh*m))]
        ext=bleed(ext,np.where(lo3,1.,0).astype(np.float32));Ls.append(['legs',np.where(lg2,A,1)*soft(lo3),ext,lo3,1.,.8])
        ba=np.where(pt[...,1]<hem+1,ba,0)
    Ls.append(['body',ba*soft(dil(ba>.02,0)|(ba>.02)),und,fill|nfill,1.,.62])
    for s in 'RL':
        q=LB['ARM'+s];pf=np.zeros((h,w),bool);aa=A*soft(dil(q,ov)&~pr_);us=base
        if (LB['PROPL']|LB['PROPR']).any():
            for a_,b_,r_ in((J['S'+s],J['E'+s],ar[s][0]),(J['E'+s],J['W'+s],ar[s][1])):pf|=seg(pt,a_,b_)[0]<r_*.85
            pf&=LB['PROPL']|LB['PROPR']
            if pf.sum()>20:us=lama(base,dil(pf,1.5*m).astype(np.uint8));aa=np.maximum(aa,pf.astype(np.float32))
        Ls.append(['arm'+s,aa,us,pf if pf.sum()>20 else None,1.,.95])
        if LB['PROP'+s].any():Ls.append(['prop'+s,A*soft(dil(LB['PROP'+s],1)),base,None,1.,.5])
    col_=(seg(pt,J['N'],J['C'])[0]<nw*1.5)&(LB['TORSO']);ramp=smooth(J['C'][1]+.34*hh,J['C'][1]+.05*hh,pt[...,1])
    Ls.append(['head',A*np.maximum(soft(dil(LB['HEAD'],ov*.8)),np.where(col_,ramp,0)),base,None,1.33,.8])
    # ---- xương
    inside=lambda p:quad[int(np.clip(p[1]*m,0,h-1)),int(np.clip(p[0]*m,0,w-1))]
    foot=max(J['TR'][1],J['TL'][1])+0;ys=np.where((A>.5).any(1))[0];foot=ys[-1]/m;cx=pel[0]
    tor=inflate(ba>.5)/m*.62;torz=lambda p:float(tor[int(np.clip(p[1]*m,0,h-1)),int(np.clip(p[0]*m,0,w-1))])
    hpv=J['N']*.35+J['C']*.65;B={'root':(cx,foot,0),'pelvis':(*pel,0),'spine':(*(pel+up*.3),0),'chest':(*(pel+up*.62),0),'neck':(*J['N'],0),'head':(*hpv,0),
     'jaw':(*(J['C']*.72+J['T']*.28),.2*hh),'extra':(*(J['T']*.35+J['C']*.65),0),'extraR':(*(J['SR']*.6+J['N']*.4),0),'extraL':(*(J['SL']*.6+J['N']*.4),0)}
    armz={}
    for s in 'RL':
        z=[0]
        for j,r in(('E',ar[s][0]),('W',ar[s][1]),('F',ar[s][1])):z.append((torz(J[j+s])+r*.8) if inside(J[j+s]) else z[-1]*.35)
        armz[s]=z;f=J['F'+s];wr=J['W'+s];mid=wr+(f-wr)*.55
        B.update({'clav'+s:(*(J['N']*.55+J['S'+s]*.45),0),'arm'+s:(*J['S'+s],0),'fore'+s:(*J['E'+s],z[1]),'hand'+s:(*wr,z[2]),'fin'+s:(*mid,(z[2]+z[3])/2),'prop'+s:(*mid,z[3])})
        a,t=J['A'+s],J['T'+s];B.update({'thigh'+s:(*J['H'+s],0),'shin'+s:(*J['K'+s],0),'foot'+s:(*a,0),'toe'+s:(*(a*.35+t*.65),.03*bh)})
    # ---- lưới
    hp=D-cv2.GaussianBlur(D*fg,(0,0),.022*bh*m)/np.maximum(cv2.GaussianBlur(fg.astype(np.float32),(0,0),.022*bh*m),.05);hp*=cv2.GaussianBlur(ero(fg,2).astype(np.float32),(0,0),2*m)
    dg=.017*bh/max(np.percentile(np.abs(hp[fg]),97),1e-3);cen=lambda p:(p-P(cx,0))*P(1,-1)+P(0,foot);WR=Writer(n,cen,rgb4,A4,m,H>700)
    for name,a,src,filled,ts,flat in Ls:
        cn,cl,cs,_=cv2.connectedComponentsWithStats((a>.15).astype(np.uint8),connectivity=8)   # bỏ vụn rời
        if cn>2:
            bad=cs[:,4]<max(30*m*m,(.004 if name[:4]=='prop' or name in('cloth','back') else .03)*cs[1:,4].max());bad[0]=False;a=np.where(bad[cl],0,a);a=np.where(dil(a>.15,2),a,0)
        if (a>.3).sum()<40:continue
        ys,xs=np.where(a>.02);pad=3*m;x0,x1,y0,y1=max(0,xs.min()-pad),min(w,xs.max()+pad+1),max(0,ys.min()-pad),min(h,ys.max()+pad+1)
        g=(2.4 if name=='head' else 4.6 if H>700 else 2.8)*(1 if H>700 or name!='head' else .72)
        thick=inflate(a>.5)/m*flat;zmid=np.zeros((h,w),np.float32);det=hp*dg*(1.25 if name=='head' else .45 if name in('cloth','back') else 1)
        if filled is not None:det=det*(1-cv2.GaussianBlur(filled.astype(np.float32),(0,0),2*m))
        W8=np.zeros((h,w,len(BONES)),np.float32);loose=np.zeros((h,w),np.float32);q=pt
        def chain(js,bs,r):
            """trọng số trơn dọc theo chuỗi khớp"""
            o=np.zeros((h,w,len(bs)),np.float32);dd=np.stack([seg(q,js[i],js[i+1])[0] for i in range(len(js)-1)]);best=dd.argmin(0);wt=np.zeros_like(o)
            for i in range(len(bs)):wt[...,i]=(best==i)
            for i in range(1,len(js)-1):
                u=js[i]-js[i-1];v=js[i+1]-js[i];u=u/max(np.linalg.norm(u),1e-3);v=v/max(np.linalg.norm(v),1e-3);ax=u+v;ax=ax/max(np.linalg.norm(ax),1e-3)
                s_=smooth(-r[i-1],r[i-1],(q-js[i])@ax);near=np.exp(-(np.maximum(0,np.linalg.norm(q-js[i],axis=-1)-2.2*r[i-1])/(r[i-1]))**2)
                pair=(best==i-1)|(best==i);e=near*pair
                wt[...,i-1]=wt[...,i-1]*(1-e)+e*(1-s_);wt[...,i]=wt[...,i]*(1-e)+e*s_
                for k in range(len(bs)):
                    if k not in(i-1,i):wt[...,k]*=(1-e)
            return wt
        def put(bs,wt,mask=None):
            for i,b in enumerate(bs):W8[...,BI[b]]+=wt[...,i]*(1 if mask is None else mask)
        torso=lambda:chain([pel+(pel-J['N'])*.25,pel+up*.3,pel+up*.62,J['N'],J['C']],['pelvis','spine','chest','neck'],[.045*bh,.05*bh,.022*bh])
        if name in('body','legs'):
            L_=np.minimum.reduce([seg(q,J['HL']*.85+J['KL']*.15,J['KL'])[0],seg(q,J['KL'],J['AL'])[0],seg(q,J['AL'],J['TL'])[0]]);R_=np.minimum.reduce([seg(q,J['HR']*.85+J['KR']*.15,J['KR'])[0],seg(q,J['KR'],J['AR'])[0],seg(q,J['AR'],J['TR'])[0]])
            side=smooth(-.012*bh,.012*bh,R_-L_);hl=smooth(-.035*bh,.045*bh,q[...,1]-(pel[1]+.012*bh))   # 1 = chân
            if O.get('skirt') and name=='body':hl=hl*.55
            tw=torso()
            for i,s_ in((0,1-side),(1,side)):
                s='RL'[i];lw=chain([J['H'+s],J['K'+s],J['A'+s],J['A'+s]*.35+J['T'+s]*.65,J['T'+s]+(J['T'+s]-J['A'+s])*.2],['a','b','c','d'],[.028*bh,.02*bh,.016*bh])
                put([b+s for b in('thigh','shin','foot','toe')],lw,s_*hl)
            put(['pelvis','spine','chest','neck'],tw,1-hl)
            cl=smooth(.30*sw,.46*sw,np.abs((q-(J['N']+pel)/2)[...,0]))*smooth(J['N'][1]+.13*bh,J['N'][1]+.02*bh,q[...,1])*.6
            for s,sg in(('R',-1),('L',1)):
                c=cl*((q[...,0]-J['N'][0])*sg>0);mv=W8[...,BI['chest']]*c;W8[...,BI['clav'+s]]+=mv;W8[...,BI['chest']]-=mv
            if O.get('skirt') and name=='body':loose=smooth(hipy,O['skirt'],q[...,1])*.75
        elif name[:3]=='arm':
            s=name[3];mid=J['W'+s]+(J['F'+s]-J['W'+s])*.55;put(['clav'+s,'arm'+s,'fore'+s,'hand'+s,'fin'+s],chain([J['N']*.55+J['S'+s]*.45,J['S'+s],J['E'+s],J['W'+s],mid,J['F'+s]+(J['F'+s]-mid)],['a']*5,[.03*bh,.022*bh,.014*bh,.01*bh]))
            _,t1=seg(q,J['S'+s],J['E'+s]);_,t2=seg(q,J['E'+s],J['W'+s]);_,t3=seg(q,J['W'+s],J['F'+s]);z=armz[s];d1,d2,d3=seg(q,J['S'+s],J['E'+s])[0],seg(q,J['E'+s],J['W'+s])[0],seg(q,J['W'+s],J['F'+s])[0]
            ws=[1/(d1+2)**2,1/(d2+2)**2,1/(d3+2)**2];zz=[z[0]+(z[1]-z[0])*np.clip(t1,0,1),z[1]+(z[2]-z[1])*np.clip(t2,0,1),z[2]+(z[3]-z[2])*np.clip(t3,0,1)]
            zmid=sum(a_*b_ for a_,b_ in zip(ws,zz))/sum(ws)
        elif name[:4]=='prop':W8[...,BI['prop'+name[4]]]=1;zmid[:]=armz[name[4]][3]
        elif name=='head':
            c=J['T']*.5+J['C']*.5;ne=smooth(J['C'][1]-.02*hh,J['C'][1]+.22*hh,q[...,1])*(np.abs(q[...,0]-J['N'][0])<.4*hh);W8[...,BI['head']]=1-ne*.75;W8[...,BI['neck']]=ne*.75
            r=np.hypot((q[...,0]-c[0])/(.46*hh),(q[...,1]-c[1])/(.56*hh));loose=smooth(1.15,3.2,r);thick=thick*(1-.55*smooth(1.1,2.2,r));zmid=-.22*hh*smooth(1.0,2.2,r)
        elif name in('cloth','back'):
            if name=='cloth':W8[...,BI['pelvis']]=1
            elif O.get('wing'):W8[...,BI['extraR']]=q[...,0]<J['N'][0];W8[...,BI['extraL']]=q[...,0]>=J['N'][0]
            else:W8[...,BI['extra']]=1
            tip=smooth(hipy-.02*bh,hipy+.42*bh,q[...,1]) if name=='cloth' else np.zeros((h,w))
            hi=smooth(hipy+.02*bh,hipy-.12*bh,q[...,1]) if name=='cloth' else np.zeros((h,w));W8[...,BI['pelvis']]*=1-hi;W8[...,BI['chest']]=np.maximum(W8[...,BI['chest']],hi)
            if name=='cloth':W8[...,BI['chest']]=np.where(hi>0,hi,0);tip=np.maximum(tip,(hi>.5)*smooth(0,.1*bh,edt(~(LB['TORSO']|LB['ARMR']|LB['ARML']))/m))
            elif O.get('wing'):tip=smooth(.05*bh,.4*bh,np.hypot(q[...,0]-J['N'][0],q[...,1]-J['N'][1]))
            loose=tip*(1 if name=='cloth' else .35);zmid[:]=-.075*bh*(1 if name=='cloth' else 1.2)
        front=zmid+thick+det;backz=zmid-thick*.85;WR.add(name,a,src,filled,front,backz,W8,loose,g)
    bp={b:[round(float(v),2) for v in(*cen(P(*B[b][:2])),B[b][2])] for b in BONES}
    ends={b:[round(float(v),2) for v in cen(J[j])] for b,j in(('finR','FR'),('finL','FL'),('toeR','TR'),('toeL','TL'),('head','T'))}
    rig=dict(id=n,loai='nguoi',cao=round(float(foot-J['T'][1]),1),kho=[W,H],goc=[round(float(cx),2),round(float(foot),2)],xuong=BONES,cha=[BI[PAR[b]] if b in PAR else -1 for b in BONES],khop=bp,cuoi=ends,
      vai=round(float(sw),1),dau=round(float(hh),1),co=[int(bool(O.get('coat'))),int(bool(O.get('skirt')))])
    fd=json.loads((ROOT/'rig/find.json').read_text()).get(n,{}).get('face')
    if fd:rig['mat']=[[round(p[0],2),round(p[1],2),round(p[2],2)] for p in fd]
    if n=='VT09':rig['led']={'lop': 'head', 'el': [139.5, 181, 42, 29.5, -8], 'mat': [[126, 182, 10.5], [165, 174, 10.5]], 'mieng': [148.5, 195, 11], 'nghieng': -8, 'vung': [95, 147, 185, 215]}
    WR.close(rig);print(round(time.time()-t0,1),'s',flush=True)
if __name__=='__main__':
    ids=[a for a in sys.argv[1:] if not a.startswith('-')] or [n for n in JOINTS if (CACHE/f'cast/{n}.png').exists()];dbg=[] if '--dbg' in sys.argv or '--label' in sys.argv else None
    for n in ids:build(n,dbg)
    if dbg:
        im=np.hstack([cv2.copyMakeBorder(x,0,0,0,6,cv2.BORDER_CONSTANT) for _,x in dbg]);cv2.imwrite(str(CACHE/'label.jpg'),im[...,::-1],[1,88])
