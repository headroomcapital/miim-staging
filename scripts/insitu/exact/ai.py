import sys,os,base64,io; sys.path.insert(0,'/Users/headroom/Desktop/claude/miim-v2/scripts/grade')
from fal_gen import call; from PIL import Image; Image.MAX_IMAGE_PIXELS=None
def uri(p,n=2880,q=94):
    im=Image.open(p).convert('RGB') if isinstance(p,str) else p; im=im.copy(); im.thumbnail((n,n),Image.LANCZOS); b=io.BytesIO(); im.save(b,'JPEG',quality=q,subsampling=0); return 'data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode()
AR={'paris':'16:9','library':'1:1'}
def edit(k,prompt,imgs,out,res='4K'): return call('fal-ai/nano-banana-pro/edit',{'prompt':prompt,'image_urls':imgs,'num_images':1,'output_format':'png','resolution':res,'aspect_ratio':AR.get(k,'4:3')},out)
