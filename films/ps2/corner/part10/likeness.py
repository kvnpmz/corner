"""Private, local-only reference comparisons. Never part of the production texture set."""
import play as p,subprocess as sp
from PIL import Image,ImageDraw,ImageOps
from pathlib import Path
import io
p.setup(288,4);p.data()
root=Path("out/part10/comparisons")
sheet=Image.new("RGB",(4*576,3*550),"#13242e")
d=ImageDraw.Draw(sheet)
# Source frame, performed frame, target distance, collar offset, camera rise, yaw wrt body, source crop
cases=[('Approach',22,616,2.77,-.724,.11,-8,None),
('Pocket',74,687,1.79,-.373,.18,-9,None),
('Shrug',107,747,1.62,-.321,.14,-12,None),
('Grin',133,810,1.62,-.32,-.07,21,None),
('Three quarters',117,793,1.56,-.275,.12,27,None),
('Profile',224,729,2.75,-.72,.1,87,None),
('Hand to thigh',312,1501,1.62,-.325,.307,-4,None),
('Rise',337,1513,1.62,-.325,.27,-4,None),
('Brows',301,1505,.76,.006,.12,0,(.269,.176,.73,.60)),
('Locks',79,637,.71,.036,.03,4,(.259,.17,.74,.50)),
('Denim',49,723,1.13,-.801,.288,19,(.24,.43,.76,.86)),
('Flip-flops',26,736,.86,-1.47,.35,-11,(.29,.66,.72,.993))]
for i,(label,n,f,dist,y,h,angle,crop) in enumerate(cases):
    im=Image.open(io.BytesIO(sp.check_output(['ffmpeg','-loglevel','error','-ss',str(n/30),'-i','/workspace/ref/profiles/dl/dl-2.mp4','-frames:v','1','-c:v','png','-f','image2pipe','-'])))
    if crop:im=im.crop(tuple(int(q*m) for q,m in zip(crop,im.size*2)))
    r=p.curves["T"][f]
    aim=r[:3]+[0,y,0]
    camera=aim+p.rot(0,r[4]+angle)@[0,h,dist]
    still=p.render(f,(camera,aim,41),hide=set(p.cast)-{'T'})
    x=i%4*576;j=i//4*550
    sheet.paste(ImageOps.fit(im,(288,512)),(x,j))
    sheet.paste(still,(x+288,j))
    d.text((x+10,j+521),label+'    dl-2   '+str(n)+'   /   Skip   '+str(f),fill='#ffe3ac')
sheet.save(root/'skip-local.jpg',quality=97)
