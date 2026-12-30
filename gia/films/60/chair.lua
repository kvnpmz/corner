--- The goon chair, open. It faces +Z and the sitter's right is -X. The left arm is like new. The right arm is worn to the wood.
local d = require("house.drawing")
local chair = {SEAT=.50, ARM=.418, ROLL=.640, R=.088}
local sides = {-1,1}
local leather,shade,edge,seam = "8a4b2c","5e2f1f","a4603a","3a1c14"
local wood,pale = "d99a57","f1d3a0"
local SKIN,WOOD,STEEL = 63,64,65

--- A padded cushion with its middle at the origin. Power squares the outline.
local function pad(m,at,w,h,l,c,turn,power)
    m:at(at,turn,function()
        m:lathe({0,0,0},{{-h*.5,0,0},{-h*.5,w*.44,l*.45},{-h*.34,w*.49,l*.49},{h*.05,w*.5,l*.5},{h*.33,w*.485,l*.487},{h*.47,w*.42,l*.44},{h*.52,w*.25,l*.28},{h*.53,0,0}},
            c,"grain",28,.7,SKIN,{3,1},nil,nil,nil,power or .42)
    end)
end

--- Two rows of stitching and a button line across a pad.
local function stitch(m,a,b)
    m:tube({a,b},.0035,seam,"grain",5,.5,SKIN)
end

--- The top of the arm, right where a forearm lies. Z runs along it.
function chair.top(s,z) return vec(s*chair.ARM,chair.ROLL+chair.R,z) end

--- 4 fat cushions that follow the back of a man lying in it. Each row is where he touches it, the tilt, its length and how fat it is.
local function back(m)
    for _,v in ipairs{{.615,-.100,4,.260,.13,leather},{.795,-.190,40,.215,.14,leather},{.945,-.385,52,.255,.14,edge},{1.205,-.430,14,.250,.15,edge}} do
        local y,z,tilt,long,fat,c = table.unpack(v)
        local out = vec(0,sin(rad(tilt)),cos(rad(tilt)))
        pad(m,vec(0,y,z)-out*(fat*.53-.014),v[1]>1.1 and .50 or .640,fat,long,c,rx(-tilt)*rx(90),.5)
    end
    local rings = {}
    for i,v in ipairs{{.34,-.235,0,.29,.045},{.36,-.260,0,.325,.070},{.62,-.285,8,.330,.072},{.74,-.375,38,.332,.072},{.84,-.515,50,.330,.072},{.97,-.628,28,.318,.070},{1.17,-.645,4,.285,.062},{1.32,-.615,-10,.240,.050},{1.345,-.608,-10,.17,.020}} do
        local y,z,tilt,w,t = table.unpack(v)
        local ring,R = {},rx(-tilt)
        for j=0,31 do
            local a = 2*pi*j/32
            local s,k = sin(a),cos(a)
            ring[j+1] = vec(0,y,z)+R*vec(w*(s<0 and -1 or 1)*math.abs(s)^.42,0,t*(k<0 and -1 or 1)*math.abs(k)^.42)
        end
        rings[i] = ring
    end
    m:rings(rings,shade,"grain",.7,SKIN,{3,2})
end

--- The footrest on its folding steel arms, held out level.
local function rest(m)
    pad(m,{0,.452,.655},.560,.085,.430,leather,rx(-3),.4)
    pad(m,{0,.405,.405},.560,.070,.110,shade,rx(-3),.4)
    m:box({0,.405,.655},{.50,.022,.38},"3a2a26","elm",2,WOOD)
    for _,s in ipairs(sides) do
        m:tube({{s*.23,.24,.30},{s*.23,.395,.60}},.013,"8b8d92","metal",7,.5,STEEL)
        m:tube({{s*.23,.36,.30},{s*.23,.26,.47},{s*.23,.392,.78}},.013,"a3a5a8","metal",7,.5,STEEL)
        m:ball({s*.243,.26,.47},.019,"6b6d72","metal",8,.6,STEEL)
    end
end

--- One arm. The roll on top runs front to back and ends in a round face with a button.
local function arm(m,s,worn)
    local x,y,r = s*chair.ARM,chair.ROLL,chair.R
    m:lathe({x,0,0},{{.085,0,0},{.085,.070,.385},{.13,.078,.395},{y-.09,.080,.395},{y-.04,.070,.385},{y-.04,0,0}},leather,"grain",24,.6,SKIN,{4,1},nil,nil,nil,.3)
    m:tube({{x,y-.012,-.375},{x,y-.005,-.30},{x,y,0},{x,y,.33},{x,y-.005,.385}},{.060,r-.005,r-.002,r,.074},worn and shade or edge,"grain",18,.6,SKIN,{4,1})
    m:tube({{x,y-.005,.372},{x,y-.005,.400}},{.071,.060},worn and leather or edge,"grain",18,.6,SKIN)
    m:ball({x,y-.005,.400},{.014,.014,.010},"d2a04e","metal",10,.6,STEEL)
    for i=-3,3 do m:ball({x+s*.081,.18+.058*(i+3),.372},{.006,.006,.006},"c08f45","metal",6,.6,STEEL) end
end

--- What 4,000 evenings did to the right arm. Leather, then foam, then bare polished wood with the grain along the arm.
local function worn(m)
    local x,y = -chair.ARM,chair.ROLL
    local random = rng(6005)
    local function patch(w,z0,z1,lift,c,tex,mat,rough,tile)
        local half,count = {},26
        for i=0,count do
            local u = i/count
            half[i] = w*(sin(pi*clip(u,.015,.985))^.38)*(1+rough*random:uniform(-1,1))
        end
        local rings = {}
        for j=0,16 do
            local k,ring = 1-j/8,{}
            for i=0,count do
                local a = half[i]*k
                ring[#ring+1] = {x+(chair.R+lift)*sin(a),y+(chair.R+lift)*cos(a),z0+(z1-z0)*i/count}
            end
            for i=count,0,-1 do
                local a = half[i]*k
                ring[#ring+1] = {x+.070*sin(a),y+.070*cos(a),z0+(z1-z0)*i/count}
            end
            rings[j+1] = ring
        end
        m:rings(rings,c,tex,.7,mat,tile)
    end
    patch(1.42,-.335,.350,.0015,"3f2016","grain",SKIN,.09,{1,3})
    patch(1.26,-.315,.335,.0035,pale,"plaster",WOOD,.10,{1,3})
    patch(1.08,-.290,.315,.0060,wood,"elm",WOOD,.03,{.5,2})
    patch(.62,-.225,.250,.0072,"eab877","elm",WOOD,.02,{.5,2})
    for i=1,14 do
        local s = i%2==0 and 1 or -1
        local z = -.30+.62*(i/15)+random:uniform(-.01,.01)
        local a = s*random:uniform(1.22,1.38)
        local o = vec(x+.093*sin(a),y+.093*cos(a),z)
        m:tube({o,o+vec(s*.010,.003,random:uniform(-.012,.012)),o+vec(s*.020,-.004,random:uniform(-.02,.02))},{.004,.003,.001},pale,"cloth",5,.6,WOOD)
    end
end

--- Where the bottle stands, on the outside of the right arm near the front.
chair.CUP = vec(-chair.ARM-.142,.560,.255)

local function holder(m)
    local c = chair.CUP
    m:lathe(c,{{-.006,0,0},{-.006,.047,.047},{.004,.050,.050},{.004,0,0}},"4a3a34","metal",16,.5,STEEL)
    for _,y in ipairs{.018,.070} do
        local ring = {}
        for i=0,20 do ring[i+1] = c+vec(.052*cos(i*pi/10),y,.052*sin(i*pi/10)) end
        m:tube(ring,.0055,"b98a48","metal",7,.5,STEEL,nil,nil,false)
    end
    for i=0,3 do
        local a = pi*(i/2+.25)
        m:tube({c+vec(.052*cos(a),0,.052*sin(a)),c+vec(.052*cos(a),.072,.052*sin(a))},.0045,"b98a48","metal",6,.5,STEEL)
    end
    m:box(c+vec(.062,.030,0),{.05,.060,.034},"5a4038","metal",2,STEEL)
end

--- 2 slats behind the backrest hold the sign over the sitter's head.
chair.SIGN = {at=vec(0,1.835,-.800),w=1.10,h=.846,tilt=-4}

local function slats(m)
    for _,s in ipairs(sides) do
        m:tube({vec(s*.27,.90,-.700),vec(s*.27,1.36,-.806),chair.SIGN.at+rx(chair.SIGN.tilt)*vec(s*.27,.33,-.030)},.017,"9c6b3c","elm",6,.5,WOOD)
    end
end

--- The board itself, in its own space. X to the reader's right, Y up, facing +Z.
function chair.board(m,name,w,h)
    m:box({0,0,-.006},{w,h,.012},"a8763f","cloth",3,WOOD)
    m:hang(name,w,h,{0,0,.0008},false,WOOD)
end

--- The price, around its own middle.
function chair.sign(m)
    local s = chair.SIGN
    chair.board(m,"price",s.w,s.h)
    for _,k in ipairs(sides) do
        m:box({k*.27,s.h*.5-.034,.003},{.13,.05,.004},"d9d2bd","cloth",3,WOOD,nil,rz(4*k))
    end
end

function chair.build(m)
    m:part("goonchair",function()
        m:lathe({0,0,0},{{.075,0,0},{.075,.335,.34},{.10,.345,.355},{.33,.345,.355},{.36,.33,.34},{.36,0,0}},shade,"grain",24,.6,SKIN,{4,1},nil,nil,nil,.32)
        for _,s in ipairs(sides) do
            for _,z in ipairs{-.26,.27} do m:box({s*.33,.040,z},{.07,.08,.07},"2f1a14","elm",2,WOOD) end
        end
        pad(m,{0,.420,.055},.655,.165,.660,leather,rx(-4),.4)
        stitch(m,{-.30,.505,.055},{.30,.505,.055})
        back(m)
        rest(m)
        arm(m,1,false)
        arm(m,-1,true)
        worn(m)
        holder(m)
        slats(m)
    end)
end

return chair
