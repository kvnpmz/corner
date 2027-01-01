local d=require("house.drawing")
local p={radius=.389,travel=.0762,cap=.144}
local rose,deep,cream="eb6081","a22046","fff2c2"
function p.distance(f)
    return p.travel*keys(f,{{955,0},{972,.065},{1004,.215},{1020,.26},{1047,.93},{1056,1}})
end
function p.center(f)
    return -.047+p.distance(f)
end
function p.bead(f)
    return keys(f,{{1052,0},{1066,.18},{1083,.77},{1090,1.06},{1096,.981},{1106,1}})
end
function p.logo()
    local a=d.page(740,368,"ffeac1")
    a:rectangle({5,5,734,362},"ac1d42")
    a:rectangle({14,14,725,353},"fff0cc")
    a:fit("GOON",{45,7,695,237},"992345",true)
    a:rectangle({40,237,699,332},"af2446")
    a:fit("L O T I O N",{66,237,680,328},"fff2c9")
    return a:grain(4)
end
function p.rail(m)
    m:box({0,-.016,0},{4,.032,.152},"b1a28d","metal",4.7,8)
    m:box({0,-.053,0},{4,.044,.053},"6e4740","metal",8.6)
    m:box({0,-.092,0},{4,.039,.027},"51363a","metal",7)
    m:box({0,-.123,0},{4,.023,.144},"503636","metal",6)
    m:box({0,-.237,0},{2,.20,1.8},"56444a","elm",4)
    m:box({0,.34,-.85},{8,1,.05},"352635","metal")
    for i=1,3 do
        m:box({0,-.022+i*.08,-.75},{2,.027,.05},"7a5951","metal",4)
    end
end
--- Profile built on the axle, with a worn white witness mark on the rim.
function p.wheel(m)
    local r=p.radius
    m:at(O,rx(90),function()
        m:lathe(O,{{-.082,0},{-.082,.417},{-.059,.417},{-.051,r},{.053,r},{.06,.381},{.06,.339},{.046,.33},{.03,.29},{.03,.15},{.07,.122},{.071,0}},"343039","metal",96,.36,8,{7,2})
        m:lathe(O,{{-.052,r+.0001},{.053,r+.0001},{.0601,.381},{.0601,.349}},"b19f83","metal",96,.25,8,{9,1})
        m:lathe(O,{{.0602,.372},{.0602,.363}},"635253","metal",96,.18,8,{11,1})
        m:lathe(O,{{.046,.33},{.032,.292},{.032,.156}},"813436","metal",80,.37,8,{5,1})
    end)
    for i=0,11 do
        m:at(O,rz(30*i+10),function()
            m:tube({{0,-.322,.034},{0,-.322,.058}},.012,"c77b41","metal",6)
            if i%3==0 then m:box({0,-.363,.061},{.034,.039,.0007},"ffca61","grain",10) end
        end)
    end
end
local function edge(f,x)
    local dx=math.max(x-p.center(f),0)
    return .0016+p.radius-math.sqrt(p.radius*p.radius-dx*dx)
end
--- The moving circle bears on the foil. Once crimped, the tail stays flat.
function p.height(f,x)
    local h=(.0035+.021*ease(x,-.021,.099))*(1-.56*ease(f,1026,1056)*ease(x,.033,.082)*(1-ease(x,.1,.135)))
    return mix(math.min(edge(f,x*.78+.016)-.00025,h),h,ease(x,.04,.102))
end
local function tube(m,f)
    local function height(x) return p.height(f,x) end
    local body={}
    for i=0,32 do
        local x=-.036+.005*i
        local h=height(x)
        local w=.035-.004*ease(x,.044,.119)-.006*ease(x,.11,.124)
        body[#body+1]={x,h*.5,w,-h*.5,0}
    end
    body[#body+1]={.132,.0068,.011,-.0086,0}
    body[#body+1]={.134,.0067,0,-.0086,0}
    m:at(O,rz(-90),function()
        m:lathe(O,body,rose,"grain",20,.59,8,{2,1},nil,nil,0,.59)
    end)
    for i=0,15 do
        local x=.027+i*.005
        local function pt(a,z) return {a,height(a)+.00013,z} end
        m:quad({pt(x,.019),pt(x+.005,.019),pt(x+.005,-.019),pt(x,-.019)},"ffffff","brand",nil,nil,0,{{i/16,0},{(i+1)/16,0},{(i+1)/16,1},{i/16,1}})
    end
    for _,x in ipairs{.016,.115} do
        local h=height(x)
        m:at({x,h*.5,0},rz(-90),function()
            m:lathe(O,{{-.0015,h*.52+.0003,x<.1 and .0356 or .031},{.0015,h*.52+.0006,x<.1 and .0356 or .031}},cream,"grain",20,.6,0,nil,nil,nil,0,.58)
        end)
    end
    m:box({-.034,.00066,0},{.012,.0013,.074},deep,"grain",18)
    local function spout(x,b,r,c)
        m:tube({{x,.0086,0},{b,.0086,0}},r,c,"grain",24,.49,8)
    end
    spout(.130,.136,.0085,deep)
    spout(.135,p.cap,.0084,"ebad52")
    spout(.137,.139,.0085,cream)
    spout(p.cap,.1465,.0045,deep)
    spout(.1465,.1466,.0033,"421823")
    m:box({.145,.009,-.0092},{.005,.005,.005},deep)
    m:tube({{.146,.009,-.0184},{.150,.009,-.0184}},.009,"f1a542","grain",18,.6)
    m:tube({{.150,.009,-.0184},{.1506,.009,-.0184}},.0075,deep,"grain",18)
    m:tube({{.1506,.009,-.0184},{.152,.009,-.0184}},.003,"ecbe73","grain",14)
    local b=p.bead(f)
    if b>.003 then
        local q=vec(.146+.007*b,.0088+.002*b-.0016*pulse(f,1091,4),0)
        m:ball(q,{.010*b,.0096*b,.0097*b},"fff6d7","grain",22,.83,63)
        m:ball(q+vec(.005,.007,.003)*b,{.0017*b,.0013*b,.0023*b},"ffffef","grain",10,.85,-1)
    end
end
function p.draw(m,f)
    local x=p.center(f)
    m:at({x,p.radius+.0016,0},rz(-p.distance(f)/p.radius*180/pi),function() m:part("steel",p.wheel) end)
    m:at({.016,0,.033},ry(-39),function() tube(m,f) end)
end
return p
