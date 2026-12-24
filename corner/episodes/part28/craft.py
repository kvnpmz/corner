"""Dinner company."""
from characters import uncle

CAST = {"D": uncle}
PRINCIPAL = {"thanks":"F", "pair":"M", "all":"F", "hush":"C"}
HIDDEN = {"evidence":"A close look at the dish next to Nell's plate",
          "nearly":"Marv's dinner and his hand",
          "pan":"Leaving Marv's face on the way to the mantel",
          "gift":"Only the stitched stocking"}

# Follow the two smiles to Nell and the change of target to Marv.
SIGHTS = [
    ("C","F",[22,36,102],10),("F","C",[54,64,73],12),
    ("C","M",[126,139,155,178,197,844],10),
    ("D","F",[77,90,589,609],14),("D","M",[209,214,227,233,632],14),
    ("G","M",[881,913,936,1004],11),("M","C",[267,370,506,1391,1407],10),
    ("F","D",[686,695],12),("M","D",[630,656,1362,1367],12),("M","G",[1030,1146,1164],15),
    ("M",[.335,.78,-.305],[1067,1090,1108],13),
    ("M",[-.554,.836,-.178],[407,416],10)
]
MATCH = [23,48,113,214,338,427,951,1114,1365,1395,1511,1524,1545]

def check(play):
    import itertools
    import numpy as np
    import look
    from ensemble import hands
    from blocking import dish_z
    from directions import require
    require([e["id"] for e in play.events[-4:]]==["jesus","guy","badguy","stocking"] and all(e["speaker"]!="F" for e in play.events),
            "dialogue","keep Nell silent and Marv’s question between the comparison and the stocking")
    # The entire stocking, including the hook, sock and the full cuff.
    corners=np.array(list(itertools.product([1.384,1.734],[.64,1.283],[-1.732,-1.615],[1]))).T
    last=play.events[-1]["end"]
    for f in range(last):
        p=look.view(*play.lenses[f],9/16)[0]@corners
        p=p[:,p[-1]>0]
        if p.size:
            x,y,z=p[:3]/p[-1]
            require(x.min()>1 or x.max()<-1 or y.min()>1 or y.max()<-1,
                    f,"the stocking is visible too soon")
    # A finger pad on the edge of the dish during each push/pull.
    for k,hand,frames in [("C","L",range(0,27)),("F","R",range(37,58))]:
        for f in frames:
            v=hands.grip(play.pose(k,f),hand,[3])-[-.554,.793,dish_z(f)]
            require(abs(np.hypot(v[0],v[2])-.100)<.012 and abs(v[1])<.012, f, "lost the rim")
    for f in range(last+30,play.N):
        verts=np.array([[x,y,-1.637,1] for x in (1.403,1.637) for y in (1.036,1.166)]).T
        p=look.view(*play.lenses[f],9/16)[0]@verts
        ndc=p[:2]/p[3]
        require((abs(ndc)<.9).all() and np.ptp(ndc[0])>1.,f,"keep both words big and in frame")
