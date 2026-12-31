local a=require("acting")
local d=require("house.drawing")
local final=require("final")
local victory=require("victory")
local s={}
local gilt="e7ae48"
local function keys(m)
    local ring={}
    for i=0,22 do
        local t=2*math.pi*i/22
        ring[i+1]={.021*sin(t),.021*cos(t),.0009*sin(2*t)}
    end
    m:tube(ring,.0029,gilt,"metal",8)
    m:box({0,-.023,0},{.017,.016,.008},gilt,"metal")
    m:box({0,-.052,0},{.045,.046,.018},"e74483","metal",2)
    for _,y in ipairs{-.032,-.072} do
        m:ball({0,y,0},{.0226,.009,.009},"ff629d","grain",12)
    end
    for _,y in ipairs{-.047,-.062} do
        m:box({0,y,.009},{.026,.012,.004},"392642","metal")
        m:box({0,y,.0115},{.01,.002,.001},"ffdde3","metal")
    end
    m:box({0,-.104,0},{.011,.059,.005},"e3d8c7","metal",3)
    m:box({-.003,-.105,.0026},{.002,.044,.001},"888584","metal")
    for j=1,4 do
        m:box({.006,-.093-.008*j,0},{.005,.005,.004},"e6ceac","metal")
    end
end
function s.phone(m)
    m:box(O,{.086,.167,.014},"202333","metal")
    m:box({0,0,.008},{.083,.162,.006},"178386","metal",2)
    m:box({0,0,-.008},{.079,.159,.002},"424073","grain",2)
    m:box({-.012,.055,.011},{.053,.036,.006},"204058","metal")
    for _,x in ipairs{-.024,-.002} do
        m:ball({x,.056,.016},{.01,.01,.004},"0c1623","metal",14)
        m:ball({x-.003,.059,.019},{.003,.003,.001},"accbc9","metal",9)
    end
    m:ball({.023,.056,.012},{.005,.005,.002},"fdd868","metal",10)
    m:box({.043,.028,0},{.003,.031,.006},"deaa58","metal")
end
function s.money(m)
    for i=-2,2 do
        m:at({-.011*i,0,i*.0027},rz(9*i),function()
            m:box(O,{.073,.148,.0018},"9eb782","grain")
            m:hang("bank",.072,.146,{0,0,.0011},false)
        end)
    end
end
function s.move(m,f)
    local o,r=a.key(f)
    m:at(o,r,keys)
    local pos,ang=a.phone(f)
    local shot=d.shot(f)
    local show=shot.id=="award"
    for _,k in ipairs(shot.visible) do
        if k=="M" then show=true end
    end
    if show then m:at(pos,ang,s.phone) end
    if f>=final.salute and (show or shot.id=="salute") then
        victory.show(m,f,shot.id)
    end
    if f>618 and f<907 then
        for _,side in ipairs{-1,1} do
            local v,t,p=a.cash(f,side)
            if p>.13 then m:at(v,t,s.money) end
        end
    end
end
local function sweatband(m)
    for i,v in ipairs{{.076,.111,.121,.025,"b8212f"},{.068,.112,.123,.005,"ffbf57"},{.081,.112,.123,.004,"ffbf57"}} do
        m:lathe(O,{{v[1]-v[4],v[2]-.004,v[3]},{v[1],v[2],v[3]},{v[1]+v[4],v[2]-.001,v[3]}},v[5],"rib",32)
    end
    for _,j in ipairs{-1,1} do
        m:tube({{0,-.052,.108},{.03*j,-.056,.111},{.057*j,-.063,.098},{.069*j,-.056,.088},{.073*j,-.044,.089}},{.009,.015,.01,.006,.0009},"56281c","grain",13)
    end
end
function s.details(k,m,p)
    for _,side in ipairs{"L","R"} do
        local w=p.P["wrist."..side]
        local n=norm(w-p.P["lowerarm01."..side])
        local l=norm(p.P["finger3-1."..side]-w)
        m:ball(w,.034,k=="G" and "844d2a" or "b3744b","grain",12,.58,8)
        m:tube({w-.03*n,w-.009*n,w+.01*l,w+.029*l},{.033,.034,.029,.024},k=="G" and "844d2a" or "b3744b","grain",14,.7,8)
        if k=="M" and side=="L" then
            m:tube({w-.051*n,w-.027*n,w-.005*n,w+.011*n,w+.016*n,w+.018*n},{.041,.044,.045,.044,.042,.036},"1e1b29","rib",22,.5,8)
        else
            m:tube({w-.046*n,w-.022*n,w-.006*n},{.041,.044,.039},k=="M" and "1e1b29" or k=="G" and "eee5d5" or "99282c","rib",16,.5,8)
        end
    end
    if k~="T" then return end
    m:at(p.H,p.R.head,sweatband)
    m:at(p.S,p.C,function()
        for _,j in ipairs{-1,1} do
            m:tube({{ .083*j,.072,.006},{.102*j,.036,.129},{.09*j,.012,.169},{.070*j,-.034,.175},{.041*j,-.095,.191},{0,-.16,.195}},.014,"b82326","rib",8)
        end
        m:ball({0,-.172,.19},{.063,.063,.014},gilt,"metal",24)
        m:ball({0,-.172,.2},{.055,.055,.009},"984b21","metal",22)
        m:hang("seal",.082,.082,{0,-.172,.211},false)
    end)
end
return s
