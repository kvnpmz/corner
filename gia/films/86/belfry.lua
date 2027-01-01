local d=require("house.drawing")
local b={shot=851}
local level=vec(1.082,1.579,1.694)
local muzzle=vec(.108,.1197,0)
local r=ry(-11)*rz(41)
b.hit=level+r*(muzzle+6.67*X)
b.pivot=b.hit+vec(.625,1.073,-.387)
function b.gun(f)
    local up=ease(f,814,841)
    local kick=f<=851 and 0 or pulse(f,853,2.14)
    local lower=ease(f,860,882)
    local q=up-lower
    local o=level+vec(-.327*(1-q)-.076*kick,-.603*(1-q)+.041*kick,.077*(1-q))
    return o,ry(-11-23*(1-q))*rz(-38+79*q+15*kick)
end
function b.arm(p,f)
    local o,R=b.gun(f)
    return d.repose(p,{L=d.spec(o+R*vec(-.134,.038,-.008),{-.31,-.87,-1.1},R*X,R*Z,"trigger")})
end
function b.tower(m)
    m:at(b.pivot,function()
        m:box({0,-4.987,-.27},{3.21,4.731,3.26},"bb7754","plaster")
        for _,q in ipairs{-1,1} do
            for _,z in ipairs{-.932,.873} do
                m:box({q*1.26,-1.052,z},{.396,3.826,.387},"d4956b","plaster")
                for _,y in ipairs{.528,-2.60} do
                    m:box({q*1.26,y,z},{.537,.276,.533},"f4c89b","plaster")
                end
            end
            for j=0,2 do
                m:tube({{q*1.54,-6.61,j*1.198-1.187},{q*1.54,-3.54,j*1.198-1.187}},.193,"eac390","plaster",10)
            end
        end
        for _,y in ipairs{-2.89,.75} do
            m:box({0,y,0},{3.549,.22,3.28},"d5a97d","plaster")
            m:box({0,y+.153,0},{3.736,.121,3.47},"774840","elm")
        end
        m:box({0,-3.241,-.014},{3.411,.54,3.233},"ead3a8","plaster")
        m:hang("law",3.206,.429,{0,-3.231,1.61},false,-1)
        m:at({-1.709,-3.231,0},ry(-90),function() m:hang("law",3.048,.431,O,false,-1) end)
        m:tube({{0,.93,0},{0,2.97,0}},{2.264,.15},"336062","metal",8)
        m:ball({0,3,0},.159,"ffb64a","metal",9)
        m:tube({{0,2.69,0},{0,3.73,0}},.043,"eed67c","metal")
        m:box({0,.198,0},{2.719,.357,.316},"5c3630","elm")
        m:tube({{0,0,-.935},{0,0,.911}},.117,"603c2b","metal",9)
    end)
end
local function bell(m)
    m:lathe(O,{{.122,0},{.122,.152},{-.191,.183},{-.234,.389},{-.282,.437},{-.613,.478},{-.963,.581},{-1.063,.739},{-1.144,.796},{-1.213,.81},{-1.247,.748},{-1.197,.68}},"e49d30","metal",20)
    m:lathe(O,{{-1.204,.708},{-1.053,.444},{-.611,.281},{-.344,.01}},"5c3024","metal",20)
    for _,y in ipairs{-.372,-.431,-.866,-1.133} do
        local radius=y< -1 and .807 or y<-.55 and .571 or .473
        m:tube({{0,y,0},{0,y+.039,0}},radius,"ffdd80","metal",20)
    end
    m:box({0,-.077,0},{.742,.147,.54},"a45822","metal")
end
function b.draw(m,f)
    if f>=815 and f<=881 then
        local o,R=b.gun(f)
        m:at(o,R,function() d.pistol(851,1.37)(m,f) end)
    end
    local t=math.max(0,(f-858)/30)
    m:at(b.pivot,rz(34*sin(t*8)*exp(-t*1.41)),function()
        m:part("brass",bell)
        m:at(O,rz(-19*sin(t*10.1)*exp(-t*.97)),function()
            m:tube({{0,-.29,0},{0,-1.496,0}},.061,"6f3822","metal")
            m:ball({0,-1.46,0},.171,"85472a","metal",10)
        end)
    end)
    if f>=858 and t<.43 then
        for j=1,28 do
            local a=j*2.4
            local v=vec(-1.03+.82*cos(a),sin(a),cos(a))*(1+j%4)
            local q=b.hit+t*v-Y*(4.91*t*t)
            m:tube({q,q-.031*v},.014,"ffe787","grain",5,1,-1)
        end
    end
end
function b.test()
    local o,R=b.gun(851)
    local v=b.hit-o-R*muzzle
    return dot(v,R*X)>6 and length(cross(v,R*X))<.001 and (R*X).y>.6
end
return b
