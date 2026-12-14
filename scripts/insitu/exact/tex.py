# step 1: per photo, build clean texture sources (table pixels with front chairs / hidden parts filled) and meshes with UVs into the old photo
import sys; from free import *; from grid import SRC; from PIL import Image, ImageDraw, ImageFilter
Image.MAX_IMAGE_PIXELS=None; Fq=json.load(open('free.json'))
def front(k):
    W,Hh=SIZE[k]
    if k not in('farmhouse','canal','walnut','library'): return np.zeros((Hh,W),np.float32)
    a=np.asarray(Image.open(f'matte-{k}.png').convert('RGB').resize((W,Hh),Image.LANCZOS),np.float32)/255
    al=np.clip((a[...,1]-np.maximum(a[...,0],a[...,2])-.12)/.5,0,1); X,Y=np.meshgrid(np.arange(W),np.arange(Hh))
    if k=='farmhouse': al*=((X>1480)|((X>1430)&(Y>1480)))
    if k=='canal': al*=((X>1545)&(X<2090)&(Y>1272)|(X>2230))&~((X>1672)&(X<1716)&(Y>1324)&(Y<1432))&~((X>1672)&(X<1832)&(Y>1325)&(Y<1342))
    if k=='walnut': al*=((X>1690)|((X>1421)&(Y>1499))|((X>1470)&(Y>1475)))
    if k=='library': al*=(X>2400)
    return al
def poly(size,pts):
    im=Image.new('L',size); ImageDraw.Draw(im).polygon([tuple(p) for p in pts],fill=255); return np.asarray(im)>0
def hull(p):
    p=sorted(map(tuple,p)); 
    def h(q):
        o=[]
        for a in q:
            while len(o)>1 and (o[-1][0]-o[-2][0])*(a[1]-o[-2][1])-(o[-1][1]-o[-2][1])*(a[0]-o[-2][0])<=0:o.pop()
            o.append(a)
        return o[:-1]
    return np.array(h(p)+h(p[::-1]))
def grow(m,r): return np.asarray(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2*r+1)))>0
def pushpull(img,m):
    a=img*m[...,None]; w=m.astype(np.float32); lv=[(a,w)]
    while min(lv[-1][1].shape)>2:
        a,w=lv[-1]; h,v=(w.shape[0]+1)//2,(w.shape[1]+1)//2; a=np.pad(a,((0,h*2-a.shape[0]),(0,v*2-a.shape[1]),(0,0))); w=np.pad(w,((0,h*2-w.shape[0]),(0,v*2-w.shape[1])))
        A=a.reshape(h,2,v,2,3).sum((1,3)); Wt=w.reshape(h,2,v,2).sum((1,3)); s=np.maximum(Wt,1); lv.append((A/s[...,None],Wt/s))
    f=lv[-1][0]/np.maximum(lv[-1][1],1e-6)[...,None]
    for a,w in lv[-2::-1]:
        u=np.repeat(np.repeat(f,2,0),2,1)[:a.shape[0],:a.shape[1]]; f=a+u*(1-np.clip(w,0,1))[...,None]
    return f
def membrane(img,m):     # smooth interpolation of img over ~m that really meets the boundary (coarse-to-fine Jacobi)
    ys,xs=np.where(~m); p=140; y0,y1,x0,x1=max(0,ys.min()-p),ys.max()+p,max(0,xs.min()-p),xs.max()+p; a=img[y0:y1,x0:x1]; w=m[y0:y1,x0:x1]
    lv=[(a*w[...,None],w.astype(np.float32))]
    while min(lv[-1][1].shape)>8:
        a,w=lv[-1]; h,v=(w.shape[0]+1)//2,(w.shape[1]+1)//2; pd=((0,h*2-a.shape[0]),(0,v*2-a.shape[1])); wp=np.pad(w,pd); A=(np.pad(a,pd+((0,0),))*wp[...,None]).reshape(h,2,v,2,3).sum((1,3)); Wt=wp.reshape(h,2,v,2).sum((1,3)); lv.append((A/np.maximum(Wt,1e-6)[...,None],(Wt>0).astype(np.float32)))
    f=None
    for a,w in lv[::-1]:
        W1=w[...,None]>0
        if f is None: f=np.where(W1,a,a[w>0].mean(0) if (w>0).any() else 0)
        else:
            u=np.repeat(np.repeat(f,2,0),2,1)[:a.shape[0],:a.shape[1]]; f=np.where(W1,a,u)
        for _ in range(40):
            g=np.pad(f,((1,1),(1,1),(0,0)),'edge'); f=np.where(W1,a,(g[:-2,1:-1]+g[2:,1:-1]+g[1:-1,:-2]+g[1:-1,2:])/4)
    o=img.copy(); o[y0:y1,x0:x1]=f; return o
def frontchain(p):
    d=np.roll(p[:,0],-1)-np.roll(p[:,0],1); return np.sign(d)==np.sign(d[p[:,1].argmax()])
def hl(k,img,pj,ol,od,fr,S):     # strength of the light line on the front top edge, per perimeter point
    p=pj(ol[:,0],od['H'],ol[:,1]); F=frontchain(p); H,W,_=img.shape; g=img.mean(2); out=np.zeros((len(p),3)); n=len(p)
    for i,(x,y) in enumerate(p):
        xi=int(np.clip(round(x),0,W-1)); yi=int(round(y)); r=int(5*S); o=int(11*S)
        if not F[i] or fr[yi-o:yi+o,xi].max()>.02: out[i]=np.nan; continue
        col=img[yi-o:yi+o+1,xi]; j=g[yi-r:yi+r+1,xi].argmax()+o-r; out[i]=np.maximum(0,col[j]-np.maximum(col[0],col[-1]))
    v=np.where(np.isfinite(out[:,0]))[0]; e=np.stack([np.interp(np.arange(n),v,out[v,c],period=n) for c in range(3)],1); ker=np.hanning(25); ker/=ker.sum()
    e=np.stack([np.convolve(np.r_[e[-12:,c],e[:,c],e[:12,c]],ker,'valid') for c in range(3)],1); np.save(f'hl-{k}.npy',e)
def perim(L,W,R,n=48,m=40):
    P=[]
    for sx,sz,t0,(ex,ez) in((1,1,0,(-1,0)),(-1,1,90,(0,-1)),(-1,-1,180,(1,0)),(1,-1,270,(0,1))):
        c=(sx*(L/2-R),sz*(W/2-R))
        for t in np.radians(t0+np.linspace(0,90,m)): P.append((c[0]+R*np.cos(t),c[1]+R*np.sin(t)))
        a=np.array(P[-1]); le=(L-2*R) if ex else (W-2*R)
        for s in np.linspace(0,1,n+2)[1:-1]: P.append((a[0]+ex*le*s,a[1]+ez*le*s))
    return np.array(P)
def grid(nu,nv,wrap=True):
    F=[]
    for j in range(nv-1):
        for i in range(nu if wrap else nu-1): F.append((j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i))
    return np.array(F)
def build(k):
    W,Hh=SIZE[k]; size=(W,Hh); S=W/2880; o=P[k][0]; d=DIM[o]; q=np.array(Fq[k]); od,cc,pose=unpack(k,q); cam=np.r_[C[k][:2],pose,C[k][5]]
    img=np.asarray(Image.open(SRC[k]).convert('RGB'),np.float32)/255; fr=front(k); np.save(f'fr-{k}.npy',fr.astype(np.float16)); bad=grow(fr>.02,int(5*S)); badc=grow(fr>.02,int(13*S))
    ol=perim(od['L'],od['W'],55); pj0=lambda x,y,z: project(cam,np.c_[x,np.broadcast_to(y,len(x)),z],size)
    m=P[k][1]; r0=fmodel(k,q); corr=np.zeros((2,4,2)); cs=np.array([[-1,-1],[1,-1],[1,1],[-1,1]])
    if 'XB' in m:      # residual of the solved model at the four corners, spread bilinearly over the slab
        cp=pj0(cs[:,0]*od['L']/2,od['H'],cs[:,1]*od['W']/2); df=lambda n:(m[n]-r0[n]) if m.get(n) is not None else 0
        for i,(nx,nu,nl) in ((cp[:,0].argmin(),('L','Lu','Ll')),(cp[:,1].argmax(),('XB','U','B')),(cp[:,0].argmax(),('R','Ru','Rl')),(cp[:,1].argmin(),('XT','T','T'))): corr[1,i]=(df(nx),df(nu)); corr[0,i]=(df(nx),df(nl) if m.get(nl) is not None else df(nu))
    def pj(x,y,z):
        p=pj0(x,y,z); u=np.clip(x/(od['L']/2),-1,1); v=np.clip(z/(od['W']/2),-1,1); h=np.clip((np.broadcast_to(y,len(x))-(od['H']-od['T']))/od['T'],0,1)[:,None]
        w=np.stack([(1+a*u)*(1+b*v)/4 for a,b in cs],1); return p+(w@corr[1])*h+(w@corr[0])*(1-h)
    def pc(i,x,y,z):   # columns: match measured left / right edge and foot
        a,b,f=r0['c'][i]; A,B,Fo=m['c'][i]; B=B if B is not None else b+(A-a); p=pj0(x,y,z); t=(p[:,0]-a)/(b-a); hh=1-np.broadcast_to(y,len(x))/(od['H']-od['T'])
        return np.c_[p[:,0]+(A-a)*(1-t)+(B-b)*t, p[:,1]+(Fo-f)*hh]
    up=poly(size,hull(pj(ol[:,0],od['H'],ol[:,1]))); lo=pj(ol[:,0],od['H']-od['T'],ol[:,1]); slab=poly(size,hull(np.r_[pj(ol[:,0],od['H'],ol[:,1]),lo]))
    t=np.linspace(0,2*np.pi,200); colm=[]
    for ii,(cx,cz,s) in enumerate(cc):
        r=od['D']*s/2; a=pc(ii,cx*1000+r*np.cos(t),0.,cz*1000+r*np.sin(t)); b=pc(ii,cx*1000+r*np.cos(t),od['H']-od['T'],cz*1000+r*np.sin(t)); colm.append(poly(size,hull(np.r_[a,b])))
    old=slab.copy(); 
    for c in colm: old|=c
    np.save(f'old-{k}.npy',old)
    # slab sources
    er=lambda m,r: ~grow(~m,r)
    ys_,xs_=np.where(slab); b_=(slice(max(0,ys_.min()-70),ys_.max()+70),slice(max(0,xs_.min()-70),xs_.max()+70)); mem=lambda mm:(lambda o:(o.__setitem__(b_,membrane(img[b_],mm[b_])),o)[1])(img.copy())
    T=mem(er(up,int((18 if k=='canal' else 9)*S))&~bad); side=slab&~grow(up,int(5*S)); sd=er(slab,int(6*S))&side&~bad;
    hl(k,img,pj,ol,od,fr,S); Sd=mem(sd)
    if k=='kitchen': T=np.clip(T,0,1)**2.2; y_=T.mean(2,keepdims=True); T=np.clip(y_+(T-y_)*1.0,0,1)*.7; T=T**(1/2.2)     # plum top read too light next to the product shots (Jochem, Dec 2026)
    # columns: valid metal only, filled vertically
    Cs=img.copy()
    for ci,c in enumerate(colm):
        ys,xs=np.where(c); x0,x1=xs.min(),xs.max(); v=er(c,max(2,int(2*S)))&~grow(slab,int(7*S))&~badc
        yb=ys.max(); 
        for x in range(x0,x1+1):
            yy=np.where(c[:,x])[0]
            if len(yy): v[yy[-1]-int(7*S):,x]=False     # dark line under the foot stays out of the texture
        block=np.zeros((Hh,x1-x0+1,3),np.float32); has=np.zeros(x1-x0+1,bool)
        for i in range(x1-x0+1):
            y=np.where(v[:,x0+i])[0]
            if len(y):
                rn=np.split(y,np.where(np.diff(y)>1)[0]+1); rl=max(map(len,rn)); y=np.concatenate([q_ for q_ in rn if len(q_)>=min(rl,45*S)])
            if len(y)>90*S:
                has[i]=True
                for ch in range(3):
                    sm=np.convolve(np.pad(img[y,x0+i,ch],12,'edge'),np.ones(25)/25,'valid'); block[:,i,ch]=np.interp(np.arange(Hh),y,img[y,x0+i,ch]); g=np.diff(y); 
                    for j in np.where(g>1)[0]: block[y[j]:y[j+1]+1,i,ch]=np.linspace(sm[j],sm[j+1],y[j+1]-y[j]+1)
                    block[:y[0],i,ch]=sm[0]; block[y[-1]:,i,ch]=sm[-1]
        idx=np.where(has)[0]; n=np.arange(x1-x0+1); near=idx[np.abs(n[:,None]-idx[None]).argmin(1)]
        edge=int(6*S); gap=~has; gap[:edge]=False; gap[-edge:]=False; raw=block.copy(); block=block[:,near]
        if ci==0: ref=(block.copy(),x0,x1,ys.min(),ys.max())
        elif gap.sum()>12*S:
            rb,_,_,ry0,ry1=ref; yi=np.clip(np.round(ry0+(np.arange(Hh)-ys.min())/(ys.max()-ys.min())*(ry1-ry0)),0,Hh-1).astype(int); xi=np.round(n/(x1-x0)*(rb.shape[1]-1)).astype(int); o2=rb[yi][:,xi]
            rows=slice(ys.min()+int(40*S),ys.max()-int(20*S)); gain=raw[rows][:,has].mean((0,1))/o2[rows][:,has].mean((0,1)); o2=np.clip(o2*gain,0,1)
            g2=np.convolve(np.pad(gap.astype(float),20,'edge'),np.hanning(43)[1:-1]/np.hanning(43).sum(),'valid'); g2=np.clip(np.maximum(g2*1.6,gap),0,1)[None,:,None]; block=block*(1-g2)+o2*g2
        ya,yz=max(0,ys.min()-int(80*S)),min(Hh,ys.max()+int(80*S)); M=int(60*S); Cs[ya:yz,x0:x1+1]=block[ya:yz]; Cs[ya:yz,x0-M:x0]=block[ya:yz,:1]; Cs[ya:yz,x1+1:x1+1+M]=block[ya:yz,-1:]
    for n,a in(('T',T),('S',Sd),('C',Cs)): Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)).save(f't{n}-{k}.png')
    # meshes (local metres: x, depth, up) + uv
    new=perim(d['L'],d['W'],55); out={}; n=len(new)
    r=np.linspace(0,1,60)**.7; V=np.concatenate([np.c_[new*a,np.full(n,d['H'])] for a in r]); oldp=np.concatenate([ol*a*.998 for a in r]); out['T']=(V,pj(oldp[:,0],od['H'],oldp[:,1]),grid(n,60))
    h=np.linspace(0,1,9); V=np.concatenate([np.c_[new,np.full(n,d['H']-d['T']+d['T']*a)] for a in h]); U=np.concatenate([pj(ol[:,0],od['H']-od['T']+od['T']*a,ol[:,1]) for a in h]); out['S']=(V,U,grid(n,9))
    t=np.linspace(0,2*np.pi,361)[:-1]; h=np.linspace(0,1,60); Vs=[];Us=[];Fs=[]
    for i,(x,(cx,cz,s)) in enumerate(zip(d['cols'],cc)):
        for a in h: Vs.append(np.c_[x+200*np.cos(t),200*np.sin(t),np.full(360,722*a)]); r=od['D']*s/2*.99; Us.append(pc(i,cx*1000+r*np.cos(t),(od['H']-od['T'])*a,cz*1000+r*np.sin(t)))
        Fs.append(grid(360,60)+i*21600)
    out['C']=(np.concatenate(Vs),np.concatenate(Us),np.concatenate(Fs))
    np.savez(f'mesh-{k}.npz',**{f'{a}{b}':v for a,(x,y,z) in out.items() for b,v in(('v',x/1000),('u',np.c_[y[:,0]/W,1-y[:,1]/Hh]),('f',z))})
if __name__=='__main__':
    for k in (sys.argv[1:] or P): build(k); print(k,flush=True)
