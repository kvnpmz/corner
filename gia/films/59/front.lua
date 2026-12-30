--- Outside the agency at 5 past 1. The coupe leaves, thinks about it and comes back.
local d = require("house.drawing")
local street = require("house.street")
local prop = require("things")
local front = {FACE=-1.25, CURB=-.30, LANE=.80, PARK=-4.15, FAR=12.2, AWAY=48, BACK=50}
local sides = {-1,1}
local iron = "1d2231"

function front.maps(maps)
    street.textures(maps,"CAFÉ LUC")
    local p = d.page(700,320,"16323a")
    p:rectangle({10,10,689,309},nil,"d9a94f",9)
    p:fit("SPECIAL",{52,34,648,156},"ffe9b8")
    p:fit("AGENTS",{52,166,648,288},"ffe9b8")
    maps.blade = p:grain(3)
end

------------------------------------------------------------------ the street

local function lamp(m)
    m:part("streetlamp",function()
        m:lathe({0,0,0},{{0,.12},{.12,.12},{.50,.075},{.62,.05},{2.86,.038},{2.92,.13},{2.98,.12}},iron,"grain",8,.5,0)
        m:lathe({0,2.97,0},{{0,.12},{.05,.15},{.46,.20},{.48,.20}},"ffd793","grain",8,.3,-1)
        m:lathe({0,3.45,0},{{0,.25},{.06,.22},{.24,.07},{.30,0}},iron,"grain",8,.5,0)
    end)
end

--- 1 of the shared houses with some of its people still awake.
local function house(m,x,z,turn,i,seed,far)
    m:at({x,0,z},ry(turn),function()
        street.building(m,i,rng(seed),far)
        local rows = rng(seed):integers(3,6)
        local random = rng(seed+700)
        for row=0,rows-1 do
            for _,c in ipairs{-2.53,0,2.53} do
                if random:random()<.42 then
                    local y = 4.72+2.98*row
                    m:box({c,y,.150},{.98,1.80,.05},random:choice{"f0a552","e8934a","f4bd6c"},"plaster",1,-1)
                    m:box({c,y,.180},{.055,1.84,.03},"3a2622","elm",1,0)
                    for _,k in ipairs{-.40,.28} do m:box({c,y+k,.180},{1.0,.05,.03},"3a2622","elm",1,0) end
                end
            end
        end
    end)
end

function front.build(m)
    m:quad({{front.CURB,0,6},{9,0,6},{9,0,-46},{front.CURB,0,-46}},"8a8290","setts",{4.5,26},nil,30)
    m:box({(front.FACE-.4+front.CURB)/2,-.02,-20},{front.CURB-front.FACE+.4,.16,52},"9a8c86","plaster",2,0)
    m:box({7.0,-.02,-20},{2.0,.16,52},"9a8c86","plaster",2,0)
    for z=-44,5,1.2 do m:box({front.CURB-.06,-.015,z},{.14,.17,1.17},"b7a89d","plaster",2,0) end
    local order = {[0]=1,4,0,3,6,1}
    for i=0,5 do
        house(m,front.FACE,.35-8.05*i,90,order[i],5900+i,i>1)
        house(m,7.6,-3.2-8.05*i,-90,(i*2+3)%7,5930+i,true)
    end
    house(m,-.6,-45,0,5,5961,true)
    house(m,7.4,-45,0,2,5962,true)
    m:box({3.2,8,-49},{3.4,16,3.2},"8e7464","plaster",1,0)
    m:lathe({3.2,16,-49},{{0,2.7},{2.4,1.0},{3.5,0}},"5a4848","grain",8,.5,0)
    for i=-1,1 do m:box({3.2+i*.9,14.4,-47.36},{.42,1.5,.10},"ffae5c","plaster",1,-1) end
    for i=0,4 do
        m:at({front.CURB-.17,.06,-10.9-7.4*i},identity(),function() lamp(m) end)
        m:at({6.2,.06,-6.0-7.4*i},identity(),function() lamp(m) end)
    end
    for i=0,3 do
        local z = -7.5-6.6*i
        local a,b,c = vec(front.FACE,5.9,z),vec(2.7,4.75,z-.5),vec(7.6,6.1,z-1.1)
        local last
        for j=0,12 do
            local u = j/12
            local q = a*(1-u)^2+b*2*u*(1-u)+c*u*u
            if last then m:tube({last,q},.010,"221f29","grain",4,.5,0) end
            if j>0 and j<12 then m:ball(q-vec(0,.07,0),.055,"ffd48a","grain",6,.3,-1) end
            last = q
        end
    end
    street.car(m,{5.0,0,-15.5},"3b2a45")
    street.car(m,{5.0,0,-21.5},"24344a",true)
    street.car(m,{5.0,0,-28.5},"4a2d2d")
    -- The agency's sign hangs over the pavement. Its door is open behind Gus.
    m:tube({{front.FACE,3.58,-2.62},{front.CURB+.36,3.58,-2.62}},.022,"20242f","metal",7,.5,0)
    m:box({-.41,3.20,-2.62},{1.04,.476,.055},"0f2329","metal",1,0)
    m:at({-.41,3.20,-2.62},identity(),function() m:hang("blade",1.01,.462,{0,0,.0285},false,-1) end)
    for _,x in ipairs{-.79,-.03} do m:tube({{x,3.43,-2.62},{x,3.58,-2.62}},.008,"20242f","metal",5,.5,0) end
    m:quad({{front.FACE+.02,.065,1.0},{front.CURB-.02,.065,1.25},{front.CURB-.02,.065,-.55},{front.FACE+.02,.065,-.30}},"f0b468","grain",{1,1},nil,-1)
end

------------------------------------------------------------------ the coupe

--- How far down the street it is. It comes back no faster than it left.
function front.travel(f)
    local go = clip((f-front.at("moment.leave"))/front.AWAY,0,1)
    local back = clip((f-front.at("moment.back"))/front.BACK,0,1)
    local function move(u) return u*u*(3-2*u) end
    return front.FAR*(move(go)-move(back))
end

--- Brake lights, then reversing lights, then brake lights again at the door.
function front.lights(f)
    local back = front.at("moment.back")
    local stop = f>=front.at("moment.brake") and f<back and 1 or f>=back+front.BACK-5 and 1 or 0
    local reverse = f>=back-3 and f<back+front.BACK+1 and 1 or 0
    return stop,reverse
end

function front.car(f)
    local s = front.travel(f)
    return {pos={front.LANE,0,front.PARK-s},rot=ry(180),controls={travel=s,wheel_spin=s*169},omit={"glass_L"}}
end

--- From the car's own axes to the street's.
function front.out(f,v)
    local car = front.car(f)
    return vec(car.pos)+car.rot*vec(v)
end

--- The reading glasses. Off his face, out of the window, over our heads.
function front.glasses(p,f)
    local t = f-front.at("moment.fling")
    if t<-6 then return p.H,p.R.head,"on" end
    local R = front.car(f).rot
    local free,turn = front.out(f,{.875,1.235,.10}),R*ry(62)*rx(-12)
    if t<0 then
        local u = ease(t,-6,0)
        return mix(p.H,free,u)+R*vec(.02,.03,.13)*sin(pi*u),slerp(p.R.head,turn,u),"hand"
    end
    local u = t/14
    return free+R*vec(.70*u,.22*u-.06*u*u,.66*u),turn*rz(24*t)*rx(10*t),"air"
end

function front.moving(m,f)
    local stop,reverse = front.lights(f)
    local car = front.car(f)
    m:at(car.pos,car.rot,function()
        for _,s in ipairs(sides) do
            m:box({s*.722,.871,-2.085},{.318,.074+.030*stop,.060},stop==1 and "ff3626" or "a11620","grain",1,-1)
            if stop==1 then m:box({s*.722,.871,-2.118},{.286,.048,.010},"ffd8bc","grain",1,-1) end
            if reverse==1 then m:box({s*.482,.846,-2.120},{.126,.050,.030},"fffbe8","grain",1,-1) end
        end
    end)
end

return front
