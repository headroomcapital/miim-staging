from fit import *
# room camera read from skirting, windows, ceiling, shelves: horizon (px) and, where two wall directions are visible, focal length (35mm eq.)
ROOM={'farmhouse':(883,None),'cafe':(568,50),'canal':(715,None),'birch-cool':(775,None),'birch-mvs':(922,None),'walnut':(935,38),'kitchen':(730,52),'paris':(778,None),'terracotta':(893,41.6),'terrazzo':(566,57),'library':(1838,38)}
FRONT={'canal','birch-cool','birch-mvs','paris'}
def fit2(k):
    o,m=P[k]; d=DIM[o]; size=SIZE[k]; S=size[0]/2880; hz,f35=ROOM[k]; best=None
    for yaw in ([0] if k in FRONT else np.radians([-60,-45,-30,-15,15,30,45,60])):
        for f0 in ([f35] if f35 else [30,40,55]):
            f=f0/36*size[0]/1000
            def fun(p):
                r=[resid(p,d,m,size)/S, [(p[1]*1000-hz)/S/2]]
                r.append([np.log(p[0]/f)/.005] if f35 else [np.log(p[0]/(42/36*size[0]/1000))/.3])
                r.append([p[2]/.001] if k in FRONT else [0])
                return np.concatenate(r)
            try:p,c=lm(fun,[f,hz/1000,yaw,0,f/S*1.5,1.3])
            except Exception: continue
            if p[4]>0 and (best is None or c<best[1]-1e-6): best=(p,c)
    return best[0]
if __name__=='__main__':
    out={}
    for k in P:
        p=fit2(k); d=DIM[P[k][0]]; r,nm=resid(p,d,P[k][1],SIZE[k],True); w=P[k][1]['R']-P[k][1]['L']; out[k]=p.tolist()
        M=P[k][1]['c'][0]; q=model(p,d,SIZE[k])['c'][0]
        print(f"{k:11s} f35={p[0]*1000/SIZE[k][0]*36:4.0f} hz={p[1]*1000:5.0f} yaw={np.degrees(p[2]):6.1f} dist={p[4]:.2f} eye={p[5]:.2f}m rms={np.sqrt((r**2).mean())/w*100:.2f}%  near column {M[1]-M[0]}->{q[1]-q[0]:.0f}px")
        print('     ',' '.join(f'{n}:{v:+.0f}' for n,v in zip(nm,r)))
    json.dump(out,open('cams.json','w'))
