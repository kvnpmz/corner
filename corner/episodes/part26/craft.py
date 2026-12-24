"""Camera coverage and continuity checks."""
from pink_coupe.cabin import FLOOR as FOOTWELL

HIDDEN={
    'twins':'The emphasis is on the cases beneath Marv’s face, with the back of Gus’s head entering.',
    'spin':'Hands and lock.',
    'miss':'Macro of the dial and catch.',
    'last':'Both latches, with his hands.',
    'contents':'Overhead insert of the open case.',
    'owner':'Nameplate on the end of the case.',
    'lift':'Bottle and the recess under it.',
    'seat':'Insert of the bottle going home.',
    'snap':'Lid and hands.',
    'drive':'Behind the coupe, hearing Gus inside.'
}
def floor(k,f,xyz):
    return FOOTWELL if f>=1155 else 0.

MATCH=[0,13,32,55,95,157,192,253,275,323,420,441,447,470,484,551,601,631,
       728,820,930,931,970,1025,1066,1115,1154,1155,1190,1222,1336,1397,1467]
