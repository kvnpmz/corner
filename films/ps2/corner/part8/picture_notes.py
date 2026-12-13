"""Run from the project root after inspect_edit, for the accompanying handout."""
from PIL import Image, ImageFont, ImageDraw
from pathlib import Path as P
import json
import subprocess as sp
import numpy as np
from scipy.io import wavfile
R=P('out/part8')
V=R/'verification'
C=json.loads((V/'checks.json').read_text())
pages=[]
ivory='#fff3d9'; sand='#e6ad68'; plum='#441f33'; teal='#173c3d'
serif='Serif-Bold'; bold='SansCondensed-Bold'; mono='SansMono'
def ink(x,y,s,size=34,c=ivory,f='Sans',w=1194):
    while True:
        font=ImageFont.truetype('/usr/share/fonts/TTF/DejaVu'+f+'.ttf',size)
        if font.getlength(s)<=w: break
        size-=1
    assert size>=17,(size,s)
    paint.text((x,y),s,font=font,fill=c,anchor='lt')
def head(bg,tag,title):
    global page,paint
    page=Image.new('RGB',(1350,1800),bg);pages.append(page)
    paint=ImageDraw.Draw(page)
    ink(72,69,'THE  CORNER    /    08     +     SUNBIRD DRIVE-IN',29,sand,bold)
    ink(1198,66,'%02d'%len(pages),30,sand,mono)
    paint.line((72,125,1278,125),fill=sand,width=2)
    ink(72,164,title,76,ivory,serif)
    ink(75,274,tag,30,ivory)
def foot(s):
    paint.line((72,1668,1278,1668),fill=sand,width=2)
    ink(72,1709,s,25,sand,mono)
def frame(n):
    if n==2: return Image.open(R/"detail"/"0002.png")
    return Image.open(R/'detail'/('%04d.png'%n))
def film(src,fs):
    stream=sp.check_output(['ffmpeg','-v','error','-i',src,'-vf','select='+ '+'.join('eq(n\\,%s)'%f for f in fs)+',scale=360:640','-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-'])
    return [Image.fromarray(a) for a in np.frombuffer(stream,'u1').reshape(len(fs),640,360,3)]
def tile(a,x,y,w):
    page.paste(a.resize((w,w*16//9),Image.Resampling.LANCZOS),(x,y))
head(teal,'Saturday afternoon   /   57.633 s   /   37 shots   /   27 dialogue cues','The Fourth Burger')
for j,(f,quote) in enumerate([(2,"“"+json.load(open("part8/performance.json"))[0]["text"]+"”"),(1220,'“I’m gonna frame it.”'),(1319,'“He hates the seeds.”')]):
    x=72+j*407; tile(frame(f),x,367,390)
    ink(x,1099,quote,33,ivory,serif,390)
    ink(x,1164,'FRAME  %04d'%f,25,sand,mono)
ink(72,1288,'Two gifts for people we never see',48,ivory,bold)
for i,s in enumerate(['Marv sees fifty years of marriage in a $17.80 receipt. Gus knows exactly',
                      'how his ex likes a cheeseburger. At the window, the conversation stops',
                      'while the gifts change hands. Watch Marv’s eyes',
                      'as he reads the order, then follow Gus’s hand to his plum lapel.']):
    ink(72,1386+54*i,s,33)
foot('PICTURE NOTES    /    H.264 HIGH    /    720 × 1280    /    30 FPS    /    STEREO')
head(plum,'One red sclera through the afternoon; a normal iris per character from Part 9','The shared sclera')
proof=Image.open(R/'comparisons/eyes.jpg')
page.paste(proof.resize((1206,962),Image.Resampling.LANCZOS),(72,356))
for i,line in enumerate(['The sclera at each pixel is the midpoint of the two reference colours.',
                       'The sample beside the iris averages RGB 216, 68, 65 before lighting.',
                       'The pupil, iris and reflection follow the gaze. The lids cover them on a blink.',
                       'This approved edition keeps one iris map; Part 9 separates the iris per character.']):
    ink(72,1394+i*56,line,31,ivory,'Sans',1202)
foot('PART 7 CONTROL     /     PART 8     •     MARV AND GUS     /     MATCHED POSE AND LIGHT')
head('#15262b','The last pause lasts 17 whole frames. Gus turns forward and has his answer.','The sound of the wait')
for j,(name,label,col) in enumerate([('dialogue','DIALOGUE',ivory),('atmos','STREET + ENGINE','#95c4b0'),('foley','SERVICE + PAPER','#eca37a'),('music','CAR RADIO','#beadd5')]):
    rate,a=wavfile.read('audio/part8/'+name+'.wav')
    n=len(a)
    p=np.max(abs(a),axis=1)
    peak=20*np.log10(p.max())
    rms=20*np.log10(np.sqrt(np.mean(a**2)))
    meter=np.maximum.reduceat(p,np.arange(1200)*n//1200)
    y=373+154*j
    ink(72,y,label,26,col,bold)
    ink(784,y,'peak  %5.1f     RMS  %5.1f dBFS'%(peak,rms),23,col,mono,495)
    for k,x in enumerate(meter):
        h=max(1,round(47*x/p.max()))
        paint.line((72+k,y+85-h,72+k,y+85+h),fill=col)
for k in range(0,51,10):
    ink(72+int(1200*rate*k/n),1000,'%ds'%k,21,sand,mono)
ink(72,1045,'Each stem is drawn relative to its own peak. The four stems sum exactly before limiting.',26)
tile(frame(1728),72,1135,264)
ink(382,1139,'“I’ll get her a cab.”',46,ivory,serif)
ink(382,1227,'GUS     /     1673 – 1714     /     FINAL FRAME 1728',26,sand,bold)
for j,s in enumerate(['AAC measured %.1f LUFS integrated, %.1f dBTP.'%(C['integrated_LUFS'],C['true_peak_dBTP']),'Three PCM comparisons found zero delay.', 'All 27 captions match the locked dialogue.', 'Review used offline transcription, waveforms', 'and decoding. Audible playback was unavailable.']):
    ink(382,1312+55*j,s,32,ivory,'Sans',882)
foot('AUDIO    /    48 kHz    /    24-BIT PCM MASTER    /    1,600 SAMPLES PER FRAME')
pages[0].save(R/'Picture-notes.pdf',save_all=True,append_images=pages[1:],quality=96,resolution=150,title='The Fourth Burger • Picture notes')
