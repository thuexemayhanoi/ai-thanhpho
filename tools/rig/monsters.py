"""Mốc khuôn mặt cho quái vật, khủng long, người ngoài hành tinh: uốn khuôn mặt chuẩn (NV05) theo điểm chấm tay
bằng thin-plate spline rồi khớp lại đúng viền môi, viền mắt. Ghi vào rig/find.json."""
import json,numpy as np
from scipy.interpolate import RBFInterpolator
from prep import ROOT
UP=[191,80,81,82,13,312,311,310,415];LO=[95,88,178,87,14,317,402,318,324]
RU=[246,161,160,159,158,157,173];RL=[7,163,144,145,153,154,155];LU=[466,388,387,386,385,384,398];LL=[249,390,373,374,380,381,382]
# trên/dưới: viền môi trong từ khóe trái sang khóe phải (màn hình); mắt: ngoài, trên, trong, dưới
D={
'NV06':dict(tr=[(180,201),(190,205),(200,207.5),(210,203),(217,197)],du=[(180,201),(186,211),(193,217),(200,219.5),(207,217),(214,206),(217,197)],R=[(165,178),(177,167),(189,178),(177,189)],L=[(224,170),(217,171),(209,180),(218,181)],cam=(204,236),tran=(200,150),ben=[(165,195),(227,190)],mui=(203,199)),
'NV07':dict(tr=[(200.5,273.5),(206,276.5),(212,279),(221,280)],du=[(200.5,273.5),(206,282),(212,287),(218,287),(221,280)],R=[(193,250.5),(200,252.5),(206,261),(199,259.5)],L=[(236,251),(231,255),(226,263.5),(232,262.5)],cam=(214,299),tran=(205,235),ben=[(183,262),(238,262)],mui=(217,272)),
'NV08':dict(tr=[(177.5,200),(183,200),(189,200.5),(195,200.5),(200,201)],du=[(177.5,200),(183,207),(189,208.5),(195,207.5),(200,201)],R=[(167.5,165),(173,165),(179,172.5),(173,172.5)],L=[(212.5,166),(207,166.5),(200.5,173.5),(208,173.5)],cam=(189,224),tran=(188,145),ben=[(160,180),(215,180)],mui=(191,186)),
'NV09':dict(tr=[(212,347),(216,331),(224,320),(238,317),(252,320),(260,331),(265,347)],du=[(212,347),(214,365),(223,383),(238,388),(252,383),(261,365),(265,347)],R=[(211,294),(216,293),(221,300),(215,300)],L=[(262,296),(257,296),(252,302),(257,302.5)],cam=(238,402),tran=(232,280),ben=[(185,330),(290,330)],mui=(242,308)),
'NV10':dict(tr=[(190,271),(196,257),(210,247),(224,242),(233,250)],du=[(190,271),(200,278),(213,275),(227,267),(233,250)],R=[(162,232),(171,231),(181,237.5),(171,239)],L=[(224,218),(219,218.5),(213,222),(219,222.5)],cam=(215,302),tran=(170,215),ben=[(125,265),(242,252)],mui=(204,235)),
'VT08':dict(tr=[(184,146),(205,146),(228,139),(247,121),(268,117),(281,128)],du=[(184,146),(200,166),(222,176),(248,180),(270,170),(281,128)],R=[(181,110),(193,103),(206,107),(194,110)],L=[(272,96),(268,94),(262,97),(268,98)],cam=(245,206),tran=(225,85),ben=[(155,140),(291,150)],mui=(245,100)),
'VT10':dict(tr=[(117,91),(128,95.5),(143,96.5),(156,93),(165,87.5)],du=[(117,91),(130,104),(145,108),(158,101),(165,87.5)],R=[(109.5,76),(118,65.5),(127.5,73),(119,83)],L=[(175,66),(165,57),(156.5,68),(166,76.5)],cam=(145,121),tran=(140,45),ben=[(105,90),(176,85)],mui=(150,80))}
def along(poly,n):
    p=np.array(poly,float);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];t=np.linspace(0,d[-1],n);return np.stack([np.interp(t,d,p[:,i]) for i in(0,1)],1)
def main():
    f=ROOT/'rig/find.json';db=json.loads(f.read_text());T=np.array(db['NV05']['face'])
    for n,c in D.items():
        idx,dst=[],[]
        def put(i,p):idx.append(i);dst.append(p)
        u,l=along(c['tr'],11),along(c['du'],11)
        for k,i in enumerate([78]+UP+[308]):put(i,u[k])
        for k,i in enumerate(LO):put(i,l[k+1])
        for S,U,W,oc,ic in(('R',RU,RL,33,133),('L',LU,LL,263,362)):
            o,t,i_,b=[np.array(v,float) for v in c[S]];th=np.linspace(0,np.pi,9)[:,None];mm=(o+i_)/2;arc=lambda v:o*(1+np.cos(th))/2+i_*(1-np.cos(th))/2+np.sin(th)*(v-mm);q,w=arc(t),arc(b);put(oc,o);put(ic,i_)
            for k,i in enumerate(U):put(i,q[k+1])
            for k,i in enumerate(W):put(i,w[k+1])
        put(152,c['cam']);put(10,c['tran']);put(234,c['ben'][0]);put(454,c['ben'][1]);put(1,c['mui']);m=np.array(c['tr']).mean(0);b=np.array(c['du'])[len(c['du'])//2];ch=np.array(c['cam'])
        put(17,b+(ch-b)*.22);put(0,u[5]+(np.array(c['mui'])-u[5])*.25)
        src=T[idx][:,:2];r=RBFInterpolator(src+np.random.default_rng(1).normal(0,1e-3,src.shape),np.array(dst,float),kernel='linear',smoothing=0)
        P=r(T[:,:2]);P[idx]=dst;k=np.ptp(P[:,0])/np.ptp(T[:,0]);db[n].update(face=[[round(float(x),2),round(float(y),2),round(float(z*k),2)] for (x,y),z in zip(P,T[:,2])],tay=1);print(n)
    for n in('VT09','NV13','VT12','VT17'):db.get(n,{}).pop('face',None)
    f.write_text(json.dumps(db,separators=(',',':')))
if __name__=='__main__':main()
