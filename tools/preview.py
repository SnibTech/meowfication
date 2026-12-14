import sys
from PIL import Image, ImageDraw
D0=sys.argv[1]; names=sys.argv[2:]
W=Image.new('RGBA',(len(names)*280+20,620),(255,255,255,255))
d=ImageDraw.Draw(W)
for i,n in enumerate(names):
    im=Image.open(f'{D0}/{n}-1024.png').resize((256,256),Image.LANCZOS)
    W.alpha_composite(im,(20+i*280,20))
    D=Image.new('RGBA',(256,256),(26,29,33,255)); D.alpha_composite(Image.open(f'{D0}/{n}.png').resize((256,256),Image.LANCZOS)); W.alpha_composite(D,(20+i*280,300))
    s=Image.open(f'{D0}/{n}.png').resize((32,32),Image.LANCZOS); W.alpha_composite(s,(20+i*280,570))
    d.text((60+i*280,580),n,fill=(0,0,0,255))
W.save(f'{D0}/preview.png')
