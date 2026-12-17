import readings
"""One word on a closed two-second sound field. Include AAC lookahead and the first attack."""
from sound import *
from PIL import Image,ImageDraw,ImageFont
from board import lines
import sys
movie=Path(sys.argv[1])
v=movie.parent/"checks" if movie.name=="workprint.mp4" else Path("out/part14/verification")
events=json.load(open('part14/performance.json'))
assert lines[0][:3]==('duck','M','DUCK!')
e=events[0]
assert (e['id'],e['speaker'],e['text'],e['startSample'])==(*lines[0][:3],0)
assert e['endSample']<96000 and min(k['startSample'] for k in events[1:])>=96000
srt=Path('out/part14/captions.srt').read_text().split('\n\n')
assert srt[0].endswith('DUCK!') and '00:00:00,000 -->' in srt[0] and srt[1].splitlines()[1][:12]>="00:00:02,000"
reveal=60
edge=1600*reveal
guard=edge+2*1600
assert e['endSample']<edge and events[1]["startSample"]>guard
buf={}
for k in ['music','atmos','foley','dialogue','premix','mix']:
    hz,x=wavfile.read('audio/part14/'+k+'.wav')
    buf[k]=x.astype(float)/(2147483648 if x.dtype==np.int32 else 1)
    if k in ['music','atmos','foley']:assert not np.any(x[:guard])
assert np.array_equal(buf['dialogue'][:96000],buf['premix'][:96000])
L=e['endSample']
assert not np.any(buf['mix'][L:96000])
assert np.corrcoef(speech(wav(e['path'])),buf['mix'][:L,0])[0,1]>.99
buf['aac']=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',movie,'-map','0:a','-f','f32le','-']),np.float32).reshape(-1,2)
def db(x):return float(20*np.log10(max(1.e-10,float(x))))
def level(x):
    start=np.arange(0,len(x),480)
    counts=np.diff(np.append(start,len(x)))
    energy=np.add.reduceat(np.mean(x.astype(float)**2,axis=1),start)
    rms=np.sqrt(energy/counts)
    active=rms>max(rms)*.1
    return db(np.sqrt(energy[active].sum()/counts[active].sum()))
def peak(x):return db(np.max(abs(sig.resample_poly(x,4,1,axis=0))))
d={}
for k in ['mix','aac']:
    x=buf[k]
    call=level(x[:L])
    normal=float(np.median([level(x[r['startSample']:r['endSample']]) for r in events[1:]]))
    d[k]=dict(active_dB=call,median_active_dB=normal,projection=call-normal,true_peak=peak(x[:96000]),boundary_peak=db(abs(x[93000:96000]).max()),onset_ms=float(np.argmax(abs(x[:,0])>.001)/48),silent_tail_peak=db(abs(x[L+2200:96000]).max()))
    print(k,d[k])
    assert 2<call-normal<5 and d[k]['true_peak']<=-1 and d[k]['silent_tail_peak']<-80 and d[k]['onset_ms']<40
d['stem_first_active_sample']={k:int(np.argmax(abs(x[:,0])>.000001)) for k,x in buf.items()}
d['picture']=[s['id'] for s in json.load(open('part14/shots.json'))['shots'] if s['start']<reveal]
assert d['picture']==['door','nextdoor','bird','sweep']
assert json.load(open('part14/shots.json'))['shots'][4]['start']>=reveal
d['boundary_frame']=reveal
d['silent_samples_after_word']=edge-L
d['guard_end']=guard
assert not np.any(buf['aac'][L+2304:edge])
d['movie']=digest(movie);d['event']=e
dump(v/'opening.json',d)
im=Image.new('RGB',(1400,850),'#152431')
draw=ImageDraw.Draw(im)
font=ImageFont.truetype('/usr/share/fonts/TTF/DejaVuSans.ttf',20)
for i,(k,start,end) in enumerate([(k,0,166400) for k in ('dialogue','music','foley','atmos','mix','aac')]+[('aac',92000,104000)]):
    y=93+i*114
    x=buf[k][start:end]
    draw.text((18,y-20),k if i<6 else 'AAC detail',font=font,fill='#ffab87')
    draw.line((157,y,1357,y),fill='#52606c')
    for j,c in enumerate(np.array_split(x,1200)):
        if c.max()!=c.min():
            draw.line((157+j,y-48*c.max()/abs(x).max(),157+j,y-48*c.min()/abs(x).max()),fill='#92e0d1')
    u=157+1200*(edge-start)/(end-start)
    draw.line((u,y-54,u,y+54),fill='#ff9672',width=2)
draw.text((18,10),'DUCK!     •     Each track normalized for display. Coral marks sample 96,000. Detail 92,000–103,999.',fill='white',font=font)
im.save(v/'opening.png')
art=json.load(open('part14/articulation.json'))
assert np.array_equal(np.array(art['M'][e['end']:reveal]),np.zeros((reveal-e['end'],4)))
assert not any(np.any(a[:reveal]) for w,a in art.items() if w!='M')
assert all(np.count_nonzero(buf[k][L:guard])==0 for k in ('dialogue','premix','mix'))
assert all(np.count_nonzero(buf[k][:guard])==0 for k in ('music','foley','atmos'))
assert digest(e['path'])==e['sha256']
assert np.corrcoef(speech(wav(e['path'])),buf['aac'][:L,0])[0,1]>.99
if movie.name!='workprint.mp4':import attack
