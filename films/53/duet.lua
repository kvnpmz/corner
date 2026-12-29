local d = require("house.drawing")
local b = require("blocking")
local duet = {}

function duet.laptop(p)
    return p.S+p.C*{.112,-.222,.225},p.C*ry(9)*rz(8)
end

function duet.computer(m,p)
    local at,rot = duet.laptop(p)
    m:at(at,rot,function()
        m:box({0,0,0},{.313,.229,.026},"2d243a","metal")
        m:box({0,0,.012},{.312,.225,.016},"958eaa","metal")
        m:box({0,.002,.021},{.3,.212,.003},"575369","metal")
        m:box({0,-.103,-.015},{.267,.017,.013},"151226","metal")
        for _,x in ipairs{-.125,-.08,.086} do
            m:box({x,.115,0},{.025,.002,.012},"181421")
        end
        m:at({0,.018,.025},rz(45),function()
            m:box({0,0,0},{.034,.034,.002},"ffc999","grain",1,-1)
        end)
        for _,i in ipairs{-1,1} do
            m:ball({i*.012,.03,.025},{.014,.014,.0015},"ffc999","grain",10,.75,-1)
        end
    end)
end

function duet.offer(p,f)
    local a = d.spec(p.P.root+{.093,.233,.297},{1,-1,-.33},{-.52,.32,.77},{-.46,.44,-.74},"loose")
    return d.repose(p,{L=d.blend(d.hang(p,1),{ease(f,1342,1355),a,{.082,.024,.052}})})
end

--- Keep the laptop under one arm while the other hand waves and takes Marv's elbow.
function duet.greeting(p,f)
    local origin,R = duet.laptop(p)
    local left = d.touching("L",origin+R*{.061,-.061,.034},{1,-1,-.32},R*{-1,.4,.09},R*{.1,0,-1},"loose","fingers")
    local u = ease(f,1216,1231)-ease(f,1245,1263)
    local C = p.C
    local wave = d.spec(p.S+C*{-.276,.005,.245},{-1,-1,.05},C*{.26*sin((f-1231)*.51),1,.028},C*{0,.02,1},"flat")
    local arm = d.blend(d.hang(p,-1),{u,wave,{-.048,0,.078}})
    if f>=1344 then
        local other = duet.offer(d.crew("M",f),f)
        local a,e = other.P["wrist.L"],other.P["lowerarm01.L"]
        local touch = mix(a,e,.58)+vec(-.022,.056,.035)
        local join = d.touching("R",touch,{.47,-.92,.12},{-.95,-.03,.04},{-.17,-.94,-.29},"loose","fingers")
        arm = d.blend(arm,{ease(f,1347,1365),join,{0,.117,.101}})
    end
    return d.repose(p,{L=left,R=arm})
end

function duet.passenger(f)
    local t = ease(f,1430,1459)
    local duck = sin(t*pi)
    local x = -1.182+.812*t
    local p = d.perform({x=x,y=.806-.428*t,z=-.239,seat=1,bx=19+29*duck-32*t,
        hips=-72*(1-t),by=-62*(1-t),yaw=-59+68*t,roll=9,smile=.42,
        pitch=8+27*duck-8*t,rx=x-.21,ry=.745,rz=.076,lx=x+.17,ly=.73,lz=.089},f)
    local ankles = {}
    for _,s in ipairs{1,-1} do
        ankles[s==1 and "L" or "R"] = {{-.37+.125*s,.295,.38+.18*t},ry(-11),rx(-90)}
    end
    return d.repose(p,nil,ankles)
end

function duet.hold(p,f)
    local handle = vec(-.916,.775,.722)+ry(b.door(f))*{.209,.475,-1.155}
    local a = d.touching("R",handle+{0,.023,0},{-.1,-1,-.45},{.08,-.22,1},{0,-1,-.33},"loose","fingers")
    return d.repose(p,{R=d.blend(a,{ease(f,1467,1479),d.hang(p,-1),{0,.043,0}})})
end

function duet.strap(m,p,distance)
    local path = {vec(-.158,.45,distance-.066)}
    for _,q in ipairs{{.115,-.333,.139},{.023,-.19,.201},{-.075,-.058,.188},{-.129,.017,.145},{-.152,.062,.057}} do
        path[#path+1] = p.S+p.C*q
    end
    path[#path+1] = vec(-.533,1.035,distance-.274)
    path[#path+1] = vec(-.739,1.045,distance-.449)
    local v = vec(.023,.015,0)
    for i=1,#path-1 do
        local x,y = path[i],path[i+1]
        m:quad({x-v,x+v,y+v,y-v},"1f1a30","cloth",nil,nil,8)
    end
end

--- Shield the keyboard with the report while tapping the password.
function duet.private(p,f)
    local mouse = d.touching("R",{.006,.807,.47},{-.45,-1,-.41},{-.32,-.35,1},{0,-1,0},"point","index")
    local tap = 0
    for _,t in ipairs(b.KEYS) do tap=math.max(tap,pulse(f,t,1.51)) end
    local press = d.touching("R",{.24+.078*sin(.188*(f-1700)),.805-.019*tap,.457},{-.41,-1,-.44},
        {.04,-.29,1},{0,-1,0},"type","index")
    local arm = d.blend(mouse,{ease(f,1688,1703),press,{0,.065,0}})
    local shield = d.spec({.553,.863,.412},{.74,-1,-.26},{.1,.78,.64},{-1,0,.15},"pinch")
    return d.repose(p,{R=arm,L=shield})
end

return duet
