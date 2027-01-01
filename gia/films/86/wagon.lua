local chase=require("chase")
local men=require("pair")
local v={}
local shell="23545b"
local trim="548285"
local shadow="142638"
local yellow="ffbd54"
v.endpos=vec(chase.trap,0,-.52)
function v.at(f)
    return v.endpos-vec(0,0,2.93*(1-ease(f,971,1045)))
end
local function tire(m)
    m:at(O,rz(90),function()
        m:tube({{0,-.116,0},{0,.116,0}},.303,"201d29","elm",16)
        m:tube({{0,-.124,0},{0,.124,0}},.188,trim,"metal",12)
    end)
end
local function hull(m)
    for _,q in ipairs{-1,1} do
        m:box({q*.972,1.4,-1.972},{.162,2.118,3.9},shell,"metal")
        m:box({q*.994,1.382,.004},{.134,2.117,.087},trim,"metal")
        m:box({q*.986,.638,.071},{.132,.237,.059},"ed432a","grain",1,-1)
        m:box({q*.986,.792,.071},{.132,.073,.059},"ffa349","grain",1,-1)
        m:box({q*.86,.399,-1.28},{.46,.213,2.707},shadow,"metal")
        for _,z in ipairs{-.372,-3.32} do m:at({q*.818,.308,z},tire) end
        for j=0,4 do m:box({q*.877,1.19,-j*.48-.16},{.033,1.534,.045},trim,"metal") end
    end
    for _,x in ipairs{-.821,.821} do m:ball({x,.008,-.375},{.304,.012,.546},"282531","grain",8) end
    m:ball({0,.003,-.99},{1.11,.007,1.17},"302938","plaster",11)
    m:box({0,2.336,-1.938},{2.065,.283,3.96},shell,"metal")
    m:box({0,1.383,-2.023},{1.92,1.874,.245},shadow,"metal")
    m:box({0,1.493,-1.871},{1.399,.67,.053},"9b8968","elm")
    for j=-5,5 do m:box({j*.128,1.486,-1.828},{.048,.689,.048},shadow,"metal") end
    m:box({0,2.259,.014},{2.107,.476,.192},shell,"metal")
    m:hang("jail",1.587,.369,{0,2.254,.117},false,-1)
    m:box({0,2.49,-1.972},{2.209,.097,4.119},trim,"metal")
    m:box({0,.471,-1.481},{1.982,.142,.961},"724c38","elm")
    m:box({0,.432,-.102},{1.94,.161,.371},"865b48","elm")
    m:box({0,.195,-.024},{1.364,.313,.115},"162934","metal")
    m:box({0,.228,.039},{.507,.141,.025},"9aae9f","metal")
    for i=-2,2 do m:box({.084*i,.225,.055},{.048,.077,.024},"334651","metal") end
    m:box({0,.384,.04},{2.268,.148,.284},trim,"metal")
    for j=-4,4 do m:box({j*.226,.382,.186},{.125,.139,.011},yellow,"metal") end
    m:box({0,2.575,-.57},{1.024,.127,.22},shadow,"metal")
    for _,q in ipairs{-1,1} do m:box({q*.256,2.646,-.57},{.473,.113,.218},q==1 and "fa4537" or "86c5e9","grain",1,-1) end
end
local function panel(m,q)
    m:box({-q*.46,1.264,0},{.914,1.537,.085},shell,"metal")
    m:box({-q*.46,1.649,.04},{.687,.479,.042},shadow,"metal")
    for k=-2,2 do
        m:box({-q*.46+.132*k,1.649,.079},{.033,.47,.038},trim,"metal")
    end
    m:box({-q*.46,.738,.044},{.911,.124,.029},yellow,"metal")
    m:box({-q*.801,1.221,.094},{.165,.064,.104},"c3c397","metal")
    for _,y in ipairs{.913,1.842} do m:box({0,y,.081},{.193,.084,.04},"8fa698","metal") end
end
function v.lid(m,f)
    local u=ease(f,1331,1353)
    m:at(v.endpos+vec(-.617,.03+u*.491,-.638),rz(113*u),function()
        m:tube({{.617,-.026,0},{.617,.04,0}},.57,"252e3b","metal",16)
        m:tube({{.617,.041,0},{.617,.058,0}},.495,"795342","metal",16)
        for j=-2,2 do
            m:box({.617+j*.151,.068,0},{.063,.024,.764-.089*math.abs(j)},"322d37","metal")
        end
    end)
end
function v.open(f,q)
    local f0=q==1 and 1426 or 1434
    return 111-111*ease(f,f0,f0+19)+3*pulse(f,f0+22,2)
end
function v.up(f,i)
    local a=i==1 and 1346 or 1365
    return ease(f,a,a+20)+.065*pulse(f,a+22,3)-.084*ease(f,1416,1438)
end
function v.draw(m,f)
    if f<960 then return end
    v.lid(m,f)
    m:at(v.at(f),function()
        m:part("hull",hull)
        for _,q in ipairs{-1,1} do
            m:at({.921*q,0,.06},ry(q*v.open(f,q)),function()
                m:part(q==1 and "right" or "left",function() panel(m,q) end)
            end)
        end
        if f<1344 or f>1453 then return end
        for i=1,2 do
            local sign=i==1 and -1 or 1
            local u=v.up(f,i)
            local turn=ease(f,1384,1397)-ease(f,1405,1416)
            local high=ease(f,1416,1432)
            m:at({sign*.361,-.764+u*(i==1 and 1.698 or 1.818),-.598},ry(-4*sign),function()
                men.upper(m,i,f,-sign*39*turn+sign*18*high,-16+11*turn,sign*(high-turn),.61+.39*high)
                for _,k in ipairs{-1,1} do
                    local a=vec(k*.197,.115,0)
                    local b=vec(k*.257,-.034,.13)
                    local c=vec(.211*k,-.136+high*.418,.292)
                    men.arm(m,a,b,c)
                    m:tube({{k*.101,-.24,0},{k*.114,-.621,.136}},.097,"314459","cloth",8)
                end
            end)
        end
    end)
end
return v
