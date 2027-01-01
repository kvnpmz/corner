local d=require("house.drawing")
local B=require("brass")
local H={}
local glass=.514
function H.wipe(f)
    local x,y,turn=keys(f,{{0,-.543,1.345,9},{13,-.524,1.411,-8},{25,-.547,1.374,7},
        {74,-.554,1.401,-6},{140,-.567,1.356,-5},{170,-.548,1.428,-2},
        {183,-.467,1.435,-11},{201,-.264,1.442,-21},{217,-.454,1.411,8},
        {233,-.569,1.388,9},{252,-.567,1.259,14},{280,-.594,1.21,12},
        {337,-.527,1.23,9},{355,-.526,1.25,10}})
    local lower=ease(f,225,271)
    return vec(x,y,glass-.018-.16*lower),rx(-14*lower)*rz(turn)
end
local function wipearm(p,f)
    local o,r=H.wipe(f)
    return d.spec(o+r*vec(0,-.095,-.051),p.C*vec(-.93,-1,-.24),r*Y,r*Z,"flat")
end
local function linen(m)
    local function weave(i,j,z)
        local x=i*.0153
        local y=j*.0174
        local fold=math.max(0,-j-2)
        return vec(x+.005*sin(.7*j+.42*i)+.004*fold*sin(1+i),y+.009*sin(1.19*i-.08*j)-.0013*fold*fold*cos(.66*i),z-.0014*fold*fold+.005*cos(.49*j+1.7*i))
    end
    for j=-7,5 do
        for i=-5,4 do
            local a,b,c,e=weave(i,j,.011),weave(i+1,j,.011),weave(i+1,j+1,.011),weave(i,j+1,.011)
            local shade=({"b73321","e1492c","d2422f","e85b31","ca3c26"})[1+(i+5)%5]
            if j==-5 or j==-3 or i==-4 then shade=j==-3 and "ffdf95" or "ffc578" end
            m:quad({a,b,c,e},shade,"cloth")
            local v=vec(0,0,.021)
            m:quad({a-v,e-v,c-v,b-v},shade,"cloth")
            if i==-5 then m:quad({a,e,e-v,a-v},shade,"cloth") end
            if i==4 then m:quad({b,b-v,c-v,c},shade,"cloth") end
            if j==-7 then m:quad({a,a-v,b-v,b},shade,"cloth") end
            if j==5 then m:quad({c,c-v,e-v,e},shade,"cloth") end
        end
    end
end
local function towel(m) m:part("towel",linen) end
local function lotion(m,f)
    local function smear(x,y,w,h,degrees,i)
        local tx=-.343+x
        local k=1-ease(f,179+120*(tx+.447),184+120*(tx+.447))
        if k<.01 then return end
        m:at({tx,1.455+y,glass+.0003*i},rz(degrees),function()
            m:ball(O,{w*k,h*k,.0016},i%2==0 and "fff3cb" or "ffe8be","grain",8,.14,-1)
            m:ball({-.27*w,.27*h,.0016},{.51*w*k,.55*h*k,.0002},"fffbdf","cloth",7,.18,-1)
        end)
    end
    smear(0,-.025,.046,.042,3,1)
    smear(-.043,-.027,.022,.031,-9,2)
    smear(-.063,-.007,.015,.031,36,3)
    for j=1,4 do
        local x=-.032+(j-1)*.023
        local a=(2.5-j)*7
        local t=({.052,.065,.058,.039})[j]
        smear(x,.021,.0097,.021,a,j+3)
        smear(x-.00088*a,t,.0093,j==4 and .012 or .018,a,j+7)
    end
    smear(.013,-.067,.009,.02,4,10)
    smear(-.019,-.055,.018,.014,0,11)
end
function H.pastry(f)
    local show=ease(f,337,371)
    return vec(.452,1.007+.398*show,.298+.09*show),ry(-19)*rx(7+18*show)*rz(7)
end
local function bake(m)
    m:box({0,-.019,0},{.191,.016,.15},"f2e0ac","plaster",.3)
    m:box({0,-.01,0},{.187,.004,.15},"fff4da","plaster",.2)
    m:ball({0,.014,0},{.081,.029,.069},"db802f","plaster",9,.23)
    local path={}
    for i=0,22 do
        local t=i*.39
        path[i+1]={.0032*i*cos(t),.032,.0026*i*sin(t)}
    end
    m:tube(path,.012,"ffac47","plaster",6,.24)
    for i=1,5 do
        local x=i*.022-.061
        m:tube({{x,.04,-.051},{x+.021,.047,.041}},.0031,"fff1c2","grain",6)
    end
    m:ball({0,.049,0},{.022,.019,.021},"b01618","grain",8)
    m:ball({.006,.058,.011},.006,"ff8271","grain")
end
function H.phone(f)
    local u=ease(f,1166,1198)-.19*ease(f,1326,1353)-.27*ease(f,1453,1483)-.54*ease(f,1496,1523)
    local a=sin(pi*u)
    local o=mix(vec(-.501,1.003,.254),vec(-.285,1.444,.538),u)+vec(.013,.021,.08)*a
    return o,ry(166+25*u)*rx(-45+16*u)*rz(-7+10*u)
end
function H.case(m)
    m:box(O,{.09,.177,.014},"ad6931","metal",.25)
    m:box({0,0,.007},{.086,.172,.004},"161628","metal",.23)
    m:hang("message",.082,.157,{0,-.002,.0093},false,-1)
    m:box({0,.071,-.009},{.081,.025,.007},"282231","grain")
    for _,x in ipairs{-.026,-.006} do
        m:tube({{x,.071,-.011},{x,.071,-.015}},.008,"504743","metal",12)
        m:tube({{x,.071,-.015},{x,.071,-.016}},.006,"18192b","metal",12)
    end
end
function H.pocket(f)
    local u=ease(f,1560,1616)
    local o=mix(vec(-.149,1.04,.105),vec(-.191,.895,.048),u)+vec(.044,.02,.015)*sin(u*pi)
    return o,ry(54+6*u)*rx(-11+23*u)*rz(-17+32*u)
end
local function corner(p,f,k)
    if k=="G" then return d.repose(p,{R=wipearm(p,f)}) end
    local o,r=H.pastry(f)
    local dish=d.touching("L",o+r*vec(.008,-.041,0),{.9,-1,-.22},r*vec(-.59,0,.82),r*Y,"offer","fingers")
    return d.repose(p,{L=dish})
end
local function call(p,f,k)
    if k=="M" then return p end
    local arms={}
    local o,r=H.pocket(f)
    arms.L=d.touching("L",o+r*vec(.006,.03,.024),p.C*vec(.78,-1,-.26),r*vec(-.27,-.97,-.04),r*vec(-.54,.14,-1),"pinch","pinch")
    if f>=1166 and f<1524 then
        o,r=H.phone(f)
        arms.R=d.spec(o+r*vec(-.002,-.137,-.054),vec(-.18+.5*ease(f,1178,1196)*(1-ease(f,1447,1490)),-1,-.30),r*vec(.094,.985,.125),r*Z,"slab")
    end
    return d.repose(p,arms)
end
local pose={bakery=corner,yard=call,curb=call,lot=function(p,f) return B.pose(p,f-650) end}
function H.pose(k,f)
    local p=d.crew(k,f)
    local place=pose[d.shot(f).set]
    return place and place(p,f,k) or p
end
function H.pane(m,f)
    local o,r=H.wipe(f)
    m:at(o,r,towel)
    if f<200 then lotion(m,f) end
end
function H.roll(m,f)
    local o,r=H.pastry(f)
    m:at(o,r,bake)
end
function H.rag(m,f)
    local o,r=H.pocket(f)
    if f<1613 then
        m:at(o,r*(.56-.26*ease(f,1590,1612)),towel)
    end
end
function H.screen(m,f)
    local o,r=H.phone(f)
    m:at(o,r,H.case)
end
function H.map()
    local p=d.perform({y=.96,seat=0,by=8,yaw=4,pitch=9,gazeY=-16,brow=-.21,rx=-.24,ry=1.38,lx=.26,ly=.92},0)
    local a=p.H+vec(-.012,-.107,0)
    local image=d.portrait("G",p,a+vec(0,.04,1.2),a,29,{.246,.43,.444},568)
    local q=d.page(620,1188,"172d38")
    q:status("fff1d4","4:17")
    q:fit("DAD",{113,71,507,167},"fff6d7",true)
    q:rectangle({13,186,606,922},"f7e9cc")
    q:paste(image,26,201)
    q:rectangle({26,201,593,262},"345348")
    q:fit("BAKERY",{74,204,536,256},"ffe2a0",true)
    q:polygon({{116,552},{278,582},{243,765},{84,745}},"e55631")
    q:line({142,558,108,750},"ffcc77",10)
    q:line({158,565,124,750},"ffcc77",5)
    q:line({94,697,251,720},"ffe4a3",13)
    q:line({106,654,264,680},"ffa768",14)
    q:ellipse({54,259,566,754},nil,"ee321b",11)
    q:arc({50,250,570,762},198,365,"ff4a25",7)
    q:fit("ACCOMPLICE",{36,795,583,893},"a22418")
    q:rounded_rectangle({29,957,561,1124},43,"ffefd0")
    for i=1,3 do q:ellipse({96*i+68,1018,96*i+114,1064},"193441") end
    return q:grain(4)
end
return H
