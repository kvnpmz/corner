"""Tests for the two orders and for what is in Marv's eyeline."""
from characters import visitors, officers

CAST={'A':officers,'B':officers,'W':visitors}
PRINCIPAL={'ready':'G','dismiss':'G','return':'G'}

# The only woman in the story has green eyes. Test both green irises in review().
# Keep the series' bilateral red test unmodified on every Marv and Gus angle.
def check_eyes(key,opened):
    import numpy as np
    red,blue,contrast,left,right=np.median(opened,axis=0)
    assert len(opened)>=6, (key,len(opened))
    if key=='reveal':
        assert contrast>12, (key,contrast)
    else:
        assert red>2 and min(left,right)>15,(key,red,left,right)

def repair(key,name,raw):
    if name=='softRelease90':
        # Both one-word takes hit silence on a voiced cycle at 0.960 s.
        # Roll off the sustained vowel over the last 90 ms.
        import numpy as np
        assert key in ('well','oh') and len(raw)==55680
        y=raw.copy()
        u=np.clip((46104-np.arange(len(y)))/4320,0,1)
        y*=np.sin(u*np.pi/2)**1.45
        return y
    # Keep the performance of the three linked clauses. Give each its own
    # voice clock so its caption never advances into the previous silence.
    cuts={0:(259,443),1:(204,367),2:(310,538)}
    first,second=cuts[0] if len(raw)==297600 else cuts[1] if len(raw)==274560 else cuts[2]
    assert len(raw) in (297600,274560,351360)
    assert name==key+"Cut"
    return {'regret':raw[:first*480], 'sorry':raw[first*480:second*480], 'happy':raw[second*480:]}[key]

def check(play):
    import numpy as np
    import marv_pistol, staging, screening
    from directions import when
    from ensemble import hands

    # What the caller sees, what the audience can't see, and the axis of the weapon.
    shots={s["id"]:s for s in play.shots}
    a,b=shots["reveal"]["start"],shots["palms"]["start"]
    assert all('W' not in shot['visible'] for shot in play.shots if shot["end"]<=a)
    assert 0<=a-when('word.angel.ski')<=6
    assert b<=when('word.angel.both')<b+6
    assert play.events[-1]['text']=="Get away from the fucking windows."
    for f in range(a,b):
        p=play.pose('W',f)
        at,R=staging.sidearm(p)
        barrel=R[:,0]
        muzzle=at+R@marv_pistol.MUZZLE
        # The two-handed pose from Part 27. Both arms must actually reach.
        for side,goal in zip(('L','R'),p['grasp']):
            wrist=p['P']['wrist.'+side]
            assert np.linalg.norm(wrist-goal)<.001,(f,side,wrist,goal)
            x,y=screening.project(play.lenses[f],wrist)
            assert 20<x<700 and y<570,(f,x,y)
        assert barrel[1]>.97 and abs(p['H'][1]-at[1])<.08,(f,at,barrel)
        # The upward continuation of the barrel is clear of both heads.
        for k in ['M','W']:
            delta=play.pose(k,f)['H']-muzzle
            assert delta[1]<-.045 and delta@barrel<0,(f,k,delta,barrel)
            assert np.linalg.norm(delta)>.25,(f,k,delta)
        face=screening.project(play.lenses[f],p['H'])
        root=screening.project(play.lenses[f],muzzle-.195*barrel)
        tip=screening.project(play.lenses[f],muzzle)
        assert root[1]-tip[1]>175 and 55<tip[1]<face[1]<root[1],(f,root,tip,face)
        assert face[0]+200<root[0]<tip[0]<675,(f,root,tip,face)
    for f in range(b,shots['palms']['end']):
        p=play.pose('M',f)
        for side in ['L','R']:
            up,front=hands.hand_axes(p,side)
            assert up[1]>.91 and front[2]>.85
            for bone in ['wrist','finger2-3','finger5-3','finger3-2']:
                x,y=screening.project(play.lenses[f],hands.drawn(p,side,p['P'][bone+'.'+side]))
                assert 5<x<715 and y<845,(f,side,x,y)
    # One kitchen camera. First standing, then seated, then up again.
    for name in ['dismiss','return']:
        assert shots['ready']['camera']==shots[name]['camera']
    for k in 'AB':
        ys=[play.pose(k,shots[n]['end']-2)['P']['root'][1] for n in ('ready','dismiss','return')]
        assert ys[0]>.9 and ys[1]<.6 and ys[2]>.9,ys

def review(play,movie,reports):
    # Unlike the men, her irises should resolve green inside the two open sockets.
    import numpy as np
    import subprocess, screening
    from directions import when
    first=when('shot.reveal.start')
    last=when('shot.reveal.end')
    buf=subprocess.check_output(['ffmpeg','-v','error','-threads','2','-ss',str(first/30),
            '-i',str(movie),'-frames:v',str(last-first),'-pix_fmt','rgb24','-f','rawvideo','-'])
    frames=np.frombuffer(buf,'uint8').reshape(last-first,1280,720,3)
    areas=[]
    for f,img in enumerate(frames,first):
        p=play.pose('W',f)
        lens=play.lenses[f]
        spots=screening.sockets(lens,screening.landmarks('W',f,p))
        def green(box):
            x,y,r,b=box
            red,g,blue=img[y:b,x:r].astype(float).transpose(2,0,1)
            return int(((g>70)&(g>red+16)&(g>blue+6)).sum())
        areas.append([green(box) for box in spots])
    assert min(np.median(areas,axis=0))>10,areas

def crossings(f,people):
    """Check the handset under the fingertips, and the grip under the padded glove."""
    import mesh_checks, play, staging
    from model import Mesh
    for k,(_,m) in people.items():
        if k not in ('G','W'):
            continue
        pose=people[k][0]
        obj=Mesh()
        me=play.cast[k]
        left,right=mesh_checks.hands(m,me)
        head=m.batches[me.design['maps']['head']][0]
        if k=='G':
            staging.phone(obj,pose)
            yield 'phone',obj,'G fingers',right,.002
            yield 'phone',obj,'G ear',head,.005
            yield 'phone',obj,'G signalling hand',left
        else:
            staging.gun(obj,pose)
            yield 'sidearm',obj,'W glove',left,.008
            yield 'sidearm',obj,'W other hand',right
            yield 'sidearm',obj,'W face',head
            yield 'sidearm',obj,'W jacket',m.batches[me.design['maps']['coat']]
            yield 'sidearm',obj,'W ski mask',m.batches['rib']
            yield 'W glove',left,'W other hand',right
            yield 'W fingers',[left,right],'W face',head
