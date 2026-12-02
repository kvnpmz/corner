import cv2,numpy as np,sys
img=cv2.imread(sys.argv[1]);h,w=img.shape[:2]
rgb=img[:,:,::-1].astype(np.int16); r,g,b=rgb[:,:,0],rgb[:,:,1],rgb[:,:,2]
mask=((b>150)&(g>140)&(b.astype(int)-r>50)).astype(np.uint8)
cols=int(sys.argv[2]); rows=int(sys.argv[3])
for j in range(rows):
    line=''
    for i in range(cols):
        blk=mask[int(j*h/rows):int((j+1)*h/rows),int(i*w/cols):int((i+1)*w/cols)]
        line+='#' if blk.mean()>0.12 else ('+' if blk.mean()>0.03 else '.')
    print(line)
