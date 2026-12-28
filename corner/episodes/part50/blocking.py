"""The bottle leads the left hand. The muzzle and the flying cork share one axis."""
import numpy as np
from model import ry, rz
from directions import when
from motion import ease, keys
import marv_pistol

DECK = .958
LIP = .355

def inputs():
    return marv_pistol.inputs()


def pop(f):
    return f - when('moment.pop')


def prop(name, f):
    t = pop(f)
    if name == 'brut':
        opening = when('moment.lift')
        step = when('shot.bank.start')
        lift = ease(f, opening-8, step-1)
        if f < step:
            return np.array([.276-.017*lift, DECK+.258*lift, .532-.236*lift]), rz(-8*lift)
        if f >= when('shot.ode.start'):
            return np.array([.243,1.077+.006*np.sin(.104*f),.285]), rz(6)
        stretch = ease(t,-32,-11)
        kick = keys(t, [(0,0),(3,1),(10,0)])[0]
        return np.array([.426+.157*stretch, 1.080+.161*stretch-.031*kick,
                         -.307-.075*stretch]), rz(-15-7*stretch+4*kick) @ ry(64)
    if name == 'gun':
        return barrel(f)
    raise KeyError(name)


def bottle(f):
    bottom, spin = prop('brut',f)
    return bottom, spin, bottom + spin[:,1]*LIP


def barrel(f):
    t = pop(f)
    _, _, tip = bottle(when('moment.pop'))
    k = keys(t, [(0,0),(2,1),(5,.42),(11,0)])[0]
    lift = ease(t, -27, -8)
    R = ry(8) @ rz(22 + 16*k - 11*(1-lift))
    return tip - R @ [.376+.04*k, .1197+.29*(1-lift), 0], R


def flyer(f):
    t = max(0,pop(f)) / 30
    p, R, tip = bottle(min(f,when('moment.pop')))
    return tip + [2.03*t, 3.94*t-4.905*t*t, -.5*t], rz(865*t) @ R


def tx(f):
    return (ease(f,'moment.press-6','moment.press-2')
            - ease(f,'moment.release','moment.release+4')
            + ease(f,'moment.reply-6','moment.reply-2'))


def camera(f,shot):
    t = pop(f)
    if shot['id']=='uncork':
        follow = ease(t,-1,11)
        return np.array([.519+.51*follow,1.331+.61*follow,1.01]), np.array([.552+.94*follow,1.51+.844*follow,-.405]), 43
    raise KeyError(shot['id'])
