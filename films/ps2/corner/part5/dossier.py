"""Build a short visual reading copy from the saved comparison evidence."""
from PIL import Image,ImageDraw,ImageFont,ImageOps
from pathlib import Path
import json
root=Path('out/part5')
pdf=[]
W,H=1500,2100
def font(n,b=False):return ImageFont.truetype('/usr/share/fonts/TTF/DejaVuSans'+('-Bold' if b else '')+'.ttf',n)
def start(order,title):
 global d,img
 img=Image.new('RGB',(W,H),'#101b22');pdf.append(img)
 d=ImageDraw.Draw(img)
 d.text((62,58),'THE CORNER     /     05      +      SOMETHING BORROWED',font=font(24,True),fill='#87dbce')
 d.text((1438,58),order,font=font(24,True),anchor='ra',fill='#87dbce')
 d.line((62,112,1438,112),fill='#3e5961',width=2)
 d.text((58,135),title,font=font(55,True),fill='#fbf0df')
def text(y,head,copy,n=31):
 d.text((62,y),head,font=font(29,True),fill='#ffc57f')
 y+=50;f=font(n);buf=''
 for w in copy.split():
  if d.textlength(buf+' '+w,font=f)>1356:
   d.text((62,y),buf,font=f,fill='#f3efe6');buf='';y+=n+12
  buf=(buf+' '+w).strip()
 d.text((62,y),buf,font=f,fill='#f3efe6')
 assert y+n<2080,(y,head)
 return y+n+53
def put(p,y,h):
 tile=ImageOps.contain(Image.open(root/p),(1390,h),method=Image.Resampling.LANCZOS)
 img.paste(tile,((W-tile.width)//2,y))
start('01  /  05','A jacket, a favor and a six a.m. ride')
for i,k in enumerate([0,573,1612]):
 frame=Image.open(root/f'verification/full_{k}.jpg')
 img.paste(frame.resize((450,800),Image.Resampling.LANCZOS),(62+463*i,240))
y=text(1094,'THE EDIT','53.767 s   /   1,613 frames   /   29 shots   /   31 lines   /   720 × 1280 at 30 fps')
y=text(y,'WHY THE CUT WORKS','Destiny stops the departing coupe. Marv closes his eyes for the kiss he imagines is coming. She hands him her ex’s jacket instead. One jump cut later he is wearing it. What he finds inside changes who needs to go to the wedding.')
y=text(y,'WHAT GUIDED THE LOOK','The Venezuela table scenes put the hands in the foreground and give both listeners a face. Spain informed the jacket presentation. Brazil informed the warm light on skin. The other main targets were the black shirt and clean brow in refstyle 3, the diner glance in 5 and the seated posture in 6.')
text(y,'THE METHOD','The existing MakeHuman-derived cast and local raea voices anchor the episode. Custom 3D geometry, animation and a local OpenGL renderer let the faces, fabric, hands and props share one frame clock. No game model appears in the film.')
start('02  /  05','The cast, from baseline to final pixels')
put('comparisons/cast.jpg',237,1246)
y=text(1520,'EXPRESSION AND SILHOUETTE','The workprint cleared Marv’s forehead but exaggerated the eyes and teeth. Lower crowns, shaped lids, moving pupils and curved lips make the last column less startled. The red eyes remain intentional.')
text(y,'MESH CHECK','Blender confirmed 7,438 triangles for Marv, 7,616 for Gus and 8,168 for Destiny. The dinner jacket brings Marv to 8,454. The GLBs hold poses. The production code holds the live performance.')
start('03  /  05','Staging the conversation')
put('comparisons/coverage.jpg',223,1814)
start('04  /  05','Where the audience looks')
put('comparisons/motion.jpg',209,1558)
text(1814,'THREE BEATS','Destiny looks between the men. The ring travels across the frame without covering Marv’s eye. Gus has time to finish his turn and deliver the second half of the answer.')
start('05  /  05','The delivered file')
v=json.loads((root/'verification/checks.json').read_text())
for i,k in enumerate([544,1040,1200]):
 im=Image.open(root/f'verification/full_{k}.jpg');img.paste(im.resize((450,800),Image.Resampling.LANCZOS),(62+i*463,233))
y=text(1092,'SOUND','The 31 takes play at their recorded speed. Dialogue gaps span 0.28 to 1.21 seconds. The mastered stereo AAC measures −14.8 LUFS and −1.6 dBTP. Checks at 1, 24 and 50 seconds found zero samples of offset against the PCM mix.')
y=text(y,'PICTURE','H.264 High, BT.709, 4:2:0, fast start. Both streams decoded in full. All frames passed timestamp and change checks. The cut pairs, motion samples, handoffs and extreme frames were reviewed by eye. The complete AAC was heard in mono excerpts.')
y=text(y,'WHAT STILL SHOWS','The hair moves in broad sections. The ring pinch stays angular at full size, and the waveform-driven mouth shapes repeat more often than in the diner reference. The street has less incidental activity than the profile clips. See the project report for the tests and remaining differences.')
d.text((62,y+7),'REBUILD    /    bash build_part5.sh',font=font(25,True),fill='#87dbce')
assert y+60<H
pdf[0].save(root/'production_report.pdf',save_all=True,append_images=pdf[1:],resolution=150,quality=94,title='The Corner 05 • Something Borrowed')
