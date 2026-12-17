from pathlib import Path
import json,numpy as np
from scipy.spatial.transform import Rotation
from PIL import Image,ImageDraw
def read(n,key):return json.load(open(f'part{n}/{key}.json'))
def rot(v):return Rotation.from_euler('xyz',v,degrees=True).as_matrix()
def norm(v):return v/np.linalg.norm(v)
def distance(n):
 a=read(n,'animation')['actors'];cam=read(n,'cameras')['frames'];shots=read(n,'shots')['shots'];d={}
 for k in 'MGYQ':
    for shot in shots:
        if k not in shot['visible']:continue
        for f in range(shot['start'],shot['end']):
            c=cam[f];pos=np.array(c[1:4]);target=np.array(c[4:7])
            r=a[k][f]
            Q=rot(r[6:9])
            p=r[:3]+rot(r[3:6])@[0,.027,0]+Q@[0,.037,.047]
            direction=norm(target-pos);x=norm(np.cross(direction,[0,1,0]));y=np.cross(x,direction)
            scale=640/np.tan(np.deg2rad(c[-1]/2))/((p-pos)@direction)
            screen=np.array([360+scale*(p-pos)@x,640-scale*(p-pos)@y])
            if 0<screen[0]<720 and 0<screen[1]<1280 and scale>220 and scale<2500:
                d[k,f]=[Q.T@norm(pos-p),screen,scale]
 return d
if __name__=='__main__':
 a=distance(12);b=distance(13)
 pair=[]
 for k,f in [('G',1255),('M',611),('Y',552),('Q',1712)]:
    v,x,s=b[k,f]
    pool={n:np.linalg.norm(u-v)+.036*max(0,np.log(s/z)) for (w,n),(u,y,z) in a.items() if k==w and u[2]>.5 and (w!='G' or n>1020) and (w!='Q' or n<1003)}
    n=min(pool,key=pool.get)
    print(k,f,n,v.round(2),a[k,n][0].round(2))
    pair.append([k,n,f])
 out=Path('out/part13/comparisons')
 proof=Image.new('RGB',(700,4*432),'#230f1b')
 for i,(k,n,f) in enumerate(pair):
    for j,(e,track,t) in enumerate([(12,a,n),(13,b,f)]):
        u,y,z=track[k,t]
        src=Image.open(f'out/part{e}/detail/{t:04}.png')
        pic=src.crop((*np.rint(y-[.165*z,.164*z]),*np.rint(y+[.165*z,.243*z]))).resize((350,432))
        ImageDraw.Draw(pic).text((6,6),str(e)+' / '+str(t),stroke_width=2,stroke_fill='black',fill='white')
        proof.paste(pic,(350*j,432*i))
 proof.save(out/'continuity.png')
