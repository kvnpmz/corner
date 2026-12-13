"""Movie frame evidence and illustrated final shooting board. Uses the locked edit."""
from pathlib import Path
from PIL import Image,ImageFont,ImageDraw,ImageOps
import json,subprocess as sp,io,textwrap
from functools import lru_cache
out=Path('out/part5')
root=out/'comparisons'
root.mkdir(exist_ok=True)
p=Path('part5/evidence')
shots=json.load(open('part5/shots.json'))['shots']
def font(size,bold=True):
 return ImageFont.truetype('/usr/share/fonts/TTF/DejaVuSans'+('-Bold' if bold else '')+'.ttf',size)
@lru_cache(None)
def grab(f,wp=False):
 mov='out/part5/workprint.mp4' if wp else 'out/part5.mp4'
 return Image.open(io.BytesIO(sp.check_output(['ffmpeg','-loglevel','error','-ss','%.7f'%(f/30),'-i',mov,'-frames:v','1','-vcodec','png','-f','image2pipe','-']))).convert('RGB')
bg='#101b22';ink='#f3efe6';accent='#ffc57f';mint='#85dbd0'
def base(w,h,title,note):
 im=Image.new('RGB',(w,h),bg)
 d=ImageDraw.Draw(im)
 d.text((19,15),title,font=font(27),fill=ink)
 d.text((20,51),note,font=font(16,False),fill=mint)
 return im,d
def crop(im,x,y,r):
 x*=im.width;y*=im.height;r*=im.width
 return im.crop((x-r,y-r,x+r,y+r)).resize((342,342),Image.Resampling.LANCZOS)
def plate(tag):return Image.open(p/'plates'/(tag+'.jpg'))
still=[11,67,98,140,166,228,278,328,402,448,505,564,640,737,843,911,948,1012,1026,1078,1144,1194,1215,1256,1330,1408,1457,1500,1556]
fs=[max(s['start'],min(f,s['end']-1)) for f,s in zip(still,shots)]
assert len(fs)==len(shots)
im,d=base(1470,2400,'THE CORNER    /    SOMETHING BORROWED','05    •    29 shots    /    30 fps    /    decoded picture selects')
for i,(s,f) in enumerate(zip(shots,fs)):
 x=16+i%6*241;y=90+i//6*457
 im.paste(grab(f).resize((234,416),Image.Resampling.LANCZOS),(x,y))
 d.text((x,y+421),f"{i+1:02}   {s['setup'].upper()}",font=font(15),fill=accent)
 d.text((x+222,y+421),f'{f:04}',font=font(15),fill=ink,anchor='ra')
im.save(out/'contact_sheet.jpg',quality=94)
im,d=base(1650,6*678+110,'THE CORNER    /    FINAL SHOOTING BOARD','05    •    Frames run from the first number up to, excluding, the second.  Camera positions and performance cues are in storyboard.json.')
for i,(s,f) in enumerate(zip(shots,fs)):
 x=18+i%5*325;y=89+i//5*678
 im.paste(grab(f).resize((288,512),Image.Resampling.LANCZOS),(x,y))
 d.text((x,y+522),f"{i+1:02}    {s['start']:04}–{s['end']:04}    {s['setup']}",font=font(17),fill=accent)
 line=' '.join(e['line'] for e in s['dialogue']) or 'Brake chirp.'
 d.text((x,y+550),'\n'.join(textwrap.wrap(line,31)),font=font(16),fill=ink)
 d.text((x,y+611),'\n'.join(textwrap.wrap(s['reaction'],35)),font=font(14,False),fill=mint)
im.save('part5/storyboard/storyboard-locked.jpg',quality=94)
if not (out/'workprint.mp4').exists():
 print('Selects saved. Historical plates require the saved workprint.')
 raise SystemExit()
def header(title,note,w,h,cols):
 im,d=base(w,h,title,note)
 for i,label in enumerate(['REFERENCE','PART 4','05   WORKPRINT','05   MASTER']):d.text((20+cols*i,87),label,font=font(17),fill=accent)
 return im,d
im,d=header('HAIRLINE    /    EXPRESSION    /    SKIN','Face crops scaled for comparison. First column uses the seated man, the diner glance and the reclined profile.',1440,1292,352)
for j,(tag,ref,rc,pc,f,wc,fc) in enumerate([
 ('marv',3,(.533,.254,.28),(.61,.472,.389),735,(.511,.404,.38),(.523,.395,.389)),
 ('destiny',5,(.661,.332,.248),(.519,.552,.48),324,(.50,.418,.50),(.50,.364,.50)),
 ('gus',6,(.318,.271,.247),(.485,.523,.355),1558,(.50,.455,.49),(.51,.448,.49))]):
 y=124+j*390
 for i,(src,reg) in enumerate(zip([Image.open(p/f'target{ref}.jpg'),plate(tag),grab(f,True),grab(f)],[rc,pc,wc,fc])):
  x=20+352*i
  im.paste(crop(src,*reg),(x,y))
  d.text((x,y+348),[f'PS2 refstyle {ref}',tag.title(),f'Frame {f}',f'Frame {f}'][i],font=font(16,False),fill=ink)
im.save(root/'cast.jpg',quality=95)
im,d=header('COVERAGE    /    WINDOW    /    STREET','Full compositions. The last row shows the cutaway added to the pause before the reveal.',1216,2282,297)
for j,(ref,tag,f,label) in enumerate([('talk','car',67,'Venezuela   /   8.38 s'),('food','destiny',402,'Spain   /   8.20 s'),('talk','prop',1026,'Venezuela   /   8.38 s'),('road','street',1215,'Venezuela   /   9.28 s')]):
 for i,src in enumerate([plate(ref),plate(tag),grab(f,True),grab(f)]):
  x=18+i*297;y=118+j*539
  im.paste(src.resize((281,500),Image.Resampling.LANCZOS),(x,y))
  d.text((x,y+506),[label,'Part 4',f'Frame {f}',f'Frame {f}'][i],font=font(15,False),fill=ink)
im.save(root/'coverage.jpg',quality=93)
im,d=base(1346,1680,'ACTING    /    MATCHED FRAMES','Workprint above, master below each time. The gaze, the diamond and the answer.')
for j,(name,fr) in enumerate([('Destiny',range(610,662,10)),('Marv',range(1017,1063,9)),('Gus',range(1283,1383,19))]):
 for i,f in enumerate(fr):
  a=18+i*220;y=87+j*529
  d.text((a,y),name+'    '+str(f),font=font(15),fill=accent)
  for k in [0,1]:
   tile=grab(f,not k).resize((211,375),Image.Resampling.LANCZOS)
   im.paste(tile.crop((0,24,211,266)),(a,y+24+k*246))
im.save(root/'motion.jpg',quality=94)
print('Saved contact, illustrated board and three comparison sheets.')
