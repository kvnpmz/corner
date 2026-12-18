"""Claire in garnet satin with a high twist, Nell in teal with a dark bob."""
import numpy as np
from model import A,ease,col,mix,ry,rx,norm
from characters import gus,men,suit,formal,figure
from characters.men import build,pose
from characters.bones import SIDES

def paint(key):
    import paint as series
    men.shared()
    painter=men.wear(key,formal.DUTY)
    men.LIBRARY[key+"paint"]=gus.portrait(painter)
    men.LIBRARY[key+"head"]=gus.headmap(np.random.default_rng(men.SEED[key]))
    men.LIBRARY[key+"locks"]=gus.locks(painter)*([.48,.26,.26] if key=="C" else [.18,.14,.22])
    men.PLAIN["eye"+key]=np.asarray(series.eyes("D")).copy()
    return dict(eye="eye"+key,bind=dict(portrait=key+"paint",cloth=key+"weave",skin="flesh",key=key+"key"))

def shape(p,x,y,z,brow):
    p[:,0]*=1-.235*ease((-y-.03)/.065)*ease((z+.035)/.085)
    p[:,2]-=.008*ease((z-.093)/.023)*np.exp(-((y+.037)/.019)**2)
    p[:,1]+=.009*ease((-y-.076)/.041)+.004*np.exp(-((y-.021)/.015)**2)
    p[:,1]+=.002*brow*np.exp(-((x+.03)/.025)**2)
def bob(p,x,y,z,brow):
    shape(p,x,y,z,brow)
    p[:,0]*=1+.08*ease((-y-.008)/.06)
    p[:,1]*=1-.018*ease((-y-.01)/.07)

def cast(key,materials):
    maps=dict(gus.DESIGN["maps"],head=key+"head",hair=key+"locks",coat=key+"front",legs=key+"weave")
    design=dict(gus.DESIGN,maps=maps,fit=shape if key=='C' else bob,face=11,hand="b26f54" if key=="C" else "844530")
    design["hair"]=dict(gus.HAIR,locks=gus.HAIR["locks"][5:],sweep=None,rings=[(87,50,102,0),(87,72,103,0),(76,97,94,-4),(55,120,73,-9),(32,131,41,-8),(0,136,0,-5)])
    return men.cut(key,materials,design,gus.CROWN,1.)

def dress(m,man,p):
    claire=man.key=="C"
    locks=man.key+'locks'
    silk='b52a44' if claire else '188987'
    hem='641431' if claire else '0d4f60'
    with m.at(p["H"],p["R"]["head"]):
        if claire:
            m.ball([0,.105,-.102],[.078,.073,.073],"c88473",locks,12,.8,3)
            m.tube([[-.06,.117,-.062],[0,.157,-.043],[.061,.12,-.068]],.007,"dba65e","metal",7,.6,8)
        for i in [-1,1]:
            for h in range(3):
                m.tube([[-.023,.103+h*.011,.055],[.024*i,.09+h*.012,.085],[.061*i,.072+h*.011,.078],[.082*i,.048+h*.01,.046],[.085*i,.041+h*.006,-.02],[.063*i,.054,-.09]],[.008,.012,.014,.01,.012,.001],"f9d4c7" if h==1 else "bb998a",locks,5,.46,3,cap=False)
            if not claire:
                m.ball([.056*i,-.04,-.067],[.062,.145,.082],"d9bac3",locks,10,.77,3)
            m.tube([[.029*i,.12,.064],[.063*i,.096,.073],[.079*i,.055,.064],[.078*i,.011,.061],[.073*i,-.041,.064],[.081*i,-.108,.042]],[.015,.02,.017,.012,.008,.001] if claire else [.03,.035,.03,.03,.031,.02],"dbb094",locks,7,.64,3)
            m.tube([[.032*i,.122,.05],[.069*i,.101,.063],[.089*i,.078,.034],[.086*i,.029,.028],[.079*i,-.044,.048]],[.018,.021,.017,.008,.001],"d79a87",locks,7,.51,3)
            m.tube([[.085*i,-.042,.02],[.087*i,-.082,.026]],.002,"f6b448","metal",5,.6,8)
            m.ball([.087*i,-.084,.025],[.007,.012,.007],"fff1bc","metal",6,.6,8)
    S,C,P=p['S'],p['C'],p['P']
    with m.at(S,C):
        lip=figure.neckband(0)*.001
        bell=A([1.45,.54,1.26])*lip+[0,-.009,-.008]
        m.rings(A([bell,lip]),silk,"cloth",.7,8)
        m.tube(np.vstack((lip,lip[:1])),.004,'e2b270','metal',5,.4,8,cap=False)
        m.ball([0,-.009,.169],[.009,.014,.007],'ffe7a4','metal',8,.52,8)
    a=np.arange(20)*np.pi/10
    def hoop(o,r,w,h):return o+np.stack([w*np.sin(a),a*0,h*np.cos(a)],1)@r.T
    hip=P['root']+p['R']['root']@[0,.02,.044]
    waist=mix(hip,S,.43)+C@[0,0,.015]
    band=hoop(waist,C,.148,.117)
    chest=[band,hoop(S+C@[0,-.19,.03],C,.152,.11),hoop(S+C@[0,-.096,.061],C,.178,.101),hoop(S+C@[0,.006,.042],C,.179,.108),hoop(S+C@[0,.045,.045],C,.168,.1),hoop(S+C@[0,.054,.048],C,.086,.069),hoop(S+C@[0,.035,.052],C,.05,.04)]
    m.rings(A(chest),silk,'cloth',.77,8,(1.65,1.32))
    m.rings(A([band-C[:,1]*.024,band+C[:,1]*.01])+(band-waist)*.06,hem,'rib',.7,8)
    R=p['R']['root']; knees=[];feet=[]
    for s,side in SIDES:
        sh,el,w,k,foot=[P[j+"."+side] for j in ("upperarm01","lowerarm01","wrist","lowerleg01","foot")]
        m.tube([sh-.044*s*C[:,0],sh,mix(sh,el,.34),el,mix(el,w,.45),w],[.062,.067,.055,.044,.042,.031],silk,'cloth',9,.76,8)
        m.tube([mix(el,w,.933),mix(el,w,.96)],.034,"e7aa56","metal",8,.5,8)
        knees.append(k);feet.append(foot)
        m.tube([k,mix(k,foot,.44),foot],[.062,.06,.034],'663842','cloth',8,.7,8)
        with m.at(foot,p["R"]["foot."+side]):
            m.ball([0,-.045,.055],[.053,.047,.121],"241529","elm",9,.56,8)
            m.ball([0,-.013,-.013],[.054,.048,.064],"301626","elm",8,.56,8)
    K=np.mean(knees,0);F=np.mean(feet,0)
    # Bias the satin across the lap and gather the fabric under the supporting arm.
    up=norm(hip-K);front=R[:,2];side=R[:,0]
    def cloth(o,u,r,h):
        z=norm(np.cross(side,u))
        pleat=1+.046*np.cos(8*a+.1*np.sin(p['t']*6))
        return o+(pleat*r*np.sin(a))[:,None]*side+(pleat*h*np.cos(a))[:,None]*z
    # The back shin pushes out the lower satin with each stride. Include both
    # stockings in the section before pleating. Keep the seated fold untouched.
    flare=0.
    if claire and p["frame"]>1618:
        flare=ease((p["frame"]-1618)/18)
    span=abs((feet[0]-feet[1]) @ front)*flare
    bottom=cloth(mix(K,F,.58),K-F,.26+.04*flare,.18+.285*span+.039*flare)
    skirt=[bottom,cloth(mix(K,F,.45),K-F,.25+.04*flare,.18+.285*span+.048*flare),cloth(K,up+norm(K-F),.23+.038*flare,.158+.226*span+.04*flare),cloth(mix(hip,K,.62),up,.22+.022*flare,.131+.047*flare),cloth(mix(hip,K,.27),up,.214,.144),hoop(hip,R,.207,.156),hoop(mix(hip,waist,.55),C,.179,.133),band]
    m.rings(A(skirt),silk,'cloth',.58,8,(3,3))
    m.rings(A([bottom,bottom+norm(K-F)*.016]),hem,'rib',.5,8)
