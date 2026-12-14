import sys; from grid import SRC; from PIL import Image
R=[]
for a in sys.argv[2:]:
    k,b=a.split(':'); b=tuple(map(int,b.split(','))); s=Image.new('RGB',(1520,int(500*(b[3]-b[1])/(b[2]-b[0]))+8))
    for i,f in enumerate((SRC[k],f'v5/g-{k}.png',f'g-{k}.png')): m=Image.open(f).convert('RGB').crop(b); s.paste(m.resize((500,s.height-8),Image.LANCZOS),(i*510,0))
    R.append(s)
S=Image.new('RGB',(1520,sum(r.height for r in R))); y=0
for r in R: S.paste(r,(0,y)); y+=r.height
S.save(sys.argv[1],quality=93)
