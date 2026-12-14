# Register the table-free plate to the photo: dense, smooth displacement from masked Lucas-Kanade around the hole, carried into the hole.
from comp import *
def samp(a,y,x):      # Catmull-Rom sampling
    H,W=a.shape[:2]; y0=np.floor(y).astype(int); x0=np.floor(x).astype(int); fy=(y-y0).astype(np.float32); fx=(x-x0).astype(np.float32)
    w=lambda t:(-.5*t**3+t**2-.5*t, 1.5*t**3-2.5*t**2+1, -1.5*t**3+2*t**2+.5*t, .5*t**3-.5*t**2)
    wy,wx=w(fy),w(fx); o=0
    for i in range(4):
        yi=np.clip(y0+i-1,0,H-1)
        for j in range(4): o=o+(wy[i]*wx[j])[...,None]*a[yi,np.clip(x0+j-1,0,W-1)]
    return o
def register(ph,pl,near,S,it=8):
    # near: pixels where plate and photo must agree. returns warped plate and displacement
    H,W=near.shape; Y,X=np.mgrid[0:H,0:W].astype(np.float32); dy=np.zeros((H,W),np.float32); dx=dy.copy(); g=ph.mean(2); m=near.astype(np.float32); w=pl
    for n in range(it):
        sg=max(1.,(5-n)*1.0)*S; a=blur(g,sg); b=blur(w.mean(2),sg); 
        # remove slow lighting differences
        a=a-blur(a,14*S); b=b-blur(b,14*S); Iy,Ix=np.gradient(b); It=a-b; ok=m*(np.abs(It)<.2)
        D=0;N=0
        for r,wt in((28*S,1.),(90*S,.08)):
            q=lambda v: blur(v*ok+1,r)-1
            D=D+wt*np.stack([q(Iy*Iy),q(Ix*Ix),q(Ix*Iy),0*Ix]); N=N+wt*np.stack([q(Iy*It),q(Ix*It)])
        lam=2e-6; A,B,Cc=D[0]+lam,D[1]+lam,D[2]; det=A*B-Cc*Cc; uy=(B*N[0]-Cc*N[1])/det; ux=(A*N[1]-Cc*N[0])/det
        dy+=np.clip(uy,-3*S,3*S); dx+=np.clip(ux,-3*S,3*S); dy=blur(dy+50,8*S)-50; dx=blur(dx+50,8*S)-50
        w=np.clip(samp(pl,Y+dy,X+dx),0,1).astype(np.float32)
    return w,dy,dx
def hp(a,S): a=a.mean(2); return blur(a,1*S)-blur(a,14*S)
if __name__=='__main__':
    for k in (sys.argv[1:] or P):
        W,Hh=SIZE[k]; S=W/2880; m=P[k][1]; pad=int(160*S); b=(slice(max(0,m['T']-pad),min(Hh,m['c'][0][2]+pad)),slice(max(0,m['L']-pad),min(W,m['R']+pad)))
        ph=np.asarray(Image.open(SRC[k]).convert('RGB'),np.float32)[b]/255; pl=np.asarray(Image.open(f'plate-{k}.png').convert('RGB').resize((W,Hh),Image.LANCZOS),np.float32)[b]/255
        old=np.load(f'old-{k}.npy')[b]; fr=np.load(f'fr-{k}.npy').astype(np.float32)[b]; near=~grow(old,int(14*S))&(fr<.02); ring=near&grow(old,int(45*S))
        w,dy,dx=register(ph,pl,near,S); h=hp(ph,S); e0=np.abs(h-hp(pl,S))[ring].mean()*255; e1=np.abs(h-hp(w,S))[ring].mean()*255
        print(f"{k:11s} shift in ring: median {np.median(np.hypot(dy,dx)[ring]):.1f}px  p95 {np.percentile(np.hypot(dy,dx)[ring],95):.1f}px   detail mismatch {e0:.2f} -> {e1:.2f}",flush=True)
