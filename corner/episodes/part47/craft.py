"""Appointments on Fifth Street."""
from ensemble import men, women

men.SEED.setdefault("R", 4705)
CAST = {"R": women}
HIDDEN = {
    "entries":"The list fills the frame as Gus reads the number.",
    "fifty":"A waist-level insert of Marv pocketing the bill.",
    "trayback":"Hands only. The receptionist finishes her goodbye off camera.",
    "national":"Marv's view across the street. The two men are behind the camera."
}
PRINCIPAL={"regular":"R"}
MATCH=[17,46,53,70,279,322,438,577,602,634,961,1151,1347,1471,1548,1574]

def inputs():
    import marv_pistol, street_life
    return marv_pistol.inputs()+street_life.inputs()

def check(play):
    """Both names have to read inside the phone frame, in that order."""
    import numpy as np
    from directions import require
    import blocking, look

    names={s['id']:s for s in play.shots}
    lines={e['id']:e for e in play.events}
    reveal=names['ourbank']['start']
    require(reveal==lines['truth']['end'] and reveal<450,'reveal','cut to the sign on the first frame after bank')
    require(lines['two']['start']-names['recoil']['start']>=24,'recoil','give the shock room before the question')
    require(names['last']['start']<lines['you']['end']<names['exit']['start'],'reaction','stay on Marv through you')
    def panel(f,x,z,w):
        v=look.view(*play.lenses[f],9/16)[0]
        pts=np.array([[x+dx,2.588+dy,z,1.] for dx in (-w/2,w/2) for dy in (-.311,.311)])@v.T
        return pts[:,:2]/pts[:,3:4],pts[:,3]
    def inside(p):
        return np.max(np.abs(p))<1
    for f,x,z,w in [(names['national']['start'],4.1,12.313,4.08),(reveal,.36,-.373,2.43)]:
        p,d=panel(f,x,z,w)
        require(inside(p) and d.min()>0 and np.ptp(p[:,0])>1.24,'bank names','show the whole name across most of the picture')
    for f in range(reveal):
        # Test the face of the sign in clip coordinates. The cornice is separate.
        if play.cut[f]['id']=='national':continue
        v=look.view(*play.lenses[f],9/16)[0]
        pts=np.array([[x,y,-.373,1.] for x in (-.81,1.53) for y in (2.394,2.787)])@v.T
        x,y,z,w=pts.T
        require(any(np.all(a<=0) for a in (w+x,w-x,w+y,w-y,w)),f,'keep every letter out of the setup')
    for f in range(46,74):
        at,r=blocking.prop('pistol',f)
        require(r[1,0]<=1.e-5,f,'muzzle must remain level or point down')
    require(r[1,0]<-.999,'holster','muzzle down')
    smile=play.curves['M'][:,play.columns.index('smile')]
    done=lines['you']['end']
    require(smile[done-12:done].min()>.9 and smile[done+11]<-.75,'punchline','let him hear the last word before dropping the smile')

def check_stems(events, stems):
    import numpy as np
    from directions import when,require
    first=when('shot.exit.start')
    hit=first+13
    song=stems['music']
    require(np.max(np.abs(song[:48000]))>.001 and np.max(np.abs(song[(hit+3)*1600:]))>.01,
            'radio','check both songs')
    require(not song[(hit-4)*1600:(hit+3)*1600].any(),'door','leave the slam between records')
    require(np.max(np.abs(stems['foley'][hit*1600:(hit+4)*1600]))>.08,
            'slam','land the impact on the frame the door shuts')

def crossings(f,people):
    """On the transfer, check the two props directly and test a narrow line from the muzzle."""
    import business, marv_pistol
    from model import Mesh
    if f>73:
        return
    barrel=business.draw(Mesh(),f,['pistol'])
    tray=business.draw(Mesh(),f,['tray'])
    yield 'slide',barrel,'tray',tray
    at,r=business.crew().prop('pistol',f)
    start=at+r@marv_pistol.MUZZLE
    ray=Mesh()
    ray.tube([start,start+4*r[:,0]],.003,'ffffff',sides=6)
    for k,(pose,person) in people.items():
        yield 'muzzle direction',ray,k,pose['wearer'] if k=='M' else person
