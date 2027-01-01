local d=require("house.drawing")
local B=require("brass")
local H=require("business")
local A=require("avenue")
local light={
    cool={.65,.624,.68},warm={.572,.464,.337},sun={-.24,.59,.73},
    sky={.578,.718,.811},haze={.941,.761,.618,.5},far={2.6,18},car={1.05,1,1},street=0
}
local set={sets={bakery=A.bakery,lot=A.lot,yard=A.yard,curb=A.curb},pose=H.pose,car=A.car,street=true,light=light}
function set.maps()
    local a={evidence=B.map(),message=H.map()}
    A.maps(a)
    return a
end
local function bakery(m,f,shot)
    if shot.visible[1]=="G" then H.pane(m,f) end
    if shot.visible[1]=="M" or shot.id=="pane" then H.roll(m,f) end
    if f<280 then m:walker(2,f,{-2.1+.031*f,0,-5.92},90,false,33) end
end
local function yard(m,f,shot)
    if shot.visible[1]=="G" then
        H.rag(m,f)
        if f>=1166 then H.screen(m,f) end
    end
end
local function lot(m,f)
    B.draw(m,f,f-650,f<660 or f>=771)
end
local places={bakery=bakery,lot=lot,yard=yard}
function set.moving(m,f)
    local shot=d.shot(f)
    local paint=places[shot.set]
    if paint then paint(m,f,shot) end
end
return set
