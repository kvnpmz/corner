import sys,subprocess,numpy as np,cv2
v=sys.argv[1]
PAL={'T':(200,167,106),'W':(232,226,210),'G':(119,128,138),'B':(46,111,168),'C':(127,216,255),'K':(30,28,26),'S':(140,120,90),'R':(192,57,43)}
def cls(b,g,r):
    # rgb
    best=None;bd=1e9
    for k,(R,G,B) in PAL.items():
        d=(r-R)**2+(g-G)**2+(b-B)**2
        if d<bd:bd=d;best=k
    return best
for t in [float(x) for x in sys.argv[2:]]:
    r=subprocess.run(['ffmpeg','-v','error','-ss','%.3f'%t,'-i',v,'-frames:v','1','-vf','scale=45:-2','-f','image2pipe','-vcodec','png','-'],capture_output=True)
    im=cv2.imdecode(np.frombuffer(r.stdout,np.uint8),cv2.IMREAD_COLOR).astype(int)
    h,w=im.shape[:2]
    print('=== t',t)
    for y in range(0,h,2):
        row=''
        for x in range(0,w,1):
            b,g,rr=im[y,x]
            row+=cls(b,g,rr)
        print(row)
