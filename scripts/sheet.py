import sys
from PIL import Image
out,cols,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);ims=[Image.open(p).convert('RGB').resize((w,w*9//16)) for p in sys.argv[4:]]
r=(len(ims)+cols-1)//cols;o=Image.new('RGB',(cols*w,r*(w*9//16)))
for i,im in enumerate(ims):o.paste(im,((i%cols)*w,(i//cols)*(w*9//16)))
o.save(out,quality=90)
