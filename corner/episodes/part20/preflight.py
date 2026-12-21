"""Additional constraints, alongside the two shared probes."""
import numpy as np
import blocking as b
from business import pad,thumb
def inputs():return ["episodes/part20/audio/foley.wav"]
def constraints(play,c):
    from scipy.io import wavfile
    for s,k in [(1,'L'),(-1,'R')]:
        def press(f,s=s,k=k):
            x,R=b.screen(f)
            return pad(play.pose('M',f),k),x+R@thumb(f,s)
        c.contact('typing'+k,(929,1016),press,tolerance=.001,every=True)
    c.contact('sill',(109,163),lambda f:(play.pose('G',f)['P']['lowerarm01.R']-[0,.054,0],b.coupe(f)[0]+[-.822,1.015,-.169]),tolerance=.003)
    c.ownership('Marv',[(0,805,'both'),(805,854,'stowed'),(854,1361,'both'),(1361,1382,'right'),(1382,1399,'flight'),(1399,1426,'gravel'),(1426,1715,'shards')],lambda f:b.owner(f)[0])
    c.ownership('Gus',[(0,1586,'pocket'),(1586,1715,'right')],lambda f:b.owner(f)[1])
    c.continuity('foot',lambda f:play.pose('M',f)['P']['foot.R'],cuts=[64,326,880,1360,1420,1450,1510],max_jump=.0001)
    c.clearance('ground',(1420,1432),lambda f:-b.ray(f)[0][0],minimum=1.,every=True)
    rate,y=wavfile.read(inputs()[0]);assert rate==c.rate
    c.foley('shot',b.FLASH,lambda:int(np.argmax(abs(y))//2),tolerance_samples=1600)
    def reading(f):
        from craft import landmarks
        face=landmarks('M',f,play.pose('M',f))
        return face['centre'],face['ray'],b.screen(f)[0]
    c.eyeline('phone',(54,325),reading,degrees=5)
