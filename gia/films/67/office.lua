local o={}
local brass,wood,dark,teal,paper="d9a257","8c4b2a","452929","235051","ffe2ac"
function o.sign(m,name,x,y,z,w,h)
    m:box({x,y,z-.019},{w+.038,h+.034,.031},dark,"elm")
    m:box({x,y,z},{w+.017,h+.016,.015},brass,"metal")
    m:hang(name,w,h,{x,y,z+.008})
end
local function stack(m,x,y,z,w,seed)
    local colors={"d9ab73","8a3627","285051","ddaa51"}
    for i=0,seed-1 do
        m:at({x,y+i*.047,z},ry(7*sin(i*3+seed)),function()
            m:box({0,.023,0},{w,.039,w*.75},"fbd69f","grain")
            m:box({0,.044,0},{w+.011,.006,w*.78},colors[i%4+1],"cloth")
            m:box({0,.024,w*.38},{w+.011,.044,.009},colors[i%4+1],"elm")
            m:box({.019,.025,w*.38+.005},{.113,.02,.001},paper)
        end)
    end
end
local function plant(m)
    m:lathe(O,{{0,.138},{.23,.195},{.24,.21},{.282,.21},{.283,.185},{.255,0}},"bb5231","plaster",15)
    m:tube({{0,.235,0},{0,.256,0}},.214,brass,"metal",15)
    m:tube({{0,.257,0},{0,.27,0}},.182,"49302a","grain",12)
    for i=1,16 do
        local a=i*2.39
        local h=.59+.036*i
        local w=.53-.026*i
        m:at(O,ry(a*57),function()
            m:tube({{0,.26,0},{w*.28,.37+h*.22,0},{w*.63,h+.037,0},{w,h-.12,0}},{.01,.038,.077,.002},({"335f44","69733a","28634e","808443"})[i%4+1],"cloth",5,.2)
        end)
    end
end
local function bottle(m)
    m:lathe(O,{{0,.052,.039},{.016,.063,.042},{.19,.063,.042},{.218,.057,.037},{.238,.027,.024},{.241,0}},"fff6d9","plaster",18,.77)
    m:lathe(O,{{.224,.034},{.234,.037},{.254,.037},{.256,.013},{.277,.012},{.28,0}},"13716b","metal",12)
    m:box({-.021,.281,0},{.097,.017,.032},"20756b","metal")
    m:box({-.063,.272,0},{.015,.021,.03},"155151","metal")
    m:ball({0,.114,.037},{.056,.073,.008},"20796f","grain",18)
    m:hang("lotion",.116,.039,{0,.115,.047},false,-1)
    m:ball({0,.154,.046},{.012,.015,.002},paper,"grain",7)
    m:box({0,.076,.046},{.045,.005,.002},paper)
end
local function lamp(m)
    m:lathe(O,{{0,.131},{.018,.135},{.043,.085},{.064,.031},{.305,.014},{.347,.024},{.365,0}},brass,"metal",16)
    m:ball({0,.38,0},{.223,.106,.114},"16685a","grain",18,.52)
    m:ball({0,.349,.012},{.229,.043,.121},"f8c665","metal",14,.25,-1)
    m:ball({0,.37,0},{.234,.031,.126},"143c39","metal",14,.32)
    m:tube({{.161,.34,.022},{.161,.229,.022}},.003,brass,"metal",6)
    m:ball({.161,.217,.022},.015,brass,"metal")
end
local function cabinet(m)
    m:box({0,.797,0},{.606,1.59,.48},"283e43","metal")
    for i=0,3 do
        local y=.244+i*.376
        m:box({0,y,.251},{.578,.352,.044},"426365","metal")
        m:box({0,y+.065,.281},{.229,.106,.025},brass,"metal")
        m:box({0,y+.065,.296},{.196,.075,.008},paper)
        for j=1,3 do m:box({-.012,y+.096-j*.014,.301},{.138-j*.018,.008,.002},"4a3b36") end
        m:tube({{-.102,y-.044,.27},{-.095,y-.047,.332},{.094,y-.047,.332},{.104,y-.044,.27}},.015,brass,"metal",6)
    end
end
function o.floor(m)
    m:box({0,-.065,1},{16,.122,16},"96684f","elm")
    for i=-10,10 do
        m:box({.45*i,-.012,.3},{.447,.024,9},i%2==0 and "b98456" or "ac774d","elm",1.81)
    end
end
function o.panels(m,w)
    m:box({0,2.11,0},{w,4.22,.1},"ce9c65","plaster",1.46)
    m:box({0,.522,.056},{w,1.044,.039},wood,"elm")
    for j=-math.floor(w),math.floor(w) do
        m:box({j*.5,.532,.09},{.044,1,.045},"663926","elm")
    end
    for _,y in ipairs{.074,.95,1.045,2.96,3.07} do
        m:box({0,y,.099},{w,.074,.119},dark,"elm")
        m:box({0,y+.024,.161},{w,.015,.012},brass,"metal")
    end
end
local function blinds(m)
    m:box({0,0,0},{1.72,1.87,.102},dark,"elm")
    m:box({0,0,.052},{1.60,1.74,.019},"ffdb99","plaster",1,-1)
    for j=-11,11 do
        m:box({0,j*.074,.091},{1.61,.049,.053},j%4==1 and "55807c" or "48706d","elm",1,0,{0,0},rx(-13))
    end
    for _,x in ipairs{-.73,-.032,.68} do m:box({x,0,.136},{.026,1.81,.012},teal,"elm") end
    m:box({0,-.94,.093},{1.81,.087,.227},wood,"elm")
end
function o.room(m)
    o.floor(m)
    m:at({0,0,-1.54},function()
        o.panels(m,8)
        m:box({0,2,.103},{1.43,1.844,.084},teal,"elm")
        m:hang("seal",.646,.646,{0,2.383,.148})
        o.sign(m,"instructor",0,1.931,.16,1.24,.183)
        for _,x in ipairs{-.7,.7} do m:box({x,1.97,.155},{.027,1.828,.023},brass,"metal") end
        for _,s in ipairs{-1,1} do
            m:at({s*1.63,1.991,.08},blinds)
            m:at({s*2.919,0,.36},cabinet)
        end
        m:at({-1.066,0,.524},cabinet)
        stack(m,-1.078,1.593,.6,.38,4)
        m:at({1.375,0,.446},cabinet)
        m:at({1.456,1.593,.411},plant)
        m:at({-1.895,0,.624},plant)
    end)
    m:box({0,.778,.792},{2.77,.066,.696},wood,"elm",1.23)
    m:box({0,.379,.994},{2.58,.75,.137},dark,"elm")
    for _,y in ipairs{.12,.719,.794} do m:box({0,y,1.144},{2.731,.017,.017},brass,"metal") end
    m:box({0,.812,.745},{1.586,.003,.501},"2a4742","cloth")
    m:at({.35,.814,.697},ry(-7),bottle)
    m:at({1.016,.813,.623},lamp)
    stack(m,.966,.814,.95,.275,3)
    stack(m,-.88,.814,.814,.34,5)
    o.sign(m,"marv",.428,.879,1.077,.452,.094)
    m:at({-.53,.815,.773},function()
        m:lathe(O,{{0,.051},{.125,.063},{.125,.051},{.117,.05}},"934630","elm",10)
        for j=1,6 do
            m:tube({{0,.02,0},{.064*cos(j*1.2),.194+j*.008,.064*sin(j*1.2)}},.009,j%2==0 and "e4a346" or "222837","elm",6)
        end
    end)
end
function o.monitor(m)
    m:box({0,-.332,0},{2,.066,1.2},wood,"elm")
    m:box({0,-.26,-.12},{.52,.097,.362},"525044","metal")
    m:box({0,0,-.176},{.662,.486,.345},"dab885","plaster")
    m:box({0,.022,-.008},{.603,.431,.044},"513636","elm")
    m:box({0,.022,.009},{.586,.418,.033},"202832","metal")
    for j=1,24 do m:box({-.285+.011*j,-.211,-.003},{.005,.026,.008},"493930") end
    m:box({.243,-.207,.005},{.07,.023,.017},"315151","metal")
    m:box({.161,-.206,.006},{.015,.01,.008},"a4ee75","grain",1,-1)
    m:box({0,0,-.793},{4,4,.025},teal,"plaster")
    m:at({.512,-.298,.035},plant)
    stack(m,-.55,-.298,0,.293,6)
    m:box({0,-.278,.342},{.577,.039,.19},"d6b689","grain")
    for j=1,4 do for i=-7,7 do
        m:box({.036*i,-.252,.24+j*.039},{.031,.016,.031},j==4 and "78604c" or "f8deb6","plaster")
    end end
end
function o.mail(m,f,agent)
    local since=f-when(agent and "moment.second" or "moment.first")
    local s=ease(since,-1,3)
    if s>0 then m:hang(agent and "private" or "staff",.543,.382*s,{0,.022,.028},false,-1) end
end
function o.clock(m)
    m:box({0,0,-.13},{3,3,.04},teal,"elm")
    m:ball({0,0,-.061},{.223,.223,.04},dark,"elm",32)
    m:ball({0,0,-.046},{.218,.218,.04},brass,"metal",32)
    m:hang("dial",.406,.406,{0,0,.001},false,-1)
    m:at({0,0,.002},rx(90),function() m:lathe(O,{{0,.296},{.001,.196}},teal,"elm",48) end)
    m:at({0,0,.002},rx(90),function()
        m:lathe(O,{{0,.223},{.008,.211},{.008,.199},{0,.197}},brass,"metal",48)
    end)
end
function o.hands(m,f)
    for j,a in ipairs{0,0,-6+6*ease(f,when("moment.twelve")-2,when("moment.twelve")+1)} do
        local h=({.112,.169,.183})[j]
        m:at({0,0,.007*j},rz(-a),function()
            m:box({0,h*.5,0},{.033-.009*j,h,.006},j==3 and "c0271b" or "192632","metal")
        end)
    end
    m:ball({0,0,.033},.017,brass,"metal")
end
function o.shade(m,f)
    local y=2.045-1.33*ease(f,1639,1670)+.033*math.max(0,sin((f-1670)*.58))*(1-ease(f,1670,1681))
    m:at({.378,y,1.246},function()
        m:box({0,.711,0},{1.32,1.427,.022},"254946","cloth",1.51)
        for j=0,22 do m:box({0,.028+j*.06,.015},{1.273,.007,.007},"2d5551","cloth") end
        for _,s in ipairs{-1,1} do
            m:box({.235*s,.714,.022},{.015,1.429,.006},"c99f57","cloth")
            m:box({.254*s,.714,.022},{.005,1.429,.006},"c99f57","cloth")
        end
        m:hang("seal",.314,.314,{0,.782,.027})
        o.sign(m,"session",0,.504,.051,.489,.109)
        m:box({0,.036,.018},{1.301,.076,.066},"703c2a","elm")
        m:box({0,.061,.053},{1.309,.014,.01},"deaa5e","metal")
    end)
end
return o
