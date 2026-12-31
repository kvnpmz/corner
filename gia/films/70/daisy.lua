local r=require("sprint")
local dog={}
local honey,flax,milk,rust,ochre,ink="e39838","ffc966","ffe5a1","a85820","c97724","27191d"
local navy,blue,gold="102637","214161","fdb534"

--- The badge hangs off the collar independently of the head.
local function shield(m)
    m:tube({{0,.031,0},{0,.012,.003}},.007,gold)
    m:ball(O,{.048,.049,.011},"ba7620","grain",10,.2)
    m:ball({0,0,.008},{.043,.045,.007},navy,"grain",10,.1)
    local points={}
    for i=0,9 do
        local a=math.pi*i/5
        local r=i%2==0 and .038 or .018
        points[i+1]=vec(r*sin(a),r*cos(a),.016)
    end
    for i=1,10 do
        m:quad({{0,0,.019},points[i%10+1],points[i],{0,0,.019}},i%2==0 and gold or "ffe499","grain")
    end
end

local function crown(m)
    m:ball({0,.009,-.016},{.128,.127,.138},honey,"grain",13,.49)
    m:ball({0,.011,.037},{.115,.106,.105},"eda547","grain",12,.58)
    for _,s in ipairs{-1,1} do
        m:ball({s*.071,-.041,.032},{.06,.078,.079},honey,"grain",9,.58)
        m:tube({{s*.073,-.002,.074},{s*.105,-.068,.061},{s*.117,-.103,.026}},{.027,.027,.001},flax,"grain",6,.36)
        m:tube({{s*.069,-.036,.049},{s*.086,-.083,.035},{s*.091,-.122,.024}},{.03,.026,.001},"e89c3a","grain",6)
        m:tube({{s*.029,.045,.122},{s*.055,.058,.11},{s*.086,.048,.094}},{.007,.011,.002},flax,"grain",7)
    end
    m:tube({{0,.109,.032},{-.03,.145,.015},{-.056,.155,.025}},{.043,.013,.001},flax,"grain",7)
    m:tube({{.037,.105,.012},{.025,.14,.011},{.006,.15,.026}},{.04,.012,.001},"f6b957","grain",7)
    m:ball({0,-.032,.137},{.072,.061,.096},"f4b656","grain",11,.6)
    m:ball({0,-.075,.141},{.081,.039,.091},ink,"grain",10,.64)
    for _,s in ipairs{-1,1} do
        m:ball({s*.032,-.054,.167},{.051,.043,.063},milk,"grain",10,.58)
        for i=0,2 do
            m:ball({s*(.04+i*.01),-.059+(i%2)*.012,.225-i*.003},{.0028,.0025,.0028},rust,"grain",6)
        end
    end
    m:tube({{0,-.038,.232},{0,-.077,.228},{0,-.094,.214}},.0024,ink)
    m:ball({0,-.02,.228},{.047,.034,.03},"271f22","grain",11,.53)
    for _,s in ipairs{-1,1} do
        m:ball({s*.024,-.021,.251},{.012,.008,.007},"0e0d13","grain",7)
    end
    m:ball({-.01,-.001,.251},{.014,.004,.004},"a4968a","grain",6)
end

local function ear(m,s)
    m:tube({{.095*s,.052,-.019},{.128*s,.041,-.019},{.145*s,-.007,-.031},{.148*s,-.086,-.044},{.137*s,-.149,-.05},{.12*s,-.176,-.062}},{.03,.045,.048,.043,.024,.002},ochre,"grain",8,.34)
    for i=-1,1 do
        local z=.025*i
        m:tube({{s*.112,.061,z-.016},{s*(.137+.005*i),.008,z},{s*.146,-.056,z-.005},{s*.141,-.11,z-.004},{s*(.128+.012*i),-.16+.011*i,z-.015}},
         {.019,.027,.029,.024,.002},({rust,"bc6522","d48429"})[i+2],"grain",7,.4)
    end
end

local function face(m,f,t,yaw,tilt,nod)
    m:part("crown",crown)
    local blink=math.max(pulse(t,15,3),pulse(t,98,4),pulse(t,238,4),pulse(t,348,3))
    local open=1-.98*blink
    local pant=.52+.46*sin(t*.327)
    local mouth=1-.93*ease(t,140,146)+.93*ease(t,269,281)
    for _,s in ipairs{-1,1} do
        local a=vec(s*.056,.012,.12)
        m:ball(a,{.029,.026,.015},rust,"grain",8)
        m:ball(a+vec(0,0,.005),{.024,.022*open,.015},"261619","grain",10)
        m:ball(a+vec(-s*.003,.002,.009),{.017,.018*open,.013},"5c321f","grain",10)
        m:ball(a+vec(-s*.004,.002,.013),{.013,.016*open,.011},"140e15","grain",10)
        if blink<.8 then
            m:ball(a+vec(-.007,.009*open,.023),{.0052,.005*open,.004},"fff4d9","grain",7,.7,-1)
            m:ball(a+vec(.004,-.004,.024),.0021,"c9a270")
        end
        local lag=keys(t,{{-14,-13},{-1,-33},{6,29},{12,-9},{20,5},{29,0}})
        local flare=keys(t,{{-10,5},{0,32},{6,42},{13,-2},{21,8},{28,0}})
        local anchor=vec(s*.098,.061,-.022)
        local R=rz(s*flare-tilt*.13+2*sin(t*.3))*rx(lag-nod*.19)
        m:at(anchor-R*anchor,R,function(m) m:part("ear"..s,function(m) ear(m,s) end) end)
    end
    local dip=mouth*(.025+.011*pant)
    m:ball({0,-.091-dip,.137},{.067,.025,.077},flax,"grain",10,.5)
    m:ball({0,-.085-dip*.53,.153},{.068,.018+dip*.5,.073},ink,"grain",10)
    if mouth>.1 then
        m:tube({{0,-.085,.17},{0,-.098-dip*.24,.222},{.005,-.104-dip*.8,.24},{.008,-.107-dip,.239}},
                {.021*mouth,.021*mouth,.017*mouth,.006*mouth},"ed766a","grain",9,.7)
    end
end

--- Position of the chest and head from approach through compression, rebound and sit.
function dog.land(t)
    local x,y,z,turn=keys(t,{
       {-22,-1.89,.48,-.01,86},{-12,-1.434,.58,-.018,83},{-6,-1.05,.757,-.062,76},
       {0,-.761,.737,-.086,63},{5,-.59,.654,-.093,44},{11,-.454,.775,-.109,16},
       {16,-.38,.724,-.117,7},{22,-.37,.713,-.11,3},{33,-.37,.724,-.112,1}})
    return vec(x,y+.005*sin(t*.146),z),ry(turn)
end

local function paw(m,s)
    m:ball({0,.033,0},{.056,.039,.064},"e9a142","grain",9,.45)
    for i=-1,1 do m:ball({i*.031,.024,.039-.008*math.abs(i)},{.021,.025,.042},milk,"grain",7,.57) end
end

function dog.draw(m,f,t)
    if t< -17 then return end
    local c,R=dog.land(t)
    local sit=ease(t,3,20)
    local rump=mix(c-R*vec(0,.035,.36),vec(-.37,.496,-.222),sit)
    m:tube({rump,(rump+c)*.5,c},{.14,.156,.14},ochre,"grain",11,.6)
    m:ball(rump,{.157,.13,.135},ochre)
    m:ball(c,{.151,.157,.142},honey)
    for _,s in ipairs{-1,1} do
        local hip=rump+R*vec(s*.105,-.035,.034)
        m:ball(hip,{.084,.105,.12},honey)
        local hind=mix(hip-R*vec(0,.21,.19),vec(-.37+s*.138,.389,-.118),sit)
        m:tube({hip,hind},{.066,.036},flax)
        local start=c+R*vec(s*.09,.004,.02)
        local plant=vec(-.37+s*.086,.389,.09+.019*s)
        local first=vec(-.59+s*.038,.39,-.018-s*.086)
        local foot=mix(start+R*vec(0,-.206,.175),first,ease(t,-9,s==1 and 0 or 2))
        local step=ease(t,s==1 and 2 or 6,s==1 and 10 or 15)
        foot=mix(foot,plant,step)+vec(0,.103*sin(step*math.pi),0)
        local wrist=foot+vec(0,.067,-.012)
        m:tube({start,mix(start,wrist,.31)-R*Z*.037,wrist,foot+Y*.032},{.068,.054,.034,.039},flax,"grain",9,.46)
        m:at(foot,ry((1-step)*67+s*6),paw)
    end
    local yaw,nod,tilt=keys(t,{{-16,3,-8,2},{-4,9,-3,0},{4,4,11,-6},{10,10,-14,-4},{20,13,-7,1},{38,23,-7,2},{49,18,-4,0},{64,-27,-12,-8},{86,-38,-10,-9},{99,-34,-8,-4},{117,15,-8,6},{138,27,-4,1},{148,-23,-8,-14},{181,-35,-11,-12},{200,-36,-8,-4},{219,2,0,0},{236,6,1,1},{245,21,-10,9},{267,23,-10,9},{283,6,-1,0},{312,3,-3,2},{331,20,-6,14},{354,19,-7,13},{371,4,-3,1}})
    if f>=r.win then
        yaw,nod,tilt=keys(f-r.win,{{0,18,-8,0},{5,19,0,1},{11,19,-4,0},{18,21,-6,0},{26,23,-7,10},{34,23,-7,9}})
    end
    local head=c+R*vec(.02*sin(yaw*.024),.269+.007*sin(t*.18),.059)
    local throat=c+R*vec(0,.161,.041)
    m:tube({c,throat,head},{.148,.122,.105},honey,"grain",11,.42)
    m:at(c,R,function(m)
        for j=-2,2 do
            local x=.04*j
            m:tube({{x,.183,.117-.009*math.abs(j)},{x*1.21,.065,.138-.012*math.abs(j)},{x*.94,-.019,.138-.01*math.abs(j)},{x*.74,-.168+.024*math.abs(j),.126-.006*math.abs(j)}},{.05,.045,.041,.002},j%2==0 and milk or "f7bf65","grain",7,.37)
        end
    end)
    m:at(throat,R*rx(-9),function(m)
        m:tube({{0,-.042,0},{0,.019,0}},.137,navy,"cloth",14)
        m:tube({{0,-.031,0},{0,.01,0}},.14,blue,"cloth",14)
        m:at({0,-.067,.159},rz(24*math.exp(-.07*math.abs(t-7))*sin(t*.57)+2*sin(t*.146)),function(m) m:part("shield",shield) end)
    end)
    m:at(head,R*ry(yaw)*rx(nod)*rz(tilt),function(m) face(m,f,t,yaw,tilt,nod) end)
end
--- The same dog lowers her shoulders over the starting stripe, weight on both front paws.
function dog.ready(m,t)
    local set=ease(t,3,19)
    local c=vec(0,.329-.098*set,-.118+.048*set)
    local haunch=vec(0,.346+.041*set,-.463)
    m:tube({haunch,mix(haunch,c,.55),c},{.145,.151,.134},ochre,"grain",11,.58)
    m:ball(haunch,{.166,.149,.132},ochre)
    m:ball(c,{.151,.157,.142},honey)
    for _,s in ipairs{-1,1} do
        local front=vec(.086*s,.006,.106)
        local rear=vec(.126*s,.006,-.392)
        m:ball(haunch+vec(.097*s,-.057,0),{.088,.13,.123},honey)
        m:tube({haunch+vec(.112*s,0,0),rear+vec(0,.103,-.085),rear+Y*.035},{.078,.041,.034},flax)
        m:tube({c+X*(.087*s),front+vec(0,.069,-.027),front+Y*.035},{.069,.037,.038},flax,"grain",9,.46)
        m:at(front,ry(s*7),paw)
        m:at(rear,ry(s*3),paw)
    end
    local head=c+vec(0,.161-.038*set,.131)
    m:tube({c,head},{.14,.107},flax)
    m:at(c+vec(0,.054,.062),rx(33),function(m)
        m:tube({{0,-.031,0},{0,.024,0}},.142,navy,"cloth",14)
        m:at({0,-.064,.145},rz(-5+9*set),function(m) m:part("shield",shield) end)
    end)
    m:at(head,ry(-13*(1-set))*rx(-18+7*set),function(m) face(m,t,t+188,0,0,0) end)
end
return dog
