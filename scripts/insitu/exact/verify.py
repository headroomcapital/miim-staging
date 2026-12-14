# Independent check: measure the table edges in the Blender layer (x-*.png alpha) and compare with the exact outline; then solve the dimensions back from those edges.
import sys; from free import *; from PIL import Image
import free as FR
Image.MAX_IMAGE_PIXELS=None
def sub(al,line,lo):     # subpixel 50% crossing from outside in
    v=al[line]; i=np.where(v>=.5)[0]; return i
def measure(k):
    W,H=SIZE[k]; a=np.asarray(Image.open(f'x-{k}.png'))[...,3].astype(float)/255; d=DIM[P[k][0]]; r=model(np.array(C[k]),d,SIZE[k])
    cols=a.max(0); rows=a.max(1); xs=np.where(cols>.5)[0]; ys=np.where(rows>.5)[0]
    m=dict(L=xs[0],R=xs[-1]+1,T=ys[0]); e=dict(L=r['L'],R=r['R'],T=r['T'])
    c=[]
    for xl,xr,ft in r['c']:     # each column measured halfway down, foot at its centre
        mid=int(ft-.25*(ft-r['B'])); row=a[mid]; cx=int((xl+xr)/2); i=cx
        while row[i-1]>.5: i-=1
        j=cx
        while row[j]>.5: j+=1
        col=a[:,cx]; f=np.where(col>.5)[0][-1]+1; c.append((i,j,f))
    return m,e,c,r,d
worst=0
for k in (sys.argv[1:] or P):
    m,e,c,r,d=measure(k); S=SIZE[k][0]/2880
    dv=[m[n]-e[n] for n in 'LRT']; dc=[(A-B) for q,w in zip(c,r['c']) for A,B in zip((q[0],q[1]),(w[0],w[1]))]; df=[q[2]-w[2] for q,w in zip(c,r['c'])]
    mx=max(map(abs,dv+dc+df))/S; worst=max(worst,mx)
    print(f"{k:11s} top L/R/T {np.round(dv,1)}  columns {np.round(dc,1)}  foot {np.round(df,1)}  max {mx:.2f}px")
print('worst',round(worst,2))
