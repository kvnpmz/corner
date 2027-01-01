local h={}
local coal="182030"
local gold="edad40"
local edge="ffdc77"
local steel="70848d"
local umber="492832"
local function rim(m,p,r,girth,c,n)
    local z=p[3]
    local path={}
    for i=0,n do
        local t=2*pi*i/n
        path[i+1]={p[1]+r*cos(t),p[2]+r*sin(t),z}
    end
    m:tube(path,girth,c,"metal",7)
end
local function lock(m)
    m:box({0,0,-.32},{2.24,2.77,.62},"223844","metal")
    m:box({0,-.13,.017},{2.106,2.117,.102},"587181","metal")
    m:box({0,-.13,.07},{1.97,2.017,.064},"274659","metal")
    m:hang("lock",1.84,.371,{0,1.14,.02},false,-1)
    m:at({0,-.127,.089},function()
        for i,a in ipairs{{.944,0,coal},{.893,.048,"98a898"},{.774,.071,"355267"},{.689,.11,"657d87"},{.51,.14,"213340"}} do
            m:tube({{0,0,a[2]},{0,0,a[2]+.077}},a[1],a[3],"metal",30)
        end
        for i=1,20 do
            m:at(O,rz(i*18),function()
                m:ball({0,.823,.134},.038,"253444","metal",6)
                if i%2==0 then
                    m:box({0,.626,.193},{.126,.207,.069},"b6b69f","metal")
                    m:box({0,.599,.231},{.035,.13,.014},"485765","metal")
                    m:box({0,.218,.313},{.065,.391,.063},"dfa44e","metal")
                end
            end)
        end
        rim(m,{0,0,.321},.366,.048,edge,24)
        m:tube({{0,0,.173},{0,0,.38}},.151,gold,"metal",10)
        m:ball({0,0,.361},.092,"b5602f","metal",6)
    end)
    for _,y in ipairs{-.8,.531} do
        m:box({-.84,y,.188},{.451,.173,.151},steel,"metal")
        m:tube({{-1.01,y-.178,.227},{-1.01,y+.178,.227}},.087,"cc984c","metal",8)
    end
end
local function beam(m)
    for _,y in ipairs{-.79,-2.71} do
        m:box({0,y,-.18},{.266,.178,1.74},"835137","elm",.72)
        m:box({0,y,.656},{.294,.201,.12},"362632","metal")
        m:ball({0,y,.724},.042,"aa8655","metal",6)
    end
    m:box({0,-1.85,-.342},{.217,2.77,.326},"794935","elm")
    m:at({.363,-1.046,-.321},rz(50),function()
        m:box(O,{.17,1.18,.189},"916342","elm")
    end)
    m:tube({{.54,-.52,.138},{.54,-.85,.138}},.024,coal,"metal",6)
    m:lathe({.54,-.97,.138},{{0,0},{.01,.221},{.096,.099},{.16,.03},{.16,0}},"ae6026","metal",10)
    m:ball({.54,-1.038,.138},{.073,.109,.073},"ffdf81","grain",7,1,-1)
end
function h.build(m)
    local r=rng(8699)
    m:box({-6,-1.76,-1.12},{34,3.08,.445},"302130","plaster")
    m:box({-6,-2.07,-.93},{34,3.5,.98},"382331","plaster",1.27)
    for i=-23,9 do
        for j=1,5 do
            local y=-.206-j*.5
            local c=r:choice{"633c3b","492d34","49232c","56303a","533139","5b393c"}
            m:box({i+j%2*.5,y,.343},{.978,.461,.475},c,"plaster",1.5)
        end
        if i%3==0 then m:at({i,0,1.011},beam) end
    end
    m:box({-6,-4.907,.02},{34,3.6,4},"452333","plaster",1.7)
    m:box({-6,-.452,1.462},{34,.146,.934},"3d2430","elm")
    for i=-61,22 do
        local x=i*.33
        for _,y in ipairs{-.463,-3.22,-3.72,-4.32,-4.9,-5.36} do
            local p=vec(x+r:uniform(-.136,.12),y+r:uniform(-.103,.087),r:uniform(1.78,1.986))
            m:at(p,rz(r:uniform(-21,21)),function()
                m:ball(O,{r:uniform(.21,.57),y> -1 and .129 or r:uniform(.165,.467),.133},r:choice{"663436","854937","512833","6e3730","573039"},"plaster",5,.71)
            end)
        end
        if i%2==1 then
            m:ball({x,-3.077,1.912},{r:uniform(.07,.184),r:uniform(.031,.114),.095},r:choice{"99745f","bd7a51","7b4535"},"plaster",5)
        end
    end
    for j=0,1 do
        local y=-.414+j*.087
        m:tube({{-23,y,2.007},{10,y,2.007}},.032,j==0 and "af7244" or "4e5559","metal",7)
        for x=-22,8,2 do m:tube({{x,y,2.007},{x+.091,y,2.007}},.053,"ca9258","metal",7) end
    end
    m:at({-1.285,-1.877,.66},lock)
    for j=-3,3 do
        m:box({1.023+.424*j,-3.179,2.33},{.422,.148,1.412},j%2==0 and "563731" or "63382c","elm")
        m:ball({1.023+.424*j,-3.11,2.944},.038,"473337","metal",6)
    end
    m:box({1.023,-3.283,3.015},{3.088,.202,.157},"453437","metal")
    for i=0,6 do m:ball({-.238+.417*i,-3.284,3.094},.036,"9f6439","metal",6) end
end
--- Brass listening trumpet, with a dark throat and a rolled rim.
local function trumpet(m)
    m:lathe(O,{{-.247,.082},{-.12,.071},{.052,.084},{.272,.128},{.469,.225},{.58,.36},{.634,.487},{.662,.512},{.694,.506},{.697,.471}},gold,"metal",19,.85)
    m:lathe(O,{{.697,.471},{.625,.333},{.559,.219},{.447,.126},{.3,.057},{.211,0}},"733022","metal",19,.83)
    m:lathe(O,{{.697,.481},{.672,.437},{.647,.386}},"ffc158","metal",19)
    m:at({0,.68,0},rx(90),function() rim(m,O,.499,.032,edge,20) end)
    for i=0,7 do
        m:at(O,ry(i*45),function()
            m:tube({{0,.086,.08},{0,.291,.13},{0,.471,.223},{0,.584,.36},{0,.675,.51}},.009,"ffdf81","metal",5)
        end)
    end
    for _,y in ipairs{-.18,.026,.175} do
        m:tube({{0,y,0},{0,y+.037,0}},y<.08 and .097 or .119,edge,"metal",10)
    end
    m:box({0,-.327,0},{.093,.337,.057},"985121","metal")
    m:box({0,-.486,0},{.238,.129,.046},"e06833","metal")
end
local function auger(m)
    m:at(O,rz(90),function()
        m:lathe(O,{{0,0},{0,.308},{.077,.308},{.816,.017},{.828,0}},"94a4aa","metal",16)
        for i=0,27 do
            local a=i*2*pi*3/27
            local t=i/28
            local b=a+.71
            local r=.36*(1-t)
            m:tube({{cos(a)*r,.025+.765*t,sin(a)*r},{cos(b)*(r-.0128),.025+.765*(t+1/28),sin(b)*(r-.0128)}},.052-.042*t,"2d3946","metal",6)
        end
        for i=0,3 do
            m:tube({{0,-.093*i,0},{0,.052-.093*i,0}},.265,i%2==0 and "ac532a" or "ffc340","metal",11)
        end
    end)
end
local function cradle(m)
    m:box({.084,0,0},{.57,.585,.487},"bf4028","metal")
    m:box({.081,0,.247},{.412,.391,.036},"f08b32","metal")
    for y=-2,2 do m:box({.053,y*.067,.275},{.241,.032,.012},"602838","metal") end
    m:tube({{.026,-.48,0},{.026,1.19,0}},.069,coal,"metal",10)
    for _,y in ipairs{.35,.83,1.099} do
        m:tube({{.026,y,0},{.026,y+.131,0}},.102,gold,"metal",10)
    end
    m:tube({{.296,.225,0},{.382,.471,0},{.581,.471,0}},.046,"606574","metal",7)
    m:tube({{.509,.471,-.232},{.509,.471,.223}},.045,"cfa05c","metal",8)
end
local function axle(m)
    m:tube({{0,0,-.33},{0,0,.33}},.062,"54535a","metal",8)
    for _,z in ipairs{-.27,.27} do
        m:tube({{0,0,z-.05},{0,0,z+.05}},.206,coal,"metal",12)
        m:tube({{0,0,z-.052},{0,0,z+.052}},.122,"c46935","metal",8)
        m:box({0,0,z+.055},{.196,.038,.012},"ffbf62","metal")
    end
end
h.cradle=cradle
h.auger=auger
h.trumpet=trumpet
h.axle=axle
return h
