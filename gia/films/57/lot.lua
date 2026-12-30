--- The lot behind the agency. The back wall faces the car's passenger side.
local d = require("house.drawing")
local lot = {WALL=-4.1, DOOR=1.12}
local sides = {-1,1}

local stone,trim,teal,deep = "e3bd9b","c99d7c","1f5a60","143d44"

local function box(m,x,y,z,w,h,b,c,tex,n)
    m:box({x,y,z},{w,h,b},c,tex or "plaster",1.4,n or 0)
end

local function panel(m,x,y,z,w,h,tex,n)
    m:quad({{x-w/2,y-h/2,z},{x+w/2,y-h/2,z},{x+w/2,y+h/2,z},{x-w/2,y+h/2,z}},"ffffff",tex,{1,1},nil,n or 0)
end

--- Letter the door, the sign and one long painted sky.
function lot.maps(maps)
    local p = d.page(1040,176,deep)
    p:rectangle({9,9,1030,166},nil,"d8c391",4)
    p:text("SPECIAL AGENTS",520,90,"fff3d4",104,nil,"mm","Aileron")
    maps.agents = p:grain(5)
    p = d.page(420,190,"f3e7c9")
    p:rectangle({8,8,411,181},nil,"1b2a30",7)
    p:text("LAB",210,98,"16242a",150)
    maps.lab = p:grain(6)
    p = d.page(1024,512,"7fb0d6")
    local top,low = col("6ea6d2"),col("f6dcbb")
    for y=0,511,4 do
        local u = (y/511)^1.7
        local c = mix(top,low,u)
        p:rectangle({0,y,1023,y+4},string.format("%02x%02x%02x",math.floor(c[1]*255),math.floor(c[2]*255),math.floor(c[3]*255)))
    end
    local random = rng(57)
    for i=1,9 do
        local x,y,w = random:uniform(0,1024),random:uniform(90,372),random:uniform(80,210)
        for j=0,6 do
            local a,b = x+w*(j/6-.5),y-14*sin(pi*j/6)+random:uniform(-6,6)
            local r = w*(.10+.10*sin(pi*(j+.4)/7))
            for _,s in ipairs{-1024,0,1024} do
                p:ellipse({a-r*1.5+s,b-r*.62+7,a+r*1.5+s,b+r*.55+7},"e9c9b0")
            end
        end
        for j=0,6 do
            local a,b = x+w*(j/6-.5),y-14*sin(pi*j/6)+random:uniform(-6,6)
            local r = w*(.10+.10*sin(pi*(j+.4)/7))
            for _,s in ipairs{-1024,0,1024} do
                p:ellipse({a-r*1.4+s,b-r*.62,a+r*1.4+s,b+r*.4},"fbeeda")
            end
        end
    end
    maps.heaven = p:noise(rng(5),.03)
end

local function shutter(m,x,y)
    box(m,x,y,.05,1.42,1.62,.12,trim)
    box(m,x,y,.075,1.18,1.38,.1,"2b3f49","metal")
    for i=-3,3 do box(m,x+i*.165,y,.17,.026,1.4,.026,"26343b","metal") end
    for _,s in ipairs{-.5,0,.5} do box(m,x,y+s,.17,1.2,.03,.03,"26343b","metal") end
    box(m,x,y-.86,.14,1.56,.1,.3,stone)
end

--- A steel door in a steel frame, with rivets, a push bar and the lab's plate at eye level.
local function door(m)
    box(m,0,1.09,.02,1.24,2.28,.14,"47575d","metal")
    box(m,0,1.06,.075,1.02,2.12,.08,"7d9297","metal")
    for _,y in ipairs{.33,2.02} do box(m,0,y,.12,.9,.05,.02,"5d7278","metal") end
    box(m,0,.17,.121,.94,.22,.012,"a9b4b2","metal")
    for _,s in ipairs(sides) do
        for i=0,5 do m:ball({s*.45,.42+i*.3,.119},.014,"b7c3c1","metal",6,.6) end
    end
    panel(m,0,1.63,.129,.72,.326,"lab")
    box(m,0,1.63,.12,.75,.356,.012,"2b3a40","metal")
    box(m,0,1.02,.17,.8,.055,.05,"c7a35e","metal")
    for _,s in ipairs(sides) do box(m,s*.36,1.02,.145,.05,.09,.06,"8d7440","metal") end
    box(m,0,2.3,.2,1.5,.07,.46,deep,"metal")
    box(m,0,.04,.42,1.7,.08,.8,"b49a86")
end

local function sign(m)
    box(m,0,2.72,.09,2.62,.52,.14,deep,"elm")
    panel(m,0,2.72,.165,2.5,.423,"agents")
    for _,s in ipairs(sides) do
        m:tube({{s*.8,3.02,.06},{s*.8,3.16,.2},{s*.8,3.13,.42},{s*.8,3.06,.46}},.018,"2a3338","metal",7,.6)
        m:tube({{s*.8,3.09,.45},{s*.8,3.0,.47}},{.03,.085},"cfa862","metal",10,.5)
    end
end

--- The back wall in its own space, x to the viewer's right and z out into the lot.
local function agency(m)
    local w = 10.6
    local mid = .15
    box(m,mid,3.1,-.7,w,6.2,1.4,stone)
    box(m,mid,.3,.02,w+.04,.6,.1,"b98f74")
    box(m,mid,.63,.03,w+.06,.07,.14,trim)
    box(m,mid,3.42,.04,w+.06,.2,.2,trim)
    box(m,mid,6.24,.06,w+.3,.26,.5,trim)
    for _,x in ipairs{-3.7,3.45} do shutter(m,x,1.95) end
    for _,x in ipairs{-3.7,-1.25,1.25,3.45} do shutter(m,x,4.75) end
    m:tube({{2.05,6.1,.12},{2.05,.1,.12}},.055,teal,"metal",9,.6)
    for _,y in ipairs{.8,2.35,3.9,5.4} do box(m,2.05,y,.11,.17,.05,.15,deep,"metal") end
    m:at({-2.15,.62,.42},function()
        box(m,0,0,0,.92,.72,.62,"cdbfa6","metal")
        for i=-4,4 do box(m,0,i*.07,.316,.78,.03,.02,"8f8570","metal") end
        m:tube({{.3,.36,-.1},{.3,2.1,-.32},{.3,2.3,-.46}},.03,"a98c62","metal",7,.6)
    end)
    m:at({3.15,0,.62},function()
        for i,row in ipairs{{0,.24,.7,.48,.56,"a87546"},{.1,.68,.52,.4,.46,"bd8a55"}} do
            box(m,row[1],row[2],0,row[3],row[4],row[5],row[6],"elm")
            for _,s in ipairs(sides) do box(m,row[1],row[2]+s*row[4]*.36,.01,row[3]+.03,.05,row[5]+.03,"7f5330","elm") end
        end
    end)
    door(m)
    sign(m)
end

--- Low wall and hedge at each end of the lot, then a line of roofs well under the horizon.
local function edges(m)
    for _,s in ipairs(sides) do
        for i=-7,7 do box(m,3.4*i,.46,s*12.4,3.38,.92,.34,i%2==0 and "d3a98a" or "cda283") end
        box(m,0,.96,s*12.4,52,.1,.46,trim)
        local random = rng(20+s)
        for i=-15,15 do
            m:ball({1.65*i+random:uniform(-.3,.3),.86+random:uniform(0,.12),s*14.1},
                {1.2,random:uniform(.5,.66),.8},random:choice{"5b7a41","4c6b3b","6c8a49"},"cloth",8,.75)
        end
        for i=-9,9 do
            box(m,5.2*i+random:uniform(-1,1),.6,s*44,4.4,1.2+random:uniform(0,.8),2,
                random:choice{"b98d79","a9808a","c49b7e"})
        end
    end
    for i=-4,4 do box(m,12.6,.5,3.4*i,.34,1,3.38,i%2==0 and "d3a98a" or "cda283") end
    box(m,12.6,1.03,0,.46,.1,30,trim)
    local random = rng(9)
    for i=-9,9 do
        box(m,44,.9,5*i,2,1.6+random:uniform(0,1.6),4.4,random:choice{"b98d79","a9808a","c49b7e"})
    end
end

function lot.build(m)
    m:quad({{-60,0,60},{60,0,60},{60,0,-60},{-60,0,-60}},"8d8580","grain",{150,150},nil,30)
    for i=-2,3 do box(m,-1.98+i*3.02+(i>0 and .5 or 0),.004,.1,.1,.008,5.3,"efe2bf","grain",30) end
    box(m,-3.2,.003,1.1,.9,.006,.09,"efe2bf","grain",30)
    m:at({lot.WALL,0,lot.DOOR},ry(90),function() agency(m) end)
    edges(m)
    for i=0,3 do
        m:at({0,0,0},ry(90*i),function()
            m:quad({{-58,-6,-57.9},{58,-6,-57.9},{58,38,-57.9},{-58,38,-57.9}},"ffffff","heaven",{1,1},nil,-1)
        end)
    end
end

return lot
