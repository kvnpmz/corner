"""The rail faces +Z. In stage view right hands are on screen left."""
import numpy as np
from model import A,X,Y,Z,rx,ry,rz,norm
from motion import ease as e, pulse as bell, keys, mix
from directions import COLUMNS as CORE
from ensemble import furniture,hands as h,perform

COLUMNS=CORE+['beat','height','reach','joy','hold','finish','arc','unfold']
XPOS={'I':-.56,'G':0.,'M':.56}
RAIL=.826
DECK=.59
POLE=A([-.255,DECK,2.46])
TABLE=furniture.Surface(0,.574,6,.47,RAIL)
HITS={'I':[64,82],'G':[65,84],'M':[67,86,986,1002,1017,1032,1046,1060,1073,1087,1102,1636,1661,1686]}
DROP=764
STOW=1556
DOWN=876
def inputs():return ['library/vehicles/pink_coupe/v1/actors.glsl']
def window(f,a,b,c,d):return e(f,a,b)*(1-e(f,c,d))
def wave(f,fs,w=6):
    return max((1-e(abs(f-i),0,w) for i in fs),default=0.)
def base(k,f,events,speech):
    t=f/30
    breath=np.sin(t*2.83+ord(k))
    v=dict(beat=f,seat=1.,lcurl=.3,rcurl=.3,roll=1.2*breath,bx=2+breath,
           pitch=-10+1.7*breath,brow=.06*breath,gazeY=6+breath)
    if k=='D':
        arc=e(f,641,728)
        turn=180+360*arc+15*(1-e(f,590,646))*np.cos(t*1.74)
        spin=window(f,645,687,709,745)
        drop=window(f,747,DROP,934,964)
        bow=window(f,965,981,988,1008)
        root=POLE+ry(turn)@[-.355,.972-.411*drop+.074*spin+.023*breath*(1-drop),-.045]
        v.update(x=root[0],y=root[1],z=root[2],seat=0,hips=turn,by=turn+14*spin,bx=5*spin+43*bow,bz=-9*spin+8*drop,
                 yaw=turn+23*spin-12*drop+6*np.sin(t*2.1),pitch=5-16*spin+51*bow-9*drop,
                 gazeX=5*np.sin(t*1.8),gazeY=-7,brow=.32+.2*spin,smile=.83+.17*bow,
                 finish=drop,arc=spin,hold=1-e(f,950,967))
        return A([v.get(name,0) for name in COLUMNS])
    hit=wave(f,HITS[k],7 if f<1200 else 11)
    up=window(f,{'I':1,'G':21,'M':34}[k],{'I':28,'G':46,'M':53}[k],90,123)
    v.update(x=XPOS[k],y=.554,z=0,joy=hit,height=up)
    if k=='I':
        sip=window(f,DROP,808,834,DOWN)
        watch=window(f,-3,5,13,27)
        cue=window(f,376,396,415,447)
        v.update(yaw=11+10*watch-9*sip+6*cue,gazeX=8+22*watch,gazeY=5-20*cue,
                 pitch=-8+2*breath+13*cue-12*sip+5*bell(f,154,6),
                 brow=.71*watch-.21*bell(f,163,27),smile=.29*window(f,148,196,291,349),
                 bx=4+3*sip+breath,by=4+3*cue,hold=window(f,627,709,891,936))
    if k=='G':
        stare=1-e(f,16,35)
        stretch=window(f,434,478,510,553)
        lift=window(f,763,783,828,872)
        lean=window(f,965,1002,1112,1145)
        hope=window(f,1192,1255,1552,1580)
        follow=window(f,1220,1249,1555,1577)
        deadpan=window(f,1556,1577,1624,1655)
        v.update(yaw=-63*stare+61*lean+38*hope+32*window(f,1128,1150,1220,1254)+39*follow-6*lift+66*deadpan,
                 by=-19*stare+15*lean+10*hope+13*deadpan,bz=-10*lean-3*hope,bx=3+3*stretch+4*lift+breath,
                 gazeX=-26*(1-e(f,11,18))+26*lean+14*follow+19*window(f,1120,1130,1218,1240),
                 pitch=-10+10*stare+9*lean+2*breath+17*follow+5*bell(f,1557,16)+12*deadpan,
                 gazeY=6-7*stare-6*lean-17*follow-14*lift,brow=-.32*stretch+.66*hope-.5*e(f,1568,1595),
                 smile=.27*hope,reach=stretch)
    if k=='M':
        start=1-e(f,34,53)
        turn=window(f,1102,1133,1202,1248)
        look=window(f,1227,1265,1418,1441)
        wonder=window(f,676,749,1030,1123)
        aside=window(f,1539,1562,1606,1630)
        pride=e(f,1436,1460)*(1-aside)
        joy=window(f,949,993,1061,1124)
        play=window(f,571,584,601,626)
        low=window(f,740,773,947,975)
        # Hold the wince on “budget” regardless of the lead-in to “She's”.
        last=next(r['end'] for r in events if r['id']=='budget')
        regret=bell(f,last-14,10)
        v.update(yaw=-12-56*start-61*turn+11*look-11*play+4*np.sin(t*2.1)-55*aside,
                 by=-16*start-17*turn-6*look-13*window(f,1557,1575,1607,1630),bx=3+breath+7*look+5*low+3*hit,
                 bz=5*turn+3*aside+3*play-3*joy+1.8*hit,
                 pitch=-11+12*start+14*turn+43*look+16*low+8*regret+breath*1.8+4*hit-5*pride+14*aside-3*bell(f,1610,8),
                 gazeX=-20*(1-e(f,27,34))-25*turn-7*play-3+4*look,gazeY=6-7*start-7*turn-25*look-6*low,
                 roll=-6*play+4*turn-4*regret+3*pride+breath*1.7,
                 brow=.57*play+.77*wonder-.32*regret+.38*look+.69*pride+.19*aside-.41*bell(f,1572,8),
                 smile=.16*wonder+.69*joy+.21*turn-.18*regret+.94*pride,
                 height=up+window(f,650,721,1109,1145)+e(f,1607,1629),
                 reach=window(f,1207,1243,1557,1582),unfold=window(f,1275,1327,1507,1529))
    return A([v.get(name,0) for name in COLUMNS])

def camera(f,s):
    u=(f-s['start'])/max(1,s['duration']-1)
    if s['id']=='hinge':u=(f-1235)/338
    lean=window(f,1536,1580,1609,1642)
    v=e(f,746,774)
    if s['id']=='rail':
        a=mix([1.125,1.241,1.56,.091,1.156,.161,70],[-.122,1.231,1.24,-.482,1.174,.15,44],e(f,-6,26))
        return a[:3],a[3:6],a[6]
    if s['id']=='follow':
        a=mix([.783,1.253,1.596,.278,1.154,.176,49],[.013,1.18,1.982,.012,1.097,.174,70],e(f,28,80))
        return a[:3],a[3:6],a[6]
    # Longitudinal track, reverses over the rail, and the two sleights of hand.
    return {
     'cover':([-.17-.12*u,1.23,1.24],[-.458,1.195,.15],41-4*u),
     'house':([.283-.045*u,1.49+.05*u,-1.37],[.192,1.332,2.43],43),
     'ask':([.57+.04*u,1.265,1.43],[.112,1.192,.155],43),
     'answer':([-.17,1.265,1.15],[-.486,1.221-.11*u,.187],40),
     'stripe':([-.054-.1*u,1.266,.905],[-.288,.843,.458],48-4*u),
     'stop':([.19,1.21,1.47],[.314+.11*u,1.192,.145],54-12*u),
     'orbit':([-.38+.65*u,1.32-.05*v,-.565],[-.255+.535*np.cos(2*np.pi*e(f,641,728)),1.53-.092*v,2.46],54-6*u),
     'lift':([-.183-.06*u,1.384,1.583],[-.289+.028*window(f,779,812,833,864),1.048,.315],53+1.5*e(f,784,820)),
     'miss':([.339,1.08,1.34],[.55,1.162,.208],48-2*u),
     'bow':([.36,1.31,-.45],[.088,1.54,2.46],58),
     'tip':([.54,1.199,1.789],[.346,1.14,.174],57-3*u),
     'confide':([-.115+.103*u,1.295,1.55],[.299,1.15,.17],55),
     'hinge':([.443+.112*u,1.302-.085*u,1.35-.077*u],[.554+.022*e(f,1502,1523),1.119+.03*e(f,1398,1462),.249],45-4*bell(f,1396,97)+6*e(f,1500,1530)),
     'encore':([.335-.138*u-.195*lean,1.205+.036*lean,1.86-.105*lean],[.309,1.152+.03*lean,.175],56-1.2*u-3*lean)
    }[s['id']]

def glass(f):
    sip=window(f,DROP,808,834,DOWN)
    return keys(f,[(0,-.32,RAIL+.002,.452),(DROP,-.32,RAIL+.002,.452),
                   (781,-.372,.974,.441),(807,-.548,1.194,.333),(834,-.55,1.183,.351),
                   (859,-.403,.944,.423),(DOWN,-.32,RAIL,.452)]),rx(-24*sip)
def card(f):
    return keys(f,[(0,-.29,RAIL+.001,.451),(783,-.29,RAIL+.001,.451),
              (804,-.149,RAIL+.001,.409),(813,-.119,.878,.359),(826,.008,.981,.296),(846,.099,.99,.115)]),ry(-16+17*e(f,783,812))@rx(86*e(f,805,826))
def wallet(f):
    centre=keys(f,[(0,.666,.96,.203),(1242,.666,.96,.203),(1266,.572,.996,.344),
                (1303,.552,1.011,.405),(1340,.559,1.044,.412),(1392,.56,1.028,.422),
                (1455,.566,1.025,.403),(1502,.56,1.04,.402),(1529,.471,1.026,.414),
                (1541,.579,1.076,.316),(1550,.657,1.034,.245),
                (STOW,.666,.96,.203)])
    opened=window(f,1275,1327,1507,1529)
    return centre,ry(11-19*opened+32*window(f,1512,1531,1541,1554)+21*window(f,1243,1266,1277,1305))@rx(-14*opened)@rz(6*np.sin(f/21)),opened
def wallet_visible(f):
    return 1240<=f<STOW
def money(f):
    return window(f,1357,1388,1450,1489)
def sit(k,p):
    c=p['c'];f=int(c['beat']);x=XPOS[k]
    arms={}
    for s,side in [(-1,'R'),(1,'L')]:
        guide=[.58*s,-1,-.59]
        rest=h.spec([x+s*.184,.869,.312],guide,[-.29*s,-.14,.92],[0,-1,-.14],'rest')
        part=.139 if f<750 else .146
        beat=c['joy']
        gap=.017+part*(1-beat)
        drift=.011*np.sin(.127*f+ord(k))
        clap=h.touching(side,[x+s*gap,.996+.063*beat+drift+s*.018,.399+.018*np.sin(.12*f)+s*.015],guide,[-.055*s,.687-.19*s,.72+.19*s],[-s,0,0],'flat','palm')
        arm=h.blend(rest,(c['height'],clap,[0,.043,.015]))
        if k=='I' and s>0:
            # Leave the outside of the tumbler free until the pickup.
            rest=h.spec([x+.117,.867,.276],guide,[-.16,-.13,.98],[0,-1,-.14],'loose')
            arm=h.blend(rest,(c['height'],clap,[0,.043,.015]))
        if k=='I' and s>0 and c['hold']:
            g,r=glass(f)
            grasp=h.touching(side,g+r@[.049,.05,-.011],guide,r@[-.41,.06,1],r@[-1,0,-.3],'cup','palm')
            arm=h.blend(arm,(c['hold'],grasp))
        if k=='G' and s<0:
            cardpos,r=card(f)
            contact=h.touching(side,cardpos+[.035,.006,.01],guide,[-.58,-.27,1],[0,-1,0],'two','two')
            grip=h.touching(side,cardpos+r@[.026,.007,.002],guide,[.77,.36,-.61],[.78,-.4,.76],'pinch','pinch')
            tuck=h.touching(side,cardpos+r@[.031,.009,.004],[-.75,-.76,.57],[.66,.21,-.83],[-.5,-.2,-.85],'flat','two')
            take=h.blend(h.blend(contact,(e(f,796,818),grip)),(e(f,825,840),tuck))
            # Keep finger pads on the near face as the pass rolls upright.
            # Blend the wrist orientation, then constrain the pad on the moving stripe below.
            arm=h.blend(arm,(.77*c['reach']+window(f,747,783,845,883),take,[0,.061,.065]))
        if k=='M' and 1207<=f<=1627:
            w,r,op=wallet(f)
            if s<0:
                anchor=w+r@[-.04-.057*op,-.029+.022*money(f),.044]
                grasp=h.touching(side,anchor,[.14,-1,-.9],r@[.60,.46,.66],r@[.94,.33,-.08],'type','palm')
                arm=h.blend(arm,(c['reach'],grasp,[0,.034,.097]))
            else:
                support=h.touching(side,w+r@[.098,-.028,.044],guide,r@[-.6,.46,.66],r@[-.94,.33,-.08],'type','palm')
                # The free hand settles back on the rail while the other pockets the cash.
                target=keys(f,[(0,.709,.935,.339),(1530,.777,1.047,.425),(1545,.803,.953,.368)])
                openhand=h.touching(side,target,guide,[0,.83,.57],[-1,0,0],'flat','palm')
                support=h.blend(openhand,(window(f,1254,1304,1508,1530),support))
                arm=h.blend(arm,(window(f,1220,1261,1530,1554),support,[0,.02,.01]))
        arms[side]=arm
    h.repose(p,arms)
    if k=='G' and 783<=f<=846:
        pos,r=card(f)
        # Solve again after finger curl. A linear blend of two correct endpoints
        # would still let the fingertips skate past the pass halfway through.
        arm=arms['R']
        arm['wrist']+=pos+r@[.031,.009,.004]-h.grip(p,'R',(2,3))
        h.repose(p,dict(R=arm))
    furniture.hooks(p,TABLE,furniture.Surface(x,.018,.52,.436,.465))
    press=p['touch']
    def touch(side,q):
        press(side,q)
        s=1 if side=='L' else -1
        if c['height']>.95:
            plane=x+s*.137*(1-c['joy'])
            q[:,0]=plane+s*np.maximum(0,(q[:,0]-plane)*s)
        if k=='I' and side=='L' and c['hold']>.96:
            pos,r=glass(f)
            local=(q-pos)@r
            weights,faces=h.hand_data(side)
            thumb=(h.grip(p,side,(1,))-pos)@r
            local+=weights[:,None]*(A([-.005,.086,-.056])-thumb)
            section=local[:,[0,2]].copy()
            h.wrap(section,faces,.044)
            local[:,[0,2]]=section
            q[:]=pos+local@r.T
        if k=='G' and side=='R' and 775<=f<=850:
            pos,r=card(f)
            local=(q-pos)@r
            near=(abs(local[:,0])<.06)&(abs(local[:,2])<.042)
            local[near,1]=np.maximum(.001,local[near,1])
            q[:]=pos+local@r.T
        if k=='M' and side=='R' and 1292<=f<=1518:
            pos,r,op=wallet(f)
            weights,_=h.hand_data(side)
            pts=(q-pos)@r
            target=A([-.057+.018*money(f),.049+.024*money(f),.015])
            tip=h.grip(p,side,(1,))
            pts+=weights[:,None]**1.6*(target-(tip-pos)@r)*window(f,1292,1328,1497,1518)
            q[:]=pos+pts@r.T
    p['touch']=touch
    return p

def dance(p):
    c=p['c'];f=c['beat'];spin=c['arc'];drop=c['finish'];rot=ry(c['hips'])
    root=p['P']['root']
    ext=window(f,640,696,735,764)+.73*window(f,203,246,250,296)
    left=h.touching('L',POLE+Y*(1.8-.49*drop+.07*spin),rot@[1,-.1,-.25],rot@[0,.28,.91],rot@[1,0,0],'hold','pinch')
    rest=h.spec(root+rot@[.216,.157,.322],rot@[.92,-1,.54],rot@[-.94,.32,.16],rot@[0,0,-1],'flat')
    right=h.spec(root+rot@[-.577+.12*drop,.34+.51*ext-.24*drop+.083*np.sin(f*.074),.16+.15*drop],rot@[-1,-.5,0],rot@[-.85,.25+.6*ext,.17],-Y,'flat')
    feet={}
    for s,side in [(-1,'R'),(1,'L')]:
        q=POLE+rot@[-.355+s*(.148+.112*drop)+min(s,0)*.35*spin,.092+spin*(.41-.26*s),.028+.101*drop-.34*spin]
        feet[side]=(q,rot@ry(s*(14+27*drop))@rx(spin*44),rot@ry(s*26*drop))
    right=h.blend(right,(1-c['hold'],h.spec(root+rot@[-.563,.203,.174],rot@[-1,-1,0],rot@[-1,-.27,.2],-Y,'flat')))
    h.repose(p,dict(L=h.blend(rest,(c['hold'],left)),R=right),feet)
    def touch(side,q):
        if side=='L' and c['hold']>.99:
            section=q[:,[0,2]]-POLE[[0,2]]
            h.wrap(section,h.hand_data(side)[1],.024)
            q[:,[0,2]]=section+POLE[[0,2]]
    p['touch']=touch
    return p
def solve(k,row,f):
    p=h.body(dict(zip(COLUMNS,row)),f)
    if k=='I' and f>60:
        p['talk']*=.71
    if k=='M':
        p['arch']=.45*bell(f,569,23)+.38*bell(f,1185,20)+.57*bell(f,1449,30)+.41*bell(f,1596,20)
    # Eye darts lead turns, then acquire the moving mark.
    if k!='D':
        def fix(t,gain):
            if not gain:return
            direction=(A(t)-p['H'])@p['R']['head']
            dx,dy,dz=direction-[0,0,.086]
            p['gaze']=mix(p['gaze'],np.clip(np.degrees(np.arctan2(dx,dz)),-29,29),gain)
            p['look']=mix(p['look'],np.clip(np.degrees(np.arctan2(dy,np.hypot(dx,dz))),-23,23),gain)
        if k=='I':fix([.04,2.25,2.38],window(f,25,42,340,368))
        if k=='G':
            fix([-.55,1.305,.216],1-e(f,8,14))
            fix([.54,1.306,.215],window(f,980,1002,1201,1224))
            fix(wallet(f)[0],window(f,1231,1245,1560,1573))
            fix([.407,1.294,.156],window(f,1560,1574,1621,1643))
        if k=='M':
            fix([-.55,1.305,.216],1-e(f,21,30))
            fix([.018,1.304,.222],window(f,1121,1136,1201,1225))
            fix(wallet(f)[0],window(f,1240,1264,1419,1430))
            fix([.07,2.252,2.382],e(f,1438,1445))
            fix([.126,1.297,.16],window(f,1537,1558,1607,1626))
    return dance(p) if k=='D' else sit(k,p)
