local d = require("house.drawing")
local wall = require("house.street").wall
local street = require("street")
local blocking = require("blocking")
local set = {sets=street.avenue,street=true,paint="street.glsl",shadows=true}
local sides = {-1,1}

--- Paint the fifty and the eight checked appointments on the sign-in sheet.
local function paper_maps(maps)
    local p = d.page(416,188,"d0daa1")
    for _,n in ipairs{5,14,19} do p:rectangle({n,n,416-n,188-n},nil,"385438",3) end
    p:ellipse({102,25,314,163},"526844")
    p:text("50",208,91,"faf1bf",127,nil,"mm",true)
    for _,x in ipairs{61,354} do
        p:text("50",x,62,"30533c",50,nil,"mm",true)
        p:text("$",x,126,"5a7e48",48,nil,"mm",true)
    end
    maps.bill = p:image()
    p = d.page(392,545,"ffecca")
    p:rectangle({12,12,380,529},nil,"996748",3)
    p:rectangle({13,13,379,90},"154545")
    p:text("SIGN IN",196,50,"fff3cf",57)
    for j=0,7 do
        local y = 118+51*j
        p:line({14,y+26,378,y+26},"998c6e",2)
        p:text(tostring(31+j),58,y,"753c2e",30)
        p:text("Marv",204,y,"2a3a54",37,nil,"mm",true)
        p:line({307,y,320,y+12,349,y-15},"165159",5)
    end
    p:line({105,92,105,528},"9d795b",3)
    maps.register = p:image()
end

function set.maps()
    local maps = {}
    street.paint_signs(maps)
    paper_maps(maps)
    return maps
end

local function cash(m)
    m:box({0,.034,0},{.17,.076,.001},"a1ab73","grain",5,32)
    wall(m,0,.034,.0006,.17,.075,"ffffff","bill",33)
end

local function sheet(m,f)
    if f>=when("line.rhyme.start+53") then return end
    local shown = false
    for _,who in ipairs(d.shot(f).visible) do
        if who=="G" then shown = true end
    end
    if not shown then return end
    m:box({0,.094,0},{.207,.249,.004},"c29c6d","grain",4,32)
    wall(m,0,.094,.0022,.204,.247,"ffffff","register",33)
    m:at({0,0,-.0022},ry(180),function()
        wall(m,0,.094,0,.204,.247,"ffffff","register",33)
    end)
end

local function tray(m)
    m:box({0,.013,0},{.377,.01,.225},"efe9cf","plaster",3,32)
    m:box({0,.0208,0},{.348,.0056,.198},"eddfbc","cloth",3,32)
    for _,s in ipairs(sides) do
        m:box({.185*s,.019,0},{.009,.026,.225},"93b7b0","metal",2,32)
        m:box({0,.019,.109*s},{.37,.026,.009},"93b7b0","metal",2,32)
    end
end

local function pistol(m)
    m:pistol(0,"prop")
end

local function doorframe(m)
    m:box({0,0,0},{.03,.072,.027},"db807b","metal",2,40,nil,rx(17))
end

set.props = {{"doorframe",doorframe},{"cash",cash},{"tray",tray},{"sheet",sheet},{"pistol",pistol}}

local function distance(f)
    return math.max(0,(f-when("shot.exit.start+16"))/30)^2*2.59
end

function set.car(f)
    local travel = distance(f)
    local angle = blocking.doorangle(f)
    local controls = {door_left=angle,door_right=f>=when("shot.exit.start") and angle*.81 or 0,travel=travel}
    local leaving = f>=when("shot.handle.start")
    return {controls=controls,pos=vec(-.34+travel,0,3.53),rot=ry(90),omit={"glass_L","glass_R"},
        glass=leaving and .81 or "opaque",sky=leaving and {.21,.24,.35} or {.52,.699,.92}}
end

function set.values(f)
    return {distanceRun=distance(f)}
end

function set.pose(k,f)
    if f>=when("shot.exit.start") then
        local car = set.car(f)
        return d.ride(f,k=="G",car.controls,car.pos,car.rot,{smile=k=="M" and -.48 or -.1})
    end
    return d.crew(k,f)
end

--- Curve the welt over the left hip and let the note pass under the seam.
local function pocket(m)
    local edge = {vec(.038,.032,.139),vec(.076,.011,.189),vec(.131,-.011,.219),
        vec(.182,-.014,.215),vec(.221,-.008,.182),vec(.238,.004,.079)}
    local low = {{.045,-.151,.109},{.077,-.179,.147},{.128,-.188,.149},{.177,-.188,.133},{.209,-.178,.113},{.208,-.135,.048}}
    local function shift(y,z)
        local shifted = {}
        for j,v in ipairs(edge) do shifted[j] = v+vec(0,y,z) end
        return shifted
    end
    local roll = shift(-.045,-.003)
    for _,row in ipairs{{edge,roll,.079},{roll,low,.163}} do
        local top,bottom,h = table.unpack(row)
        for i=1,#top-1 do
            m:quad({bottom[i],bottom[i+1],top[i+1],top[i]},"344662","cloth",{.075,h},nil,32)
        end
    end
    m:tube(edge,.0052,"152435","cloth",8,.8,32)
    m:tube(shift(-.006,.003),.0029,"546888","cloth",8,.8,32)
    m:tube(shift(-.012,.003),.001,"a58366","cloth",6,.8,32)
end

local function holster(m)
    m:lathe({0,0,0},{{-.113,0,0},{-.11,.03,.038},{-.091,.037,.055},{.065,.049,.077},
        {.074,.053,.083},{.076,.041,.065},{.031,.038,.06},{.025,0,0}},"4c2721","grain",12,.53,32,nil,nil,nil,nil,.54)
    m:box({0,.01,-.118},{.042,.126,.141},"452323","grain",4,32)
    m:lathe({0,0,0},{{.018,.052,.079},{.054,.053,.079}},"7e432c","grain",12,.58,32,nil,nil,nil,nil,.59)
    m:ball({-.052,.036,.009},.009,"d5a461","metal",8)
    for i=0,8 do m:box({-.052,.025,.013*i-.053},{.002,.0018,.007},"e4ad66","grain",2,32) end
end

function set.details(k,m,p)
    if k=="R" then
        m:at(p.S+p.C*vec(.073,-.104,.16),p.C*ry(15),function()
            m:box({0,0,0},{.076,.028,.004},"f6e3bf","grain",2,33)
            for i,w in ipairs{.024,.033} do m:box({0,.004-.007*(i-1),.003},{w,.003,.002},"274448","grain",2,33) end
        end)
        return
    end
    if k~="M" or p.sit>0 then return end
    local w = p.P["wrist.R"]
    local forearm = w-p.P["lowerarm01.R"]
    m:tube({w-.08*forearm,w,w+.44*(p.P["finger3-1.R"]-w)},{.023,.027,.026},"bb774b","flesh",9,.74,8)
    if p.frame>=35 and p.frame<=77 then
        m:tube({w+.06*forearm,w+.089*forearm},{.035,.031},"24202c","cloth",8,.48,8)
    end
    m:at(p.P.root,p.R.root,pocket)
    if p.frame<74 then m:snapshot("wearer") end
    m:at(p.P.root,p.R.root,function()
        if p.frame>=74 then m:at({-.208,-.024,.113},rx(90)*ry(-90),pistol) end
        m:at({-.208,-.046,.227},holster)
    end)
end

local footTraffic = {news=true,show=true,truth=true,report=true,weapon=true,log=true,goon=true,cost=true,handle=true,drive=true}

function set.moving(m,f)
    local id = d.shot(f).id
    if id=="national" then
        m:walker(4,f,{3.02,0,11.417},142,true)
        m:walker(8,f,{3.59,0,11.60},-105,true)
        m:walker(2,f-274,{2.498,0,10.69},-90,false,39)
    elseif footTraffic[id] then
        for j,v in ipairs{-8,-16,-24,-37,-47,-58} do
            local i = j-1
            local t = f*(i%2==0 and 1 or -1)
            local x = v+(i%2==0 and 0 or 4.3)
            local travel = (.935+.034*(i%5))*(1.14+.097*(i%4))*t/39
            if -32<x+travel and x+travel<-3.4 then
                m:walker(i,f,{x,0,.91+.59*(i%2)},i%2==0 and 90 or -90,false,39)
            end
        end
    end
end

return set
