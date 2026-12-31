local d=require("house.drawing")
local b={}
local gold,light,shade,ink="df9c44","ffdb7a","875025","153839"
local function rim(m,y,w,h,c)
    m:lathe(O,{{y,w-.003},{y+.002,w},{y+h,w},{y+h+.002,w-.003}},c,"metal",24,.53,60)
end
local function barrel(m,w,h)
    m:lathe(O,{{0,0},{0,w*.97},{.004,w},{h*.775,w},{h*.822,w*.96},{h*.961,w*.612},{h,w*.44},{h,0}},gold,"metal",24,.51,60)
    rim(m,.001,w*1.023,.01,shade)
    rim(m,.008,w*1.05,.005,light)
    rim(m,h*.765,w*1.03,.004,light)
    rim(m,h*.791,w,.004,shade)
    m:tube({{0,h-.006,0},{0,h+.027,0}},w*.445,gold,"rib",20,.3,60)
    rim(m,h,w*.497,.004,shade)
    rim(m,h+.019,w*.478,.006,light)
end
local function slug(m)
    local C=vec(0,.104,.078)
    m:ball(C,{.04,.038,.009},"281d20","grain",12,.38)
    for i=1,15 do
        local a=i*2*pi/15
        local v=vec(cos(a),sin(a),0)
        local out=.044+(i*3%7)*.004
        local p=C+.035*v
        local q=C+v*out-Z*(.001+v.x^2*.018)
        m:tube({C+.017*v,p+Z*.005,mix(p,q,.62),q},{.013,.009,.0024,.0007},i%4==0 and "572e18" or "37201a","metal",5,.34)
        m:tube({C+.025*v+Z*.009,p+Z*.003,q},{.003,.0066,.001},i%2==0 and "814924" or "fed474","metal",5,.3,60)
    end
    m:ball(C+.007*Z,{.026,.027,.011},"1f171d","grain",11)
    m:at(C+Z*.01,rx(74)*rz(-12),function()
        m:lathe(O,{{-.01,0},{-.009,.022},{.014,.018},{.018,.019},{.021,.014},{.021,0}},"ac5128","metal",11,.35)
        rim(m,.01,.019,.003,"ee9f59")
        m:ball({0,.021,0},{.016,.005,.015},"716d6a","metal",10,.28)
        m:ball({-.005,.024,.002},{.008,.003,.006},"cac0b5","grain",7,.31)
    end)
end
local function label(m)
    local function at(i,y)
        local a=(i-6)*pi/18
        return {.0821*sin(a),y,.0821*cos(a)}
    end
    for i=0,11 do
        m:quad({at(i,.049),at(i+1,.049),at(i+1,.146),at(i,.146)},"ffffff","label",{1/12,1},{i/12,0},-1)
    end
end
local function bottle(m)
    barrel(m,.081,.222)
    for _,y in ipairs{.026,.151} do
        rim(m,y,.082,.01,ink)
        rim(m,y+.004,.0828,.002,light)
    end
    label(m)
    m:at(O,ry(116),slug)
end
function b.press(f)
    if f<=1526 or f>=1559 then return 0 end
    return ease(f,1526,1531)-ease(f,1532,1542)+.09*pulse(f,1544,1.8)
end
function b.draw(m,f)
    m:part("urn",bottle)
    m:at(-.026*b.press(f)*Y,function()
        m:tube({{0,.241,0},{0,.297,0}},.013,shade,"metal",14,.4,60)
        m:lathe(O,{{.279,.014},{.28,.034},{.284,.042},{.302,.042},{.31,.036},{.314,0}},gold,"metal",20,.54,60)
        rim(m,.294,.044,.007,light)
        m:tube({{0,.294,0},{-.083,.295,0},{-.11,.291,0},{-.127,.263,0}},{.016,.014,.015,.012},gold,"metal",10,.53,60)
        m:tube({{-.04,.305,0},{-.092,.305,0},{-.111,.301,0},{-.134,.267,0}},.0035,light,"metal",8)
        m:ball({-.127,.262,0},{.009,.004,.008},"442124","metal",9)
    end)
end
function b.son(m,tall)
    local h=tall and .124 or .1
    barrel(m,.034,h)
    rim(m,.02,.035,.034,"fff0cd")
    m:ball({0,.039,.035},{.012,.012,.002},"b15631","grain",8)
    m:tube({{0,h+.022,0},{0,h+.046,0}},.006,shade,"metal")
    m:tube({{0,h+.046,0},{0,h+.056,0}},.018,light,"metal",12,.32,60)
    m:tube({{0,h+.051,0},{.044,h+.052,0},{.055,h+.041,0}},.006,gold,"metal",10,.3,60)
    m:at({0,h-.014,.028},rz(tall and -8 or 10),function()
        for _,s in ipairs{-1,1} do
            m:quad({{s*.003,0,0},{s*.027,-.014,-.002},{s*.032,.017,-.006},{s*.002,.004,0}},"16131e","cloth")
            m:quad({{0,0,.002},{s*.012,0,.002},{s*.024,-.031,.004},{s*.011,-.029,.008}},"1e1a26","cloth")
        end
        m:ball({0,0,.002},{.009,.01,.006},"33283b","cloth",8)
    end)
end
function b.map()
    local p=d.page(475,255,"faedc1")
    p:rectangle({3,4,472,252},nil,ink,7)
    p:rectangle({14,14,461,240},nil,"ba8847",4)
    p:fit("GOON",{28,25,447,138},ink,true)
    p:fit("LOTION",{29,144,446,227},ink)
    return p:grain(6)
end
return b
