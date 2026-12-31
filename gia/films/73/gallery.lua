local d=require("house.drawing")
local fair=require("fair")
local bird=require("mallard")
local g={}
local brass,blue,red,cream,ink="e7a53c","235684","c22c31","ffe5aa","352333"
g.light={cool={.652,.64,.735},warm={.684,.469,.292},sun={-.57,.72,.48},
    sky={.18,.175,.351},haze={.305,.218,.321,.45},far={3.52,8},car={1,1,1},street=0}
local art=require("midway")
g.maps,g.range,g.stall=art.maps,art.range,art.stall
local function disc(m)
    m:box({0,.212,0},{.037,.424,.03},brass,"metal")
    m:box({0,.159,.016},{.017,.288,.004},"88412a","elm")
    m:ball({0,.205,.023},.01,cream,"metal",9)
    for i,c in ipairs{ink,brass,red,cream,red,cream,red} do
        local radius=({.14,.136,.126,.112,.086,.058,.033})[i]
        m:tube({{0,.42,.009+i*.004},{0,.42,.021+i*.004}},radius,c,"grain",30)
    end
end
local function prize(m)
    m:box({0,-.041,0},{.399,.082,.158},"81361e","elm")
    m:box({0,-.04,0},{.405,.06,.16},"432328","elm")
    for _,y in ipairs{-.01,-.075} do m:box({0,y,0},{.407,.006,.164},brass,"metal") end
    m:at({0,-.041,-.082},ry(180),function()
        m:hang("prize",.204,.069,O,false,-1)
    end)
    m:part("mallard",bird.carve)
end
local function streak(m)
    m:tube({{-.147,0,0},{-.025,0,0}},.0175,"95372a","elm")
    m:tube({{-.129,0,0},{-.049,0,0}},.0185,"ffb72c","elm")
    m:tube({{-.044,0,0},{-.024,0,0},{-.009,0,0},{0,0,0}},{.019,.022,.042,.043},"e83424","grain",16)
    m:tube({{-.178,0,0},{-.13,0,0}},{.037,.014},blue,"elm",10)
    for i=-1,1 do
        local y=.026*i
        m:tube({{-.336+.04*i*i,y,0},{-.184,y,0}},{.0004,.005},i==0 and "fffedf" or "ffea89","flat",6,.6,-1)
    end
end
local function whack(m,x,f)
    local t=f/7
    if t<0 or t>=1 then return end
    for i=1,8 do
        local u=vec(cos(i*pi/4+.23),sin(i*pi/4+.23),0)
        local c=vec(x,0,.139)
        m:tube({c+u*(.046+.139*t),c+u*(.147+.046*t)},{.014*(1-t),.001},"ffffdd","flat",5,.6,-1)
    end
end
local function coil(m,c,r)
    local a=vec(-.009,-.413,0)
    local path={}
    for n=0,60 do
        local u=n/60
        path[#path+1]=mix(a,c,u)+vec(.039*cos(10*pi*u),0,.039*sin(10*pi*u))
    end
    m:tube({a,c},.017,ink,"metal",9)
    m:tube(path,.0078,brass,"metal",7)
    m:at(c,r,function()
        m:lathe(O,{{-.014,.065},{-.007,.081},{0,.081},{0,0}},brass,"metal",18)
        m:part("mallard",bird.carve)
    end)
end
function g.moving(m,f,id)
    if id=="cork" then
        local a,r=fair.prop(f)
        m:at(a,r,function() d.pistol(fair.fire,.91)(m,f) end)
    elseif id=="trophy" then
        local a,r=fair.base(f)
        m:at(a,r,prize)
    else
        m:at(fair.target(0,0,0),ry(-90),function()
            for _,s in ipairs{-1,1} do
                local t=s<0 and fair.left or fair.right
                m:at({s*fair.width,-.42,0},rx(fair.fall(f,t)),function() m:part("disc",disc) end)
            end
            local a,r=fair.dodge(f)
            coil(m,a,r)
            if f>=fair.flight and f<=1246 then
                whack(m,-fair.width,f-fair.left)
                whack(m,fair.width,f-fair.right)
                m:at({fair.dart(f),0,.095},streak)
            end
        end)
    end
end
return g
