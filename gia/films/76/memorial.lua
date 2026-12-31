local b=require("brass")
local d=require("house.drawing")
local s={}
local navy,red,ivory,gold,green="1d3657","922232","f1e4c9","efb75a","24413d"
local function star(p,x,y)
    local points={}
    for i=0,9 do
        local a=i*pi/5
        local w=i%2==0 and 26 or 11
        points[i+1]={x+w*sin(a),y-w*cos(a)}
    end
    p:polygon(points,ivory)
end
function s.flag()
    local p=d.page(540,360,navy)
    for j=0,4 do
        for i=0,6-j%2 do star(p,45+75*(i+.5*(j%2)),44+68*j) end
    end
    return p:grain(9)
end
local function drape(m)
    local function fold(x) return .006*sin(x*87)+.004*sin(x*144+.75)+.002*sin(x*61) end
    local function edge(x,y)
        return vec(x,y,.622+(.7+2.3*(1-y))*fold(x))
    end
    for i=0,12 do
        local x=-.338+i*.052
        local c=i%2==0 and red or ivory
        m:quad({{x,1.026,.618},{x+.052,1.026,.618},{x+.052,1.026,.278},{x,1.026,.278}},c,"cloth",{.38,2})
        for j=0,3 do
            local a=x+.013*j
            local z=a+.013
            local l=edge(a,1.014)
            local u=edge(z,1.014)
            m:quad({l,u,{z,1.026,.615},{a,1.026,.615}},c,"cloth",{.2,.25})
            local bottom=.856
            local pt=edge(a,bottom+.007*sin(a*32))
            local qt=edge(z,bottom+.007*sin(z*32))
            if i<5 then
                local function uv(v,t) return {(v+.338)/.26,t} end
                m:quad({pt,qt,u,l},"ffffff","union",nil,nil,0,{uv(a,0),uv(z,0),uv(z,1),uv(a,1)})
            else
                m:quad({pt,qt,u,l},c,"cloth",{.16,1.6})
            end
            m:tube({pt,qt},.0024,gold,"rib",6)
        end
    end
end
local function casket(m)
    for _,tier in ipairs{
        {.733,.68,.338,.035,"321622"},{.754,.667,.327,.019,"a46431"},{.769,.648,.313,.017,"54241e"},
        {.856,.621,.292,.164,"663022"},{.946,.656,.315,.023,"a3623b"},
        {.965,.67,.326,.014,"512620"},{.98,.663,.311,.012,"aa6738"},{1.004,.645,.307,.04,"442426"}} do
        m:box({0,tier[1],.439},{tier[2],tier[4],tier[3]},tier[5],"elm",2.3)
    end
    for _,x in ipairs{-.251,-.095,.095,.251} do
        m:ball({x,.806,.59},{.025,.029,.009},"371a16","metal")
        m:tube({{x,.806,.59},{x,.806,.62}},{.022,.009},gold,"metal",12,.5,60)
    end
    for _,sign in ipairs{-1,1} do
        m:tube({{sign*.073,.806,.62},{sign*.27,.806,.62}},.009,gold,"metal",10,.47,60)
        for _,x in ipairs{.073,.27} do m:ball({sign*x,.806,.62},.012,gold,"metal",10,.5,60) end
        m:box({sign*.235,.332,.43},{.048,.764,.239},"211c23","elm")
        m:box({sign*.235,.686,.43},{.066,.059,.285},"474049","metal")
    end
    m:box({0,.712,.439},{.674,.024,.333},"1c2e28","cloth")
    drape(m)
end
local function rose(m,q,size,kind)
    local colors=kind==1 and {"75232f","b91528","f43c3e","ff7860"} or {"bb8d63","edce9b","fff0d4","fff7e4"}
    m:ball(q,{size*.77,size*.66,size*.81},colors[1],"cloth",7)
    for i=0,10 do
        local t=i*2.4
        local w=size*(.69-.047*i)
        local R=ry(deg(t))*rx(22+i*5)
        m:at(q+vec(w*cos(t),(.12+.047*i)*size,w*sin(t)),R,function()
            m:ball(O,{size*(.23-i*.007),size*.37,size*(.53-i*.02)},colors[2+i%3],"cloth",7,.38)
        end)
    end
end
local function spray(m)
    m:ball({.217,1.051,.459},{.113,.031,.109},"253f32","grain",11,.26)
    for j=1,19 do
        local u=j*2*pi/19
        m:at({.214+.081*cos(u),1.055+.012*sin(u*3),.466+.073*sin(u)},ry(-deg(u))*rz(8+(j*17%38)),function()
            m:ball(O,{.062,.013,.021},j%2==0 and "42533a" or "546741","grain",7,.11)
        end)
    end
    for i=1,11 do
        local ang=i*2.397
        local p=vec(.206+.109*cos(ang),1.043+.028*(i%3),.464+.096*sin(ang))
        m:tube({{.29,1.027,.369},p},.003,green,"grain")
        m:at(p,ry(i*71)*rz(7*i-48),function()
            m:ball(O,{.018,.037,.006},i%2==0 and "547158" or green,"grain",7,.13)
        end)
    end
    for i,v in ipairs{{.281,.088,.461,.044},{.128,.073,.46,.046},{.225,.117,.426,.047},{.214,.052,.508,.043},{.299,.046,.53,.028},{.165,.043,.55,.026}} do
        m:tube({{.227,1.038,.456},{v[1],1.026+v[2],v[3]}},.004,"344935","rib",6)
        m:at({v[1],1.026+v[2],v[3]},rx(54+i*5)*ry(25*i),function() rose(m,O,v[4],i%2) end)
    end
    for i=1,13 do
        local x=.162+.052*sin(i*5)
        local p=vec(x,1.127+.063*cos(i*3),.421+.08*sin(i*3))
        m:tube({{.187,1.049,.421},p},.0011,"7e8a56","grain",5)
        m:ball(p,.007,"ffecc1","cloth",6)
    end
end
local function cross(m,x,y,z,w,c)
    m:at({x,y,z},function()
        m:box({0,-w*2,0},{.133*w,w*4,.095*w},c,"plaster")
        m:box({0,-.284*w,0},{.66*w,.119*w,.105*w},c,"plaster")
        m:box({0,-.294*w,.059*w},{.036*w,.524*w,.02*w},"858073","plaster")
        m:box({0,-.284*w,.059*w},{.492*w,.03*w,.02*w},"858073","plaster")
        m:box({0,-1.094*w,0},{.614*w,.322*w,.224*w},c,"plaster")
    end)
end
local function cypress(m,x,z,h)
    m:at({x,0,z},ry(137*x),function()
        m:tube({O,{0,h*.92,0}},{.068,.027},"3d3030","elm")
        m:lathe(O,{{.35,.09},{h*.28,.274},{h*.57,.241},{h*.845,.127},{h,.014}},"1e3436","elm",9,.1)
        for j=1,15 do
            local a=2.4*j
            local f=.23+.046*j
            local w=.17*(1.28-f)
            m:at({w*sin(a),h*f,w*cos(a)},rz(6*sin(a)),function()
                m:ball(O,{w*1.09,h*.135,w*1.16},j%2==0 and "24433b" or "304339","metal",7,.29)
            end)
        end
    end)
end
local function churchyard(m)
    m:box({0,-.05,-3},{24,.1,22},"4a563d","grain")
    m:quad({{-8,-.7,-13},{8,-.7,-13},{8,7,-13},{-8,7,-13}},"ffffff","plaster",{1.1,2},nil,61)
    for j=1,8 do
        m:ball({2.4*sin(11*j),.91+.55*cos(j),-11},{2,.89+.21*sin(j),.74},"36494f","elm",12,.3)
    end
    for _,t in ipairs{{-1.06,-4,2.62},{-1.35,-4.4,3.1},{1.26,-4.8,2.56},{1.36,-5,2.86},{-1.97,-6,2.11},{2.18,-6.75,2.14},{-2.48,-7,3.21},{2.2,-8,2.8}} do cypress(m,t[1],t[2],t[3]) end
    for j=-6,6 do
        local x=j*.617
        local f=1.58+.121*cos(j*7)
        m:box({x,f-.58,-4.4},{.515,1.17,.124},"8f8371","plaster")
        m:ball({x,f,-4.4},{.257,.23,.062},"8f8371","plaster",10)
        if j%3==1 then cross(m,x,2.026,-4.1,.48,"a59980") end
    end
    for i=-3,3 do
        local x=i*.808
        cross(m,x,i==0 and 1.988 or 1.827,-2.69,.864,"b7ab93")
    end
    local stream=rng(765)
    for _,k in ipairs{-1,1} do
        local root=vec(k*1.5,0,-2.56)
        m:tube({root,root+vec(-k*.23,1.8,0),root+vec(-k*.39,3.2,0)},{.16,.104,.06},"47332f","elm")
        for i=0,7 do
            local tip=root+vec(-k*(.22+.62*stream:random()),2.525+.57*stream:random(),-.29*stream:random())
            local p=root+vec(-k*.26,1.95+i*.098,0)
            m:tube({p,mix(p,tip,.5)+vec(0,.12,0),tip},{.032,.017,.005},"533737","elm",7)
            for j=1,13 do
                local v=tip+vec(.087*stream:normal(),.071*stream:normal(),.093*stream:normal())
                v=vec(k*math.max(.664,math.abs(v.x)),math.max(2.41,v.y),v.z)
                m:tube({tip,v},.005,"733d2f","elm",5)
                m:ball(v,{.117,.064,.102},({"bc5620","71342a","c86b1e","f29b33","aa4825"})[1+(i+j)%5],"metal",6,.18)
            end
        end
    end
end
function s.fixed(m)
    churchyard(m)
    casket(m)
    spray(m)
    for i=0,1 do m:at({-.244+.093*i,1.026,.508},function() b.son(m,i==1) end) end
end
function s.wind(m,f)
    for i=1,20 do
        local t=((f*(.65+.26*sin(5*i))+i*117)%267)/267
        local x=1.353*sin(i*7.2)+.54*t+.167*sin(i*3.8+t*11)
        local z=-1.3+.87*sin(i*3.2)
        m:at({x,2.84-t*2.92,z},rz(i*77+t*640)*ry(787*t+i*17),function()
            m:quad({{-.016,0,0},{.002,-.036,.006},{.017,0,0},{0,.027,.002}},i%2==0 and "c37332" or "ffbd56","grain")
        end)
    end
end
return s
