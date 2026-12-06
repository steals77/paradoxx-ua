import sys, os
from PIL import Image, ImageDraw
keys=sys.argv[2:]; tiles=[]
for k in keys:
    for f in sorted(os.listdir(f"gal/{k}")):
        if f.endswith(".jpg"):
            try: im=Image.open(f"gal/{k}/{f}").convert("RGB")
            except Exception: continue
            im.thumbnail((240,180)); t=Image.new("RGB",(240,200),"white"); t.paste(im,(0,0))
            ImageDraw.Draw(t).text((3,183),f"{k}/{f[:2]}",fill="black"); tiles.append(t)
cols=6; rows=(len(tiles)+cols-1)//cols
S=Image.new("RGB",(cols*240,rows*200),"white")
for i,t in enumerate(tiles): S.paste(t,((i%cols)*240,(i//cols)*200))
S.save(sys.argv[1],quality=80); print(len(tiles))
