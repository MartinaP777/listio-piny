import sys
from PIL import Image, ImageDraw, ImageChops, ImageStat
def displej(src,dst):
    f=Image.open(src).convert('RGB'); s=1468/f.height
    r=f.resize((round(f.width*s),1468),Image.LANCZOS); o=(r.width-680)//2
    c=r.crop((o,0,o+680,1468)).convert('RGBA')
    m=Image.new('L',(680,1468),0); ImageDraw.Draw(m).rounded_rectangle((0,0,679,1467),85,fill=255)
    ImageDraw.Draw(c).rounded_rectangle((234,22,445,79),29,fill=(0,0,0,255))
    c.putalpha(m); c.save(dst); return c
if __name__=='__main__':
    for v in sys.argv[1:]: displej(f'Listio-v{v}-2027-foto.png',f'Listio-v{v}-2027-displej.png')
