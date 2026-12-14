import sys; from grid import SRC; from PIL import Image
# usage: pairs.py out k:x0,y0,x1,y1 ...  -> left original, right new, 1:1
R=[]
for a in sys.argv[2:]:
    k,b=a.split(':'); b=tuple(map(int,b.split(','))); p=Image.open(SRC[k]).convert('RGB').crop(b); g=Image.open(f'g-{k}.png').crop(b); s=Image.new('RGB',(p.width*2+8,p.height+8)); s.paste(p,(0,0)); s.paste(g,(p.width+8,0)); R.append(s)
S=Image.new('RGB',(max(r.width for r in R),sum(r.height for r in R))); y=0
for r in R: S.paste(r,(0,y)); y+=r.height
S.save(sys.argv[1],quality=93)
