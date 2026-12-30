--- The mob's big dark house. Its desk inside, then its front with the coupe waiting in the drive.
local d = require("house.drawing")
local prop = require("things")
local night = {
    DESK={top=.760,near=-.10,far=-.98}, SHEET=vec(.012,.7635,-.395), CHAIR=vec(0,0,-1.42),
    HOUSE=-6.40, PANE={x=-.06,y=3.02,w=1.86,h=1.98}, SCALE=1.50, INK="331a16", SLEEVE=74
}
local sides = {-1,1}
local tau = 2*pi
local WOOD,LEATHER,STONE,PANE,SKY,GRAVEL,LEAF = 73,74,75,76,77,78,79

local function box(m,x,y,z,w,h,b,c,tex,mat,tile)
    m:box({x,y,z},{w,h,b},c,tex or "plaster",tile or 1.1,mat or STONE)
end

function night.maps(maps)
    local p = d.page(512,512,"77705f")
    local random = rng(6330)
    for i=1,2400 do
        local x,y,r = random:uniform(5,507),random:uniform(5,507),random:uniform(1.6,5.2)
        p:ellipse({x-r,y-.7*r,x+r,y+.7*r},random:choice{"8f8775","6a6353","a39a86","5d5749","857c69"})
    end
    maps.drive = p:grain(4,.05)
    local w = d.page(256,512,"4a1f26")
    for j=0,8 do for i=0,4 do
        local x,y = i*64+(j%2)*32-16,j*64
        w:ellipse({x-15,y-22,x+15,y+22},nil,"6b3036",4)
        w:ellipse({x-6,y-9,x+6,y+9},"6b3036")
    end end
    maps.damask = w:grain(3,.05)
end

--- A dark study with 1 pool of light on the desk. We sit where the interviewer sits.
function night.study(m)
    local t = night.DESK
    local z,l = (t.near+t.far)/2,t.near-t.far
    m:box({0,t.top-.020,z},{1.90,.040,l},"5b2f1c","elm",1.4,WOOD)
    m:box({0,t.top+.0005,z+.02},{1.30,.003,l-.16},"2f4a37","cloth",2,LEATHER)
    m:box({0,t.top-.40,t.far+.03},{1.80,.72,.05},"43220f","elm",1.4,WOOD)
    m:quad({{-2.6,0,.8},{2.6,0,.8},{2.6,0,-3.3},{-2.6,0,-3.3}},"3b1c18","cloth",{5,5},nil,WOOD)
    m:quad({{-2.6,1.05,-3.3},{2.6,1.05,-3.3},{2.6,3.4,-3.3},{-2.6,3.4,-3.3}},"ffffff","damask",{5,2.3},nil,WOOD)
    m:box({0,.52,-3.28},{5.2,1.06,.06},"4a2715","elm",1.2,WOOD)
    m:box({0,1.07,-3.25},{5.2,.05,.09},"6b3b20","elm",1.2,WOOD)
    for i=-3,3 do m:box({i*.74,.55,-3.24},{.60,.74,.03},"57301b","elm",1.2,WOOD) end
    for _,s in ipairs(sides) do
        m:box({s*1.18,2.02,-3.25},{.74,.98,.05},"a9762f","metal",1.2,prop.BRASS)
        m:box({s*1.18,2.02,-3.222},{.60,.84,.02},"1b1512","grain",2,WOOD)
        m:ball({s*1.18,2.14,-3.215},{.13,.17,.02},"8a5a3c","grain",16,.4,WOOD)
        m:ball({s*1.18,1.80,-3.215},{.25,.20,.02},"30303a","cloth",16,.4,WOOD)
        m:ball({s*1.18,2.30,-3.212},{.16,.075,.02},"3a2c26","cloth",14,.4,WOOD)
    end
    m:at(night.CHAIR,identity(),function()
        m:box({0,.42,.02},{.56,.10,.52},"5a1e22","cloth",2,LEATHER)
        m:lathe({0,.44,-.26},{{0,.29,.075},{.55,.31,.080},{.72,.27,.075},{.80,.17,.060},{.83,0,0}},"5a1e22","cloth",26,.5,LEATHER)
        for i=0,10 do
            local a = pi*(i/10)
            m:ball({.285*cos(a),1.00+.225*sin(a),-.185},.0095,"d9a94a","metal",7,.6,prop.BRASS)
        end
    end)
end

--- 1 floor above the drive with a single lit window in it.
local function facade(m)
    local z,w = night.HOUSE,night.PANE
    local l,r,b,t = w.x-w.w/2,w.x+w.w/2,w.y-w.h/2,w.y+w.h/2
    local stone,trim = "8b8494","a59caa"
    local top = 4.52
    box(m,(-6+l)/2,top/2,z-.15,l+6,top,.30,stone)
    box(m,(6+r)/2,top/2,z-.15,6-r,top,.30,stone)
    box(m,w.x,b/2,z-.15,w.w,b,.30,stone)
    box(m,w.x,(t+top)/2,z-.15,w.w,top-t,.30,stone)
    box(m,0,top+.10,z+.02,12.4,.22,.56,trim)
    box(m,0,top-.06,z+.02,12.2,.12,.30,trim)
    box(m,0,1.66,z+.03,12.2,.13,.16,trim)
    for _,s in ipairs(sides) do
        box(m,w.x+s*(w.w/2+.085),w.y,z+.03,.17,w.h+.30,.14,trim)
        for i=0,5 do box(m,s*2.98,.35+.76*i,z+.02,.50,.62,.10,trim) end
    end
    box(m,w.x,t+.15,z+.05,w.w+.56,.22,.22,trim)
    box(m,w.x,b-.09,z+.09,w.w+.50,.12,.32,trim)
    box(m,w.x,.62,z+.02,1.20,1.24,.08,"3a2c33","elm")
    m:quad({{-7,top+.18,z+.28},{7,top+.18,z+.28},{5,6.35,z-3.4},{-5,6.35,z-3.4}},"5a4a55","rib",{18,5},nil,STONE)
    for _,s in ipairs(sides) do
        box(m,s*2.05,6.15,z-2.2,.52,1.30,.52,"77606a")
        box(m,s*2.05,6.84,z-2.2,.66,.12,.66,trim)
    end
end

--- The blind, lit from behind. Everything on it is a shadow.
function night.blind(m)
    local w,z = night.PANE,night.HOUSE
    local x0,x1,y0,y1 = w.x-w.w/2,w.x+w.w/2,w.y-w.h/2,w.y+w.h/2
    m:quad({{x0,y0,z-.20},{x1,y0,z-.20},{x1,y1,z-.20},{x0,y1,z-.20}},"ffffff","flat",{1,1},nil,PANE)
end

local function garden(m)
    m:quad({{-9,0,7},{9,0,7},{9,0,night.HOUSE-.1},{-9,0,night.HOUSE-.1}},"ffffff","drive",{8,6},nil,GRAVEL)
    local random = rng(6331)
    for _,s in ipairs(sides) do
        m:box({s*2.62,.42,-2.4},{.80,.86,7.0},"33452f","cloth",2,LEAF)
        for i=1,46 do
            m:ball({s*random:uniform(2.20,2.98),random:uniform(.62,.92),random:uniform(-5.7,1.0)},{random:uniform(.13,.23),random:uniform(.10,.17),random:uniform(.13,.23)},random:choice{"3c5036","2f422c","465c3d"},"cloth",8,.8,LEAF)
        end
        m:lathe({s*2.10,0,-5.70},{{0,.16,.16},{.10,.20,.20},{.34,.26,.26},{.40,.28,.28},{.42,.24,.24}},"8b8494","plaster",14,.4,STONE)
        m:lathe({s*2.10,.36,-5.70},{{0,.20,.20},{.30,.29,.29},{.80,.23,.23},{1.35,.10,.10},{1.62,0,0}},"33472f","cloth",12,.8,LEAF)
    end
end

function night.drive(m)
    m:quad({{-30,-3,-28},{30,-3,-28},{30,22,-28},{-30,22,-28}},"ffffff","flat",{1,1},nil,SKY)
    facade(m)
    night.blind(m)
    garden(m)
end

--- Draw a shape as a shadow on the blind. X and Y are metres from the middle of the sill, larger than life.
function night.cast(m,x,y,size,draw)
    local w = night.PANE
    local s = size or night.SCALE
    m:at({w.x+x,w.y-w.h/2+y,night.HOUSE-.17},mat({s,0,0},{0,s,0},{0,0,.012}),draw)
end

local INK = night.INK

--- A man in the audience, seen as a shadow. He leans towards the middle and his hat says who he is.
function night.listener(m,kind,lean,nod)
    m:at({0,0,0},rz(lean),function()
        m:lathe({0,0,0},{{-.60,.30,.1},{-.20,.27,.1},{-.02,.24,.1},{.05,.19,.1},{.09,.09,.1},{.15,.065,.1}},INK,"flat",20,.2,-1)
        m:at({0,.165,0},rz(nod or 0),function()
            m:ball({0,.085,0},{.088,.112,.1},INK,"flat",18,.2,-1)
            if kind=="fur" then
                m:lathe({0,.120,0},{{-.02,.118,.1},{.045,.128,.1},{.115,.112,.1},{.135,.05,.1},{.14,0,0}},INK,"flat",18,.2,-1)
                for _,s in ipairs(sides) do m:ball({s*.108,.100,0},{.030,.062,.1},INK,"flat",10,.2,-1) end
            elseif kind=="cap" then
                m:ball({.012,.166,0},{.122,.044,.1},INK,"flat",18,.2,-1)
                m:ball({.105,.146,0},{.052,.013,.1},INK,"flat",12,.2,-1)
            elseif kind=="brim" then
                m:lathe({0,.140,0},{{0,.168,.1},{.012,.170,.1},{.016,.108,.1},{.095,.096,.1},{.105,.060,.1},{.098,0,0}},INK,"flat",22,.2,-1)
            elseif kind=="big" then
                m:ball({0,.050,0},{.110,.098,.1},INK,"flat",16,.2,-1)
            end
        end)
    end)
end

--- Marv's shadow from his own pose, with his hair and the wire of his earpiece.
function night.shadow(m,p)
    local H,R,S,C,P = p.H,p.R.head,p.S,p.C,p.P
    local function lump(x,y,z,a,b) m:ball(H+R*vec(x,y,z),{a,b,a},INK,"flat",14,.2,-1) end
    lump(0,-.010,.010,.084,.112)
    lump(0,-.075,.030,.062,.062)
    lump(0,.095,-.010,.104,.052)
    lump(.052,.108,.020,.062,.046)
    lump(-.056,.104,.018,.060,.048)
    lump(-.012,.130,.010,.068,.034)
    for _,s in ipairs(sides) do lump(s*.090,.055,-.015,.030,.050) lump(s*.093,-.012,-.010,.017,.030) end
    m:tube({H+R*vec(0,-.070,-.010),S+C*vec(0,.030,0)},{.062,.070},INK,"flat",12,.2,-1)
    m:hoops({{P.root+vec(0,-.10,0),p.R.root,.180,.13},{P.root+vec(0,.06,0),p.R.root,.176,.13},{mix(P.root,S,.55),C,.172,.13},{S+C*vec(0,-.140,0),C,.186,.13},{S+C*vec(0,-.030,0),C,.186,.12},{S+C*vec(0,.035,0),C,.120,.10},{S+C*vec(0,.060,0),C,.070,.07}},INK,"flat",22,.2,-1)
    for side,s in pairs{L=1,R=-1} do
        local sh,el,w = P["upperarm01."..side],P["lowerarm01."..side],P["wrist."..side]
        m:tube({sh-C*vec(.050*s,-.010,0),sh,mix(sh,el,.5),el,mix(el,w,.5),w},{.062,.064,.055,.049,.043,.030},INK,"flat",12,.2,-1)
        local palm,tip = P["finger3-1."..side],P["finger3-2."..side]
        m:tube({w,mix(w,palm,.62),palm,tip},{.030,.037,.034,.020},INK,"flat",12,.2,-1)
        m:ball(tip,{.019,.024,.02},INK,"flat",10,.2,-1)
    end
end

return night
