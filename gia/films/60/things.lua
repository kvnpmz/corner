--- Everything small enough to pick up.
local d = require("house.drawing")
local granny = require("granny")
local prop = {SIZE=1.12}
local sides = {-1,1}
local PAINT,STEEL,GLOW,ORDNANCE = 64,65,-1,73

function prop.maps(maps)
    local p = d.page(420,300,"fff5d9")
    p:text("LOTION",210,96,"114854",104)
    p:rectangle({40,166,380,176},"e2a24e")
    p:ellipse({168,196,252,280},"287275")
    p:polygon({{210,184},{174,232},{246,232}},"287275")
    maps.lotion = p:grain(3,.02)
    p = d.page(420,560,"0b2a26")
    for i=1,8 do p:line({i*47,0,i*47,560},"123c36",3) end
    for i=1,11 do p:line({0,i*47,420,i*47},"123c36",3) end
    p:line({-10,392,150,360,262,398,430,372},"2f7466",20)
    p:line({96,-10,118,190,78,372,92,570},"2f7466",15)
    p:line({330,-10,306,180,336,384,318,570},"2f7466",15)
    p:line({110,186,310,196},"2f7466",11)
    for _,v in ipairs{{150,52,268,150},{144,232,274,326},{140,430,284,536},{22,60,76,300},{352,220,404,350}} do p:rectangle(v,"17493f") end
    p:rectangle({4,4,415,555},nil,"0a1513",9)
    maps.radar = p:grain(4,.02)
    local plum,cream = "2a1b45","fff5df"
    p = d.page(640,1376,"f7dfb7")
    p:rectangle({0,0,640,150},plum)
    p:fit("YOUR BUYER",{70,42,570,120},cream)
    p:ellipse({44,204,596,756},plum)
    p:ellipse({44,192,596,744},cream)
    p:paste(granny.photo(520),60,208,true)
    p:fit("BARBARA",{36,790,604,940},plum)
    p:fit("71",{200,950,440,1130},"c4283c")
    p:rounded_rectangle({40,1180,600,1310},40,plum)
    p:fit("GOON CHAIR $80",{70,1206,570,1284},cream)
    maps.profile = p:grain(5,.02)
end

--- The bottle from Marv's nightstand, with the label toward +Z.
local function bottle(m)
    m:lathe({0,0,0},{{0,0,0},{0,.037,.027},{.010,.043,.032},{.134,.043,.032},{.147,.038,.030},{.160,.022,.022},{.163,0,0}},"fff8e4","grain",18,.65,PAINT,nil,nil,nil,nil,.48)
    m:lathe({0,.159,0},{{0,.022,.022},{.020,.022,.022},{.024,.016,.016},{.024,0,0}},"287275","metal",12,.5,PAINT)
    m:tube({{0,.183,0},{0,.214,0}},.0065,"e9e2cf","metal",8,.5,PAINT)
    m:tube({{0,.212,-.010},{0,.216,.010},{0,.211,.040}},{.010,.011,.006},"287275","metal",9,.5,PAINT)
    for _,s in ipairs(sides) do
        m:at({0,0,0},ry(s==1 and 0 or 180),function()
            m:quad({{-.0385,.030,.0333},{.0385,.030,.0333},{.0385,.112,.0333},{-.0385,.112,.0333}},"ffffff","lotion",{1,1},nil,PAINT)
        end)
    end
end

function prop.bottle(m)
    m:at({0,0,0},identity()*prop.SIZE,function() m:part("bottle",function() bottle(m) end) end)
end

--- A steel puck with one red light, flat along Z.
function prop.tracker(m,on)
    m:lathe({0,0,0},{{-.007,0,0},{-.007,.024,.024},{-.004,.027,.027},{.005,.027,.027},{.008,.023,.023},{.008,0,0}},"3b4147","metal",20,.5,STEEL)
    m:lathe({0,0,0},{{.0082,.0150,.0150},{.0082,0,0}},"1b1f22","metal",18,.4,STEEL)
    m:ball({0,.008,0},{.0085,.0065,.0085},on and "ff3b24" or "5a1712","flat",12,.8,GLOW)
    if on then m:lathe({0,.0086,0},{{0,.0150,.0150},{.0001,.0085,.0085}},"a82318","flat",18,.4,GLOW) end
end

--- The screen that goes with it. Faces +Z.
function prop.screen(m,on)
    m:box({0,0,0},{.092,.146,.020},"2b2f35","metal",3,STEEL)
    m:box({0,.006,.0095},{.082,.114,.004},"15181b","metal",3,STEEL)
    m:hang("radar",.074,.099,{0,.0095,.0122},false,GLOW)
    for i=-1,1 do m:ball({i*.022,-.059,.011},{.0075,.0055,.004},i==0 and "c2452f" or "6d737a","metal",9,.6,STEEL) end
    m:tube({{.034,.073,0},{.036,.128,-.004}},.0038,"1c2024","metal",7,.5,STEEL)
    m:ball({.036,.130,-.004},.0065,"1c2024","metal",7,.6,STEEL)
    m:ball({.002,.010,.0128},{.0056,.0056,.0012},on and "ff3b24" or "6b1d16","flat",14,.6,GLOW)
    if on then
        local ring = {}
        for i=0,18 do ring[i+1] = {.002+.0105*cos(i*pi/9),.010+.0105*sin(i*pi/9),.0128} end
        m:tube(ring,.0012,"ff6a4a","flat",5,.4,GLOW,nil,nil,false)
    end
end

--- Marv's phone, with the buyer's page on it. Faces +Z.
prop.PHONE = {w=.086,h=.178}
function prop.phone(m)
    local w,h = prop.PHONE.w,prop.PHONE.h
    m:box({0,0,-.0005},{w,h,.010},"16262c","metal",3,STEEL)
    m:box({0,0,.0035},{w-.004,h-.004,.004},"0a1013","metal",2,STEEL)
    m:hang("profile",w-.007,h-.008,{0,0,.0061},false,GLOW)
end

--- A missile as long as the coupe. The nose points along +Z and its middle is at the origin.
prop.MISSILE = {nose=2.10, tail=-1.95, r=.175, fin=.46}
local olive,dark,red,band = "6d7c43","4c5830","c92d20","edbb3c"
local function missile(m)
    local r = prop.MISSILE.r
    m:at({0,0,0},rx(90),function()
        m:lathe({0,0,0},{{-1.80,.150,.150},{-1.70,.170,.170},{-1.20,r,r},{0,r,r},{1.24,r,r}},olive,"metal",22,.6,ORDNANCE,{4,3})
        m:lathe({0,0,0},{{1.23,0,0},{1.23,r+.003,r+.003},{1.42,.171,.171},{1.60,.153,.153},{1.76,.126,.126},{1.90,.092,.092},{2.00,.058,.058},{2.07,.026,.026},{2.10,0,0}},red,"metal",22,.8,ORDNANCE,{3,2})
        m:lathe({0,0,0},{{-1.95,.128,.128},{-1.90,.134,.134},{-1.80,.118,.118},{-1.78,.150,.150}},"35322f","metal",20,.5,ORDNANCE)
        m:lathe({0,0,0},{{-1.94,.120,.120},{-1.86,.070,.070},{-1.86,0,0}},"15110e","flat",20,.4,PAINT)
        for _,v in ipairs{{.98,1.10,band},{-.98,-.93,band},{.40,.415,dark},{-.42,-.405,dark}} do
            m:lathe({0,0,0},{{v[1],r,r},{v[1],r+.0035,r+.0035},{v[2],r+.0035,r+.0035},{v[2],r,r}},v[3],"metal",22,.3,ORDNANCE)
        end
        for i=0,7 do
            local a = i*pi/4
            m:ball({(r+.001)*cos(a),.36,(r+.001)*sin(a)},{.009,.009,.009},"8c9760","metal",6,.6,ORDNANCE)
        end
    end)
    for i=0,3 do
        m:at({0,0,0},rz(45+90*i),function()
            local function blade(a0,a1,b0,b1,out,t,c)
                m:rings({{{-t,.150,a0},{t,.150,a0},{t,.150,a1},{-t,.150,a1}},{{-t*.6,out,b0},{t*.6,out,b0},{t*.6,out,b1},{-t*.6,out,b1}},{{0,out+.002,b0},{0,out+.002,b0},{0,out+.002,b1},{0,out+.002,b1}}},c,"metal",.2,ORDNANCE,{1,1})
            end
            blade(-1.86,-1.02,-1.95,-1.52,prop.MISSILE.fin,.012,red)
            blade(.30,.74,.30,.50,.285,.009,dark)
        end)
    end
end

function prop.missile(m) m:part("missile",function() missile(m) end) end

prop.MUZZLE = vec(.128,.1175,0)

--- A big gold pistol. The bore runs along +X and the hand takes it like Marv's own.
local gold,deep,bright = "e2a530","9a6218","ffdf82"
local GOLD = 71
local function pistol(m)
    m:box({.004,.1200,0},{.236,.0400,.0330},gold,"flat",5,GOLD)
    m:box({.004,.1405,0},{.232,.0030,.0220},bright,"flat",5,GOLD)
    for _,s in ipairs(sides) do
        m:box({.004,.1290,s*.0168},{.226,.0030,.0016},bright,"flat",5,GOLD)
        m:box({.004,.1080,s*.0168},{.226,.0022,.0016},deep,"flat",5,GOLD)
        for i=0,6 do m:box({-.098+.0085*i,.1200,s*.0170},{.0030,.0300,.0016},deep,"flat",5,GOLD) end
        m:box({.034,.1190,s*.0169},{.045,.0140,.0012},deep,"flat",5,GOLD)
    end
    m:tube({{.10,.1175,0},{.1285,.1175,0}},.0118,bright,"flat",14,.5,GOLD)
    m:tube({{.1282,.1175,0},{.1290,.1175,0}},.0078,"1a0f08","flat",12,.3,STEEL)
    m:box({.022,.0905,0},{.150,.0230,.0270},gold,"flat",5,GOLD)
    m:box({.060,.0785,0},{.070,.0050,.0220},deep,"flat",5,GOLD)
    m:box({.112,.1450,0},{.010,.0070,.0050},deep,"flat",5,GOLD)
    m:box({-.102,.1455,0},{.012,.0080,.0190},deep,"flat",5,GOLD)
    m:box({-.120,.1330,0},{.018,.0190,.0110},deep,"flat",5,GOLD,nil,rz(24))
    m:at({-.084,.0430,0},rz(-14),function()
        m:box({0,0,0},{.0480,.1080,.0200},gold,"flat",5,GOLD)
        for _,s in ipairs(sides) do
            m:box({0,-.004,s*.0108},{.0400,.0840,.0030},"f3e6cf","plaster",6,PAINT)
            m:ball({0,.026,s*.0124},{.0050,.0050,.0018},gold,"flat",9,.6,GOLD)
        end
        m:box({0,-.0560,0},{.0540,.0080,.0250},deep,"flat",5,GOLD)
    end)
    m:tube({{-.052,.0790,0},{-.050,.0560,0},{-.034,.0450,0},{-.010,.0480,0},{.002,.0640,0},{.003,.0800,0}},.0042,gold,"flat",7,.5,GOLD)
    m:tube({{-.030,.0800,0},{-.026,.0660,0},{-.031,.0560,0}},.0036,deep,"flat",6,.5,GOLD)
end

function prop.pistol(m)
    m:part("goldpistol",function() pistol(m) end)
end

--- Where the pistol is when a hanging right hand has it. Dir is the way the barrel looks and the sights face the camera.
function prop.hold(w,dir)
    local x,ahead = norm(vec(dir)),vec(0,0,-1)
    local y = norm(ahead-x*dot(ahead,x))
    local R = columns(x,y,cross(x,y))
    return w-R*vec(-.163,.055,.021),R
end

--- 2 frames of flash, then smoke that thins out as it climbs. In the pistol's own space, with up as the street sees it.
function prop.flash(m,since,up)
    local o = prop.MUZZLE
    if since==0 or since==1 then
        local k = since==0 and 1 or .55
        m:lathe(o,{{0,.018*k,.018*k},{.030*k,.040*k,.040*k},{.030*k,0,0}},"fffbe2","flat",12,.5,GLOW)
        m:tube({o,o+vec(.090*k,0,0),o+vec(.330*k,0,0)},{.030*k,.046*k,.002},"fff3b4","flat",9,.5,GLOW)
        for i=0,7 do
            local a = i*pi/4+.3
            local long = (i%2==0 and .200 or .125)*k
            local way = vec(.45,cos(a),sin(a))
            m:tube({o+way*.012,o+way*long*.45,o+way*long},{.016*k,.018*k,.001},i%2==0 and "ffd35c" or "ff9a35","flat",6,.5,GLOW)
        end
    end
    if since>=1 and since<26 then
        for i=0,4 do
            local t = since-i*1.5
            if t>0 then
                local fade = clip(1-t/(17+2*i),0,1)
                local at = o+vec(.050+.022*i,0,0)+vec(up)*(.011*t+.012*i)+vec(0,0,.018*sin(2.1*i)+.004*t*cos(1.7*i))
                m:ball(at,(.014+.0036*t)*fade^.6,({"d9d2c8","c9c1b8","e4ddd2"})[i%3+1],"plaster",9,.8,PAINT)
            end
        end
    end
end

--- Air on its way out of a tire, one small puff after another. Out is the way the hole looks.
function prop.air(m,since,o,out)
    for i=0,12 do
        local t = since-2-5*i
        if t>0 and t<15 then
            local u = t/15
            local at = vec(o)+vec(out)*(.010+.19*(1-(1-u)^2))+vec(.03*sin(2.3*i)*u,.10*u*u+.02*cos(1.9*i)*u,.05*cos(2.9*i)*u)
            m:ball(at,(.010+.030*u)*(1-u)^.55*(1-.045*i),i%2==0 and "e6e2dc" or "d3cec8","plaster",8,.8,PAINT)
        end
    end
end

--- A pigeon that was asleep on the next street. Flap runs from -1 to 1.
function prop.bird(m,flap)
    m:ball({0,0,0},{.055,.052,.130},"737b89","grain",8,.6,-11)
    m:ball({0,.034,.118},{.034,.036,.040},"56616f","grain",7,.6,-11)
    m:box({0,.006,-.165},{.075,.010,.120},"5d6573","cloth",3,-11)
    for _,s in ipairs(sides) do
        m:at({s*.030,.022,.010},rz(s*56*flap),function()
            m:box({s*.095,0,0},{.19,.012,.135},"8c94a1","cloth",3,-11)
            m:at({s*.185,0,-.008},rz(-s*24*flap),function() m:box({s*.085,0,-.010},{.17,.008,.095},"666e7c","cloth",3,-11) end)
        end)
    end
end

return prop
