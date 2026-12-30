--- The airport: the machine and its belt, the hall behind it, the counter and the kerb outside.
local d = require("house.drawing")
local t = {BELT=.46, TOP=1.04, FRONT=.42, BACK=1.02}
local sides = {-1,1}
local CREAM,PEACH,TEAL,DEEP,ORANGE,STEEL = "f1e3c8","eec39a","2f7f86","1f4c55","e8752f","aeb9b8"
t.TEAL,t.DEEP,t.ORANGE,t.CREAM = TEAL,DEEP,ORANGE,CREAM

function t.maps(maps)
    -- Big pale floor tiles.
    local p = d.page(768,768,"d8ccba")
    local random = rng(31)
    for i=0,3 do for j=0,3 do
        local k = random:uniform(-.05,.05)
        local c = col("d8ccba")*(1+k)*255
        p:rectangle({i*192+2,j*192+2,i*192+189,j*192+189},string.format("%02x%02x%02x",math.floor(clip(c[1],0,255)),math.floor(clip(c[2],0,255)),math.floor(clip(c[3],0,255))))
    end end
    for i=1,900 do
        local x,y,r = random:uniform(5,763),random:uniform(5,763),random:uniform(1.2,3.8)
        p:ellipse({x-r,y-r,x+r,y+r},random:choice{"c2b199","e8dfd0","b79f83","cbb8a2"})
    end
    maps.tiles = p:grain(32,.03)
    -- The dark rubber of the belt.
    p = d.page(512,512,"3b3f45")
    for i=0,7 do p:rectangle({0,i*64,512,i*64+5},"2a2d32") p:rectangle({0,i*64+6,512,i*64+9},"50555c") end
    maps.rubber = p:grain(33,.07)
    p = d.page(512,64,"f0b429")
    for i=-1,9 do p:polygon({{i*64,64},{i*64+32,64},{i*64+64,0},{i*64+32,0}},"262a2e") end
    maps.hazard = p:grain(34,.05)
    -- Signs.
    p = d.page(900,220,DEEP)
    p:rectangle({10,10,889,209},nil,"f2dfb8",6)
    p:text("X-RAY",290,114,"fff1cf",150) p:rounded_rectangle({590,40,850,180},22,ORANGE) p:text("LANE 2",720,112,"fff6e2",72)
    maps.xray = p:grain(35,.04)
    p = d.page(1400,240,DEEP)
    p:rounded_rectangle({40,44,196,196},22,ORANGE) p:text("5",118,122,"fff6e2",140)
    p:text("CHECK IN",620,124,"fff1cf",150) p:polygon({{1130,60},{1230,120},{1130,180}},"f2c14a")
    maps.checkin = p:grain(36,.04)
    p = d.page(1500,250,DEEP)
    p:text("DEPARTURES",690,128,"fff1cf",176) p:polygon({{1300,196},{1300,120},{1262,120},{1340,48},{1418,120},{1380,120},{1380,196}},"f2c14a")
    maps.departures = p:grain(37,.04)
    -- The board over the counter, before and after.
    for i,v in ipairs{{"wait","ON TIME","ffd98a"},{"board","BOARDING","8dffae"}} do
        p = d.page(760,700,"10181d")
        p:rectangle({0,0,760,120},ORANGE) p:text("FLIGHT 58",225,63,"fff6e2",74) p:text("GATE 9",605,63,"fff6e2",62)
        p:text("LISBON",380,255,"f6efdc",150)
        if i==2 then p:rounded_rectangle({24,400,736,650},26,"1d6b41") end
        p:text(v[2],380,528,v[3],i==2 and 122 or 116)
        maps[v[1]] = p:image()
    end
    -- Morning outside the glass, with the tail of an aircraft.
    p = d.page(1120,630,"9fc9e6")
    local top,low = col("7fb7de"),col("ffe3bd")
    for y=0,628,4 do
        local c = mix(top,low,(y/630)^1.35)*255
        p:rectangle({0,y,1120,y+4},string.format("%02x%02x%02x",math.floor(c[1]),math.floor(c[2]),math.floor(c[3])))
    end
    for i=1,12 do
        local x,y,w = random:uniform(0,1120),random:uniform(84,330),random:uniform(63,168)
        for j=0,6 do
            local a,q = x+w*(j/6-.5),y-11*sin(pi*j/6)+random:uniform(-4,4)
            local r = w*(.10+.10*sin(pi*(j+.4)/7))
            p:ellipse({a-r*1.5,q-r*.62,a+r*1.5,q+r*.45},"fff3df")
        end
    end
    p:rectangle({0,448,1120,630},"b9b3a6")
    p:rectangle({0,448,1120,456},"8fa07c")
    p:rectangle({0,532,1120,540},"f3d77a")
    local function plane(points,x,ink)
        local list = {}
        for i,v in ipairs(points) do list[i] = {(x+v[1])*.7,v[2]*.7} end
        p:polygon(list,ink)
    end
    for i=0,2 do
        local x = 90+i*560
        plane({{40,640},{20,560},{440,560},{500,610},{480,640}},x,"f7f1e4")
        plane({{20,575},{-30,400},{50,400},{120,565}},x,i%2==0 and ORANGE or TEAL)
        for k=0,9 do p:ellipse({(x+150+k*27)*.7,412,(x+162+k*27)*.7,421},"567a8c") end
        plane({{170,620},{90,690},{130,690},{280,622}},x,"d9d2c3")
    end
    maps.apron = p:grain(38,.03)
    p = d.page(1024,512,"8fc0e2")
    top,low = col("6fb0de"),col("fff0d2")
    for y=0,508,4 do
        local c = mix(top,low,(y/512)^1.5)*255
        p:rectangle({0,y,1024,y+4},string.format("%02x%02x%02x",math.floor(c[1]),math.floor(c[2]),math.floor(c[3])))
    end
    for i=1,9 do
        local x,y,w = random:uniform(0,1024),random:uniform(60,330),random:uniform(80,200)
        for j=0,6 do
            local a,q = x+w*(j/6-.5),y-13*sin(pi*j/6)+random:uniform(-5,5)
            local r = w*(.10+.10*sin(pi*(j+.4)/7))
            for _,s in ipairs{-1024,0,1024} do p:ellipse({a-r*1.4+s,q-r*.6,a+r*1.4+s,q+r*.42},"fff6e6") end
        end
    end
    maps.heaven = p:grain(39,.03)
end

local function box(m,x,y,z,w,h,b,c,tex,n) m:box({x,y,z},{w,h,b},c,tex or "plaster",1.4,n or 0) end
local function panel(m,x,y,z,w,h,tex,n)
    m:quad({{x-w/2,y-h/2,z},{x+w/2,y-h/2,z},{x+w/2,y+h/2,z},{x-w/2,y+h/2,z}},"ffffff",tex,{1,1},nil,n or 0)
end
t.panel = panel

------------------------------------------------------------------ the machine

--- One rubber strip of the curtain. It hangs from the top of the opening.
local function curtain(m,z,top,low)
    for i=0,11 do
        local x = -.418+i*.076
        m:box({x,(top+low)/2,z+.006*(i%2)},{.070,top-low,.007},i%2==0 and "2c3137" or "363c43","grain",1)
    end
end

--- The belt runs along Z and ends at z=0. The machine starts 1.15 behind it.
function t.machine(m)
    local B = t.BELT
    m:box({0,B-.025,-.60},{.86,.05,1.20},"3b3f45","rubber",1)
    m:quad({{-.43,B+.001,0},{.43,B+.001,0},{.43,B+.001,-1.2},{-.43,B+.001,-1.2}},"ffffff","rubber",{1,1.4})
    m:tube({{-.43,B-.045,.004},{.43,B-.045,.004}},.046,"3b3f45","rubber",14,.8)
    for _,s in ipairs(sides) do
        box(m,s*.485,B-.030,-.58,.085,.105,1.24,STEEL,"metal")
        box(m,s*.485,B+.030,-.58,.055,.024,1.24,ORANGE,"metal")
        for _,z in ipairs{-.10,-.95} do box(m,s*.47,.19,z,.07,.38,.07,"77838a","metal") box(m,s*.47,.015,z,.14,.03,.14,"4c565c","metal") end
    end
    box(m,0,.30,-.58,.80,.20,1.06,"8b979b","metal")
    -- The body.
    local z0,z1 = -1.15,-3.05
    local zc,len = (z0+z1)/2,z0-z1
    box(m,0,.21,zc,1.30,.42,len,DEEP,"metal")
    for _,s in ipairs(sides) do box(m,s*.555,.93,zc,.19,1.04,len,CREAM,"metal") end
    box(m,0,1.36,zc,1.30,.22,len,CREAM,"metal")
    box(m,0,1.49,zc,1.34,.05,len+.04,TEAL,"metal")
    box(m,0,.86,z0-.42,.92,.80,.04,"14181b")
    m:box({0,1.225,z0+.012},{.98,.055,.030},"ffffff","hazard",1)
    for _,s in ipairs(sides) do m:box({s*.487,.85,z0+.012},{.040,.72,.026},"f0b429","metal",1) end
    curtain(m,z0-.015,1.215,.50)
    for _,s in ipairs(sides) do
        box(m,s*.555,1.05,z0+.014,.10,.16,.02,"2a3338","metal")
        m:ball({s*.555,1.085,z0+.030},.020,s>0 and "61e08a" or "ff6a4d","grain",12,.8,-1)
        m:ball({s*.555,1.020,z0+.030},.016,"c3202c","metal",12,.8)
    end
    -- The sign on its 2 posts.
    for _,s in ipairs(sides) do m:tube({{s*.44,1.50,-1.40},{s*.44,1.74,-1.40}},.020,"5b676d","metal",10,.6) end
    box(m,0,1.880,-1.40,1.16,.300,.060,DEEP,"metal")
    panel(m,0,1.880,-1.366,1.12,.274,"xray")
end

------------------------------------------------------------------ the hall

local function window_wall(m,z,from,to)
    local w = to-from
    local x = (from+to)/2
    panel(m,x,2.55,z-.6,w,4.6,"apron",-1)
    box(m,x,.26,z,w,.52,.30,PEACH) box(m,x,.54,z+.02,w,.05,.40,CREAM)
    box(m,x,4.72,z,w,.50,.40,CREAM)
    for i=0,math.floor(w/1.5+.5) do box(m,from+i*1.5,2.5,z,.09,4.1,.14,"f7efe0","metal") end
    for _,y in ipairs{1.72,3.30} do box(m,x,y,z+.01,w,.055,.10,"f7efe0","metal") end
end

local function bench(m)
    for i=-2,2 do
        m:box({i*.56,.44,0},{.50,.05,.46},TEAL,"cloth",1) m:box({i*.56,.72,-.23},{.50,.46,.05},TEAL,"cloth",1,0,nil,rx(-9))
    end
    box(m,0,.36,0,2.8,.05,.08,"77838a","metal")
    for _,s in ipairs(sides) do box(m,s*1.1,.18,0,.05,.36,.40,"77838a","metal") end
end

local function plant(m)
    m:lathe({0,0,0},{{0,.19,.19},{.42,.24,.24},{.46,.25,.25},{.46,.22,.22},{.43,0,0}},ORANGE,"plaster",18,.7)
    local random = rng(8)
    for i=1,15 do
        local a,h = i*2.399,random:uniform(.7,1.35)
        local r = random:uniform(.18,.46)
        m:tube({{.04*sin(a),.44,.04*cos(a)},{r*.55*sin(a),.44+h*.62,r*.55*cos(a)},{r*1.25*sin(a),.44+h*.80,r*1.25*cos(a)}},{.012,.052,.004},random:choice{"4f7f45","5e9150","3f6c3b"},"cloth",6,.7)
    end
end

local function post(m)
    m:lathe({0,0,0},{{0,.17,.17},{.02,.17,.17},{.045,.05,.05},{.06,.026,.026},{.92,.026,.026},{.94,.036,.036},{.98,.036,.036},{.98,0,0}},"4b575e","metal",16,.6)
end

--- The floor and everything behind the trio. The machine stands `back` metres away.
function t.hall(m,back,high)
    local y = high or 3.32
    m:quad({{-14,0,7},{14,0,7},{14,0,-12},{-14,0,-12}},"ffffff","tiles",{11.7,7.9},nil,30)
    window_wall(m,-10.2,-13.5,13.5)
    box(m,0,4.98,-4,28,.10,14,"f4ead6")
    for i=-4,4 do for j=0,2 do m:box({i*2.6,4.90,-1.5-j*3.6},{1.7,.04,.34},"fff6df","grain",1,-1) end end
    for _,x in ipairs{-3.1,3.1} do
        m:lathe({x,0,-6.4},{{0,.36,.36},{.16,.36,.36},{.18,.30,.30},{4.92,.30,.30}},CREAM,"plaster",20,.6)
        m:lathe({x,0,-6.4},{{1.30,.306,.306},{1.52,.306,.306}},ORANGE,"plaster",20,.6)
    end
    m:at({-2.4,0,-8.6},ry(0),function() m:part("bench",bench) end) m:at({1.5,0,-8.6},ry(0),function() m:part("bench",bench) end)
    m:at({-4.3,0,-6.9},ry(0),function() m:part("plant",plant) end) m:at({2.15,0,-5.7},ry(0),function() m:part("plant",plant) end)
    -- A queue rope on both sides of the machine.
    for _,s in ipairs(sides) do
        for i=0,3 do m:at({s*1.75,0,-1.5-i*1.35},ry(0),function() m:part("post",post) end) end
        box(m,s*1.75,.90,-3.52,.012,.055,4.05,ORANGE,"cloth")
    end
    -- The hanging sign.
    for _,s in ipairs(sides) do m:tube({{s*1.2,4.9,-5.2},{s*1.2,y+.30,-5.2}},.018,"5b676d","metal",8,.6) end
    box(m,0,y,-5.2,3.30,.60,.10,DEEP,"metal") panel(m,0,y,-5.145,3.24,.555,"checkin")
    m:at({0,0,-(back or 0)},ry(0),function() m:part("machine",t.machine) end)
end

------------------------------------------------------------------ the counter

--- The counter itself. People stand on its -Z side, the clerk on its +Z side.
function t.counter(m)
    local z0,z1,y = t.FRONT,t.BACK,t.TOP
    box(m,0,y*.5-.02,(z0+z1)/2+.03,3.6,y-.05,z1-z0-.10,CREAM)
    box(m,0,.09,z0+.05,3.6,.18,.06,DEEP)
    for i=-3,3 do box(m,i*.60,.60,z0+.075,.52,.74,.025,i%2==0 and TEAL or "3b8f95","plaster") end
    m:box({0,y-.02,(z0+z1)/2},{3.72,.045,z1-z0+.06},"b9835a","lacquer",1.2)
    box(m,0,y-.055,z0-.012,3.72,.030,.030,ORANGE,"metal")
end

--- What stands on it.
function t.desk_things(m)
    local y = t.TOP+.003
    m:box({.40,y+.010,.88},{.36,.018,.135},"3a444a","grain",1)
    m:quad({{.225,y+.0205,.815},{.225,y+.0205,.945},{.575,y+.0205,.945},{.575,y+.0205,.815}},"ffffff","keys",nil,nil,0,{{1,1},{1,0},{0,0},{0,1}})
    m:lathe({.80,y,.62},{{0,.042,.042},{.095,.046,.046},{.095,.040,.040},{.080,0,0}},"d2543f","plaster",16,.7)
    for i,v in ipairs{{-.012,.10,"f2c14a"},{.014,.115,"2f7f86"},{.004,.12,"20282d"}} do m:tube({{.80+v[1],y+.06,.62},{.80+v[1]*2.4,y+.06+v[2],.612}},.0042,v[3],"grain",7,.6) end
    for i=0,3 do m:box({.98+.004*i,y+.004+.004*i,.70},{.19,.003,.08},"ffffff","pass",1) end
end

--- The wall behind the clerk, with the board over her head.
function t.wall(m)
    m:quad({{8,0,-6},{8,0,3},{-8,0,3},{-8,0,-6}},"ffffff","tiles",{6.7,3.75},nil,30)
    box(m,0,2.4,3.02,14,4.8,.10,PEACH)
    box(m,0,.55,2.95,14,1.10,.06,TEAL)
    box(m,0,1.13,2.94,14,.06,.09,CREAM)
    for i=-6,6 do box(m,i*1.02,2.95,2.955,.035,3.5,.03,"e2ae82") end
    box(m,0,4.80,1.0,14,.10,5,"f4ead6")
    for i=-2,2 do m:box({i*1.7,4.72,1.6},{1.2,.04,.32},"fff6df","grain",1,-1) end
    -- A steel door and a hatch for bags.
    box(m,-1.75,1.05,2.94,.98,2.10,.05,"8b979b","metal") box(m,-1.75,1.05,2.915,.86,1.98,.03,"aab5b6","metal")
    box(m,-1.42,1.05,2.88,.05,.24,.05,"4b575e","metal")
    box(m,1.65,.86,2.93,1.10,.86,.06,DEEP,"metal")
    for i=0,9 do m:box({1.18+i*.105,.84,2.89+.006*(i%2)},{.098,.76,.008},i%2==0 and "2c3137" or "363c43","grain",1) end
    -- The frame of the board.
    for _,s in ipairs(sides) do m:tube({{-.10+s*.40,2.85,2.12},{-.10+s*.40,4.75,2.12}},.020,"5b676d","metal",8,.6) end
    box(m,-.10,2.423,2.14,1.02,.95,.09,"2a3338","metal")
end

--- The face of the board. `on` is false until it changes.
function t.board(m,on)
    m:quad({{.37,1.99,2.09},{-.57,1.99,2.09},{-.57,2.856,2.09},{.37,2.856,2.09}},"ffffff",on and "board" or "wait",{1,1},nil,-1)
end

--- The hall seen from Gus's side. X runs away from us.
function t.across(m)
    m:quad({{-5,0,6},{12,0,6},{12,0,-7},{-5,0,-7}},"ffffff","tiles",{7.1,5.4},nil,30)
    m:at({9.2,0,0},ry(-90),function() window_wall(m,0,-7.5,7.5) end)
    box(m,4,4.98,0,18,.10,14,"f4ead6")
    for i=0,3 do m:box({1.4+i*2.4,4.90,-.6},{.34,.04,3.4},"fff6df","grain",1,-1) end
    m:lathe({5.6,0,-2.5},{{0,.36,.36},{.16,.36,.36},{.18,.30,.30},{4.92,.30,.30}},CREAM,"plaster",20,.6)
    m:lathe({5.6,0,-2.5},{{1.30,.306,.306},{1.52,.306,.306}},ORANGE,"plaster",20,.6)
    m:at({7.6,0,.6},ry(-90),function() m:part("bench",bench) end)
    m:at({4.4,0,-1.55},ry(0),function() m:part("plant",plant) end)
    for i=0,2 do m:at({2.6+i*1.3,0,-.95},ry(0),function() m:part("post",post) end) end
    box(m,3.9,.90,-.95,2.6,.055,.012,ORANGE,"cloth")
    for _,s in ipairs(sides) do m:tube({{3.0,4.9,-.25+s*.5},{3.0,3.05,-.25+s*.5}},.018,"5b676d","metal",8,.6) end
    box(m,3.0,2.66,-.25,.09,1.02,1.10,"2a3338","metal")
    m:quad({{2.945,2.20,-.75},{2.945,2.20,.25},{2.945,3.12,.25},{2.945,3.12,-.75}},"ffffff","board",{1,1},nil,-1)
    m:at({0,0,0},ry(0),function() t.counter(m) end)
end

------------------------------------------------------------------ outside

--- The kerb. The road runs along X in front of the building.
function t.kerb(m)
    m:quad({{-30,0,12},{30,0,12},{30,0,-1.15},{-30,0,-1.15}},"8b8b8f","grain",{60,13},nil,30)
    box(m,0,.060,-3.2,60,.12,4.1,"cdbfab") box(m,0,.066,-1.20,60,.135,.16,"f1e3c8")
    for i=-12,12 do box(m,i*1.3,.137,-1.20,.65,.004,.162,"e8b33a","grain") end
    for i=-8,8 do m:box({i*3.2,.003,3.1},{1.7,.004,.12},"f3e6c4","grain",1) end
    -- The front of the terminal: glass between columns under a deep canopy.
    box(m,0,2.2,-5.45,60,4.4,.10,"6f98a5","metal")
    for i=-9,9 do
        local x = i*1.62
        m:box({x,1.75,-5.38},{1.46,2.7,.04},i%3==0 and "ffdca6" or "bcd6da","grain",1,i%3==0 and -1 or 0)
        box(m,x+.81,1.9,-5.33,.12,3.6,.16,"f7efe0","metal")
        box(m,x,.36,-5.34,1.5,.12,.12,"f7efe0","metal")
        box(m,x,2.38,-5.34,1.5,.07,.10,"f7efe0","metal")
    end
    for i=-3,3 do
        m:lathe({i*4.4+1.0,.12,-2.6},{{0,.27,.27},{.14,.27,.27},{.16,.20,.20},{3.6,.20,.20}},CREAM,"plaster",18,.6)
        m:lathe({i*4.4+1.0,.12,-2.6},{{1.10,.206,.206},{1.30,.206,.206}},ORANGE,"plaster",18,.6)
    end
    box(m,0,3.92,-3.3,60,.34,4.6,CREAM) box(m,0,3.92,-1.03,60,.44,.10,ORANGE)
    for i=-6,6 do m:box({i*2.2,3.738,-2.9},{1.5,.03,.24},"fff6df","grain",1,-1) end
    box(m,-.135,2.86,-1.62,1.80,.355,.10,DEEP,"metal") panel(m,-.135,2.86,-1.565,1.76,.294,"departures")
    for _,s in ipairs(sides) do m:tube({{-.135+s*.74,3.03,-1.62},{-.135+s*.74,3.78,-1.62}},.020,"5b676d","metal",8,.6) end
    -- A gantry over the road says the same to the drivers.
    for _,z in ipairs{-3.0,3.3} do m:tube({{10.6,0,z},{10.6,4.9,z}},.075,"77838a","metal",10,.6) end
    m:tube({{10.6,4.8,-3.0},{10.6,4.8,3.3}},.060,"77838a","metal",10,.6)
    m:at({10.45,3.85,.60},ry(-90),function() box(m,0,0,-.05,3.10,.63,.10,DEEP,"metal") panel(m,0,0,.004,3.02,.516,"departures") end)
    m:at({-2.05,.12,-3.7},ry(0),function() m:part("plant",plant) end)
    -- The upper floor and the sky.
    box(m,0,5.6,-5.2,60,3.1,1.0,PEACH)
    m:quad({{-34,3,-16},{34,3,-16},{34,20,-16},{-34,20,-16}},"ffffff","heaven",{1,1},nil,-1)
end

--- What we see from the front of the coupe: the road behind it and the terminal along its side.
function t.behind(m) end

return t
