import sys
from PIL import Image
f=Image.open(sys.argv[1]).convert('RGBA')
sheet=Image.new('RGBA',(532+148,256),(255,255,255,255))
sheet.alpha_composite(f.resize((256,256),Image.NEAREST),(0,0))
bg=Image.new('RGBA',(256,256),(26,29,33,255)); bg.alpha_composite(f.resize((256,256),Image.NEAREST)); sheet.alpha_composite(bg,(276,0))
sheet.alpha_composite(f.resize((32,32),Image.LANCZOS),(560,20)); sheet.alpha_composite(f,(552,100))
sheet.save(sys.argv[2])
