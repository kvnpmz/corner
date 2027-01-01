local d=require("house.drawing")
local B=require("brass")
local H=require("business")
local A=require("avenue")
local S=require("breakfast")
local light={
    cool={.65,.624,.68},warm={.572,.464,.337},sun={-.24,.59,.73},
    sky={.578,.718,.811},haze={.941,.761,.618,.5},far={2.6,18},car={1.05,1,1},street=0
}
local set={paint="bounce.glsl",sets={bakery=A.bakery,lot=A.lot,yard=A.yard,curb=A.curb,breakfast=S.table},pose=H.pose,car=A.car,street=true,light=light}
function set.values(f)
    local shot=d.shot(f).id
    return {report=f==650 and 1 or f==651 and .29 or 0, finder=(shot=="snap" or shot=="again") and 1 or 0}
end
function set.maps()
    local a={evidence=B.map(),message=H.map(),number=S.map()}
    A.maps(a)
    return a
end
local function bakery(m,f,shot)
    if shot.id=="snap" or shot.id=="pane" then m:hang("bread",.476,.105,{-.387,1.882,.592},false,-1) end
    if shot.visible[1]=="G" then H.pane(m,f) end
    if shot.visible[1]=="M" or shot.id=="pane" then H.roll(m,f) end
    if f<280 then m:walker(2,f,{-2.1+.031*f,0,-5.92},90,false,33) end
end
local function yard(m,f,shot)
    if shot.visible[1]=="G" then
        H.rag(m,f)
        if f>=1166 and f<1524 then H.screen(m,f) end
    end
end
local function lot(m,f)
    B.draw(m,f,f-650,f<660 or f>=771)
end
local places={bakery=bakery,lot=lot,yard=yard,curb=yard,breakfast=S.sweep}
local function finder(m,f)
    local o,a,fov=d.lens(f)
    local z=norm(o-a)
    local x=norm(cross(Y,z))
    local y=norm(cross(z,x))
    local h=.24*math.tan(fov*pi/360)
    local w=.5625*h
    local lock=pulse(f,205,2.2)+pulse(f,1613,2.2)
    m:at(o-.24*z,columns(x,y,z),function()
        for _,i in ipairs{-1,1} do
            for _,j in ipairs{-1,1} do
                local u=.842-.079*lock
                m:box({i*(u-.085)*w,j*u*h,0},{.181*w,.0059*h,.00012},"ffeec1","grain",1,-1)
                m:box({i*u*w,j*(u-.05)*h,0},{.011*w,.104*h,.00012},"ffeec1","grain",1,-1)
            end
        end
        m:ball({-.766*w,.615*h,0},.037*w,"ff5034","grain",9,.1,-1)
    end)
end
function set.moving(m,f)
    local shot=d.shot(f)
    local paint=places[shot.set]
    if paint then paint(m,f,shot) end
    if shot.id=="again" or shot.id=="snap" then finder(m,f) end
end
return set
