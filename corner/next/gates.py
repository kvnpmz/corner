"""Recompute the boards, camera, sample clocks, articulation and performance independently."""
import json
import numpy as np
from scipy.io import wavfile
from readings import sound,V,HERE,conform
from prepare import subtitles,tracks
from characters.perform import COLUMNS
import play
def check():
    play.data()
    e=conform()
    assert e==play.events and len(e)==19
    assert (HERE/'candidate.srt').read_text()==subtitles(e)
    assert e[0]['text']=='Four!' and e[0]['startSample']==0 and e[1]['startSample']>=96000
    assert e[-1]['text']=='Does this guy ever shut up?' and e[-1]['end']+44==play.N
    assert 1500<=play.N<=1800
    assert play.B==json.loads((HERE/'shots.json').read_text())
    assert [(s['start'],s['end']) for s in play.shots]==[(s['start'],b) for s,b in zip(play.shots,[s['start'] for s in play.shots[1:]]+[play.N])]
    art,actors=tracks(e,play.N)
    assert set(actors)==set('MG')
    assert json.loads((HERE/'articulation.json').read_text())==art
    assert json.loads((HERE/'animation.json').read_text())==dict(actors=actors,columns=COLUMNS)
    cams=json.loads((HERE/'cameras.json').read_text())['frames']
    assert len(cams)==len(play.lenses)==play.N
    for f,(pos,aim,lens) in enumerate(play.lenses):
        assert cams[f]==[play.cut[f]['id'],*pos,*aim,lens]
        assert np.isfinite(cams[f][1:]).all() and 15<lens<80
    stems=[]
    for name in ['dialogue','atmosphere','foley','music','premix','mix']:
        rate,w=wavfile.read(HERE/'audio'/f'{name}.wav')
        assert w.shape==(1600*play.N,2) and rate==48000 and np.isfinite(w).all()
        stems.append(w)
    voice,air,fx,score,pre,master=stems
    assert np.array_equal(sum(stems[:4]),pre)
    assert not any(v[:96000].any() for v in (air,fx,score))
    assert not master[e[0]['samples']+2048:96000].any()
    assert not score[1185*1600:].any()
    assert np.std(master)>0 and abs(master.astype(float)).max()<.89*2**31
    for row in e:
        assert row['endSample']==row['startSample']+row['samples'] and row['end']==(row['endSample']+1599)//1600
        assert np.std(voice[row['startSample']:row['endSample']])>.055
    print('PASS 19 takes, all',play.N,'frames, sample clocks, stems and silence')
if __name__=='__main__':check()
