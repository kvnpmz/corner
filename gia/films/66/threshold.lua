local d=require("house.drawing")
local t={}
function t.floor(m)
    m:box({-1,1,-1},{2.02,2,.18},"3c5368","elm")
    m:box({-1,.09,-.87},{2.02,.18,.127},"263e51","elm")
    m:box({-1,.17,-.81},{2.02,.019,.039},"ae7940","metal")
    for i=1,7 do
        for j=-7,6 do
            local z=(j+.5)*.206
            m:box({.04+i*.46-.23,-.031,z},{.459,.061,.204},({"b06b40","c78654","b6754a","ab6842"})[1+(i*3+j*7)%4],"elm",1.45)
        end
    end
    for i=1,5 do for j=-5,4 do
        m:box({-.04-i*.62+.31,-.042,(j+.5)*.4},{.617,.083,.397},({"81869b","798599","818ca0"})[1+(i+j)%3],"plaster",2)
    end end
    m:box({0,-.009,0},{.082,.026,3},"c08837","metal",3)
    for _,a in ipairs{-.037,-.027,.027,.037} do
        m:box({a,.004,0},{.003,.002,3},"f5c368","metal")
    end
    for j=-4,4 do
        m:ball({0,.004,j*.245},{.006,.0016,.006},"694020","metal")
        m:box({0,.0055,j*.245},{.009,.0007,.0013},"382736")
    end
end
local function monitor(m)
    m:lathe(O,{{-.043,.054},{-.043,.061},{-.039,.063},{.039,.063},{.043,.061},{.043,.054}},"21202a","rib",24)
    m:at({0,0,.067},function()
        m:box(O,{.146,.112,.042},"151521","grain",3)
        m:box({0,0,.021},{.14,.108,.006},"353440","grain",3)
        m:box({0,0,.024},{.133,.098,.003},"111425")
        m:hang("identity",.128,.09,{0,0,.026},false,-1)
        for _,x in ipairs{-.068,.068} do for _,y in ipairs{-.05,.05} do
            m:ball({x,y,.024},.0024,"cabfa2","metal")
        end end
        m:ball({.038,.056,.009},{.006,.002,.004},"e8412e","grain",8,.65,-1)
    end)
    m:at(O,ry(95),function()
        m:box({0,0,.063},{.062,.095,.009},"b89f6f","metal")
        m:box({0,0,.069},{.045,.081,.006},"232331","rib")
        m:box({0,0,.073},{.011,.085,.003},"766a59","metal")
    end)
    m:box({0,0,-.061},{.109,.093,.022},"24242c","grain")
    for j=1,5 do m:box({0,.014*j-.042,-.073},{.065,.003,.002},"13141a") end
end
local h=require("hands")
local function shoe(m,g)
    local leather=g and "673d2e" or "1b1921"
    local edge=g and "8c573c" or "332f37"
    m:lathe(O,{{0,.052,.14,0,.065},{.011,.06,.147,0,.065},{.021,.06,.147,0,.065},{.025,.057,.144,0,.065}}, "151421","grain",24,.33,0,nil,nil,nil,0,.66)
    m:lathe(O,{{.022,.061,.147,0,.065},{.029,.061,.146,0,.065},{.03,.056,.143,0,.065}},edge,"grain",24,.26,0,nil,nil,nil,0,.65)
    m:lathe(O,{{.03,.056,.142,0,.065},{.049,.057,.141,0,.065},{.064,.055,.136,0,.062},{.079,.053,.12,0,.05},{.098,.052,.09,0,.023},{.132,.049,.072,0,.008},{.137,.044,.066,0,.008},{.131,0}},leather,"grain",20,.69,0,nil,nil,nil,0,.74)
    for i=0,3 do
        local z=.067+i*.016
        local y=.125-i*.009
        m:tube({{-.036,y-.011,z+.006},{0,y+.002,z},{.036,y-.009,z-.007}},.0028,edge,"rib",6)
    end
    for _,s in ipairs{-1,1} do
        m:tube({{s*.049,.032,.126},{s*.047,.066,.115},{s*.035,.102,.094},{s*.033,.127,.052}},.0015,edge,"grain",5)
    end
end
local function leg(m,g,lift)
    local color=g and "4f3436" or "365678"
    local dark=g and "392831" or "253d5e"
    local rise=.107+.202*lift
    local function rings(a,b,rad,c)
        m:lathe(O,{{a,rad,rad+.001},{b,rad,rad+.001}},c,"cloth",14)
    end
    m:part(g and "oxford" or "black",function() shoe(m,g) end)
    m:lathe(O,{{.11,.042,.05},{.162,.046,.051},{.24,.052,.056},{.39,.069,.078},{.48,.074,.084}},"b57853","grain",14)
    m:lathe(O,{{rise,.064,.072},{rise,.077,.088},{rise+.016,.082,.091},{rise+.041,.078,.084},{rise+.054,.081,.087},{rise+.108,.078,.082},{.5,.084,.094},{.74,.094,.093},{1,.099,.115}},color,"cloth",16,.47)
    rings(rise+.01,rise+.015,.091,dark)
    if lift>.02 then
        rings(rise+.014,rise+.015+.041*lift,.093,color)
        rings(rise+.014+.039*lift,rise+.016+.041*lift,.094,dark)
    end
    if g then
        for i=0,13 do
            local a=i*pi/7
            local b=vec(cos(a),0,sin(a))
            m:tube({b*.09+Y*(rise+.01),b*.086+Y*(rise+.08),b*.095+Y*.54,b*.098+Y*.7},i%2==0 and .0015 or .0009,i%2==0 and "946459" or "302635","cloth",4)
            local y=.144+.052*i
            if y>rise+.028 then rings(y,y+.002,.09,"8f6458") end
        end
    else
        for _,z in ipairs{.005,.011} do m:tube({{.083,rise+.012,z},{.078,rise+.105,z},{.085,.5,z},{.094,.74,z}},.0014,"ab8962","rib",5) end
    end
end
--- At 6 the sole must retreat. The alarm starts on the next crossing only.
function t.foot(f)
    local step=1-ease(f,303,316)+ease(f,710,725)-ease(f,728,739)
    local lift=sin(pi*step)
    return vec(.275-.242*step,.042*lift+.006*step,.12+.027*step),ry(-87+5*step)*rx(7*lift)
end
function t.warning(f)
    if f<717 or f>=735 then return 0 end
    return .78+.22*pulse(f,721,5)+.17*pulse(f,730,4)
end
function t.cuffs(f)
    return ease(f,784,811),ease(f,1336,1359)-ease(f,1401,1423)
end
local function grip(m,k,o,amount,away)
    local s=k=="M" and 1 or -1
    local v=vec(s*(.058+.32*away),.125+.202*amount+.15*away,.067+.08*away)
    h.at(m,k,k=="M" and "R" or "L",o+v,{-s,-.48,-.14},{0,.25,-1},"hold","pinch",{s,.66,.14})
end
function t.turn(f) return ease(f,827,850) end
function t.draw(m,f)
    local rise,bare=t.cuffs(f)
    local turn=t.turn(f)
    local offer=ease(f,1340,1369)
    local a,r=t.foot(f)
    local b=vec(-.364+.333*offer,.109*sin(offer*pi*.67),-.018+.069*offer)
    local pov=f>=1094 and f<1184
    local give=f>=1338 and f<1529
    if pov then b=vec(-.277,0,-.118) end
    m:at(a,r,function() leg(m,false,rise) end)
    m:at({.476,0,-.17},ry(-78),function() leg(m,false,0) end)
    m:at(b,ry(81)*rx(-12*offer),function() leg(m,true,bare) end)
    m:at(pov and {-.357,0,.207} or {-.498,0,.279},ry(64),function() leg(m,true,0) end)
    if rise>.32 then
        local o=a+vec(0,.224,0)
        m:at(o,ry(-180+180*turn-(pov and 26 or give and 21 or 0))*rx(pov and -31 or -3),monitor)
    end
    if f>768 and f<816 then grip(m,"G",a,rise,1-ease(f,768,784)+ease(f,806,818)) end
    if f>=816 and f<868 then
        local leave=1-ease(f,813,827)+ease(f,846,867)
        local point=a+vec(-.074-.28*leave,.23+.042*leave,.025+.038*sin(turn*pi)+.1*leave)
        h.at(m,"G","L",point,{1,-.18,.08},{0,-.39,-1},"cup","pinch",{-1,.35,.19})
    end
    if give then
        if f<1377 then grip(m,"G",b,bare,ease(f,1359,1377)) end
        if f>1376 then grip(m,"M",b,bare,1-ease(f,1377,1402)+ease(f,1423,1443)) end
    end
end
return t
