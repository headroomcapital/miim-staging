# Grade the 4K wide heroes to the MIIM grading standard: wall and floor offsets per image for the BACKDROP only,
# chroma-weighted brass, top to the lacquer target.
# v2 (26 Nov 2026): the first version applied the wall/floor offsets to the whole frame, so the columns got a
# lightness step exactly at the floor/wall line (Jochem spotted it). Now the table (top + columns, masked from the
# aligned colour and metal versions) only gets the colour-cast part (a, b), never the per-row lightness.
# usage: python3 grade_heroes.py <raw dir> <out dir>
import sys; sys.path.insert(0,'/Users/headroom/Desktop/claude/miim-v2/scripts/grade')
import numpy as np, os
from PIL import Image
from common import rgb2lab, lab2rgb
Image.MAX_IMAGE_PIXELS=None
WALL=np.array([71.4,0.4,1.5]); FLOOR=np.array([68.0,-0.5,4.4]); BRASS=np.array([60.6,2.7,22.4])
TOP={'yellow':(85.3,-18.7,70.9),'stone':(81.5,1.2,8.0),'cobalt':(17.8,31.3,-48.3),'plum':(22.2,15.7,0.7)}
C=['yellow','stone','cobalt','plum']; G=[('i','aluminium','v2'),('i','brass','v2'),('ii','aluminium','v3'),('ii','brass','v2')]
def blur(a,r):
    R=int(np.ceil(3*r)); k=np.exp(-0.5*(np.arange(-R,R+1)/r)**2); k/=k.sum(); a=a.astype(np.float32)
    a=np.apply_along_axis(lambda v:np.convolve(np.pad(v,R,mode='edge'),k,'valid'),0,a)
    return np.apply_along_axis(lambda v:np.convolve(np.pad(v,R,mode='edge'),k,'valid'),1,a)
def up(a,size): return np.asarray(Image.fromarray(a.astype(np.float32),mode='F').resize(size,Image.BILINEAR))
RAW=sys.argv[1] if len(sys.argv)>1 else 'raw'; OUT=sys.argv[2] if len(sys.argv)>2 else 'graded'
os.makedirs(OUT,exist_ok=True)
# column masks per object: brass and aluminium versions differ only on the columns (half resolution)
COL={}
for o,va in [('i','v2'),('ii','v3')]:
    A=rgb2lab(np.asarray(Image.open(f'{RAW}/miim-{o}-stone-aluminium-{va}.png').convert('RGB').resize((3168,1344),Image.LANCZOS),dtype=np.float32)/255)
    B=rgb2lab(np.asarray(Image.open(f'{RAW}/miim-{o}-stone-brass-v2.png').convert('RGB').resize((3168,1344),Image.LANCZOS),dtype=np.float32)/255)
    COL[o]=np.clip(blur((np.abs(A[...,2]-B[...,2])>8).astype(np.float32),1.5)*1.4,0,1); del A,B
for o,m,v in G:
    names=[f'miim-{o}-{c}-{m}-{v}' for c in C]
    smalls=[Image.open(f'{RAW}/{n}.png').convert('RGB').resize((1584,672),Image.LANCZOS) for n in names]
    labs=[rgb2lab(np.asarray(s,dtype=np.float32)/255) for s in smalls]
    H,W=labs[0].shape[:2]
    st=np.sqrt((np.stack(labs).std(0)**2).sum(-1)); core=st>8
    at=np.clip(blur(np.clip(st/np.median(st[core]),0,1),1.5)*1.3,0,1)*(blur(core.astype(np.float32),5)>0.01)
    topcore=core&(at>0.95)
    ys,xs=np.where(core); x0,x1,y0=xs.min(),xs.max(),ys.min()
    zone=np.zeros((H,W),np.float32); zone[y0:, max(0,x0-20):x1+20]=1; zone=blur(zone,6)*(1-at)
    edge=np.zeros((H,W),bool); edge[:,:int(.07*W)]=True; edge[:,-int(.07*W):]=True
    prof=labs[0][:, :int(.07*W),0].mean(1)
    g=np.abs(np.convolve(prof,[1]*6+[-1]*6,'same')); g[:int(.2*H)]=0; g[int(.65*H):]=0; hz=int(g.argmax())
    fw=1/(1+np.exp(-(np.arange(H)-hz)/(0.012*H)))            # 0 wall .. 1 floor
    for c,n,lab in zip(C,names,labs):
        wall=np.median(lab[int(.04*H):hz-int(.04*H)][edge[int(.04*H):hz-int(.04*H)]],0)
        fl=np.median(lab[int(.86*H):int(.97*H)][edge[int(.86*H):int(.97*H)]],0)
        ow=WALL-wall; of=FLOOR-fl; ow[0]=np.clip(ow[0],-4,4); of[0]=np.clip(of[0],-4,4)
        rowoff=(1-fw)[:,None]*ow+fw[:,None]*of
        objoff_s=np.array([0.0,(ow[1]+of[1])/2,(ow[2]+of[2])/2])
        wo=np.maximum(np.asarray(Image.fromarray(COL[o]).resize((W,H),Image.BILINEAR)),np.clip(at*1.5,0,1))[...,None]
        l2=lab+(1-wo)*rowoff[:,None,:]+wo*objoff_s
        db=np.zeros(3)
        if m=='brass':
            wb=np.clip((l2[...,2]-FLOOR[2]-5)/6,0,1)*zone; db=BRASS-l2[wb>0.9].mean(0); db[0]=0
        dt=np.array(TOP[c])-l2[topcore].mean(0); dt[0]=np.clip(dt[0]*0.7,-5,5)
        print(f'{n:28s} hz={hz/H:.2f} wall {ow.round(1)} floor {of.round(1)} brass {db.round(1)} top {dt.round(1)}')
        big=Image.open(f'{RAW}/{n}.png').convert('RGB'); BW,BH=big.size
        L=rgb2lab(np.asarray(big,dtype=np.float32)/255); del big
        ro=np.stack([np.interp(np.linspace(0,H-1,BH),np.arange(H),rowoff[:,k]) for k in range(3)],-1).astype(np.float32)
        # backdrop gets the per-row offset; the table (top + columns) only the colour-cast part, no lightness step
        objoff=np.array([0.0,(ow[1]+of[1])/2,(ow[2]+of[2])/2],np.float32)
        wobj=np.maximum(up(COL[o],(BW,BH)),up(np.clip(at*1.5,0,1),(BW,BH)))[...,None]
        L+=(1-wobj)*ro[:,None,:]+wobj*objoff
        if m=='brass':
            L+=(np.clip((L[...,2]-FLOOR[2]-5)/6,0,1)*up(zone,(BW,BH)))[...,None]*db
        L+=up(at,(BW,BH))[...,None]*dt
        out=Image.fromarray((np.clip(lab2rgb(L),0,1)*255+0.5).astype(np.uint8)); del L
        out.crop((0,24,BW,BH-24)).save(f'{OUT}/{n}.png')        # 6336x2640 = 2.4:1, the site's hero shape
