import sys, subprocess, numpy as np, cv2
def frame(path):
    return cv2.imread(path)
def cls(rgb):
    r,g,b=(float(x) for x in rgb)
    mx,mn=max(r,g,b),min(r,g,b)
    if mx<80: return 'D'
    if b>190 and b-r>150: return 'K'
    if r>120 and r-g>50 and r-b>70: return 'R'
    if b-r>55: return 'B'
    if b>150 and b-r>25 and g>r: return 'B'
    if mx-mn<32 and mx>172: return 'W'
    if mx-mn<32 and mx>78: return 'G'
    if r-b>15 and r>=g: return 'T'
    return 'd'
img=cv2.imread(sys.argv[1]); h,w=img.shape[:2]
cols=int(sys.argv[2]) if len(sys.argv)>2 else 60
rows=int(sys.argv[3]) if len(sys.argv)>3 else 44
for j in range(rows):
    line=''
    for i in range(cols):
        y0=int(j*h/rows); y1=int((j+1)*h/rows); x0=int(i*w/cols); x1=int((i+1)*w/cols)
        blk=img[y0:y1,x0:x1].reshape(-1,3)
        m=blk.mean(axis=0)[::-1]
        line+=cls(m)
    print(line)
