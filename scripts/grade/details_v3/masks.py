import sys; sys.path.insert(0,'/Users/headroom/Desktop/claude/miim-v2/scripts/grade')
import numpy as np
from PIL import Image
from common import rgb2lab
C=['yellow','stone','cobalt','plum']
combos=[('i','aluminium','angle',''),('i','aluminium','frontal',''),('i','brass','angle',''),('i','brass','frontal',''),
        ('ii','aluminium','angle','-v2'),('ii','aluminium','frontal',''),('ii','brass','angle','-b3'),('ii','brass','frontal','-b3')]
S=1024
def name(o,c,m,v,suf): return f'miim-{o}-{c}-{m}-detail-{v}{suf}'
def load(p,s=S): return np.asarray(Image.open(p).convert('RGB').resize((s,s),Image.LANCZOS),dtype=np.float32)/255
def blur(a,r):
    R=int(np.ceil(3*r)); k=np.exp(-0.5*(np.arange(-R,R+1)/r)**2); k/=k.sum(); a=a.astype(np.float32)
    a=np.apply_along_axis(lambda v:np.convolve(np.pad(v,R,mode='edge'),k,'valid'),0,a)
    return np.apply_along_axis(lambda v:np.convolve(np.pad(v,R,mode='edge'),k,'valid'),1,a)
def masks(labs):
    st=np.sqrt((np.stack(labs).std(0)**2).sum(-1))
    top=st>8; top=blur(top.astype(np.float32),2)>0.5
    # background model: per-row median of the pixels far from the top, at the frame edges
    ref=labs[1]  # stone version: top is closest to neutral, but we only use rows outside the top
    H=ref.shape[0]; edge=np.zeros_like(top); edge[:,:int(.08*S)]=True; edge[:,-int(.08*S):]=True
    bgrow=np.array([np.median(ref[y][edge[y]&~top[y]],0) if (edge[y]&~top[y]).sum()>10 else [np.nan]*3 for y in range(H)])
    for k in range(3):
        v=bgrow[:,k]; ok=~np.isnan(v); bgrow[:,k]=np.interp(np.arange(H),np.arange(H)[ok],v[ok])
    d=np.sqrt(((ref-bgrow[:,None,:])**2).sum(-1))
    obj=(blur((d>7).astype(np.float32),3)>0.5)&~blur(top.astype(np.float32),6).astype(bool)
    # column = object pixels below the top, filled per row between first and last hit
    col=np.zeros_like(obj)
    for y in range(H):
        xs=np.where(obj[y])[0]
        if len(xs)>20: col[y,xs.min():xs.max()+1]=True
    col&=~(blur(top.astype(np.float32),4)>0.02)
    return top,col

def column_mask(top,obj_d):
    """Columns are vertical: take their x-extent in a band just under the top (no shadows there yet),
    then keep object pixels inside those extents down to the base."""
    H,W=top.shape
    tb=np.where(top.any(1))[0]; 
    # lowest row of the top per x, then band = 1.5%..8% of H below the top's lowest row near each x
    low=np.full(W,-1)
    for x in range(W):
        ys=np.where(top[:,x])[0]
        if len(ys): low[x]=ys.max()
    col=np.zeros_like(top)
    hits=np.zeros(W,bool)
    for x in range(W):
        if low[x]<0: continue
        y0=low[x]+int(.015*H); y1=min(H,low[x]+int(.08*H))
        if y1>y0 and obj_d[y0:y1,x].mean()>0.9: hits[x]=True
    # runs of hits = columns (ignore tiny runs)
    xs=np.where(hits)[0]; runs=[]
    if len(xs):
        start=xs[0]; prev=xs[0]
        for x in xs[1:]:
            if x!=prev+1: runs.append((start,prev)); start=x
            prev=x
        runs.append((start,prev))
    runs=[r for r in runs if r[1]-r[0]>0.03*W]
    for a,b in runs:
        ends=[]
        for x in range(a,b+1):
            y=low[x]+1
            while y<H and obj_d[y,x]: y+=1
            ends.append(y)
        cap=int(np.percentile(ends,50))+int(.01*H)
        for i,x in enumerate(range(a,b+1)):
            col[low[x]+1:min(ends[i],cap),x]=True
    return col,runs
def masks2(labs):
    st=np.sqrt((np.stack(labs).std(0)**2).sum(-1))
    top=blur((st>8).astype(np.float32),2)>0.5
    ref=labs[1]; H=ref.shape[0]
    edge=np.zeros_like(top); edge[:,:int(.08*S)]=True; edge[:,-int(.08*S):]=True
    bgrow=np.array([np.median(ref[y][edge[y]&~top[y]],0) if (edge[y]&~top[y]).sum()>10 else [np.nan]*3 for y in range(H)])
    for k in range(3):
        v=bgrow[:,k]; ok=~np.isnan(v); bgrow[:,k]=np.interp(np.arange(H),np.arange(H)[ok],v[ok])
    d=np.sqrt(((ref-bgrow[:,None,:])**2).sum(-1))
    obj=(blur((d>5).astype(np.float32),2)>0.5)&~top
    col,runs=column_mask(top,obj)
    return top,col,bgrow
