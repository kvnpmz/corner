import numpy as np
from model import A
def earpiece(m, p):
    """Marv's earpiece, in his right ear, and its coiled lead down into the collar."""
    with m.at(p["H"], p["R"]["head"]):
        m.ball([-0.082, -0.02, -0.003], [0.01, 0.021, 0.015], "1b1b2b", "metal", 8, spec=42)
        m.ball([-0.091, -0.019, -0.002], [0.004, 0.012, 0.008], "b8b3a5", "metal", 6, spec=44)
        m.ball([-0.094, -0.016, 0.002], [0.003, 0.003, 0.003], "6beeff", "flat", 6, spec=52)
        m.tube([[-0.082, -0.024, -0.006], [-0.086, -0.043, -0.021], [-0.077, -0.054, -0.057],
                [-0.049, -0.098, -0.084], [-0.045, -0.145, -0.097]], 0.0033, "302c35", "metal", 5, spec=42)


EAR = A([-0.0903, -0.015, 0.001])  # between the two finger pads on the receiver, head space


def belt(m, p, side):
    """A woven shoulder strap flat along the chest and back to the pillar. side +1 is the car's left."""
    from ensemble.suit import cast_on

    surface, _ = p["coat"]
    y = np.linspace(-0.345, 0.01, 17)
    xy = np.stack((side * (0.106 + 0.708 * y), y), axis=1)
    z = cast_on(xy, surface, p["chest_faces"])
    # When he leans, the lowest point can fall past the hem: carry the nearest part of the chest down.
    found = np.isfinite(z)
    assert found.sum() > len(z) // 2, z
    z = np.interp(np.arange(len(z)), np.flatnonzero(found), z[found])
    pts = np.column_stack((xy, z + 0.014)) @ p["C"].T + p["S"]
    import blocking
    origin,R=blocking.coupe(p["frame"])
    pts = np.vstack((origin+R@[.174*side,.42,-.07],pts,origin+R@[side*.522,.975,-.21],origin+R@[side*.54,.98,-.31],
                     origin+R@[side * 0.805, 1.067, -0.52]))
    p["strap"] = pts
    for a, b in zip(pts, pts[1:]):
        for ofs, w, tint in [(0, 0.026, "202335"), (-0.022, 0.0011, "595056"), (0.022, 0.0011, "524757")]:
            def v(q, dx):
                return q + A([side * (dx + ofs) * 0.83, -(dx + ofs) * 0.57, 0.0008 if ofs else 0])
            m.quad([v(a, -w), v(a, w), v(b, w), v(b, -w)], tint, "cloth", tile=(0.5, 2), spec=56)
    m.box(pts[0], [0.052, 0.07, 0.065], "5e3937", "metal", spec=57)
    m.box(pts[-1], [0.06, 0.08, 0.08], "272939", spec=42)


def chest_point(p, x, y, lift=0.0):
    """A point on the front of the jacket, from chest coordinates (x to his left, y up from the collar)."""
    from ensemble.suit import cast_on

    surface, _ = p["coat"]
    z = cast_on(A([[x, y]]), surface, p["chest_faces"])[0]
    if not np.isfinite(z):
        z = 0.12
    return A([x, y, z + lift]) @ p["C"].T + p["S"]


def breast_pocket(m, p, filled):
    """A welt over the bottom half of the phone, following the checked coat."""
    from ensemble.suit import cast_on

    if p['frame']>=880:
        # Keep a real shell over the lower part of the handset. The mouth relaxes after the draw.
        from motion import ease
        width=.059
        u=np.array([-1.,-.71,-.39,0.,.39,.71,1.])
        shell=[]
        for y,dz in ((-.263,0),(-.246,.005),(-.196,.005),(-.162,.006),(-.159,.009),(-.15,.009)):
            row=[]
            for t in u:
                a,b=.084+width*t,y+.002*t
                at=chest_point(p,a,b,.002)
                depth=((at-p['S'])@p['C'])[2]
                fill=(1-ease(p['frame'],1596,1604))*float(abs(t)<1 and y>-.26)
                row.append(at+p['C'][:,2]*(dz+fill*(.19-depth)))
            shell.append(row)
        for low,high,tint in zip(shell,shell[1:],('452021','562928','683b3a','341a1a','90564b')):
            for i in range(len(u)-1):
                m.quad([low[i],low[i+1],high[i+1],high[i]],tint,'cloth',tile=(.3,.3),spec=2)
        return
    x = np.linspace(.050, .118, 9)
    u = (x - .084) / .034
    y = -.133 + .005*u
    layers = ((-.034, .002), (-.016, .004), (-.014, .006), (-.002, .006), (0, .007))
    xy = np.vstack([np.column_stack((x, y+dy)) for dy,_ in layers])
    z = cast_on(xy, p["coat"][0], p["chest_faces"])
    z = z.reshape(len(layers), len(x))
    for depth in z:
        ok = np.isfinite(depth)
        assert ok.sum() >= 6
        depth[~ok] = np.interp(x[~ok], x[ok], depth[ok])
    z = z.ravel()
    # The welt bows over the case. The lower edge blends back into the suit.
    z += np.concatenate([dz + filled * .023 * (1-u*u) * min(1., (dy+.034)/.018) for dy,dz in layers])
    rows = (np.column_stack((xy,z)) @ p["C"].T + p["S"]).reshape(len(layers),len(x),3)
    for low,high,tint in zip(rows,rows[1:],("502f2e","321a1b","603b39","976865")):
        for i in range(len(x)-1):
            m.quad([low[i],low[i+1],high[i+1],high[i]],tint,"cloth",tile=(.2,.2),spec=2)


def sill(p):
    """Keep the elbow inside the cabin until the bottom of the sleeve clears the window rail."""
    import blocking as b
    origin,_=b.coupe(p['frame'])
    def press(v):
        x,y,z=(v-origin).T
        sleeve=(x<-.64)&(y>.64)
        inner=sleeve&(x>-.76)&(y<1.016)
        edge=sleeve&~inner&(x>-.857)&(y<1.048)
        v[inner,0]=origin[0]+np.maximum(x[inner],-.65)
        v[edge,1]=origin[1]+1.048
    p['press']=press


def rail(m,p):
    """Compress the seat of Gus's trousers against the top flange."""
    import blocking as b
    for v in m.batches['Gweave']:
        seat=(v[:,0]>b.RAIL[0]-.30)&(v[:,1]>.48)
        v[seat,1]=np.maximum(v[seat,1],.7205)


def lining(m,p,f):
    """Part the two fronts along the jacket opening. Keep both original UVs and woven edges."""
    from motion import ease
    amount=ease(f,1407,1412)-ease(f,1455,1460)
    if amount<=0:return
    pos,rot=p['S'],p['C']
    # The dark facing under the raised lapel covers the hollow interior of the coat.
    with m.at(pos,rot):
        m.quad([[-.065,-.353,.054],[.139,-.353,.054],[.139,-.042,.054],[-.065,-.042,.054]],
               '19263e','cloth',spec=2)
        m.quad([[-.058,-.187,.067],[.095,-.187,.067],[.095,-.052,.067],[-.058,-.052,.067]],
               'c0bac0','cloth',spec=4)
    v=m.batches['Mfront'][0]
    xyz=(v[:,:3]-pos)@rot
    tri=v.reshape(-1,3,12)
    edge=xyz[:,0].reshape(-1,3)
    front=(xyz[:,2]>.04)&(xyz[:,1]>-.437)&(xyz[:,1]<-.008)&(v[:,11]<17.38)
    part=front.reshape(-1,3).any(1)
    # The tailored coat already has vertices on the centre line. Snap these to the
    # cut and duplicate them once per facing, avoiding a second cut at the endpoint.
    edge[abs(edge)<.0001]=0
    crosses=part&(edge.min(1)<=0)&(edge.max(1)>=0)
    pieces=[]
    for face,x in zip(tri[crosses],edge[crosses]):
        for side in (-1,1):
            poly=[]
            for i in range(3):
                if x[i]*x[i-1]<0:
                    r=x[i]/(x[i]-x[i-1])
                    point=face[i]+r*(face[i-1]-face[i])
                    # Duplicate seam vertices for the lining and lapel.
                    point[:3]+=side*.00002*rot[:,0]
                    poly.append(point)
                if x[i]==0:
                    point=face[i].copy()
                    offset=(point[:3]-pos)@rot[:,0]
                    point[:3]+=(side*.00002-offset)*rot[:,0]
                    poly.append(point)
                elif x[i]*side>0:poly.append(face[i])
            for j in range(1,len(poly)-1):pieces.extend((poly[0],poly[j],poly[j+1]))
    batch=np.vstack([tri[part&~crosses].reshape(-1,12),pieces]).astype('f')
    x,y,z=((batch[:,:3]-pos)@rot).T
    weight=amount*np.clip((z-.049)/.054,0,1)*np.clip((.176-abs(x))/.125,0,1)
    weight*=np.clip(np.minimum((-.038-y)/.066,(y+.366)/.086),0,1)
    batch[:,:3]+=np.outer(weight*np.where(x>=0,.085,-.053),rot[:,2])
    batch[:,10]*=1.-weight*np.where(x<0,.56,.08)
    m.batches['Mfront'][0]=np.vstack([tri[~part].reshape(-1,12),batch])
