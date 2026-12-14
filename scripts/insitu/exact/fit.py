# Fit a level (pitch 0, shift) camera to the exact MIIM table. Units mm. Residual = how far the photographed table is off the real proportions.
import numpy as np, json
DIM={'i':dict(L=2100,W=1000,H=760,T=38,R=55,D=400,cols=[-525,525]),'ii':dict(L=1000,W=1000,H=760,T=38,R=55,D=400,cols=[0])}
SIZE={k:(2880,2150) for k in 'farmhouse cafe canal birch-cool birch-mvs walnut kitchen terracotta terrazzo'.split()}; SIZE['paris']=(2880,1607); SIZE['library']=(4096,4096)
# L/R: x extreme of the slab; T: top y; B: lowest y of slab; U: lowest y of the upper face; Lu,Ll,Ru,Rl: y of upper/lower edge at the extremes; c: (xl,xr,yfoot) per column (near first -> -525 side unless flip)
P={
'farmhouse':('i',dict(L=521,R=2179,T=1081,B=1263,U=1222,Lu=1177,Ll=1212,Ru=1104,Rl=1130,c=[(977,1329,1893),(1580,None,1703)])),
'cafe':('ii',dict(L=821,R=2045,T=992,B=1209,U=1167,Lu=1092,Ll=1128,Ru=1047,Rl=1085,c=[(1274,1638,1842)])),
'canal':('i',dict(L=572,R=2298,T=1146,B=1276,U=1245,Lu=1241,Ll=1273,Ru=1241,Rl=1271,c=[(888,1164,1775),(1710,1988,1771)])),
'birch-cool':('ii',dict(L=932,R=1947,T=1097,B=1209,U=1171,Lu=1168,Ll=1206,Ru=1168,Rl=1206,c=[(1275,1605,1847)])),
'birch-mvs':('i',dict(L=557,R=2337,T=1186,B=1286,U=1254,Lu=1250,Ll=1283,Ru=1250,Rl=1283,c=[(899,1183,1816),(1712,1999,1816)])),
'walnut':('i',dict(L=705,R=2427,T=1092,B=1287,U=1248,Lu=1171,Ll=1202,Ru=1132,Rl=None,c=[(1079,1415,1875),(1800,2096,1698)])),
'kitchen':('ii',dict(L=779,R=2045,T=1020,B=1213,U=1166,Lu=1124,Ll=1168,Ru=1047,Rl=1085,c=[(1256,1656,1957)])),
'paris':('i',dict(L=749,R=2148,T=980,B=1045,U=1018,Lu=1016,Ll=1042,Ru=1016,Rl=1042,c=[(1000,1229,1460),(1667,1895,1460)])),
'terracotta':('i',dict(L=562,R=2351,T=1109,B=1323,U=1282,Lu=1212,Ll=1246,Ru=1143,Rl=1170,c=[(1014,1377,1919),(1701,1999,1740)])),
'terrazzo':('ii',dict(L=823,R=2023,T=1083,B=1281,U=1242,Lu=1162,Ll=1197,Ru=1142,Rl=1175,c=[(1280,1607,1807)])),
'library':('i',dict(L=1042,R=3383,T=2368,B=2824,U=2761,Lu=2639,Ll=2691,Ru=2421,Rl=2463,c=[(1742,2278,3659),(2500,2937,3293)])),
}
for _k,(_t,_b) in dict(farmhouse=(1655,1130),cafe=(1322,1625),walnut=(1915,1120),kitchen=(1180,1832),terracotta=(1803,1105),terrazzo=(1365,1540),library=(2586,2043)).items(): P[_k][1].update(XT=_t,XB=_b)
def outline(d,n=120):
    L,W,R=d['L']/2,d['W']/2,d['R']; a=[]
    for sx,sz,t0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
        t=np.radians(t0+np.linspace(0,90,n)); a.append(np.c_[sx*(L-R)+R*np.cos(t),sz*(W-R)+R*np.sin(t)])
    return np.vstack(a)
def project(p,pts,size):            # pts Nx3 (x along table, y up, z across)
    f,cy,yaw,X,Z,H=p; f*=1000; cy*=1000; X*=1000; Z*=1000; H*=1000
    c,s=np.cos(yaw),np.sin(yaw); x=c*pts[:,0]-s*pts[:,2]+X; z=s*pts[:,0]+c*pts[:,2]+Z; y=pts[:,1]-H
    return np.c_[size[0]/2+f*x/z, cy-f*y/z]
def model(p,d,size):
    o=outline(d); u=project(p,np.c_[o[:,0],np.full(len(o),d['H']),o[:,1]],size); l=project(p,np.c_[o[:,0],np.full(len(o),d['H']-d['T']),o[:,1]],size)
    r=dict(L=u[:,0].min(),R=u[:,0].max(),T=u[:,1].min(),U=u[:,1].max(),B=l[:,1].max(),Lu=u[u[:,0].argmin(),1],Ll=l[l[:,0].argmin(),1],Ru=u[u[:,0].argmax(),1],Rl=l[l[:,0].argmax(),1],c=[])
    top=u[:,1].min(); bot=u[:,1].max(); w1=np.exp(-(u[:,1]-top)/1.5); w2=np.exp(-(bot-u[:,1])/1.5); r['XT']=(w1*u[:,0]).sum()/w1.sum(); r['XB']=(w2*u[:,0]).sum()/w2.sum()
    t=np.linspace(0,2*np.pi,181)
    for cx in d['cols']:
        g=project(p,np.c_[cx+d['D']/2*np.cos(t),np.zeros(181),d['D']/2*np.sin(t)],size); r['c'].append((g[:,0].min(),g[:,0].max(),g[:,1].max()))
    return r
KEYS=['L','R','T','B','U','Lu','Ll','Ru','Rl','XT','XB']
def resid(p,d,m,size,named=False):
    r=model(p,d,size); out=[];nm=[]
    for k in KEYS:
        if m.get(k) is not None: out.append(r[k]-m[k]); nm.append(k)
    for i,(a,b) in enumerate(zip(r['c'],m['c'])):
        for j,q in enumerate(('xl','xr','foot')):
            if b[j] is not None: out.append(a[j]-b[j]); nm.append(f'c{i}{q}')
    return (np.array(out),nm) if named else np.array(out)
def lm(fun,p,it=300):
    p=np.array(p,float); lam=1e-2; r=fun(p); c=r@r
    for _ in range(it):
        J=np.array([(fun(p+np.eye(len(p))[i]*1e-5)-r)/1e-5 for i in range(len(p))]).T; A=J.T@J; g=J.T@r
        try: s=np.linalg.solve(A+lam*np.diag(np.diag(A)+1e-9),-g)
        except Exception: lam*=10; continue
        q=p+s; rq=fun(q)
        if np.isfinite(rq).all() and rq@rq<c: 
            d=c-rq@rq; p,r,c=q,rq,rq@rq; lam*=.3
            if d<1e-9: break
        else: lam*=4
        if lam>1e14: break
    return p,c
def fit(k):
    o,m=P[k]; d=DIM[o]; size=SIZE[k]; best=None; S=size[0]/2880
    for yaw in np.radians([-60,-45,-30,-15,0,15,30,45,60]):
        for f in(1.8,3,5):
            p0=[f*S,(.42 if k!='library' else .55)*size[1]/1000,yaw,0,f*1.4,1.4]
            fun=lambda p:np.r_[resid(p,d,m,size), 0.0*p]
            try:p,c=lm(fun,p0)
            except Exception: continue
            if p[0]>0 and p[4]>0 and p[5]>.76 and (best is None or c<best[1]-1e-6): best=(p,c)
    return best
if __name__=='__main__':
    out={}
    for k in P:
        p,c=fit(k); d=DIM[P[k][0]]; r,nm=resid(p,d,P[k][1],SIZE[k],True); w=P[k][1]['R']-P[k][1]['L']
        out[k]=p.tolist(); print(f"{k:11s} f35={p[0]*1000/SIZE[k][0]*36:4.0f}mm horizon y={p[1]*1000:5.0f} yaw={np.degrees(p[2]):6.1f} dist={p[4]:.2f}m H={p[5]:.2f}m  rms={np.sqrt((r**2).mean()):4.1f}px ({np.sqrt((r**2).mean())/w*100:.2f}% of table width) ")
        print('     ',' '.join(f'{n}:{v:+.0f}' for n,v in zip(nm,r)))
    json.dump(out,open('cams.json','w'))
