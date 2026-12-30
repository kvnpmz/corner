--- The clicker, the megaphone, the front page, the pen, the holster and the light in the radio.
local d = require("house.drawing")
local prop = {PAGE={.42,.545}, KNOB=vec(-.0475,.004,.002)}
local tau = 2*pi
local sides = {-1,1}

--- Cover an outline in short strokes of fur that hang down and away from the middle.
local function pelt(p,random,points,dark,light,long,center)
    p:polygon(points,dark)
    for i=1,#points do
        local a,b = points[i],points[i%#points+1]
        local span = math.sqrt((a[1]-b[1])^2+(a[2]-b[2])^2)
        for j=0,math.floor(span/4) do
            local u = j*4/math.max(1,span)
            local x,y = a[1]+(b[1]-a[1])*u,a[2]+(b[2]-a[2])*u
            local ox,oy = x-center[1],y-center[2]
            local n = math.sqrt(ox*ox+oy*oy)+1e-6
            local h = random:uniform(.35,1)*long
            p:line({x-ox/n*6,y-oy/n*6,x+ox/n*h*.62+random:uniform(-2,2),y+oy/n*h*.42+h*.62},random:uniform(0,1)<.75 and dark or light,random:integers(3,6))
        end
    end
end

local function strokes(p,random,box,n,c,long,lean)
    for i=1,n do
        local x,y = random:uniform(box[1],box[3]),random:uniform(box[2],box[4])
        local h = random:uniform(.5,1)*long
        p:line({x,y,x+lean*h+random:uniform(-2,2),y+h},c[i%#c+1],random:integers(2,5))
    end
end

--- Paint our own version of the picture everybody knows. He strides left and looks back at us.
local function picture(p,x0,y0,w,h)
    local random = rng(6120)
    local function X(u) return x0+u*w end
    local function Y(v) return y0+v*h end
    p:rectangle({x0,y0,x0+w,y0+h},"cfc6ae")
    for i=0,17 do
        local v = i/18
        local g = math.floor(214-22*v)
        p:rectangle({x0,Y(.40*v),x0+w,Y(.40*(v+1/18))},string.format("%02x%02x%02x",g,g-8,g-28))
    end
    for k,row in ipairs{{.42,.23,"a79f8b",17},{.47,.31,"857e6e",13},{.53,.40,"5f5a50",9}} do
        local base,tall,c,n = table.unpack(row)
        for i=0,n do
            local u = (i+random:uniform(-.3,.3))/n
            local t = tall*random:uniform(.72,1.08)
            if k<3 or math.abs(u-.5)>.20 then
                for j=0,3 do
                    local s = (1-j/4)*.052*(k*.42+.6)
                    local low = base-t*j/4.2
                    p:polygon({{X(u-s),Y(low)},{X(u+s),Y(low)},{X(u+.002),Y(low-t*.40)}},c)
                end
            end
        end
        p:rectangle({x0,Y(base-.012),x0+w,Y(base+.03)},c)
    end
    p:rectangle({x0,Y(.53),x0+w,y0+h},"b7ab8e")
    strokes(p,random,{X(0),Y(.55),X(1),Y(.97)},420,{"a59a7e","c8bd9f","968b71","d3c9ac"},9,.5)
    p:polygon({{X(.60),Y(.93)},{X(.98),Y(.885)},{X(.99),Y(.93)},{X(.62),Y(.985)}},"6d6455")
    p:ellipse({X(.585),Y(.925),X(.635),Y(.99)},"9b907a","544c40",3)

    local S = h*.845
    local ox,oy = X(.47),Y(.475)
    local function at(list)
        local out = {}
        for i,q in ipairs(list) do out[i] = {ox+q[1]*S,oy+q[2]*S} end
        return out
    end
    p:ellipse({ox-.36*S,Y(.905),ox+.37*S,Y(.965)},"8d826a")
    local fur,pale,far = "2b2320","4b3d34","3a302b"
    pelt(p,random,at{{-.115,-.29},{-.215,-.13},{-.285,.02},{-.33,.085},{-.30,.12},{-.255,.095},{-.17,-.03},{-.055,-.16}},far,pale,15,{ox-.2*S,oy-.09*S})
    pelt(p,random,at{{.015,.06},{.115,.17},{.17,.29},{.255,.40},{.31,.425},{.315,.465},{.245,.475},{.115,.355},{.01,.235},{-.06,.12}},far,pale,14,{ox+.1*S,oy+.25*S})
    pelt(p,random,at{{-.10,.03},{-.165,.17},{-.155,.29},{-.175,.43},{-.27,.465},{-.275,.505},{-.09,.505},{-.055,.31},{-.01,.21},{.09,.10},{.085,.02}},fur,pale,15,{ox-.09*S,oy+.22*S})
    pelt(p,random,at{{-.10,-.37},{-.165,-.25},{-.15,-.09},{-.125,.06},{-.02,.115},{.095,.09},{.125,-.04},{.135,-.19},{.095,-.325},{.03,-.385}},fur,pale,17,{ox,oy-.13*S})
    pelt(p,random,at{{.075,-.335},{.145,-.27},{.185,-.13},{.225,0},{.255,.095},{.245,.15},{.20,.15},{.175,.09},{.125,-.02},{.06,-.15},{.03,-.26}},fur,pale,15,{ox+.13*S,oy-.09*S})
    strokes(p,random,{ox-.12*S,oy-.32*S,ox+.09*S,oy+.05*S},120,{pale,"3c312b","5a4a3e"},17,-.16)
    strokes(p,random,{ox-.12*S,oy+.12*S,ox-.05*S,oy+.38*S},44,{pale,"3c312b"},14,-.05)
    strokes(p,random,{ox+.10*S,oy-.24*S,ox+.17*S,oy-.06*S},40,{pale,"5a4a3e"},14,.25)
    local hx,hy = ox-.035*S,oy-.435*S
    local function face(list)
        local out = {}
        for i,q in ipairs(list) do out[i] = {hx+q[1]*S,hy+q[2]*S} end
        return out
    end
    pelt(p,random,face{{-.012,-.118},{-.066,-.075},{-.088,-.008},{-.082,.066},{-.03,.108},{.045,.106},{.088,.06},{.092,-.012},{.066,-.078},{.026,-.118}},fur,pale,13,{hx,hy})
    p:polygon(face{{-.048,-.040},{-.056,.012},{-.040,.060},{0.006,.078},{.050,.058},{.064,.010},{.055,-.040},{.004,-.052}},"8f7a66")
    p:polygon(face{{-.062,-.052},{-.052,-.026},{.002,-.034},{.058,-.026},{.068,-.054},{.004,-.068}},"241d1b")
    for _,s in ipairs(sides) do
        local ex,ey = hx+(.004+.030*s)*S,hy-.010*S
        p:ellipse({ex-.0205*S,ey-.0165*S,ex+.0205*S,ey+.0165*S},"f7f1df","241d1b",3)
        p:ellipse({ex-.0085*S,ey-.0085*S,ex+.0085*S,ey+.0085*S},"14100f")
    end
    p:polygon(face{{-.012,.010},{-.019,.031},{.004,.037},{.027,.031},{.019,.010}},"6b5848")
    p:line({hx-.022*S,hy+.055*S,hx+.004*S,hy+.050*S,hx+.032*S,hy+.056*S},"2a201d",5)
    strokes(p,random,{hx-.05*S,hy+.074*S,hx+.055*S,hy+.09*S},22,{fur,pale},12,0)
end

local function front()
    local p = d.page(1000,1300,"e6dcc1")
    p:rectangle({30,26,970,32},"2a2522")
    p:fit("THE MOUNTAIN POST",{200,38,800,82},"2a2522",true)
    p:rectangle({30,88,970,92},"2a2522")
    p:fit("1 BIGFOOT",{36,104,964,322},"171313")
    p:rectangle({30,336,970,342},"2a2522")
    p:rectangle({40,352,960,1190},"2a2522")
    picture(p,48,360,904,822)
    local random = rng(6121)
    for c=0,2 do
        for r=0,3 do
            local x = 42+c*312
            p:rectangle({x,1212+r*20,x+292-(r==3 and 110 or random:uniform(0,20)),1219+r*20},"7d7365")
        end
    end
    return p:grain(6,.075)
end

local function back()
    local p = d.page(500,650,"ddd3b9")
    local random = rng(6122)
    for c=0,3 do
        local x = 22+c*118
        local y = 30
        while y<620 do
            if random:uniform(0,1)<.08 and y<520 then
                p:rectangle({x,y,x+104,y+66},"a89d88")
                y = y+78
            else
                p:rectangle({x,y,x+104-random:uniform(0,14),y+4},"9d937f")
                y = y+10
            end
        end
    end
    return p:grain(7,.06)
end

--- Two numbers on one drum, a white 1 above and a white 0 below, each in half the picture.
local function drum()
    local p = d.page(320,640,"f7f1dd")
    for i,n in ipairs{"1","0"} do
        local y = 160+(i-1)*320
        for _,s in ipairs{{-5,0},{5,0},{0,-4},{0,4},{0,0}} do p:text(n,160+s[1],y+s[2],"17151a",300,nil,"mm") end
    end
    for _,y in ipairs{0,318,638} do p:rectangle({0,y,319,y+3},"b9b09a") end
    return p:grain(3,.03)
end

function prop.maps(maps)
    maps.front = front()
    maps.back = back()
    maps.drum = drum()
    local p = d.page(240,75,"f2bc5e")
    for i=0,20 do
        p:rectangle({14+i*10.6,i%5==0 and 12 or 22,16.4+i*10.6,38},"5b3420")
    end
    p:rectangle({118,8,124,67},"b3241c")
    maps.dial = p:grain(3,.03)
end

--- The counter faces +Z. A roll of 0 shows the 1 and a roll of 1 shows the 0.
function prop.clicker(m,roll,twist)
    m:part("clicker",function(m)
        m:at({0,0,0},rx(90),function(m)
            m:lathe({0,0,0},{{-.0135,0},{-.0135,.035},{-.010,.040},{.006,.0405},{.0115,.0385},{.0135,.0350},{.0135,.0310},{.0120,.0300},{.0120,0}},
                "c3cad4","metal",28,.45,67)
        end)
        m:box({0,.0012,.0118},{.0500,.0440,.0030},"2a2c36","metal",4,67)
        m:tube({{0,.036,-.002},{0,.0485,-.002}},{.0072,.0066},"aab2bf","metal",10,.4,67)
        m:lathe({0,.0475,-.002},{{0,0},{0,.0105},{.0055,.0112},{.0075,.009},{.0075,0}},"d5dbe3","metal",14,.4,67)
        local loop = {}
        for i=0,16 do
            local a = i*tau/16
            loop[#loop+1] = {.0145*cos(a),-.0530+.0145*sin(a),-.004}
        end
        m:tube(loop,.0022,"b8bfca","metal",6,.5,67,nil,nil,false)
        m:tube({{-.037,.004,.002},{-.043,.004,.002}},.0045,"8f97a4","metal",8,.4,67)
    end)
    m:quad({{-.0215,-.0175,.01345},{.0215,-.0175,.01345},{.0215,.0199,.01345},{-.0215,.0199,.01345}},"ffffff","drum",{1,1},nil,63,
        {{0,.5-.5*roll},{1,.5-.5*roll},{1,1-.5*roll},{0,1-.5*roll}})
    m:at(prop.KNOB,rx(twist or 0)*rz(90),function(m)
        m:part("winder",function(m)
            m:lathe({0,-.0055,0},{{0,0},{0,.0125},{.0100,.0135},{.0125,.0115},{.0125,0}},"d9b36a","metal",10,.1,67)
            for i=0,9 do
                local a = i*tau/10
                m:box({.0130*sin(a),-.0002,.0130*cos(a)},{.003,.0085,.003},"b58d48","metal",4,67,nil,ry(deg(a)))
            end
        end)
    end)
end

--- The ranger's megaphone lies along +X like the pistol, with its grip where the pistol has one.
prop.MOUTH = vec(-.190,.158,0)
function prop.megaphone(m)
    m:part("megaphone",function(m)
        m:at({0,.158,0},rz(-90),function(m)
            m:lathe({0,0,0},{{-.190,.020},{-.190,.034},{-.176,.036},{-.168,.024},{-.10,.034},{-.04,.047},{.05,.071},{.13,.103},{.165,.128},{.176,.131},{.176,.123},{.12,.094},{.02,.052},{-.06,.030},{-.10,0}},
                "e9e3d2","grain",26,.55,67)
            m:lathe({0,0,0},{{.158,.1235},{.166,.1305},{.180,.1345},{.181,.1255},{.172,.124}},"b9352f","grain",26,.4,67)
            m:lathe({0,0,0},{{-.062,.0425},{-.060,.0455},{-.030,.0525},{-.028,.0495}},"b9352f","grain",22,.4,67)
        end)
        m:tube({{-.066,.117,0},{-.072,.05,0},{-.084,-.006,0}},{.019,.0175,.019},"2c2d35","grain",10,.4,67)
        m:box({-.055,.115,0},{.075,.022,.030},"2c2d35","grain",3,67)
        m:tube({{-.044,.108,0},{-.034,.088,0},{-.040,.068,0}},.0045,"b9352f","grain",6,.4,67)
    end)
end

--- How far the page curves towards its reader at this distance from the middle.
function prop.bend(x) return .030*(x/prop.PAGE[1]*2)^2 end

--- A stiff front page, a little curved so that it holds itself up. The picture faces +Z.
function prop.paper(m)
    m:part("frontpage",function(m)
        local w,h,z = prop.PAGE[1],prop.PAGE[2],prop.bend
        for i=0,7 do
            local u,v = i/8,(i+1)/8
            local a,b = (u-.5)*w,(v-.5)*w
            m:quad({{a,-h/2,z(a)},{b,-h/2,z(b)},{b,h/2,z(b)},{a,h/2,z(a)}},"ffffff","front",{1,1},nil,68,{{u,0},{v,0},{v,1},{u,1}})
            m:quad({{b,-h/2,z(b)-.0015},{a,-h/2,z(a)-.0015},{a,h/2,z(a)-.0015},{b,h/2,z(b)-.0015}},"ffffff","back",{1,1},nil,68,{{1-v,0},{1-u,0},{1-u,1},{1-v,1}})
        end
    end)
end

--- The pen writes along +Z.
function prop.pen(m)
    m:part("pen",function(m)
        m:tube({{0,0,-.075},{0,0,.050}},.0056,"efe9da","grain",9,.4,67)
        m:tube({{0,0,-.077},{0,0,-.040}},.0060,"2b56a8","grain",9,.4,67)
        m:tube({{0,0,.050},{0,0,.068},{0,0,.074}},{.0050,.0022,.0010},"d9dde3","metal",9,.4,67)
        m:tube({{0,0,-.078},{0,0,-.070}},.0056,"d9dde3","metal",9,.4,67)
        m:box({0,.0068,-.052},{.003,.0016,.040},"d9dde3","metal",4,67)
    end)
end

--- Marv's holster hangs from his belt on the right, open at the top.
function prop.holster(m)
    m:part("holster",function(m)
        m:lathe({0,-.075,.006},{{-.075,0,0},{-.075,.016,.026},{.01,.022,.040},{.075,.026,.050},{.082,.024,.048},{.078,.020,.044},{.02,0,0}},"3a2a24","cloth",14,.4,62)
        m:box({.020,.004,.004},{.012,.075,.052},"2c201c","cloth",3,62)
        m:ball({-.027,-.008,.022},.0045,"c9a45f","metal",7,.6,67)
    end)
end

--- Light the dial, or leave it dark with the needle barely showing.
function prop.dial(m,on)
    if on then
        m:quad({{.0615,.727,.4155},{-.0615,.727,.4155},{-.0615,.765,.4155},{.0615,.765,.4155}},{1.12,1.06,.96},"dial",{1,1},nil,-1)
    else
        m:quad({{.0615,.727,.4165},{-.0615,.727,.4165},{-.0615,.765,.4165},{.0615,.765,.4165}},"1d2c33","grain",{1,1},nil,-1)
        m:box({.002,.746,.4155},{.0024,.029,.001},"4a2226","grain",1,-1)
    end
end

return prop
