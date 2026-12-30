"""Decoded reference measurements are diagnostics. Never update a style by comparison."""
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

from .contracts import workspace, BRIDGE, read, sha, local, insist
from .util import sha256_file

SHOTS=(('call',112,216,'Dialogue between both leads during the camera push.'),
       ('across',410,491,'Contact and movement across the frame.'),
       ('ride',1351,1430,'Windscreen reflections, painted light and both faces.'))
FILTER='+'.join(f'between(n\\,{a}\\,{b-1})' for _,a,b,_ in SHOTS)
COUNT=sum(b-a for _,a,b,_ in SHOTS)


def metadata(movie):
    streams=json.loads(subprocess.check_output(['ffprobe','-v','error','-of','json','-show_streams',
                                                str(movie)]))['streams']
    v,a=streams
    insist((v['width'],v['height'],v['r_frame_rate'],v['codec_name'],v['profile'],v['pix_fmt'],
            v['color_space'],v['color_transfer'],v['color_primaries'],v['nb_frames'],
            a['codec_name'],a['profile'],a['channels'],a['sample_rate'])==
           (720,1280,'30/1','h264','High','yuv420p','bt709','bt709','bt709','1672','aac','LC',2,'48000'),
           'mismatched reference geometry, transfer, timebase or codec')
    return dict(frames=int(v['nb_frames']),rate=30,width=720,height=1280,pcm_rate=48000,
                codec='H.264 High yuv420p BT.709',audio='AAC-LC stereo')


def frames(movie):
    command=['ffmpeg','-loglevel','error','-xerror','-threads','2','-i',str(movie),'-an',
             '-vf','select='+FILTER,'-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-']
    with subprocess.Popen(command,stdout=subprocess.PIPE) as p:
        try:
            for _ in range(COUNT):
                data=p.stdout.read(720*1280*3)
                insist(len(data)==720*1280*3,'short reference decode')
                yield data
            insist(not p.stdout.read(1) and p.wait()==0,'unexpected frame count')
        finally:
            p.stdout.close()


def audio(movie):
    data=subprocess.check_output(['ffmpeg','-loglevel','error','-xerror','-i',str(movie),'-vn',
                                  '-acodec','pcm_s16le','-f','s16le','-'])
    insist(len(data)>=1672*1600*4,'missing audio samples')
    return data


def seed(project):
    movie=local(project,'films/part18.mp4')
    insist(sha256_file(movie)==BRIDGE,'changed master')
    archive=local(workspace(project),'archive/corner/part18')
    board=json.loads(read(archive/'shots.json'))
    record=json.loads(read(project/'films/part18.checks.json'))
    insist(record['approval']['approved_sha256']==record['verified']['master_sha256']==BRIDGE,'approval drift')
    pcm=audio(movie)
    rows=[]
    stream=frames(movie)
    for name,a,b,choice in SHOTS:
        insist(any(s['id']==name and s['start']==a and s['end']==b for s in board['shots']),'shot drift')
        rows.append(dict(id=name,start=a,end=b,reason=choice,pcm_sha256=sha(pcm[a*6400:b*6400]),
                         rgb_sha256=[sha(next(stream)) for f in range(a,b)]))
    insist(next(stream,None) is None,'extra frames')
    return dict(schema=1,style='style-1',master=BRIDGE,movie='films/part18.mp4',
                intervals='start inclusive and end exclusive',source=record['approval']['commit'],
                inputs='../archive/corner/part18/direction.json',saved='../archive/corner/part18/checks/direction-inputs',
                adapter='tools/corner/lockin/lab.py',shots=rows,seconds=COUNT/30,format=metadata(movie),
                measurements={k:record['checks'][k] for k in ('integrated_LUFS','true_peak_dBTP','sync_windows')})


def compare(project,first,second,folder):
    import numpy as np
    from PIL import Image, ImageDraw
    reference=json.loads(read(project/'reference/manifest.json'))
    insist(seed(project)==reference,'reference drift')
    movies=[project/reference['movie'],first,second]
    for p in movies:
        insist(p.resolve()==p and p.is_file() and metadata(p)==reference['format'],'format mismatch')
    sources=[audio(p) for p in movies]
    streams=[frames(p) for p in movies]
    shots=[]
    sheet=Image.new('RGB',(3*270,len(SHOTS)*510),'#161616')
    draw=ImageDraw.Draw(sheet)
    for i,(name,a,b,_) in enumerate(SHOTS):
        worst=(-1,None,None)
        metrics=[]
        for f in range(a,b):
            pixels=[np.frombuffer(next(it),np.uint8).reshape(1280,720,3) for it in streams]
            def delta(a,b):
                return float(np.abs(a.astype('int16')-b).mean())
            row=[delta(pixels[j],pixels[k]) for j,k in ((0,1),(0,2),(1,2))]
            metrics.append(row)
            if max(row)>worst[0]:
                worst=(max(row),f,pixels)
        for j,(title,rgb) in enumerate(zip(('Approved','Render one','Repeat'),worst[2])):
            sheet.paste(Image.fromarray(rgb).resize((270,480)),(270*j,i*510+28))
            draw.text((270*j+6,i*510+6),f'{title}  {name}  f{worst[1]}')
        samples=[np.frombuffer(buf[a*6400:b*6400],'<i2').astype('int32') for buf in sources]
        peaks=[int(np.abs(samples[j]-samples[k]).max()) for j,k in ((0,1),(0,2),(1,2))]
        peak=np.max(metrics,axis=0)
        noise=float(peak[2])
        test_shift=8
        perturbed=np.where(worst[2][0]<128,worst[2][0].astype('int16')+test_shift,
                         worst[2][0].astype('int16')-test_shift)
        measured=delta(worst[2][0],perturbed)
        insist(measured==test_shift and measured>noise,'perturbation obscured by noise')
        shots.append(dict(id=name,worst_frame=worst[1],peak_frame_mean_absolute_rgb=peak.tolist(),
                          average_absolute_rgb=np.mean(metrics,axis=0).tolist(),peak_absolute_pcm=peaks,
                          repeat_noise=noise,known_perturbation=measured,
                          review=bool(max(peak[:2])>noise or max(peaks[:2])>peaks[2])))
    for s in streams:
        insist(next(s,None) is None,'extra frames')
    sheet.save(folder/'comparison.png')
    data=dict(schema=1,master=BRIDGE,first=sha256_file(first),repeat=sha256_file(second),shots=shots,
              order=['approved vs first','approved vs repeat','first vs repeat'],
              interpretation='Flag any change larger than the measured repeat on the same hardware. '
              'Zero repeat variation cannot explain a nonzero change. Inspect codec, GPU and source separately. '
              'These measurements confer no approval.')
    with (folder/'metrics.json').open('x') as out:
        json.dump(data,out,sort_keys=True,indent=2)
    return data
