local d=require("house.drawing")
local v={lane=-2.18,hole=-4.82}
local brass,chrome,rubber="dfa84f","b8bbb7","211f29"
local dark,trim,window="1c2231","404058","283443"
local milk,green="ffe6b4","167571"
local function plate(m,x,y,z,w,h,name)
    m:hang(name,w,h,{x,y,z},false,0)
end
local function cab(m,x,h,y,z,s)
    m:box({s*x,y,z},{.057,h,.057},chrome,"metal")
    m:box({s*(x+.079),y+.076,z},{.231,.17,.109},dark,"metal")
    m:box({s*(x+.079),y+.076,z-.053},{.192,.132,.012},window,"metal")
end
local function screen(m,z,y,w,h)
    m:box({0,y,z},{w,h,.055},window,"metal")
    for _,x in ipairs{-.38,.38} do
        m:tube({{x-.223,y-h*.49,z+.03},{x+.29,y-h*.38,z+.04}},.012,"191d27","metal")
    end
    m:quad({{-.65,y-h*.44,z+.029},{-.48,y-h*.44,z+.029},{.2,y+h*.48,z+.029},{-.045,y+h*.48,z+.029}},"404d5b","grain")
end
local function grille(m,z,y,h,amount)
    m:box({0,y,z},{.92,h,.081},chrome,"metal")
    m:box({0,y,z+.04},{.865,h-.045,.043},rubber,"rib")
    for j=-amount,amount do
        m:box({j*.39/amount,y,z+.065},{.018,h-.06,.016},chrome,"metal")
    end
end
local function bottle(m)
    m:tube({{0,0,0},{0,.075,0},{0,.69,0},{0,.815,0},{0,.843,0}},{.23,.263,.26,.148,.082},milk,"grain",14)
    m:tube({{0,.814,0},{0,.96,0}},.092,brass,"metal",12)
    m:box({-.084,.991,0},{.33,.082,.084},green,"grain")
    m:box({-.223,.955,0},{.055,.124,.084},green,"grain")
    m:tube({{0,.225,0},{0,.554,0}},.268,green,"grain",14)
    m:ball({0,.37,.261},{.069,.078,.014},milk,"grain")
    m:ball({0,.438,.261},{.041,.077,.012},milk,"grain")
end
--- Cream and teal delivery van with a matching pump dispenser bolted over the cab.
function v.delivery(m)
    m:box({0,.584,0},{1.824,.62,4.572},green,"metal")
    m:box({0,1.49,-.512},{1.887,1.676,3.661},milk,"grain")
    m:box({0,1.36,1.68},{1.79,1.18,1.19},green,"metal")
    m:box({0,2.01,1.688},{1.864,.142,1.31},milk,"metal")
    m:box({0,2.275,1.78},{1.89,.472,1.104},green,"metal")
    m:box({0,2.534,.02},{1.937,.087,4.746},milk,"metal")
    m:box({0,.327,2.303},{1.9,.145,.21},chrome,"metal")
    plate(m,0,2.275,2.338,1.724,.416,"lotion")
    plate(m,0,.325,2.413,.615,.134,"dennis")
    screen(m,2.262,1.462,1.648,.814)
    grille(m,2.295,.686,.411,8)
    for _,s in ipairs{-1,1} do
        m:box({s*.902,1.465,1.761},{.039,.828,.816},window,"metal")
        cab(m,.947,.24,1.415,2.042,s)
        m:ball({s*.694,.715,2.292},{.169,.169,.042},chrome,"metal",10)
        m:ball({s*.694,.715,2.321},{.135,.134,.042},"fff0bc","grain",10,.72,-1)
        m:box({s*.673,.508,2.299},{.273,.062,.049},"ff8423","grain")
        m:box({s*.92,1.905,1.742},{.056,.064,.91},brass,"metal")
        m:box({s*.953,.895,-.501},{.051,.118,3.697},brass,"metal")
        m:box({s*.953,2.25,-.501},{.051,.092,3.69},green,"metal")
        m:at({s*.952,1.612,-.507},ry(s*90),function()
            plate(m,0,0,0,3.296,.84,"lotion")
            plate(m,0,-.474,.005,2.188,.205,"delivery")
        end)
        m:ball({s*.76,2.606,2.21},{.088,.059,.069},"ff8d13","grain")
        m:box({s*.758,.66,-2.357},{.185,.35,.06},"b83526","grain")
    end
    m:at({0,1.61,-2.35},ry(180),function() plate(m,0,0,0,1.7,.432,"lotion") end)
    m:at({0,2.581,1.292},ry(-18),bottle)
end
--- Hood flags and bumper strobes distinguish the presidential car from the outriders.
function v.limo(m,president)
    m:box({0,.563,0},{1.941,.59,5.21},dark,"metal")
    m:box({0,.838,0},{1.931,.076,5.21},trim,"metal")
    m:box({0,1.168,-.342},{1.77,.66,3.188},window,"metal")
    m:box({0,1.501,-.331},{1.783,.094,3.252},dark,"metal")
    m:box({0,.378,2.612},{1.913,.124,.175},chrome,"metal")
    screen(m,1.251,1.172,1.73,.616)
    grille(m,2.633,.642,.47,11)
    for _,s in ipairs{-1,1} do
        for _,z in ipairs{-1.891,-.86,.13,1.229} do m:box({s*.89,1.184,z},{.063,.649,.111},dark,"metal") end
        m:box({s*.968,.606,0},{.019,.043,5.181},chrome,"metal")
        m:box({s*.898,1.444,-.331},{.027,.033,3.211},chrome,"metal")
        m:box({s*.695,.67,2.626},{.433,.182,.078},"ffebbb","grain",1,-1)
        m:box({s*.695,.578,2.629},{.433,.045,.083},brass,"grain")
        cab(m,.93,.155,1.024,1.05,s)
        if president then
            m:tube({{s*.815,.781,2.21},{s*.941,1.461,2.21}},.017,brass,"metal")
            m:ball({s*.943,1.46,2.21},.046,brass)
            m:at({s*1.084,1.299,2.108},ry(36*s),function() plate(m,0,0,0,.381,.238,"flag") end)
        end
    end
    if president then m:ball({0,.692,2.729},{.132,.132,.036},brass,"metal") end
    plate(m,0,.353,2.704,.66,.158,president and "one" or "guard")
end
function v.maps(maps)
    maps.lotion=d.sign("LOTION",1000,246,"106b6b","ffefc0","faca62",true):grain(5)
    maps.dennis=d.sign("DENNIS",460,100,"f6db8b","452e37"):grain(5)
    maps.delivery=d.sign("EXPRESS DELIVERY",1120,123,"ffe6b4","98372b"):grain(3)
    maps.one=d.sign("PRESIDENT",620,130,"121e38","f6c566","e8c291"):grain(3)
    maps.guard=d.sign("ESCORT",450,110,"142339","f6db9d"):grain(3)
    local p=d.page(180,108,"fff7db")
    for i=0,6 do p:rectangle({0,16*i,179,16*i+7},"c52e31") end
    p:rectangle({0,0,78,56},"1b3553")
    for i=0,5 do for j=0,3 do p:ellipse({5+i*12,4+13*j,10+i*12,9+13*j},"ffefbe") end end
    maps.flag=p:grain(4)
end
local function wheel(m,s)
    local function disc(a,b,r,c)
        m:tube({{a*s,0,0},{b*s,0,0}},r,c,"metal",16,.38)
    end
    disc(-.124,.112,.348,rubber)
    disc(.11,.123,.232,"817675")
    disc(.122,.131,.204,"3b3c46")
    for k=1,4 do m:at(O,rx(k*45),function() m:box({.132*s,0,0},{.011,.38,.046},chrome,"metal") end) end
    disc(.133,.144,.092,chrome)
end
function v.z(f,i)
    if f<800 then return 4.55-(f-687)*.073+7.49*i end
    if f>=1187 then return 1.2-(f-1187)*.134+i*7.5 end
    local t=when("moment.thump")+56*i
    return v.hole+(i==0 and 1.49 or 1.62)-(f-t)*.134
end
local function car(m,f,i)
    local van=i==0
    local z=v.z(f,i)
    local lead=van and 1.49 or 1.62
    local diff=f>=1187 and 500 or f-when("moment.thump")-i*56
    local seat=lead*2/.134
    local function jolt(t)
        return -.13*pulse(t,0,3.35)+.087*pulse(t,5,3.76)-.044*pulse(t,10,3.3)+.012*pulse(t,15,3)
    end
    local a,b=jolt(diff),jolt(diff-seat)
    local wobble=sin((f+i)*.13)*.17
    local rock=rz((a+b)*19)*rx((b-a)*12+wobble)
    m:at({v.lane,0,z},ry(180),function()
        for _,s in ipairs{-1,1} do
            for _,l in ipairs{-1,1} do
                local dip=s==1 and -.073*pulse(diff-(l==-1 and seat or 0),0,2.7) or 0
                m:at({s*.858,.35+dip,lead*l},rx(-z*164),function() wheel(m,s) end)
            end
        end
        m:at({0,.68+.53*(a+b),0},rock,function()
            m:at({0,-.68,0},function()
                if van then m:part("van",v.delivery)
                else
                    m:part(i==1 and "president" or "security",function() v.limo(m,i==1) end)
                    for _,s in ipairs{-1,1} do
                        local lit=(f//5+i)%2==(s==1 and 1 or 0)
                        local hue=s==-1 and "ff3021" or "22aeff"
                        m:box({s*.328,.74,2.72},{.162,.083,.047},lit and hue or "2a262c","grain",1,lit and -1 or 0)
                        if i>1 then
                            m:box({0,1.588,-.12},{1.29,.093,.16},rubber,"metal")
                            m:box({s*.33,1.674,-.12},{.629,.098,.153},lit and hue or dark,"grain",1,lit and -1 or 0)
                        end
                    end
                end
            end)
        end)
    end)
    if diff>-4 and diff<44 then
        for j=1,37 do
            local t=(diff+(j%2==0 and -seat or 0)-j%4+2)/30
            if t>0 then
                local h=t*(1.8+(j%9)*.43)-5*t*t
                if h>0 then
                    local x=-2.98-t*(1.2+1.62*math.sin(j*1.73))
                    m:ball({x,h,v.hole+t*2.2*cos(j*1.14)},{.015+.01*(j%3),.046,.025},j%4==0 and "eed7a8" or "7792a4","grain",4)
                end
            end
        end
    end
end
function v.approach(m,f) car(m,f,0) end
function v.drive(m,f)
    for i=0,3 do car(m,f,i) end
end
function v.shade(f)
    local shadows={}
    for i=0,3 do
        local z=v.z(f,i)
        shadows[#shadows+1]=d.shadow({v.lane,0,z},{1.46,3.27},.88)
        shadows[#shadows+1]=d.shadow({v.lane+.43,0,z-.18},{1.5,3.28},.59)
    end
    return shadows
end
return v
