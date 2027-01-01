local d=require("house.drawing")
local y={}
local cream,red,roof,glass,navy,gold="edc992","b97056","74383c","395665","183039","d39546"
local function window(m)
    m:box(O,{.99,1.64,.12},navy,"elm")
    m:box({0,0,.08},{.884,1.531,.033},glass,"grain")
    for i=0,3 do m:box({0,.69-i*.247,.114},{.888,.079,.021},"688289","plaster") end
    m:box({0,0,.127},{.051,1.542,.034},cream,"elm")
    m:box({0,.215,.128},{.927,.05,.031},cream,"elm")
    for _,s in ipairs{-1,1} do
        m:box({s*.49,0,.128},{.081,1.691,.143},cream,"plaster")
        m:box({0,s*.81,.112},{1.166,.122,.263},cream,"plaster")
    end
    m:box({0,-.387,.302},{1.039,.044,.053},navy,"metal")
    for i=-4,4 do m:box({.113*i,-.58,.302},{.023,.451,.021},navy,"metal") end
end
local function tree(m)
    m:lathe(O,{{0,.256},{.51,.338},{.53,.38},{.59,.392},{.593,0}},"b7643d","plaster")
    m:lathe(O,{{.527,.39},{.558,.391}},cream,"grain")
    m:tube({O,{.033,1.342,.009}},.067,"604030","elm")
    for i=0,26 do
        local a=i*2.4
        local u=i/27
        local r=.177-.131*u
        local w=.354-.272*u
        local col=({"495537","465741","284432","526b39","56663d","596f42"})[i%6+1]
        m:ball({r*cos(a),.91+u*1.775,r*sin(a)},{w,.48*(1-.41*u),w},col,"plaster",7,.33)
    end
end
function y.build(m)
    m:box({0,-.061,0},{35,.12,25},"655c5c","plaster",.82)
    for i=-3,3 do
        local x=2.484*i
        m:box({x+.081,.002,.32},{.071,.006,4.676},"dcc691","grain")
    end
    for i=-3,3 do
        local x=i*4.8
        m:box({x,4.25,-6.3},{4.796,8.5,2.81},i%2==0 and red or "d49466","plaster",.5)
        m:box({x,.45,-4.82},{4.806,.9,.27},"875949","plaster")
        for j=0,3 do
            local h=j*2.51
            m:box({x,h+.42,-4.83},{4.822,.133,.22},cream,"plaster")
            m:box({x-2.39,h+1.709,-4.799},{.3,2.492,.24},cream,"plaster")
            for s=-1,1 do
                if i~=0 or j>0 or s~=0 then
                    m:at({x+s*1.498,h+1.664,-4.838},function(m) m:part("casement",window) end)
                end
            end
        end
        m:box({x,8.66,-6.28},{4.78,.61,3.2},roof,"grain")
    end
    m:box({0,1.35,-4.76},{1.72,2.7,.27},cream,"plaster")
    m:box({0,1.26,-4.57},{1.524,2.52,.21},navy,"elm")
    for _,s in ipairs{-1,1} do
        m:box({s*.366,1.522,-4.444},{.58,1.69,.047},glass,"grain")
        m:box({s*.081,1.147,-4.394},{.044,.359,.056},gold,"metal")
        m:at({s*1.848,0,-3.737},function(m) m:part("topiary",tree) end)
    end
    m:box({0,2.741,-4.562},{2.11,.209,.63},cream,"plaster")
    m:box({0,3.111,-4.51},{1.811,.562,.18},navy,"grain")
    m:hang("agency",1.79,.527,{0,3.111,-4.413},false,-1)
end
function y.pose(k,f)
    local c=d.row(k,f)
    local row={jaw=c.jaw,fric=c.fric,wide=c.wide,round=c.round,bx=-1+.53*sin(f*.08)}
    if k=="G" then
        local slant=ease(f,1377,1402)-ease(f,1465,1481)+ease(f,1557,1571)
        row.by=-5
        row.yaw=-33*slant
        row.gazeX=-24*(ease(f,1371,1377)-ease(f,1460,1465)+ease(f,1553,1557))
        row.pitch=1+3*pulse(f,1477,12)
        row.blink=pulse(f,1419,3)+pulse(f,1560,3)
        row.brow=-.17+.32*pulse(f,1577,13)
    else
        local look=ease(f,1416,1440)-ease(f,1468,1505)
        row.yaw=8+27*look
        row.by=4
        row.gazeX=4+19*(ease(f,1411,1415)-ease(f,1458,1464))
        row.gazeY=-14*pulse(f,1471,7)
        row.blink=pulse(f,1465,3)+pulse(f,1546,3)
        row.pitch=1.5+6*pulse(f,1477,10)-4*ease(f,1486,1526)
        row.roll=1.7-4*ease(f,1503,1538)
        row.smile=.067
    end
    return d.ride(f,k=="G",{},O,ry(0),row)
end
function y.shade(f)
    return ease(f,1548,1560)-.067*pulse(f,1562,2)
end
function y.moving(m,f)
    local u=math.max(0,y.shade(f))
    local h=.422*u
    m:tube({{-.666,.924,.288},{-.053,.924,.288}},.021,"302231","metal",11)
    if h>.0005 then
        m:quad({{-.67,.93,.284},{-.044,.93,.284},{-.044,.93+h,.284},{-.67,.93+h,.284}},"ffffff","private",{1,u},{0,1-u},-1)
        m:tube({{-.667,.931+h,.284},{-.047,.931+h,.284}},.013,gold,"metal",11)
    end
end
return y
