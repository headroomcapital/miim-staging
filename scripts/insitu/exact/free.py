# What the photo shows: same camera, but table dimensions free -> explains the photographed table (used to sample its pixels, and to report mm errors)
from fit2 import *
C=json.load(open('cams.json'))
def unpack(k,q):
    n=len(DIM[P[k][0]]['cols']); d=dict(L=q[0]*1000,W=q[1]*1000,H=q[2]*1000,T=q[3]*100,R=55,D=q[4]*1000); return d,q[5:5+3*n].reshape(n,3),q[5+3*n:]
def fmodel(k,q):
    d,cc,pose=unpack(k,q); cam=np.r_[C[k][:2],pose,C[k][5]]
    r=model(cam,dict(d,cols=[]),SIZE[k]); t=np.linspace(0,2*np.pi,181)
    for (cx,cz,s) in cc:
        g=project(cam,np.c_[cx*1000+d['D']*s/2*np.cos(t),np.zeros(181),cz*1000+d['D']*s/2*np.sin(t)],SIZE[k]); r['c'].append((g[:,0].min(),g[:,0].max(),g[:,1].max()))
    return r
def free(k):
    o,m=P[k]; d=DIM[o]; S=SIZE[k][0]/2880; cc=[[c/1000,0,1] for c in d['cols']]
    q0=np.r_[d['L']/1000,d['W']/1000,.76,.38,.4,np.ravel(cc),C[k][2:5]]; w=np.r_[.15,.15,.05,.15,.1,np.ravel([[.1,.1,.06]]*len(cc)),[.2,.5,.5]]
    def fun(q):
        r=fmodel(k,q); a=[r[n]-m[n] for n in KEYS if m.get(n) is not None]+[r['c'][i][j]-b[j] for i,b in enumerate(m['c']) for j in range(3) if b[j] is not None]
        return np.r_[np.array(a)/S,(q-q0)/w]
    q,c=lm(fun,q0); return q,np.abs(fun(q)[:-len(q0)]).max()
if __name__=='__main__':
    out={}
    for k in P:
        q,e=free(k); d,cc,_=unpack(k,q); out[k]=q.tolist()
        print(f"{k:11s} L {d['L']:.0f} W {d['W']:.0f} H {d['H']:.0f} T {d['T']:.0f}  col "+'  '.join(f"Ø{d['D']*s:.0f} at ({x*1000:+.0f},{z*1000:+.0f})" for x,z,s in cc)+f"   max fit err {e:.1f}px")
    json.dump(out,open('free.json','w'))
