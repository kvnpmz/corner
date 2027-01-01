local h=require("cellar")
local pair=require("pair")
local c={trap=-10.1}
function c.travel(f)
    local launch=ease(f,1112,1153)
    local slow=clip((f-1130)/91)
    return 1.452*launch+5.204*slow+.303*ease(f,1209,1238)+6.927*ease(f,1248,1322)
end
function c.car(f)
    local s=c.travel(f)
    return {pos=vec(-s,0,1.011*ease(f,1108,1197)),rot=ry(-90),controls={travel=s},omit={"glass_L","glass_R"}}
end
function c.rig(f)
    local fall=clip((f-1108)/208)
    local roll=fall*fall*(3-2*fall)
    local dx=clip(f/344)*.588
    return 1.431-dx+1.07*ease(f,900,969)-.96*ease(f,1016,1106)-10.96*(roll*.17+fall*.83)
end
function c.direction(f)
    local whirl=1-(1-clip((f-872)/47))^2
    local nose=20+4*sin(f*.113)+4*sin(.037*f)
    local search=57*sin((f-344)*.097)*(ease(f,338,362)-ease(f,405,435))
    return nose+search+896*whirl+186*ease(f,1103,1136)-2*ease(f,1140,1192)+10*pulse(f,918,6)-83*ease(f,1287,1327)
end
local function dashes(m,x,f)
    for i=0,1 do
        local t=(f/18+i*.5)%1
        local arc={}
        for k=-4,4 do
            local a=k*.149
            arc[k+5]={x+(.19+.524*t)*sin(a),.422-(.385+.637*t)*cos(a),2.157}
        end
        m:tube(arc,.009+.016*sin(t*pi),i==0 and "ffde72" or "ffae51","grain",6,1,-1)
    end
end
function c.draw(m,f)
    local x=c.rig(f)
    local rush=ease(f,1104,1141)
    local shock=ease(f,857,866)-ease(f,909,957)
    local scan=ease(f,338,376)-ease(f,395,438)+ease(f,843,871)-ease(f,905,923)
    local rattle=1-ease(f,333,345)+ease(f,902,910)-ease(f,967,987)+rush-ease(f,1309,1320)
    local lean=ease(f,329,348)-ease(f,350,382)+shock
    local phase=1.65-x*7.85
    local bit=math.min(f,340)+clip(f-902,0,71)+clip(f-1117,0,204)
    local aim=-10*ease(f,335,355)+14*ease(f,362,390)-4*ease(f,393,414)-30*ease(f,1293,1326)
    local spin=c.direction(f)
    local pivot=ease(f,900,923)-ease(f,1079,1102)
    local front=vec(x,-2.475,1.499-.233*sin(pi*pivot))
    m:at(front,ry(-180*pivot),function()
        for j=1,2 do pair.walker(m,j,f,phase+(j-1)*1.75,rattle*(.43+.57*rush),shock,lean,scan,pivot) end
        m:at({0,.012*rattle*sin(f*1.87),0},function()
            m:part("rig",h.cradle)
            m:at(O,rz(aim),function()
                m:at({-.317,0,0},rx(23*bit),function() m:part("drill",h.auger) end)
            end)
            m:at({.028,1.202,0},ry(spin+180*pivot)*rz(69+10*shock-13*lean-7*ease(f,1290,1320)),function()
                m:part("ear",h.trumpet)
            end)
        end)
        m:at({0,-.43,0},rz(-x*281),function() m:part("wheel",h.axle) end)
        if rattle>.07 and f<1298 then
            for j=1,26 do
                local u=((f+.731*j)%13)/13
                local dx=cos(j*4.25)*u*.334
                m:ball({-1.029+dx-.04*u,.09+u*(.98+.53*sin(j*1.1))-1.73*u*u,.143+.23*sin(j*4)},(.012+.008*(j%4))*rattle,j%3==1 and "d27c39" or "ffe093","plaster",5)
            end
        end
    end)
    if f<=332 or f>=1102 then dashes(m,.32-c.travel(f),f) end
end
return c
