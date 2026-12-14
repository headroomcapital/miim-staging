from tex import *
def blur(m,r):     # float gaussian (three box passes); 8-bit rounding gave speckle
    m=m.astype(np.float64); w=max(1,int(round(np.sqrt(4*r*r+1)))|1); h=w//2
    for ax in (0,1)*3:
        a=np.moveaxis(m,ax,0); p=np.pad(a,((h+1,h),(0,0)),'edge'); cs=np.cumsum(p,0); m=np.moveaxis((cs[w:]-cs[:-w])/w,0,ax)
    return np.clip(m,0,None).astype(np.float32)
def soft(a,m,r):   # masked blur, so the membrane follows light and shadow and not single pixels
    w=blur(m.astype(np.float32),r); return np.stack([(blur((a[...,i]+.5)*m,r)/np.maximum(w,.02))-.5 for i in range(3)],-1)
def light(k,cam,d,S,size):
    e=np.load(f'hl-{k}.npy'); o=perim(d['L'],d['W'],55); p=project(cam,np.c_[o[:,0],np.full(len(o),d['H']-.8),o[:,1]],size); F=frontchain(p); W,Hh=size; acc=np.zeros((Hh,W,3),np.float32)
    for i in range(len(p)):
        a,b=p[i],p[(i+1)%len(p)]
        if not(F[i] and F[(i+1)%len(p)]): continue
        for t in np.arange(0,1,1/max(1,abs(b[0]-a[0])*1.0)):
            x=a[0]+(b[0]-a[0])*t; y=a[1]+(b[1]-a[1])*t; xi=int(round(x)); v=e[i]*(1-t)+e[(i+1)%len(p)]*t
            if not 0<=xi<W: continue
            for yy in range(int(y)-3,int(y)+5): acc[yy,xi]=np.maximum(acc[yy,xi],v*np.exp(-((yy-y)/(1.15*S))**2))
    return acc
def comp(k):
    W,Hh=SIZE[k]; S=W/2880; ph=np.asarray(Image.open(SRC[k]).convert('RGB'),np.float32)/255; pl=np.asarray(Image.open(f'plate-{k}.png').convert('RGB').resize((W,Hh),Image.LANCZOS),np.float32)/255
    old=np.load(f'old-{k}.npy'); fr=np.load(f'fr-{k}.npy').astype(np.float32); hole=grow(old,int(9*S))
    for xl,xr,ft in P[k][1]['c']:     # old dark line / shadow just under the old foot goes too
        ya=int(ft-75*S); x0=int(xl-40*S); x1=int((xr if xr else xl+380*S)+40*S); w=old[ya:,x0:x1]
        for s in range(0,int(34*S),int(8*S)): hole[ya+s:,x0:x1]|=grow(w,int(9*S))[:w.shape[0]-s]
    ok=~grow(old,int(30*S)); ab=[np.polyfit(pl[ok][::97,i],ph[ok][::97,i],1) for i in range(3)]; pl=np.clip(np.stack([pl[...,i]*ab[i][0]+ab[i][1] for i in range(3)],-1),0,1)   # per channel: a full colour matrix amplified noise
    from align import register     # put the plate exactly on the photo around the table (paris was 10 px off)
    mm=P[k][1]; pad=int(160*S); bx=(slice(max(0,int(mm['T']-pad)),min(Hh,int(mm['c'][0][2]+pad))),slice(max(0,int(mm['L']-pad)),min(W,int(mm['R']+pad))))
    if k=='paris': w_,_,_=register(ph[bx],pl[bx],(~grow(old,int(14*S))&(fr<.02))[bx],S); pl=pl.copy(); pl[bx]=w_     # only paris: elsewhere the plate is within 1-2 px and warping pulled hidden chair parts into view
    near=~hole&(fr<.02); lg=np.clip(np.log(np.stack([blur(ph[...,i]*near,3*S)+.004 for i in range(3)],-1)/np.stack([blur(pl[...,i]*near,3*S)+.004 for i in range(3)],-1)),-2,.9)   # light and shadow as a gain, so plate texture darkens along
    D=membrane(lg,near); sm=np.stack([blur(D[...,i]+3,5*S)-3 for i in range(3)],-1); fill=np.clip(pl*np.exp(sm),0,1)
    a=blur(hole.astype(np.float32),2.5*S)[...,None]; bg=ph*(1-a)+fill*a
    R=np.asarray(Image.open(f'x-{k}.png').convert('RGBA'),np.float32)/255; al=R[...,3:]; 
    # contact shadow at the exact foot
    d=DIM[P[k][0]]; cam=np.array(C[k]); t=np.linspace(0,2*np.pi,200); ft=np.zeros((Hh,W),bool)
    for c in d['cols']: ft|=poly((W,Hh),project(cam,np.c_[c+202*np.cos(t),np.zeros(200),202*np.sin(t)],(W,Hh)))
    ftf=ft.astype(np.float32); sh=.62*blur(np.roll(ftf,int(2*S),0),3*S)+.22*blur(np.roll(ftf,int(7*S),0),16*S); bg=bg*(1-np.clip(sh,0,.8)[...,None])
    R[...,:3]=np.clip(R[...,:3]+.9*light(k,cam,d,S,(W,Hh)),0,1); o=bg*(1-al)+R[...,:3]*al
    f=fr[...,None]; res=o*(1-f)+ph*f
    Image.fromarray((np.clip(res,0,1)*255+.5).astype(np.uint8)).save(f'g-{k}.png')
if __name__=='__main__':
    for k in (sys.argv[1:] or P): comp(k)
    ks=sys.argv[1:] or list(P)
    for k in ks:
        g=Image.open(f'g-{k}.png'); p=Image.open(SRC[k]).convert('RGB'); m=P[k][1]; pad=int(90*SIZE[k][0]/2880); b=(m['L']-pad,m['T']-pad,m['R']+pad,m['c'][0][2]+pad)
        u,v=p.crop(b),g.crop(b); s=Image.new('RGB',(u.width,u.height*2+10)); s.paste(u,(0,0)); s.paste(v,(0,u.height+10)); s.thumbnail((1500,1900)); s.save(f'ba-{k}.jpg',quality=90)
