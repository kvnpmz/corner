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
    local dial=d.page(700,700,"1b2228")
    dial:ellipse({10,10,690,690},"23262b","b9936b",10)
    dial:ellipse({29,29,671,671},nil,"4c4b47",4)
    for i=0,20 do
        local a=(i-10)*.090
        local x,y=sin(a),cos(a)
        local r=i%5==0 and 207 or 238
        dial:line({350+x*r,382-y*r,350+276*x,382-276*y},i<4 and "ed472d" or "f6e4b4",i%5==0 and 17 or 8)
    end
    dial:fit("E",{63,259,168,366},"ff6243")
    dial:fit("F",{534,259,639,366},"f5e2be")
    dial:fit("FUEL",{192,467,508,545},"f5e2be")
    dial:rounded_rectangle({277,562,423,605},15,"78231b","ba7557",5)
    maps.gas=dial:grain(3,.034)
    local clock=d.page(720,234,"141f21")
    clock:fit("12:00",{38,34,526,200},"ffd16d")
    clock:fit("PM",{542,92,680,197},"ffd16d")
    maps.clock=clock:grain(3,.027)
    local page=d.page(640,820,"fbefd8")
    page:fit("2. HOBBIES",{52,36,586,118},"3c2827")
    for i=1,13 do
        local y=96+i*52
        page:line({30,y+16,610,y+16},"8c9c9b",2)
        if i<=9 then
            local x=42
            while x<548 do
                local l=math.min(random:integers(38,149),598-x)
                for j=0,l-5,5 do
                    page:line({x+j,y+random:integers(-2,9),x+j+9,y-random:integers(4,22)},"283b58",4)
                end
                x=x+l+random:integers(14,42)
            end
        end
    end
    maps.notebook=page:grain(3,.03)
end

--- A close view over the wheel. Red leather, brass rings and a clock in the instrument panel.
function night.dashboard(m)
    m:box({0,1,-.049},{.78,.57,.105},"49201d","twill",3,80)
    for _,sign in ipairs(sides) do
        m:box({0,1+sign*.16,.002},{.55,.008,.009},"cf9966","metal",1,66)
        m:box({0,1+sign*.168,.002},{.55,.005,.009},"271719","grain",1,80)
    end
    m:box({0,1.046,.003},{.178,.178,.006},"9e7847","metal",1,66)
    m:box({0,1.046,.006},{.175,.175,.002},"211f22","grain",1,80)
    m:at({0,1.046,0},rx(90),function()
        m:lathe({0,0,0},{{0,.096,.096},{.010,.096,.096},{.015,.091,.091},{.015,.085,.085},{.007,.081,.081}},"bba27b","metal",46,.6,66)
    end)
    local function face(id,y,w,h,z)
        m:quad({{-w,y-h,z},{w,y-h,z},{w,y+h,z},{-w,y+h,z}},"ffffff",id,{1,1},nil,80)
    end
    face("gas",1.046,.084,.084,.0078)
    m:box({0,.908,.004},{.170,.064,.019},"ab8e65","metal",1,66)
    m:box({0,.908,.013},{.162,.057,.009},"221b18","grain",1,80)
    face("clock",.908,.076,.0247,.018)
    for _,sign in ipairs(sides) do
        for _,y in ipairs{.968,1.124} do
            m:ball({sign*.078,y,.008},{.004,.004,.002},"978574","metal",10,.7,66)
            m:box({sign*.078,y,.010},{.005,.0008,.001},"342527","grain",1,80)
        end
    end
end

function night.fuel(t)
    return keys(t,{{0,42},{6,45},{12,57},{16,50},{21,54},{25,52},{31,53}})
end

function night.needle(m,t)
    local angle=night.fuel(t)
    m:at({0,1.038,.011},rz(angle),function()
        m:box({0,.023,0},{.003,.084,.002},"f65d2c","grain",1,80)
        m:ball({0,0,.002},{.010,.010,.004},"ba9d75","metal",15,.65,66)
        m:ball({0,0,.005},{.006,.006,.002},"33363b","grain",12,.45,80)
    end)
    if t>=8 then m:box({0,.990,.009},{.030,.008,.001},"ff4b22","grain",1,80) end
end

--- The pen goes back to the margin and starts a second line.
function night.note(t)
    local line=t>=26 and 1 or 0
    local u=clip((t-line*26)/21)
    local lift=t<26 and ease(t,21,25) or 0
    local x=-.079+.157*(u-lift)+.0013*sin(63*u)
    return vec(x,.766+.019*sin(lift*pi),-.396+line*.018+.0034*sin(78*u+line)*(.86+.34*cos(32*u))+.0011*sin(106*u+line*4))
end

function night.notes(m,t)
    m:at({.012,.765,-.467},rx(-90),function()
        m:box({0,0,-.0012},{.213,.284,.0024},"eee0c2","grain",1,61)
        m:quad({{-.106,-.141,.0002},{.106,-.141,.0002},{.106,.141,.0002},{-.106,.141,.0002}},"ffffff","notebook",{1,1},nil,61)
    end)
    for _,start in ipairs{0,26} do
        if t>start then
            local row={}
            for i=0,math.min(21,t-start)*4 do
                local q=night.note(start+i/4)
                row[#row+1]=vec(q[1],.7656,q[3])
            end
            m:tube(row,.00083,"243754","grain",5,.5,-1)
        end
    end
    for i=1,17 do
        m:at({-.118,.763+.004*i,-.74},ry(7*sin(i*6.63)),function()
            m:box({0,0,0},{.196,.004,.247},i%2==0 and "ddd2bc" or "f6efda","grain",1,61)
            if i==17 then m:quad({{-.098,.0022,.123},{.098,.0022,.123},{.098,.0022,-.123},{-.098,.0022,-.123}},"ffffff","notebook",{1,1},nil,61) end
        end)
    end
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
        m:ball(sh-C*vec(.022*s,.012,0),{.080,.067,.064},INK,"flat",16,.3,-1)
        m:tube({sh-C*vec(.076*s,.024,0),sh,mix(sh,el,.5),el,mix(el,w,.5),w},{.065,.060,.055,.046,.043,.030},INK,"flat",12,.2,-1)
        m:ball(el,.046,INK,"flat",12,.3,-1)
        local palm,tip = P["finger3-1."..side],P["finger3-2."..side]
        m:tube({w,mix(w,palm,.62),palm,tip},{.030,.037,.034,.020},INK,"flat",12,.2,-1)
        m:ball(tip,{.019,.024,.02},INK,"flat",10,.2,-1)
        if side=="R" then
            local a,b=P["finger2-1.R"],P["finger2-3.R"]
            m:tube({palm,a,b,b+norm(b-a)*.025},{.024,.018,.012,.009},INK,"flat",9,.4,-1)
        end
    end
end

return night
