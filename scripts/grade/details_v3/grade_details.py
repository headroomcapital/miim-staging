# Grade the new 4K close-ups to the MIIM grading standard (same targets as grade_v2.py):
# 1. one Lab offset per image so the floor hits the standard grey (removes the pink cast the colour edits
#    added; the aluminium column carries the same cast, so it lands on neutral with the floor);
# 2. brass: a/b shift on brass-coloured pixels (chroma-weighted) to the house brass;
# 3. top: shift to the lacquer target (a, b fully; L at 70%, capped at 5).
exec(open('masks.py').read())
import os
Image.MAX_IMAGE_PIXELS=None
FLOOR=np.array([68.0,-0.5,4.4]); BRASS=np.array([60.6,2.7,22.4])
TOP={'yellow':(85.3,-18.7,70.9),'stone':(81.5,1.2,8.0),'cobalt':(17.8,31.3,-48.3),'plum':(22.2,15.7,0.7)}
from common import lab2rgb
os.makedirs('graded',exist_ok=True)
def up(a,n): return np.asarray(Image.fromarray(a.astype(np.float32),mode='F').resize((n,n),Image.BILINEAR))
for (o,m,v,suf) in combos:
    labs=[rgb2lab(load(f'raw/{name(o,c,m,v,suf)}.png')) for c in C]
    st=np.sqrt((np.stack(labs).std(0)**2).sum(-1))
    core=st>8; at=np.clip(blur(np.clip(st/np.median(st[core]),0,1),1.5)*1.3,0,1)
    at=at*(blur(core.astype(np.float32),6)>0.01)
    topcore=core&(at>0.95)
    _,col=np.load(f'mask_{o}_{m}_{v}.npy')
    near=np.clip(blur(col.astype(np.float32),25)*8,0,1)*(1-at)   # where a column can be
    edge=np.zeros((S,S),bool); edge[:,:int(.08*S)]=True; edge[:,-int(.08*S):]=True
    floorsel=edge&~core&(np.arange(S)[:,None]>S*.5)
    for i,c in enumerate(C):
        lab=labs[i]
        off=FLOOR-np.median(lab[floorsel],0); off[0]=np.clip(off[0],-3,3)
        l2=lab+off
        wb=np.zeros((S,S),np.float32); db=np.zeros(3)
        if m=='brass':
            wb=np.clip((l2[...,2]-FLOOR[2]-4)/6,0,1)*near
            bc=wb>0.9; db=BRASS-l2[bc].mean(0); db[0]=0
        dt=np.array(TOP[c])-l2[topcore].mean(0); dt[0]=np.clip(dt[0]*0.7,-5,5)
        print(f'{name(o,c,m,v,suf):44s} floor off {off.round(1)}  brass {db.round(1)}  top {dt.round(1)}')
        big=np.asarray(Image.open(f'raw/{name(o,c,m,v,suf)}.png').convert('RGB'),dtype=np.float32)/255; N=big.shape[0]
        L=rgb2lab(big)+off
        if m=='brass':
            # brass weight recomputed at full res from chroma, limited to the column zone
            wbig=np.clip((L[...,2]-FLOOR[2]-4)/6,0,1)*up(near,N); L=L+wbig[...,None]*db
        L=L+up(at,N)[...,None]*dt
        Image.fromarray((np.clip(lab2rgb(L),0,1)*255+0.5).astype(np.uint8)).save(f'graded/{name(o,c,m,v,suf)}.png')
