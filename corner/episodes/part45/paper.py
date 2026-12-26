"""Printed props. The composite is in graphite with two green pencil accents."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONT = "engine/fonts/Inter-Bold.ttf"
INK = "#262022"
RED = "#a82d21"
BUFF = "#fff2d1"


def typeblock(im, label, rect, ink=INK):
    font = ImageFont.truetype(FONT, 120)
    tile = Image.new("L", (int(font.getlength(label)) + 12, 178))
    ImageDraw.Draw(tile).text((5, 0), label, font=font, fill=255)
    x, y, w, h = rect
    im.paste(ink, (x, y, x+w, y+h), tile.crop(tile.getbbox()).resize((w, h), Image.Resampling.LANCZOS))


def wanted():
    im = Image.new("RGB", (720, 990), BUFF)
    d = ImageDraw.Draw(im)
    d.rectangle((20, 20, 700, 970), outline=INK, width=6)
    d.rectangle((31, 31, 689, 959), outline=INK, width=2)
    typeblock(im, "WANTED", (54, 52, 612, 115))
    d.rectangle((54, 183, 666, 190), fill=INK)

    rng = np.random.default_rng(450)
    # Catmull-Rom curves with a couple of imperfect passes over the contour.
    def arc(nodes):
        q = np.array([nodes[0], *nodes, nodes[-1]], float)
        t = np.arange(0, 1, .08)[:, None]
        return np.vstack([.5*(2*b + (c-a)*t + (2*a-5*b+4*c-e)*t*t
                              + (3*b-a-3*c+e)*t**3) for a,b,c,e in zip(q,q[1:],q[2:],q[3:])])

    def pencil(nodes, width=4, shade=INK, fill=None):
        line = arc(nodes)
        if fill:
            d.polygon(list(map(tuple, line)), fill)
        for w in [width, max(1, width//3)]:
            pts = line + rng.normal(0, 2.1 if w == 1 else .66, line.shape)
            d.line(list(map(tuple, pts)), fill=shade, width=w)

    # A loose crop of waved hair. Keep the asymmetric forelock and the stray wisps.
    hair = [(139,656),(179,547),(161,439),(180,331),(239,254),(327,211),
            (437,219),(525,283),(560,374),(553,465),(574,612),(602,661),
            (461,625),(276,621),(193,659),(139,656)]
    pencil(hair,6,fill="#58483d")
    for i in range(105):
        a = rng.uniform(0,1)
        side = rng.choice([-1,1])
        x = 361+side*a*143
        z = 359+side*(112+76*a)
        pencil([(366,219),(x,237+54*a),(z,349),(z+rng.normal(3,13),493),
                (z+side*12,587),(z+side*rng.uniform(0,55),rng.uniform(621,676))],
               int(rng.integers(1,5)),rng.choice(["#342c27","#443730","#9c8163","#221d1d"]))
    pencil([(295,525),(287,590),(246,625),(166,653),(115,685),(612,685),
            (555,653),(468,617),(435,578),(430,529)],4,fill="#efdbb8")
    for i in range(27):
        d.line((293+i*5,553,280+i*5,586+min(i,27-i)*3),"#896d53",2)
    pencil([(232,377),(242,466),(270,520),(318,565),(358,580),(406,562),
            (454,519),(480,463),(488,358),(420,271),(321,280),(232,377)],6,fill="#fff3d6")
    for i in range(11):
        pencil([(244+i*2,385),(254+i*2,460),(286+i*2,520),(335+i*2,568)],2,"#c8ab85")
    for side in [-1,1]:
        def feature(nodes,*args,**kw):
            pencil([(360+side*x,y+(side*2)) for x,y in nodes],*args,**kw)
        feature([(23,374),(44,362),(86,356),(112,366),(83,365),(36,376)],5,fill=INK)
        feature([(31,406),(49,393),(77,388),(99,399),(86,412),(54,414),(31,406)],3,fill="#fffbee")
        x,y = 360+side*64,402+side*2
        d.ellipse((x-17,y-15,x+16,y+13),"#428254",INK,3)
        d.ellipse((x-7,y-10,x+7,y+8),INK)
        d.ellipse((x-6,y-9,x,y-3),"#fffdf6")
        feature([(29,405),(47,393),(78,388),(99,398),(109,391)],6)
        feature([(44,422),(71,425),(89,420)],2,"#897866")
        feature([(55,462),(73,470),(85,489)],2,"#a08067")
        for i in range(9):
            feature([(82+i*4,453),(95+i*3,439)],2,"#bd9268")
        feature([(26,469),(13,465),(3,469)],3)
        d.ellipse((360+side*135-8,466,360+side*135+8,483),BUFF,INK,3)
    pencil([(357,405),(348,436),(336,459),(344,466)],3,"#886b58")
    # Open smile, two distinct incisors.
    pencil([(288,486),(331,488),(367,490),(431,482),(395,521),
            (363,530),(330,524),(288,486)],4,fill="#482e29")
    pencil([(299,489),(339,485),(361,488),(382,484),(422,485)],5,"#904635")
    d.polygon([(302,491),(352,492),(352,513),(330,509)],"#fffffa")
    d.polygon([(367,492),(418,488),(393,508),(367,513)],"#fffffa")
    pencil([(318,525),(348,536),(382,534),(400,520)],5,"#9e5947")
    pencil([(197,420),(216,312),(303,246),(422,249),(513,314),(522,414),
            (463,365),(413,300),(352,327),(291,338),(238,394),(197,420)],4,fill="#493830")
    for i in range(34):
        pencil([(190+i*2,410-i*.4),(227+i,324+i*2),(334+i*2,240+i*2),(403+i,249+i)],
               2, rng.choice(["#211e1f","#ad8968","#332820"]))
    pencil([(405,252),(391,291),(336,329),(260,352),(217,431)],3)
    pencil([(405,264),(458,285),(495,364),(541,411)],5,"#bc906b")
    d.rectangle((54,682,666,690),fill=INK)
    d.rectangle((54,705,666,800),fill=RED)
    typeblock(im,"REWARD",(139,717,442,70),BUFF)
    typeblock(im,"STEAK DINNER",(73,817,574,58))
    typeblock(im,"FOR TWO",(198,888,324,52))
    return im


def bull():
    im = Image.new("RGB",(480,600),"#fff6db")
    d = ImageDraw.Draw(im)
    d.rectangle((10,10,470,590), outline="#564330", width=3)
    for i,r in enumerate([216,181,145,110,76,54]):
        d.ellipse((240-r,300-r,240+r,300+r),fill=("#212431",BUFF)[i%2] if i<5 else "#ef4a25")
    for x in (33,447):
        for y in (32,568):
            d.line((x-8,y,x+8,y), INK, 2)
            d.line((x,y-8,x,y+8), INK, 2)
    return im


def upload(scope):
    rng = np.random.default_rng(454)
    def send(key,im):
        grain = rng.normal(1,.05,(im.height,im.width,1))
        scope.map(key,np.asarray(im)/255*grain)
    poster=wanted()
    send("wanted",poster)
    # Afternoon sunlight just catches the printing through the stock.
    send("reverse",Image.blend(Image.new("RGB",poster.size,"#eddbbb"),poster,.077))
    send("rings",bull())
    for key,label,w,h,bg,ink in [
        ("lane","03",140,108,"#f3b643",INK),
        ("agency","AGENCY   /   OUTDOOR RANGE",660,83,"#1d393b",BUFF),
        ("line","FIRING LINE",396,64,"#f5c262",INK),
    ]:
        im = Image.new("RGB",(w,h),bg)
        ImageDraw.Draw(im).rectangle((4,4,w-5,h-5),outline=ink,width=2)
        typeblock(im,label,(19,16,w-38,h-32),ink)
        send(key,im)
