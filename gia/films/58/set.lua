local d = require("house.drawing")
local lights = require("house.lights")
local t = require("terminal")
local prop = require("things")
local b = require("blocking")
local gail = require("gail")

local morning = {cool={.63,.62,.67},warm={.55,.45,.32},sun={-.46,.66,.60},haze={.98,.90,.78,.35},far={5,26},sky={.80,.86,.90},car={1,1,1},street=0}
local counter = {cool={.62,.61,.67},warm={.50,.41,.30},sun={-.42,.70,-.58},haze={0,0,0,0},far={5,26},sky={.80,.86,.90},car={1,1,1},street=0}
local above = {cool={.60,.60,.66},warm={.54,.46,.36},sun={-.42,.34,.84},haze={0,0,0,0},far={5,26},sky={.2,.22,.25},car={1,1,1},street=0}
local side = {cool={.63,.62,.67},warm={.55,.45,.32},sun={-.70,.60,-.38},haze={.98,.90,.78,.35},far={5,26},sky={.80,.86,.90},car={1,1,1},street=0}
local out = {cool={.60,.61,.70},warm={.72,.55,.36},sun={-.52,.60,.60},haze={.90,.80,.70,.40},far={8,60},sky={.60,.76,.90},car={1.02,1,1},street=0}

local set = {
    paint="look.glsl", pose=b.pose, street=true,
    light={plate=above,chute=above,hall=morning,front=morning,desk=counter,across=side,kerb=out}
}

------------------------------------------------------------------ places

--- The bodies lie still in this place and the camera rides with the machine, so the picture moves past them.
local function chute(m)
    m:quad({{-.64,-3.0,-.172},{.64,-3.0,-.172},{.64,3.6,-.172},{-.64,3.6,-.172}},"ffffff","rubber",{1.1,5.6},nil,30)
end

set.sets = {
    plate=function(m) m:quad({{-.58,-1.031,0},{.58,-1.031,0},{.58,1.031,0},{-.58,1.031,0}},"ffffff","plate",{1,1},nil,prop.PLATE) end,
    chute=chute,
    hall=function(m) t.hall(m,0,4.02) end,
    front=function(m) t.hall(m,2.6,3.32) t.counter(m) end,
    desk=function(m) t.wall(m) t.counter(m) t.desk_things(m) end,
    across=function(m) t.across(m) end,
    kerb=function(m) t.kerb(m) end
}

function set.maps()
    local maps = {}
    t.maps(maps)
    prop.maps(maps)
    return maps
end

function set.values(f)
    return {jaw=b.jaw(f),scan=f/110,glow=b.group(f)=="desk" and 1 or 0}
end

function set.car(f)
    local g = b.group(f)
    if g~="car" and g~="kerb" then return end
    local c = b.car(f)
    -- No windshield while we look through it, so the 2 faces stay clear.
    if g=="car" then c.omit = {"glass_fixed"} end
    return c
end

------------------------------------------------------------------ what moves

--- Everything that belongs to the machine: its lid, the rubber strips, the rails and the floor under it.
local function machine(m,E)
    m:quad({{-3,E-5,-.62},{3,E-5,-.62},{3,E+5,-.62},{-3,E+5,-.62}},"ffffff","tiles",{3.2,5.4},nil,30)
    for _,s in ipairs{-1,1} do
        m:box({s*.700,E-1.6,-.135},{.110,3.4,.14},t.CREAM,"metal",1)
        m:box({s*.700,E-1.6,-.058},{.050,3.4,.030},t.ORANGE,"metal",1)
        for i=0,11 do m:ball({s*.735,E-.12-i*.27,-.062},{.012,.012,.008},"77838a","metal",8,.8) end
    end
    -- The lid seen from above, with a striped lip.
    m:box({0,E+1.30,.36},{1.62,2.56,.40},t.CREAM,"metal",1)
    m:box({0,E+.055,.575},{1.62,.100,.030},"ffffff","hazard",1)
    m:box({0,E+.70,.585},{1.10,.84,.030},t.TEAL,"metal",1)
    t.panel(m,0,E+.42,.6035,1.02,.250,"xray")
    for _,s in ipairs{-1,1} do for _,y in ipairs{.17,1.05} do m:ball({s*.735,E+y,.565},{.020,.020,.010},"8b979b","metal",10,.8) end end
    m:ball({-.66,E+.42,.585},{.034,.034,.020},"61e08a","grain",16,.8,-1)
    -- Rubber strips. Where somebody is underneath they ride up over him and lie down on his way out.
    local L,top = .56,.40
    for i=0,15 do
        local x = -.600+i*.080
        local near = math.min(math.abs(x+.285),math.abs(x-.285))
        local body = 1-ease(near,.17,.30)
        local under = ease(E,.02,.20)*(1-ease(E,1.86,2.02))
        local high = mix(-.165,.175-.55*near*near*4,body*under)
        local out = mix(.03,.44+.02*sin(i*2.4)+.012*sin(E*31+i*1.7),body*under)
        local list = {}
        for k=0,6 do
            local u = k/6
            local y = E+.02-out*(1-(1-u)^1.6)
            local z = top+(high+.012-top)*(u^1.25)
            list[k+1] = {{x-.0375,y,z},{x+.0375,y,z}}
        end
        for k=1,6 do
            local a,c = list[k],list[k+1]
            m:quad({c[1],c[2],a[2],a[1]},i%2==0 and "343a41" or "2a2f35","grain")
        end
        m:box({x,list[7][1][2],list[7][1][3]},{.075,.008,.010},"4b525a","grain",1)
    end
end

function set.moving(m,f)
    local shot = d.shot(f)
    local g = b.group(f)
    if g=="chute" then machine(m,b.edge(f)) end
    if shot.set=="desk" then
        t.board(m,f>=b.at("shot.board.start")+7)
        if shot.id~="board" then
            local o,turn = b.screen(f)
            m:at(o,ry(0),function() prop.screen(m,turn) end)
        end
    end
    if shot.id=="badge" or shot.id=="choose" then
        local o,turn = b.badge(f)
        m:at(o,turn,function() prop.badge(m) end)
    end
    if shot.id=="cuff" then
        local spy,gus = d.pose("S",f),d.pose("G",f)
        local time = f-b.at("shot.cuff.start")
        local a,A = b.cuff_on(spy,"L",b.OUT.S)
        local c,C = b.cuff_on(gus,"R",b.OUT.G)
        m:at(a,A,function() prop.cuff(m,.0440,1-ease(time,b.CLICK[1]-4,b.CLICK[1])) end)
        m:at(c,C,function() prop.cuff(m,.0415,1-ease(time,b.CLICK[2]-4,b.CLICK[2])) end)
        prop.chain(m,a+A*vec(.0,-.004,.050),c+C*vec(.0,.006,.048),.030)
        -- Only his hands and his white cuffs are in the picture.
        for _,side in ipairs{"L","R"} do
            m:hands("G",gus,side)
            local el,w = gus.P["lowerarm01."..side],gus.P["wrist."..side]
            prop.sleeve(m,el,w,side=="L" and 1.03 or .92)
        end
    end
    if shot.id=="bag" then
        local o,R = b.folder(f)
        m:at(o,R,function() prop.folder(m) end)
        m:at({-.030,1.115,.475},rx(-82)*rz(4),function() gail.bag(m,.55) end)
    end
    if shot.id=="kerb" then
        local spy,gus = d.pose("S",f),d.pose("G",f)
        local a,A = b.cuff_on(spy,"L",vec(0,.2,1))
        local c,C = b.cuff_on(gus,"R",vec(0,.2,1))
        m:at(a,A,function() prop.cuff(m,.0430,0) end)
        m:at(c,C,function() prop.cuff(m,.0440,0) end)
        prop.chain(m,a+A*vec(.048,0,0),c+C*vec(.050,0,0),.012,1.9)
        b.crowd(m,f)
    end
    if shot.id=="ride" then b.crowd(m,f) end
end

--- One round drop from under the hat. It hangs for a moment at her temple, then rolls down the plastic.
local function sweat(m,p,f)
    local t = f-b.at("shot.sweat.start")
    if t<4 then return end
    local y = keys(t,{{4,.066},{16,.050},{24,.044},{44,-.050},{58,-.092}})
    local size = keys(t,{{4,.35},{12,1},{58,1}})
    local r = keys(y,{{-.122,.071},{-.104,.088},{-.082,.100},{-.054,.107},{-.022,.110},{.014,.110},{.050,.107},{.080,.097}})
    local x = math.min(.074+.003*sin(y*50),r*.94)
    local z = math.sqrt(math.max(0,r*r-x*x))
    local out = norm(vec(x,0,z))
    m:at(p.H+p.R.head*(vec(x,y,z*.985+.004)),p.R.head*ry(math.deg(math.atan(out[1],out[3]))),function()
        m:lathe({0,0,0},{{-.0125*size,0,0},{-.0112*size,.0056*size,.0040*size},{-.0070*size,.0092*size,.0062*size},{-.0010*size,.0098*size,.0066*size},{.0060*size,.0070*size,.0050*size},{.0125*size,.0034*size,.0028*size},{.0180*size,0,0}},"ffffff","flat",20,.95,77)
    end)
end

function set.details(k,m,p)
    local f = p.frame
    if k=="M" then
        m:earpiece(p)
        if b.group(f)=="car" then local c = b.car(f) m:belt(p,1,c.pos,c.rot) end
    elseif k=="D" and b.group(f)=="car" then
        local c = b.car(f)
        gail.strap(m,p,-1,c.pos,c.rot)
    elseif k=="S" and b.shot(f)=="sweat" then sweat(m,p,f) end
end

return set
