--- The man at the black door. His collar is up and his hat is down, so he could be anybody.
local crowd = require("crowd")
local man = {STEP=.60,SPEED=.040}
local COAT,EDGE,FELT,BAND = "8a7458","65523b","4a4038","2a2522"
local who = {skin=1,hair="4a3026",cut="short"}

--- Where he is after so many frames. He comes through the hall, over the sill and turns for the street.
function man.path(t)
    local s = man.SPEED*t
    local x = 7.30-s
    local z = 2.62-.40*ease(x,6.5,5.2)
    return x,z,-90-24*ease(x,6.75,6.0)
end

local function ground(x)
    if x>6.72 then return .32 end
    if x>6.38 then return .22 end
    return .12
end

--- One planted foot while the body passes over it, then a quick step forward.
local function foot(t,k)
    local u = man.SPEED*t/(2*man.STEP)+k*.5
    u = u-math.floor(u)
    if u<.5 then return man.STEP*(.5-2*u),0,0 end
    local v = (u-.5)*2
    return man.STEP*(-.5+v*v*(3-2*v)),.085*sin(math.pi*v),24*sin(math.pi*v)*(1-v)-10*v*(1-v)
end

--- The frames on which a foot comes down, counted from the start of his walk.
function man.falls(last)
    local list = {}
    local half = man.STEP/man.SPEED
    for i=0,math.floor(last/half) do list[#list+1] = i*half end
    return list
end

local function coat(m,sway)
    m:lathe({0,0,0},{{.40,.205,.180,0,-.010+sway},{.62,.196,.168,0,-.004+.6*sway},{.92,.176,.138},{1.04,.164,.126},{1.18,.176,.130},{1.31,.196,.134},{1.385,.190,.116},{1.432,.140,.094},{1.462,.080,.074}},COAT,"twill",20,.2,0,{3,3})
    m:tube({{.012,1.36,.132},{.014,1.10,.136},{.014,.80,.156},{.016,.44,.170+sway}},.006,EDGE,"twill",6,.3)
    m:lathe({0,0,0},{{1.026,.172,.134},{1.036,.176,.138},{1.066,.176,.138},{1.076,.172,.134}},EDGE,"twill",20,.2)
    m:box({.0,1.051,.142},{.052,.052,.012},"c9a15a","metal")
    for _,s in ipairs{-1,1} do for _,y in ipairs{1.27,1.17} do m:ball({s*.062,y,.134},.010,"3a2c20","elm",7) end end
end

--- The collar stands up round his mouth and stays open a hand's width in front.
local function collar(m)
    m:at({0,1.405,.004},rx(7),function(m)
        local n = 14
        for j=0,n-1 do
            local list = {}
            for i=0,1 do
                local a = math.rad(24+312*(j+i)/n)
                local flare = 1+.14*math.max(0,cos(a))
                list[#list+1] = {vec(.098*sin(a),0,.092*cos(a)),vec(.138*sin(a)*flare,.182-.030*math.max(0,-cos(a)),.130*cos(a)*flare)}
            end
            local a0,a1,b0,b1 = list[1][1],list[1][2],list[2][1],list[2][2]
            m:quad({a0,b0,b1,a1},COAT,"twill")
            m:quad({b0*.93,a0*.93,a1*.94+vec(0,.006,0),b1*.94+vec(0,.006,0)},EDGE,"twill")
        end
    end)
end

local function hat(m)
    m:at({0,.058,-.004},rx(13),function(m)
        m:lathe({0,0,0},{{-.004,.0,.0},{-.006,.150,.166},{.004,.176,.196},{.014,.172,.192},{.010,.120,.136},{.012,.103,.116},{.092,.096,.112},{.122,.074,.092},{.112,.030,.060},{.108,0,0}},FELT,"cloth",24,.3)
        m:lathe({0,0,0},{{.012,.107,.121},{.042,.105,.119}},BAND,"cloth",24,.3)
    end)
end

--- Draw him so many frames into his walk. One hand holds the collar shut and the other is in its pocket.
function man.draw(m,t)
    local x,z,turn = man.path(t)
    local half = man.STEP/man.SPEED
    local bob = .014*math.abs(sin(math.pi*t/half))
    local base = mix(ground(x+.16),ground(x-.16),.5)
    m:at({x,base,z},ry(turn),function(m)
        local sway = .020*sin(math.pi*t/half)
        for k,s in ipairs{-1,1} do
            local fz,fy,tip = foot(t,k)
            local hip,ankle = vec(s*.085,.88-bob,0),vec(s*.088,.095+fy,fz)
            local bend = mix(hip,ankle,.5)+vec(0,.02,.05+.45*fy)
            m:tube({hip,bend,ankle},{.088,.066,.052},"26262f","cloth",10,.2)
            m:at(ankle,rx(tip),function(m) m:box({0,-.048,.050},{.092,.090,.265},"17131a","elm") end)
        end
        m:at({0,-bob,0},rx(4),function(m)
            coat(m,sway)
            crowd.arm(m,{coat=COAT,shirt=EDGE,skin=1},1,vec(.236,.985,.085),rx(150)*rz(10))
            crowd.arm(m,{coat=COAT,shirt=EDGE,skin=1},-1,vec(-.010,1.425,.168),rz(-64)*ry(-30)*rx(18))
            m:at({0,1.622,.026},rx(9)*ry(2.5*sin(.21*t)),function(m)
                crowd.head(m,who)
                hat(m)
            end)
            collar(m)
        end)
    end)
end

return man
