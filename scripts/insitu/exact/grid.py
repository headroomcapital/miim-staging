import os,sys
from PIL import Image, ImageDraw, ImageFont
O=os.path.expanduser('~/Desktop/MIIM/website-images-full-res/4-interiors/'); M=os.path.expanduser('~/Desktop/MIIM/insitu-v4/')
SRC={'farmhouse':O+'miim-i-cobalt-brass-insitu-farmhouse.jpg','cafe':O+'miim-ii-yellow-brass-insitu-cafe.jpg','canal':O+'miim-i-stone-aluminium-insitu-canal.jpg',
'birch-cool':O+'miim-ii-cobalt-aluminium-insitu-birch-cool.jpg','birch-mvs':O+'miim-i-yellow-brass-insitu-birch-mvs.jpg','walnut':O+'miim-i-yellow-aluminium-insitu-walnut-v3.jpg',
'kitchen':O+'miim-ii-plum-brass-insitu-kitchen-v2.jpg','paris':O+'miim-i-plum-brass-insitu-paris-v2.jpg','terracotta':M+'merged/terracotta-0.jpg','terrazzo':O+'miim-ii-plum-brass-insitu-terrazzo.jpg','library':M+'merged/library-0.jpg'}
def grid(key,box,out,scale=1.0,step=50):
    im=Image.open(SRC[key]).convert('RGB').crop(box); im=im.resize((int(im.width*scale),int(im.height*scale)),Image.LANCZOS)
    d=ImageDraw.Draw(im); f=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',15)
    for x in range((box[0]//step+1)*step,box[2],step):
        X=(x-box[0])*scale; big=x%(step*2)==0; d.line([(X,0),(X,im.height)],fill=(0,255,0) if big else (0,150,80),width=1)
        if big: d.text((X+2,2),str(x),fill=(255,0,0),font=f)
    for y in range((box[1]//step+1)*step,box[3],step):
        Y=(y-box[1])*scale; big=y%(step*2)==0; d.line([(0,Y),(im.width,Y)],fill=(0,255,0) if big else (0,150,80),width=1)
        if big: d.text((2,Y+2),str(y),fill=(255,0,0),font=f)
    im.save(out,quality=90)
if __name__=='__main__':
    B={'farmhouse':(450,1000,2250,1950),'cafe':(750,930,2150,1900),'canal':(500,1080,2400,1860),'birch-cool':(850,1030,2050,1900),'birch-mvs':(480,1120,2420,1870),
       'walnut':(620,1040,2500,1930),'kitchen':(700,960,2100,2000),'paris':(650,930,2250,1500),'terracotta':(500,1040,2420,1960),'terrazzo':(750,1030,2100,1850),'library':(950,2280,3500,3750)}
    for k,b in B.items(): grid(k,b,f'g-{k}.jpg',min(1,1900/(b[2]-b[0])) if k!='library' else 0.75)
