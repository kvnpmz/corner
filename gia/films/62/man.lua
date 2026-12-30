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

local function plant(i,s)
    local x = 7-i*man.STEP-(i==1 and .04 or 0)
    local y = i<=0 and .325 or i==1 and .22 or .12
    local _,z,turn = man.path(i*man.STEP/man.SPEED)
    return vec(x,y+.093,z+s*.088),turn
end

--- Each shoe stays fixed through the weight shift and clears the nosing before it drops.
function man.foot(t,k)
    local stride = t*man.SPEED/man.STEP
    local i = 2*math.floor((stride-k)*.5)+k
    local v = clip(stride-i-1,0,1)
    local a,first = plant(i,2*k-3)
    local b,last = plant(i+2,2*k-3)
    local p = mix(a,b,ease(v,0,1))
    local lift = .115*sin(math.pi*v)
    local y = mix(a[2],b[2],ease(v,.76,1))+lift
    return vec(p[1],y,p[3]),ry(mix(first,last,ease(v,0,1)))*rx(18*sin(math.pi*v)*(1-v)),lift
end

--- The frames on which a foot comes down, counted from the start of his walk.
function man.falls(last)
    local list = {}
    local half = man.STEP/man.SPEED
    for i=0,math.floor(last/half) do list[#list+1] = i*half end
    return list
end

--- Both skirts spread around the knees on each stride, taking the front seam with them.
local function coat(m,front,back)
    local depth,shift = (front-back)*.5,(front+back)*.5
    local rings = {
        {.422,.231,.187+depth,0,shift},{.595,.218,.159+depth,0,shift},
        {.75,.202,.173+.45*depth,0,-.020+.45*shift},{.92,.182,.165,0,-.026},
        {1.04,.164,.126},{1.18,.176,.130},{1.31,.196,.134},{1.385,.190,.116},{1.432,.140,.094},{1.462,.080,.074}
    }
    m:lathe({0,0,0},rings,COAT,"twill",20,.2,0,{3,3})
    local seam = {{.012,1.36,.132},{.014,1.10,.136}}
    for i=4,1,-1 do seam[#seam+1] = {.016,rings[i][1],rings[i][3]+rings[i][5]} end
    m:tube(seam,.006,EDGE,"twill",6,.3)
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
    local base = .325-.105*ease(t,half-4,half+5)-.10*ease(t,2*half-4,2*half+5)
    local origin,heading = vec(x,base,z),ry(turn)
    m:at(origin,heading,function(m)
        local front,back = .052,-.052
        for k,s in ipairs{-1,1} do
            local pos,rot,fy = man.foot(t,k)
            local hip,ankle = vec(s*.085,.88-bob,0),heading.T*(pos-origin)
            local bend = mix(hip,ankle,.5)+vec(0,.02,.05+.45*fy)
            local knee = rx(-4)*(bend+vec(0,bob,0))
            front,back = math.max(front,knee[3]),math.min(back,knee[3])
            m:tube({hip,bend,ankle},{.088,.066,.052},"26262f","cloth",10,.2)
            m:at(ankle,heading.T*rot,function(m) m:box({0,-.048,.050},{.092,.090,.265},"17131a","elm") end)
        end
        m:at({0,-bob,0},rx(4),function(m)
            coat(m,front,back)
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
