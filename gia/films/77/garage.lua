local w=require("laundry")
local d=require("house.drawing")
local g={}
local deep,light,terra,brass="203841","41767b","ba603c","d5a363"
local function pipe(m,a,b,s)
    m:tube({a,b},s,"884332","metal",10)
    for i=0,4 do
        local t=i*.24+.02
        m:tube({mix(vec(a),vec(b),t-.0045),mix(vec(a),vec(b),t+.0045)},s+.012,"613e36","metal",10)
    end
end
local function window(m)
    m:box({0,0,.01},{2.52,1.14,.084},deep,"elm",1.2)
    local glass={"facc8a","f7ba77","ffdb9a","efaa63","f0a770","ffe4aa"}
    for x=-3,2 do
        for y=-1,0 do
            local u,v=x*.4+.20,.51*y+.253
            m:box({u,v,.059},{.362,.465,.033},glass[(x*3+y*7)%6+1],"plaster",.77,-1)
            for i=1,3 do
                m:box({u,v-.235+i*.02,.08},{.357,.007,.005},"d69b60","paint",.36,-1)
            end
        end
    end
    m:box({0,-.584,.064},{2.76,.115,.28},"846449","elm",1.4)
    m:box({0,-.6,.216},{2.75,.012,.028},brass)
end
local function side(m)
    m:box({0,1.84,-.117},{10.86,3.74,.218},"a67351","plaster",4.55)
    m:box({0,.718,-.019},{10.78,1.46,.078},"376469","plaster",4)
    for i=0,6 do
        m:box({0,i*.19+.116,.028},{10.66,.007,.008},"254d53","metal")
        for j=-13,12 do
            m:box({.4*j+.2*(i%2),i*.19+.21,.028},{.006,.19,.006},"2b5259","metal")
        end
    end
    for i,y in ipairs{.088,1.416,1.47,3.025,3.24} do
        m:box({0,y,.026},{10.8,i==3 and .027 or .092,.087},i==3 and "e6ad66" or deep,"metal",1.3)
    end
    for _,x in ipairs{-3.36,3.36} do
        m:box({x,1.76,.079},{.24,3.7,.272},"70422f","metal",2)
        m:box({x,.783,.166},{.28,1.56,.16},deep,"metal")
        for j=0,3 do
            m:box({x,.37+j*.252,.255},{.273,.087,.015},"e9a542","paint",1,0,{0,0},rz(19))
        end
    end
    for _,x in ipairs{-1.662,1.662} do m:at({x,2.256,0},window) end
    pipe(m,{-5,3.15,.195},{5,3.15,.195},.048)
    for _,x in ipairs{-.194,.194} do
        pipe(m,{x,.02,.092},{x,3.12,.092},.039)
        m:box({x,1.09,.161},{.17,.24,.087},"526263","metal")
        m:box({x,1.132,.206},{.12,.025,.021},terra)
    end
end
local function bottle(m,n)
    local shade=({"dbad57","c5583e","a3c7b6","467b88","f4dab0"})[n%5+1]
    local h=.14+.024*(n%4)
    m:lathe(O,{{0,.065,.049},{.016,.071,.055},{h,.071,.055},{h+.046,.03},{h+.072,.029},{h+.073,0}},shade,"plaster",12,.4,0,nil,nil,nil,0,.57)
    m:lathe(O,{{h+.059,.034},{h+.089,.034},{h+.089,0}},deep,"rib",10)
    m:lathe(O,{{.039,.072,.056},{.126,.072,.056}},"ecd5a1","grain",12,.41,0,nil,nil,nil,0,.57)
    m:ball({0,.081,.056},{.04,.036,.006},terra,"paint",8)
end
local function shelf(m)
    for _,s in ipairs{-1,1} do
        m:box({.851*s,1.175,0},{.06,2.35,.4},deep,"elm")
        m:box({.841*s,1.18,.22},{.04,2.34,.056},light,"metal")
    end
    m:box({0,1.154,-.186},{1.7,2.26,.04},"482d28","elm",2.2)
    for i=1,6 do
        local y=i*.381
        m:box({0,y-.024,0},{1.678,.052,.437},"925436","elm")
        if i%3==0 then
            for k=-4,3 do m:at({k*.188+.04,y,.09},function() bottle(m,k+i) end) end
        else
            for j=-1,1 do
                for k=1,3 do
                    m:at({.544*j+.017*sin(j+i+k),y+(k-1)*.097,.033},ry(6*sin(k+i)),function()
                        w.fold(m,({"c7724c","eac98e","467d86","e4d8ba","80554c"})[(k+j+i)%5+1],.243,.092)
                    end)
                end
            end
        end
    end
end
local function workbench(m)
    m:box({0,.424,0},{2.24,.838,.49},"74392d","elm")
    m:box({0,.87,0},{2.35,.068,.61},"b4713b","elm")
    for i=-2,2 do
        for j=0,3 do
            local x,y=i*.44,.17+j*.184
            m:box({x,y,.256},{.415,.162,.049},"934436","metal")
            m:box({x,y+.025,.3},{.182,.02,.043},brass,"metal")
        end
    end
    for j=0,5 do m:at({j*.22-.666,.907,.066},function() bottle(m,j) end) end
end
--- Open bay, glazed brick dado, old copper pipes and an amber band of high windows.
function g.room(m)
    m:box({0,-.071,0},{12,.14,11},"726662","metal",7)
    m:box({0,3.61,-.98},{11,.11,10},"515057","plaster",6)
    for i=-2,2 do
        m:box({i*2.1,3.459,0},{.12,.286,10},"3d3130","elm",4)
        m:box({i*2.1,.001,0},{.017,.002,10},"39383d","metal",2)
        m:box({0,.001,i*2.1-1.27},{11,.002,.023},"434047","metal",2)
    end
    m:at({0,0,-4.53},side)
    for _,s in ipairs{-1,1} do
        m:at({s*4.82,0,0},ry(-s*90),side)
        m:at({s*3.76,0,-1.955},ry(-s*37),shelf)
        m:box({s*2.1,.002,-1.25},{.058,.002,4.58},"b2824f","metal",2)
    end
    m:at({2.351,0,-1.04},ry(-9),workbench)
    m:at({-2.891,0,.351},ry(19),shelf)
    for _,x in ipairs{-2.42,2.42} do
        m:tube({{x,3.535,-.29},{x,2.816,-.29}},.014,deep)
        m:lathe({x,2.664,-.29},{{0,.245},{.022,.248},{.153,.068},{.219,.045},{.219,0}},terra,"metal",16)
        m:ball({x,2.653,-.29},{.128,.055,.128},"ffda77","grain",12,.7,-1)
    end
    m:at({1.372,.982,-.021},function() bottle(m,1) end)
    m:at({1.558,.982,.026},function() bottle(m,2) end)
    m:at({1.593,0,-.295},function()
        m:lathe(O,{{.015,.13},{.39,.149},{.4,.145},{.396,0}},light,"metal",14)
        m:tube({{0,.37,.095},{0,.67,.095},{0,.67,-.091},{0,.37,-.091}},.01,deep)
    end)
    m:tube({{1.586,.69,-.071},{1.713,.66,-.222},{1.738,.18,-.388},{1.761,.081,-.6},{1.765,.086,-.98}},.034,deep,"rib")
    m:at({-.466,0,.676},ry(23),function()
        for _,x in ipairs{-.281,.281} do
            for _,z in ipairs{-.19,.19} do
                m:tube({{x,.061,z},{x,.673,z}},.019,"bcaf8a","metal")
                m:tube({{x-.028,.068,z},{x+.028,.068,z}},.066,"20222d","grain",12,.4,0,nil,{0,0,1})
            end
        end
        for i,y in ipairs{.18,.67} do
            m:box({0,y,0},{.745,.046,.516},deep,"metal")
            m:box({0,y+.026,0},{.753,.009,.524},brass,"metal")
        end
        m:at({0,.701,0},function() w.full(m,4) end)
    end)
    w.pump(m)
    m:at(w.hamper,w.basket)
    for i=1,3 do m:at({-1.9+.86*i,0,-.73},ry(i*8-16),function() w.full(m,i) end) end
end
function g.shadows()
    local shadows={}
    local function add(x,z,a,b,p)
        shadows[#shadows+1]=d.shadow({x,0,z},{a,b},p or .61)
    end
    for j=1,3 do add(-1.9+.86*j,-.73,.412,.32) end
    add(-.466,.676,.408,.293,.39)
    add(-1.365,.538,.42,.328)
    add(1.29,.24,.516,.48)
    add(.153,1.03,.303,.29,.72)
    add(2.37,-1.04,1.39,.376)
    add(-2.891,.351,1.01,.369)
    return shadows
end
return g
