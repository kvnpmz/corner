local d=require("house.drawing")
local gear={}

function gear.label()
    local a=d.page(480,320,"ffeabb")
    a:rectangle({0,0,480,19},"822240")
    a:rectangle({0,301,480,320},"822240")
    a:fit("ROSE",{142,28,338,81},"94283b",true)
    a:rectangle({18,92,462,214},"922246")
    a:fit("LOTION",{24,98,456,207},"fff0d0")
    a:fit("1 GAL",{116,228,364,290},"8c203e")
    return a:grain(4)
end

--- The top of the handle is the origin of every jug.
function gear.jug(m)
    local pink="ff95a2"
    m:box({-.013,-.16,0},{.172,.162,.128},pink,"grain")
    m:box({-.013,-.164,0},{.152,.164,.144},"fa8098","grain")
    for _,side in ipairs{-1,1} do
        m:tube({{-.013+side*.072,-.24,0},{-.013+side*.072,-.083,0}},{.018,.018},"fa8b99","grain",8)
    end
    m:box({-.013,-.233,0},{.176,.016,.139},"cb506e","grain")
    m:box({-.013,-.092,0},{.176,.019,.14},"fa92a2","grain")
    m:lathe({-.071,-.077,0},{{-.04,.032},{.002,.031},{.022,.026},{.066,.024}},"ffb2b1","grain",10)
    m:lathe({-.071,-.023,0},{{0,.028},{.008,.028},{.01,.026},{.012,.03},{.04,.03},{.044,.026},{.044,0}},"065063","rib",12,.55)
    m:lathe({-.071,-.023,0},{{.006,.029},{.01,.029}},"f9cb7d","grain",12)
    m:tube({{-.046,-.071,0},{-.046,-.014,0},{-.036,0,0},{.048,0,0},{.062,-.013,0},{.062,-.088,0}},.0135,"ffbac0","grain",9)
    m:hang("label",.149,.10,{-.013,-.163,.073},false)
end

function gear.bucket(m)
    local body="ffb429"
    m:lathe(O,{{-.318,0},{-.318,.105},{-.304,.108},{-.12,.144},{-.105,.15},{-.096,.15},{-.096,.138},{-.129,.137},{-.303,.098},{-.303,0}},body,"metal",18,.42)
    m:lathe(O,{{-.312,.111},{-.297,.115},{-.294,.112}},"833726","metal",18)
    m:lathe(O,{{-.15,.142},{-.137,.144}},"ffffb1","grain",18)
    m:lathe(O,{{-.111,.151},{-.094,.151},{-.091,.139}},"fdda86","grain",18)
    m:tube({{-.146,-.14,0},{-.143,-.074,0},{-.104,-.014,0},{-.058,0,0},{.058,0,0},{.104,-.014,0},{.143,-.074,0},{.146,-.14,0}},.0055,"443746","metal",8)
    m:tube({{-.073,0,0},{.073,0,0}},.016,"88381a","elm",8)
    for _,x in ipairs{-.145,.145} do m:ball({x,-.135,0},.013,"543a36","metal",8) end
end

function gear.level(f)
    local rise=keys(f,{{0,.394},{186,.428},{555,.463},{905,.48},{1105,.487},{1140,.492},{1176,.574},{1208,.53},{1218,.541},{1249,1.037},{1276,.907},{1312,1.058},{1342,.871},{1560,.862}})
    return rise+.023*sin(f*.075)+.012*cos(f*.152)
end

--- The last jug starts on the port side, is nudged close enough to catch, then joins the first row.
function gear.grid(f,i,j)
    local x,z=keys(f,{{0,.944,1.022},{276,.896,1.011},{383,.745,.996},{463,.67,1.026},{500,.605,1.015},{757,.602,1.031},{942,.517,1.012},{1165,.019,1.013},{1216,.03,1.021},{1264,.009,.685},{1298,0,.62}})
    local u=(i-3.5)*.205
    local v=(j-2.5)*.185
    local pull=ease(f,431,490)-ease(f,730,807)
    local bob=.009*sin(f*.114+u*6+v*3)+.004*cos(f*.18+j)
    local height=gear.level(f)+.179+bob-.055*ease(f,1169,1288)-.038*pulse(f,1322,9)
    local k=(j==1 and 1 or 0)*pull
    
    if j==1 then height=height+.055*pulse(f,389,45) end
    return vec(x+u+.011*sin(f*.077),height+k*(.25-.044*(i-1)),z+v-.231*k*math.max(0,1-.23*(i-1))+.009*sin(f*.091)),ry(3*cos(i*7+j*12))*rx(2.7*sin(.108*f+i*.3)+k*7)*rz(2.3*sin(.13*f+j*.89)+2.1*cos(i+j*.5))
end

function gear.last(f)
    local h=gear.level(f)
    local x,y,z,a,b=keys(f,{{0,-.216,0,.913,-12,10},{137,-.156,0,.817,-7,-11},{296,-.169,0,.862,4,6},{344,-.154,0,.827,4,-3},{365,.081,.027,.729,-3,-11},{376,.098,.051,.703,0,-5},{403,.08,.403,.42,-7,4},{442,.091,.418,.41,3,4}})
    local p=vec(x,h+.17+y,z)
    local r=ry(a)*rz(b+3*sin(f*.12))*rx(-3+6*sin(f*.063))
    local join=ease(f,442,498)
    local u,v=gear.grid(f,1,1)
    return mix(p,u,join),slerp(r,v,join)
end

function gear.pail(f)
    local x,y,z,angle,roll=keys(f,{
        {0,-.259,.917,.341,10,-4},{10,-.232,1.066,.363,-56,0},{19,-.18,1.022,.395,-113,9},
        {31,-.201,1.025,.382,-120,14},{45,-.216,.914,.346,-22,7},{70,-.215,.702,.336,4,0},
        {155,-.16,.742,.337,7,4},{174,-.192,.646,.381,1,2},{204,-.181,.942,.35,-8,5},
        {228,-.195,1.01,.337,-10,2},{248,-.158,1.012,.368,-110,8},{257,-.157,1.005,.363,-113,8},
        {278,-.199,.876,.377,-10,3},{318,-.219,.844,.372,-5,3},
        {334,-.493,.935,.449,-42,-5},{345,-.396,.817,.49,-62,0},{364,-.134,.801,.496,-59,0},
        {375,-.31,.828,.515,-44,5},{395,-.415,.833,.36,0,-4},{435,-.469,.743,.36,7,-8},
        {600,-.411,.731,.367,2,-6},{663,-.36,.78,.344,1,2},{824,-.359,.824,.379,6,1},
        {908,-.38,.731,.367,3,-3},{1139,-.359,.836,.365,-8,-2},{1206,-.408,.791,.378,5,-1},
        {1238,-.51,.833,.391,-12,-13},{1267,-.776,1.127,.578,-7,-11},{1355,-.81,1.112,.942,-14,-4},{1380,-.791,1.11,1.201,6,-8},{1444,-.125,1.13,1.37,-8,-15},
        {1476,.175,1.12,1.382,-9,6},{1617,1.37,1.138,.92,-16,9}})
    local clear=ease(f,36,52)-ease(f,307,333)
    local rest=ease(f,371,400)-ease(f,1215,1243)
    local bucketDepth=.461+.004*sin(f*.085)
    x=mix(x,-.193+.014*cos(f*.084),rest)
    local low=ease(f,45,60)-ease(f,181,203)
    x=mix(x,-.082,low)
    angle=mix(angle,-4,low)
    roll=mix(roll,0,low)
    z=mix(z,bucketDepth,rest+clear)
    y=y+.046*rest+.123*(ease(f,39,61)-ease(f,143,170))+.118*(ease(f,936,1004)-ease(f,1092,1171))+.075*(ease(f,525,588)-ease(f,659,740))+.041*(ease(f,1183,1202)-ease(f,1218,1235))
    angle=mix(angle,-2.8,rest)
    roll=mix(roll,-2,rest)
    local tip=ease(f,4,19)-ease(f,26,48)+ease(f,230,247)-ease(f,258,280)
    local toss=vec(.051*tip,-.044*tip,0)
    return vec(x,mix(y,gear.level(f)+.209,ease(f,1235,1255)),z)+toss,ry(41*tip)*rz(roll+2*sin(f*.082))*rx(angle+2.6*sin(f*.112))
end

function gear.knot(f)
    local p=gear.grid(f,1,1)
    local tug=ease(f,501,525)-ease(f,579,619)
    local loop=p+vec(.066,-.013,.013)
    return loop,loop+vec(.079+.119*tug,.082+.072*tug,-.04-.038*tug)
end

local function twine(m,points)
    m:tube(points,.0095,"b7330b","cloth",6)
    local q={}
    for _,p in ipairs(points) do q[#q+1]=vec(p)+{0,.004,.005} end
    m:tube(q,.0062,"ffa327","grain",6)
end

function gear.raft(m,f)
    local rails={}
    for j=1,4 do
        local row={}
        for i=1,6 do
            local p,r=gear.grid(f,i,j)
            if i==1 and j==1 then p,r=gear.last(f) end
            m:at(p,r,function() m:part("jug",gear.jug) end)
            local a=p+r*vec(.044,-.033,0)
            local b=p+r*vec(.074,-.021,0)
            rails[i]=rails[i] or {}
            if i~=1 or j~=1 or f>=486 then
                row[#row+1]=a
                row[#row+1]=b
                rails[i][#rails[i]+1]=b
                m:tube({a+{0,0,-.02},a+{.006,.009,0},a+{0,0,.022},b+{0,-.022,.015},b+{0,-.024,-.019},a+{.007,.008,-.02}},.007,"ff8323","grain",7)
            end
        end
        twine(m,row)
    end
    for i=1,6 do twine(m,rails[i]) end
    if f>=463 then
        local knot,hand=gear.knot(f)
        local release=ease(f,573,605)
        local endp=mix(hand,knot+{.185,-.052,.097},release)
        local a=gear.grid(f,2,1)
        local begin=mix(a+{.045,-.037,0},knot,ease(f,463,489))
        twine(m,{begin,mix(begin,endp,.49)+vec(0,-.04*(1-ease(f,497,525)),0),endp,endp+vec(.064,-.034,.02),endp+vec(.08,-.091,.017)})
    end
end
return gear
