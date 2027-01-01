local d=require("house.drawing")
local S={}
local function crockery(m)
    m:box({0,0,-.015},{.65,.62,.023},"edc2a0","cloth",.4)
    for i=-9,9 do
        m:box({i*.035,0,-.0031},{.012,.62,.0005},"b4614c","cloth",.23)
        m:box({0,i*.035,-.0027},{.65,.012,.0005},"ce7b5b","cloth",.24)
        for j=-6,6 do m:box({i*.035,j*.035,-.0021},{.012,.012,.0005},"994138","cloth",.21) end
    end
    m:at({.007,.012,0},rx(90),function()
        m:lathe(O,{{-.002,0},{-.002,.071},{.003,.094},{.011,.112},{.015,.116},{.017,.116},{.017,.107},{.012,.095},{.005,.079},{.005,0}},"efe9cf","grain",40)
        for _,v in ipairs{{.0174,.113,.0013},{.0175,.109,.0007},{.0071,.081,.0006}} do
            local arc={}
            for i=0,60 do arc[i+1]={v[2]*cos(i*pi/30),v[1],v[2]*sin(i*pi/30)} end
            m:tube(arc,v[3],"19657b","grain",6)
        end
    end)
    m:at({.057,.172,0},rx(90),function()
        m:tube({{0,0,0},{0,.052,0}},{.038,.049},"2b6974","grain",24)
        m:tube({{0,.049,0},{0,.055,0}},.049,"f6eee2","grain",24)
        m:tube({{0,.055,0},{0,.056,0}},.045,"49241c","grain",24)
        m:tube({{-.04,.036,0},{-.068,.031,0},{-.075,.018,0},{-.066,.014,0},{-.037,.013,0}},.005,"27727f","metal")
    end)
    m:at({-.03,-.133,0},rz(-11),function()
        m:box({0,0,.003},{.15,.013,.008},"473232","elm")
        m:box({.069,0,.003},{.076,.02,.003},"a5a4a2","metal")
        m:ball({.109,0,.003},{.012,.01,.002},"a5a4a2","metal")
        for _,x in ipairs{-.065,-.014} do m:ball({x,0,.007},.002,"e4b975","metal") end
    end)
end
function S.table(m)
    crockery(m)
    local r=rng(5800)
    for i=1,63 do
        local t=2.42*i
        local a=r:uniform(.061,.091)
        m:ball({a*cos(t),.015+a*sin(t),.009},r:uniform(.00042,.00166),i%2==0 and "bf671e" or "854225","plaster",5)
    end
    m:at({0,.014,0},rz(-7),function()
        m:box({0,-.009,.014},{.117,.109,.017},"843819","plaster",.09)
        m:box({0,-.01,.022},{.108,.1,.003},"ec9f49","plaster",.12)
        for _,x in ipairs{-.026,.026} do
            m:ball({x,.045,.013},{.039,.027,.01},"9e4920","plaster",12,.12)
            m:ball({x,.044,.019},{.035,.023,.005},"ed9d43","plaster",11,.12)
        end
        for i=1,230 do
            local x,y=r:uniform(-.051,.051),r:uniform(-.057,.056)
            local w=r:uniform(.00036,.002)
            m:ball({x,y,.0236},{w,.76*w,.00027},i%4==0 and "bf702f" or "ffbb64","plaster",5,.09)
        end
    end)
    m:at({-.05,.109,.029},rz(9),function()
        m:box(O,{.041,.046,.003},"f5b62a","plaster")
        m:hang("number",.038,.043,{0,0,.0018},false,-1)
        m:box({0,-.022,0},{.044,.003,.013},"d58f21","grain")
    end)
end
function S.map()
    local page=d.page(252,294,"ffc72e")
    page:fit("1",{33,21,219,266},"191827")
    return page:grain(4)
end
local function ridge(m,path)
    m:tube(path,.00071,"482d23","grain",5,.034)
end
local function thumb(m)
    for i=1,8 do
        local path={}
        local r=i*.0021
        for j=0,48 do
            local t=j*.093-.66
            local x=r*math.cos(t)
            local y=r*1.14*math.sin(t)
            if j==0 then path[#path+1]={x-.0031,y-.019,.0247} end
            path[#path+1]={x+y*.13,y,.0247}
            if j==48 then path[#path+1]={x-.003,y-.019,.0247} end
        end
        ridge(m,path)
    end
    for i=1,7 do
        local path={}
        local r=.017+.0022*i
        for j=0,54 do
            local t=j*.106-1.257
            local x=r*math.cos(t)
            local y=r*1.29*math.sin(t)
            path[#path+1]={x+.002*math.sin(2*t)+.00047*math.sin(6*t+i*.27),y,.0248}
        end
        ridge(m,path)
    end
end
local function dust(m,swipe)
    local fan=.006+.011*swipe
    local r=rng(483)
    m:at({.135,0,.098},ry(53),function()
        m:tube({{0,0,-.068},{0,0,.09}},{.0091,.013},"8a4a27","elm",12)
        m:tube({{0,0,-.094},{0,0,-.047}},.014,"beb6a3","metal",15)
        for _,h in ipairs{-.088,-.054} do m:tube({{0,0,h},{0,0,h+.004}},.0145,"e0b062","metal",16) end
    end)
    for j=1,49 do
        local a=2.4*j
        local y=sin(a)*(.048+fan)*(.9+.1*cos(35*a))
        local x=cos(a)*(.019+fan)
        local dx=.006*r:uniform(-1,1)
        local root=vec(.061+.009*cos(a),sin(a)*.011,.043-.006*cos(a))
        local shade=({"382c2a","261e22","463932","65544d","211c24"})[j%5+1]
        m:tube({root,{.039+.3*x,y*.51,.037+dx},{.014+x*.83,y*.94,.032+dx},{x+dx,y,.027+dx*.14}},{.0028,.0044,.004,.0015},shade,"cloth",5)
    end
end
function S.sweep(m,f)
    local a=ease(f,1033,1055)
    local b=ease(f,1053,1084)
    local x=.105-.135*a+.203*b
    local lift=(1-a)*.02+.044*ease(f,1070,1087)
    if f>=1051 then
        m:at({.003,.014,0},rz(-21),function() m:part("thumb",thumb) end)
    end
    if f<1084 then
        m:at({x,.023+.007*cos(.24*f),lift},rz(-8+12*a-17*b),function() dust(m,a-b) end)
        if f>1052 then
            for i=1,27 do
                local q=(f-1052)/30
                local u=q*(.053+.04*cos(i*73))
                local p=vec(x*.47+.03*cos(i*1.27)+u,.026+.04*sin(i*1.9)+u,.028+.021*sin(q*3))
                m:ball(p,.00067,"493739","grain",4)
            end
        end
    end
end
return S
