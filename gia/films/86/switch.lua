local d=require("house.drawing")
local s={}
local function place(f)
    local u=ease(f,299,321)-ease(f,346,366)
    local tap=ease(f,324,333)-ease(f,335,342)
    local o=vec(.317,1.197-.256*(1-u)-tap*.008,1.77+.027*u)
    return o,rx(-27+3*tap)*rz(-8),tap
end
local function body(m)
    m:box(O,{.104,.155,.031},"291e33","metal")
    m:box({0,0,.016},{.097,.147,.009},"e95c7f","metal")
    m:box({0,.001,.021},{.089,.14,.006},"283041","metal")
    for _,q in ipairs{-1,1} do
        m:box({.021*q,-.035,.025},{.034,.034,.008},"131723","metal")
        m:box({.021*q,-.035,.03},{.019,.005,.003},"ffe1ae","grain")
    end
    m:box({.021,-.035,.03},{.005,.018,.003},"ffe1ae","grain")
    m:tube({{0,.067,0},{0,.097,0}},.012,"3c2c3b","metal",8)
    local arc={}
    for i=0,12 do arc[i+1]={.022*cos(i*pi/6),.11+.022*sin(i*pi/6),0} end
    m:tube(arc,.004,"dbb761","metal",6)
end
function s.draw(m,f)
    local o,R,u=place(f)
    m:at(o,R,function()
        m:part("fob",body)
        m:at({0,.026,.038-.009*u},function()
            m:tube({{0,0,-.016},O},.031,"d33835","metal",14)
            m:ball({-.005,-.009,.002},{.011,.008,.002},"fff0b4","grain",7,1,-1)
            m:box({.004,.003,.002},{.005,.026,.002},"fff0b4","grain",1,-1)
            m:box({.009,.012,.002},{.014,.006,.002},"fff0b4","grain",1,-1)
        end)
        m:box({0,-.06,.025},{.015,.004,.003},f<333 and "bdf77b" or "fb2d28","grain",1,-1)
    end)
end
function s.pose(p,f)
    local o,R,u=place(f)
    local a=d.touching("L",o+R*vec(.044,-.024,-.003),{1,-1,-.67},R*vec(-.73,.17,.53),R*vec(-.45,0,-1),"hold","fingers")
    local tip=o+R*vec(-.053*(1-u),.026-.05*(1-u),.029+.068*(1-u))
    local b=d.touching("R",tip,{-.72,-1,-.53},R*vec(.78,.28,-.5),R*vec(.04,-1,-.41),"point","index")
    return d.repose(p,{L=a,R=b})
end
function s.contact(f)
    local o,R,u=place(f)
    return o+R*vec(0,.026,.038-.009*u)
end
return s
