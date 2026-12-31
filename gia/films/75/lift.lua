local d=require("house.drawing")
local elevator={}
local gold,edge,shadow,panel="d69949","ffdb86","411b25","812832"
local function chevron(m,y,w,r,col)
    m:tube({{-.118*w,y-.064*w,.517},{0,y+.029*w,.517},{.118*w,y-.064*w,.517}},r,col,"metal",6)
end
function elevator.build(m)
    m:box({0,1.38,-1.405},{2.6,3,.092},shadow,"elm")
    m:box({0,2.56,-.44},{2.54,.14,2.4},gold,"elm")
    m:box({0,2.472,-.44},{1.628,.028,1.68},"ffdc95","plaster",2,-1)
    for j=-3,3 do m:box({.22*j,2.45,-.44},{.017,.023,1.7},gold,"metal") end
    for i=-2,2 do
        local x=i*.433
        m:box({x,1.25,-1.34},{.423,2.45,.068},i%2==0 and panel or "943a34","elm",1.75)
        for _,side in ipairs{-1,1} do
            m:box({x+.191*side,1.25,-1.3},{.009,2.18,.017},gold,"metal")
            m:box({x,1.25+side*1.088,-1.3},{.388,.009,.017},gold,"metal")
        end
    end
    m:box({0,1.75,-1.28},{.36,.36,.02},gold,"metal",1,0,nil,rz(45))
    m:box({0,1.75,-1.26},{.304,.304,.02},shadow,"elm",1,0,nil,rz(45))
    m:hang("level",.206,.181,{0,1.75,-1.239},false,-1)
    m:box({0,.9,-1.244},{2.08,.109,.105},shadow,"elm")
    m:box({0,.94,-1.178},{2.08,.026,.038},edge,"metal")
    m:box({0,.385,-1.29},{2.09,.67,.114},"511924","elm")
    m:box({0,.07,-1.22},{2.04,.13,.09},gold,"metal")
    for _,s in ipairs{-1,1} do
        m:box({s*1.038,1.24,-.51},{.062,2.53,2.02},"902c32","elm")
        for j=-3,1 do m:box({s*1.002,1.232,j*.4},{.016,2.42,.014},gold,"metal") end
        m:box({s*.942,.9,-.39},{.119,.08,1.61},gold,"metal")
        m:box({s*.681,1.71,-1.201},{.141,.612,.115},"502229","elm")
        m:box({s*.681,1.71,-1.115},{.104,.496,.105},"ffcc77","grain",2,-1)
        for j=-2,2 do m:box({s*.681,1.71+.113*j,-1.092},{.134,.019,.117},gold,"metal") end
        m:box({s*1.827,1.45,.125},{2.08,3.1,.55},"2a303a","plaster")
        for j=0,4 do m:box({s*(.777+j*.029),1.15,.463-j*.008},{.024,2.38,.077},j%2==0 and gold or shadow,"metal") end
    end
    m:box({0,2.865,.458},{3.84,1.13,.055},"37232d","elm")
    for j=0,2 do m:box({0,2.3+.036*j,.492},{1.802,.024,.051},j==1 and shadow or gold,"metal") end
    m:box({0,2.533,.491},{.401,.21,.03},"261926","grain")
    chevron(m,2.515,.91,.016,"ffbd5a")
    chevron(m,2.568,.91,.016,edge)
    m:box({0,-.039,.081},{5,.073,5},"472337","plaster")
    for j=-3,3 do
        for i=-3,3 do
            m:box({i*.31,-.009,j*.32-.576},{.307,.017,.317},(i+j)%2==0 and "ce9358" or "f5c98c","elm",1.8,30)
        end
    end
    m:box({0,.002,.385},{1.66,.014,.194},gold,"metal")
    for j=-2,2 do m:box({0,.009,.385+.031*j},{1.66,.002,.009},shadow,"metal") end
end
function elevator.width(f)
    return keys(f,{{399,.006},{406,.006},{443,.758},{486,.758},{513,.008},{540,.008},{563,.754},{624,.758},{652,.718},{674,.581},{679,.578},{700,.759},{775,.759},{1016,.036},{1046,.759},{1086,.759}})
end
local function door(m)
    m:box({.427,1.167,.405},{.854,2.338,.049},gold,"metal")
    m:box({.425,1.167,.433},{.786,2.34,.017},"682933","elm",1.72)
    for _,x in ipairs{.052,.066,.11,.6,.64,.69} do
        m:box({x,1.16,.445},{.006,2.32,.012},gold,"metal")
    end
    m:box({.018,1.16,.439},{.009,2.32,.012},edge,"metal")
    m:box({.002,1.16,.422},{.008,2.32,.05},"401f2b","metal")
    for j=0,4 do
        local w=.186+j*.034
        m:tube({{.123,1.2-w,.451},{.123+w,1.2,.451},{.123,1.2+w,.451}},.006,gold,"metal",5)
    end
end
function elevator.move(m,f)
    local x=elevator.width(f)
    for _,s in ipairs{-1,1} do
        m:at({s*x,s==1 and 0 or 2.32,0},rz(s==1 and 0 or 180),function() m:part("door",door) end)
    end
end
function elevator.copy(m,p)
    m:earpiece(p)
    local r=p.R.head
    local ear=p.H+r*vec(-.09,-.027,-.008)
    local clip=p.S+p.C*vec(-.124,-.006,-.032)
    local coil={}
    for j=0,56 do
        local u=j/56
        coil[#coil+1]=mix(ear,clip,u)+r*vec(-.006*sin(u*65),0,.006*cos(u*65))
    end
    m:tube(coil,.0026,"bca98b","metal",5)
    m:at(p.S,p.C,function()
        m:hang("Mfront",.296,.148,{0,-.134,.159},false,61)
    end)
end
return elevator
