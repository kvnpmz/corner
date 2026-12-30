--- The lunch box and what is in it, the question page, the clipboard, the pen, the desk lamp and the grenade.
local d = require("house.drawing")
local prop = {
    BOX={w=.290,d=.232,h=.064,lid=.036}, PAGE={.250,.350}, BOOK={.128,.168,.018},
    PAPER=61, TIN=62, BRASS=66, FLESH=72
}
local sides = {-1,1}
local tau = 2*pi
local RED,DEEP,TINNED,SILVER = "c9302a","8f1c1c","cfc8b4","d3d6da"

--- The same words in the same letters, on the whiteboard and on the book.
local function ordinary(p,box,ink,line)
    local l,t,r,b = table.unpack(box)
    local h = b-t
    p:fit("HOW TO BE",{l+(r-l)*.10,t,r-(r-l)*.10,t+h*.40},ink)
    p:fit("ORDINARY",{l,t+h*.44,r,t+h*.90},ink)
    p:rectangle({l+(r-l)*.02,t+h*.955,r-(r-l)*.02,t+h},line or ink)
end

local function star(p,x,y,r,c)
    local points = {}
    for i=0,9 do
        local a = -pi/2+i*pi/5
        local k = i%2==0 and r or r*.40
        points[i+1] = {x+k*cos(a),y+k*sin(a)}
    end
    p:polygon(points,c)
end

--- A ragged hole with a scorched edge. Nothing behind it but the dark side of the board.
local function hole(p,random,x,y,r)
    local function ring(size,rough,c)
        local points = {}
        for i=0,25 do
            local a = i*tau/26
            local k = size*(1+random:uniform(-rough,rough))
            points[i+1] = {x+k*cos(a),y+k*sin(a)}
        end
        p:polygon(points,c)
    end
    for i=1,9 do
        local a = random:uniform(0,tau)
        local far = r*random:uniform(1.25,1.95)
        p:line({x+r*.7*cos(a),y+r*.7*sin(a),x+far*cos(a+.10),y+far*sin(a+.10)},"5a3b22",5)
    end
    ring(r*1.36,.10,"b48a55")
    ring(r*1.17,.09,"6b4422")
    ring(r,.08,"120d0b")
end

--- Question 1, then either question 2 or what 3 bullets left of it.
local function questions(shot)
    local p = d.page(900,1260,"f8f0da")
    p:rectangle({0,0,900,176},"1c4a55")
    p:fit(shot and "INTERVIEW" or "MOB INTERVIEW",{38,34,862,142},"fdf3d8")
    p:fit("1. TYPICAL DAY?",{58,216,842,332},"1b1a20")
    for i=0,1 do p:rectangle({58,398+i*70,842,403+i*70},"b9c3c4") end
    if shot then
        local random = rng(6301)
        p:fit("2.",{58,568,168,698},"1b1a20")
        for _,v in ipairs{{318,628,66},{520,656,60},{716,620,70}} do hole(p,random,table.unpack(v)) end
    else
        p:fit("2. HOBBIES?",{44,528,856,732},"1b1a20")
    end
    for i=0,4 do p:rectangle({58,840+i*78,842,845+i*78},"b9c3c4") end
    return p:grain(4,.03)
end

local disguise = {
    {hair="d8a24a",brow="8a6326",glasses="shades",yaw=8,roll=-3,clear={.55,.70,.80}},
    {hair="2a2326",brow="1d1718",beard=true,yaw=-9,roll=2,clear={.78,.72,.55}},
    {hair="8d8b8a",brow="5e5b59",tache=true,yaw=5,roll=4,clear={.62,.76,.62}}
}

--- Photograph 1 of the men in the lid. Keith's own figure sat for the first 3 in other men's hair.
local function sitter(i,size)
    local v = disguise[i]
    if v then
        local p = d.perform({y=.96,seat=0,by=v.yaw,yaw=v.yaw*.4,roll=v.roll,smile=-.10,brow=.10,rx=-.26,ry=.92,lx=.26,ly=.92},0)
        p.guise = v
        local aim = p.H+vec(0,-.004,0)
        return d.portrait("K",p,aim+vec(0,.02,1.12),aim,18.5,v.clear,size)
    end
    local p = d.perform({y=.96,seat=0,by=10,yaw=6,roll=-3,smile=.30,brow=.25,gazeX=-3,rx=-.26,ry=.92,lx=.26,ly=.92},0)
    local aim = p.H+vec(0,-.004,0)
    return d.portrait("M",p,aim+vec(-.10,.02,1.12),aim,18.5,{.95,.78,.50},size)
end

local function gallery()
    local p = d.page(1000,800,"9c131b")
    p:fit("MOB TARGETS",{74,89,926,181},"fff5d0")
    for i=0,3 do
        local x,y = 118+(i%2)*413,201+(i//2)*294
        p:rectangle({x,y,x+348,y+282},"fff3d6")
        p:paste(sitter(i+1,266),x+41,y+8)
        if i<3 then
            for _,s in ipairs(sides) do
                p:line({x+174-s*153,y+10,x+174+s*153,y+271},"740c16",45)
                p:line({x+174-s*153,y+10,x+174+s*153,y+271},"ee242b",30)
            end
        else
            p:rectangle({x+10,y+210,x+338,y+277},"4b1517")
            p:fit("NEXT",{x+52,y+216,x+296,y+272},"ffdf54")
        end
    end
    return p:image()
end

local function cover(titled)
    local p = d.page(512,672,"b5161e")
    p:rectangle({16,16,495,655},nil,"e9b949",9)
    if titled then
        ordinary(p,{54,70,458,330},"ffdf86")
        star(p,256,484,112,"f6c64c")
    else
        star(p,256,336,168,"f6c64c")
    end
    return p:grain(5,.05)
end

function prop.maps(maps)
    maps.shotpage = questions(true)
    maps.wholepage = questions(false)
    maps.gallery = gallery()
    maps.redbook = cover(true)
    maps.redback = cover(false)
    local p = d.page(1300,800,"f3f4ee")
    for i=0,40 do
        local random = rng(700+i)
        local x,y = random:uniform(0,1250),random:uniform(0,760)
        p:line({x,y,x+random:uniform(60,240),y+random:uniform(-26,26)},"e8eae4",random:integers(8,30))
    end
    ordinary(p,{110,96,1190,700},"1d3a63","c9302a")
    maps.board = p:grain(6,.03)
    local t = d.page(520,150,"1c1b22")
    t:fit("KEITH",{44,22,476,128},"f6f1e2")
    maps.label = t:grain(4,.04)
    local g = d.page(256,256,"5d6b38")
    for i=0,3 do for j=0,3 do
        g:rounded_rectangle({i*64+5,j*64+5,i*64+59,j*64+59},9,"75854a","46532a",4)
        g:line({i*64+13,j*64+13,i*64+48,j*64+13},"8e9e60",5)
    end end
    maps.pineapple = g:grain(5,.05)
end

--- 1 half of the tin, an open tray with rounded corners. Its rim is at height h.
local function tray(m,h)
    local w,l = prop.BOX.w/2,prop.BOX.d/2
    m:lathe({0,0,0},{{.006,0,0},{0,w-.010,l-.010},{.003,w-.003,l-.003},{.010,w,l},{h,w,l}},RED,"grain",36,.25,prop.TIN,nil,nil,nil,0,.42)
    m:lathe({0,0,0},{{h,w,l},{h+.0015,w-.002,l-.002},{h,w-.005,l-.005}},SILVER,"metal",36,.4,prop.TIN,nil,nil,nil,0,.42)
    m:lathe({0,0,0},{{h,w-.005,l-.005},{.009,w-.007,l-.007},{.006,w-.014,l-.014},{.006,0,0}},TINNED,"grain",36,.25,prop.TIN,nil,nil,nil,0,.42)
end

--- The bottom is at the origin and the catch faces -Z, to the man who opens it. The lid swings up on the hinge at +Z.
function prop.lunchbox(m,open,options)
    local b,o = prop.BOX,options or {}
    m:part("tin",function(m)
        tray(m,b.h)
        for _,s in ipairs(sides) do
            m:box({s*.056,.034,-b.d/2-.006},{.014,.016,.014},SILVER,"metal",2,prop.TIN)
            m:box({s*.090,b.h+.002,b.d/2+.003},{.040,.012,.010},SILVER,"metal",2,prop.TIN)
        end
        m:tube({{-.056,.034,-b.d/2-.010},{-.058,.032,-b.d/2-.034},{-.044,.031,-b.d/2-.042},{.044,.031,-b.d/2-.042},{.058,.032,-b.d/2-.034},{.056,.034,-b.d/2-.010}},.0066,"2a262b","grain",8,.5,prop.TIN)
        m:box({0,.046,-b.d/2-.004},{.046,.014,.006},SILVER,"metal",2,prop.TIN)
    end)
    if not o.empty then
        m:at({-.036,.016,-.004},rx(-90)*rz(180-7),function(m) prop.book(m) end)
    end
    m:at({0,b.h+.0015,b.d/2},rx(open),function(m)
        m:part("tinlid",function(m)
            m:at({0,b.lid,-b.d/2},rz(180),function(m) tray(m,b.lid) end)
            local y,z,w = b.lid-.0075,b.d,b.w/2-.014
            m:quad({{w,y,-.012},{-w,y,-.012},{-w,y,-z+.012},{w,y,-z+.012}},"ffffff","gallery",{1,1},nil,prop.PAPER)
            m:box({0,b.lid+.001,-b.d/2},{.150,.002,.052},"1c1b22","grain",2,prop.TIN)
            m:quad({{-.073,b.lid+.0026,-b.d/2+.024},{.073,b.lid+.0026,-b.d/2+.024},{.073,b.lid+.0026,-b.d/2-.024},{-.073,b.lid+.0026,-b.d/2-.024}},"ffffff","label",{1,1},nil,prop.PAPER)
        end)
        m:at({0,.010,-b.d-.002},rx(o.latched and 0 or -118),function(m)
            m:box({0,-.010,-.004},{.050,.044,.006},SILVER,"metal",2,prop.TIN)
            m:box({0,.012,.012},{.050,.005,.036},SILVER,"metal",2,prop.TIN)
            m:ball({0,-.022,-.009},{.012,.006,.005},"9a9ea6","metal",10,.6,prop.TIN)
        end)
    end)
end

--- The gold star is on both sides. The title is only on the front, which faces +Z.
function prop.book(m)
    m:part("redbook",function(m)
        local w,h,t = prop.BOOK[1],prop.BOOK[2],prop.BOOK[3]
        m:box({.002,0,0},{w-.006,h-.008,t-.004},"efe3c4","rib",6,prop.PAPER)
        for _,s in ipairs(sides) do m:box({0,0,s*(t/2-.001)},{w,h,.002},"a8131b","cloth",2,prop.PAPER) end
        m:box({-w/2+.001,0,0},{.003,h,t},"a8131b","cloth",2,prop.PAPER)
        m:quad({{-w/2,-h/2,t/2+.0006},{w/2,-h/2,t/2+.0006},{w/2,h/2,t/2+.0006},{-w/2,h/2,t/2+.0006}},"ffffff","redbook",{1,1},nil,prop.PAPER)
        m:quad({{w/2,-h/2,-t/2-.0006},{-w/2,-h/2,-t/2-.0006},{-w/2,h/2,-t/2-.0006},{w/2,h/2,-t/2-.0006}},"ffffff","redback",{1,1},nil,prop.PAPER)
    end)
end

--- 19 years old. Bread, something green, bread.
function prop.sandwich(m)
    m:part("sandwich",function(m)
        for i,y in ipairs{.013,.042} do
            m:lathe({0,y-.011,0},{{0,0,0},{0,.052,.050},{.004,.0565,.0545},{.018,.0560,.0540},{.022,.052,.050},{.022,0,0}},"7c5836","grain",24,.3,prop.PAPER,nil,nil,nil,0,.55)
            m:lathe({0,y+.0112,0},{{0,.049,.047},{.0006,0,0}},"b99a68","plaster",24,.3,prop.PAPER,nil,nil,nil,0,.55)
        end
        m:lathe({0,.024,0},{{0,.054,.052},{.003,.061,.058},{.007,.054,.052}},"6d7440","grain",24,.3,prop.PAPER,nil,nil,nil,0,.6)
        for i=0,6 do
            local a = .4+i*.92
            m:ball({.052*cos(a),.026,.050*sin(a)},{.013,.004,.013},i%2==0 and "7f874a" or "5c6237","grain",7,.6,prop.PAPER)
        end
    end)
end

--- The page faces +Z.
function prop.page(m,name)
    local w,h = prop.PAGE[1],prop.PAGE[2]
    m:quad({{-w/2,-h/2,0},{w/2,-h/2,0},{w/2,h/2,0},{-w/2,h/2,0}},"ffffff",name,{1,1},nil,prop.PAPER)
end

function prop.clipboard(m)
    m:part("clipboard",function(m)
        local w,h = prop.PAGE[1]+.022,prop.PAGE[2]+.040
        m:box({0,.006,-.004},{w,h,.006},"8a5631","plaster",3,prop.PAPER)
        m:at({0,-.004,.0002},identity(),function(m) prop.page(m,"shotpage") end)
        m:box({0,.186,.004},{.100,.026,.012},SILVER,"metal",2,prop.TIN)
        m:tube({{-.030,.196,.008},{-.022,.214,.010},{.022,.214,.010},{.030,.196,.008}},.0042,"aeb3ba","metal",8,.5,prop.TIN)
    end)
end

--- The pen writes along +Z. Its point is at the origin.
function prop.pen(m,dark)
    m:part(dark and "darkpen" or "pen",function(m)
        local body = dark and "17161c" or "2a57a6"
        m:tube({{0,0,-.140},{0,0,-.022}},.0050,body,"grain",10,.4,prop.TIN)
        m:tube({{0,0,-.022},{0,0,-.004},{0,0,0}},{.0046,.0018,.0008},"e2c071","metal",10,.4,prop.TIN)
        m:tube({{0,0,-.080},{0,0,-.074}},.0056,"e2c071","metal",10,.4,prop.TIN)
        m:box({0,.0064,-.116},{.003,.002,.042},"e2c071","metal",4,prop.TIN)
    end)
end

prop.NECK = vec(0,.330,-.060)

--- The foot and the arm of the desk lamp. The head sits on the neck and shines along its own +Z.
function prop.lampstand(m)
    m:part("lampstand",function(m)
        m:lathe({0,0,0},{{0,.074,.074},{.010,.074,.074},{.018,.060,.060},{.022,.012,.012},{.050,.010,.010}},"22443c","metal",26,.4,prop.TIN)
        m:tube({{0,.040,0},{0,.150,.030}},.0068,"b9bdc2","metal",9,.5,prop.TIN)
        m:ball({0,.152,.030},.0125,"22443c","metal",10,.6,prop.TIN)
        m:tube({{0,.152,.030},prop.NECK},.0068,"b9bdc2","metal",9,.5,prop.TIN)
        m:ball(prop.NECK,.0135,"22443c","metal",10,.6,prop.TIN)
    end)
end

function prop.lamphead(m)
    m:part("lamphead",function(m)
        m:at({0,0,0},rx(90),function(m)
            m:lathe({0,0,0},{{-.030,0,0},{-.030,.020,.020},{-.010,.030,.030},{.030,.040,.040},{.075,.070,.070},{.108,.086,.086},{.110,.084,.084}},"2f6354","metal",30,.35,prop.TIN)
            m:lathe({0,0,0},{{.110,.084,.084},{.075,.066,.066},{.030,.036,.036},{.010,0,0}},{1.55,1.30,.80},"flat",30,.35,-1)
        end)
        m:ball({0,0,.066},{.034,.034,.036},{2.4,2.2,1.7},"flat",14,.6,-1)
    end)
end

--- A paperweight that keeps people honest.
function prop.grenade(m)
    m:part("grenade",function(m)
        m:lathe({0,0,0},{{0,.016,.016},{.004,.026,.026},{.018,.035,.035},{.040,.038,.038},{.062,.034,.034},{.076,.022,.022},{.082,.013,.013}},"ffffff","pineapple",26,.6,prop.TIN,{4,2})
        m:lathe({0,.080,0},{{0,.0125,.0125},{.016,.0125,.0125},{.018,.009,.009},{.026,.009,.009},{.026,0,0}},"9a9478","metal",14,.4,prop.TIN)
        m:tube({{0,.106,0},{.020,.107,0},{.036,.094,0},{.043,.060,0},{.041,.030,0}},.0046,"a9a384","metal",8,.4,prop.TIN)
        local ring = {}
        for i=0,18 do local a = i*tau/18 ring[i+1] = {-.030+.014*cos(a),.094+.014*sin(a),.004} end
        m:tube(ring,.0019,"d9c37a","metal",7,.5,prop.TIN)
        m:tube({{-.017,.094,.004},{.016,.094,0}},.0018,"d9c37a","metal",6,.5,prop.TIN)
    end)
end

--- The interviewer keeps the next question under his account book. It has nothing written on it.
function prop.ledger(m)
    m:part("ledger",function(m)
        m:box({0,0,0},{.300,.018,.205},"efe3c4","rib",6,prop.PAPER)
        for _,s in ipairs(sides) do m:box({0,s*.0100,0},{.312,.003,.215},"221d28","cloth",2,prop.TIN) end
        m:box({-.155,0,0},{.004,.023,.215},"221d28","cloth",2,prop.TIN)
        for _,x in ipairs(sides) do for _,z in ipairs(sides) do
            m:box({x*.143,.0120,z*.0945},{.026,.0016,.026},"c9a045","metal",3,prop.BRASS)
        end end
    end)
end

--- The big brass handle on its own. It turns about +Z and stands out from the door along +Z.
function prop.handle(m)
    m:part("handle",function(m)
        m:at({0,0,0},rx(90),function(m)
            m:lathe({0,0,0},{{0,.014,.014},{.034,.014,.014},{.040,.030,.030},{.052,.044,.044},{.066,.049,.049},{.080,.044,.044},{.090,.026,.026},{.093,0,0}},"f0b43c","metal",26,.7,prop.BRASS)
        end)
    end)
end

--- Marv's holster hangs from his belt on the right, open at the top.
function prop.holster(m)
    m:part("holster",function(m)
        m:lathe({0,-.075,.006},{{-.075,0,0},{-.075,.016,.026},{.01,.022,.040},{.075,.026,.050},{.082,.024,.048},{.078,.020,.044},{.02,0,0}},"3a2a24","cloth",14,.4,prop.TIN)
        m:box({.020,.004,.004},{.012,.075,.052},"2c201c","cloth",3,prop.TIN)
        m:ball({-.027,-.008,.022},.0045,"c9a45f","metal",7,.6,prop.BRASS)
    end)
end

return prop
