local d=require("house.drawing")
local b=require("business")
local post=require("post")
local c=require("canteen")
local vendor=require("vendor")
local food=require("club")
local function light(sun,cool,warm,haze)
    return {cool=cool,warm=warm,sun=sun,haze=haze,far={2.45,11},sky={.51,.68,.751},car={1,1,1},street=0}
end
local set={
    sets={gate=post.gate,booth=post.booth,aisle=c.aisle,vendor=vendor.build},
    car={gate={pos={.78,0,-1.75},rot=ry(-56),omit={"glass_L","glass_R"}}},
    pose=b.pose,paint="house.glsl",
    light={
        gate=light({-.52,.69,.56},{.61,.606,.693},{.60,.45,.316},{.92,.686,.50,.68}),
        booth=light({.37,.67,.74},{.64,.619,.678},{.52,.434,.28},{.26,.39,.41,.48}),
        aisle=light({.39,.8,-.54},{.62,.637,.702},{.52,.42,.306},{.45,.55,.61,.36}),
        vendor=light({-.42,.78,.52},{.55,.584,.68},{.66,.487,.272},{0,0,0,0})
    }
}
function set.values(f)
    local s=d.shot(f).set
    local y=food.height(f)
    local flash=({[1200]=.49,[1201]=.667,[1202]=.464,[1203]=.26,[1204]=.121,[1205]=.048})[f] or 0
    return {flash=flash,hall=s=="aisle" and 1 or 0,radio=s=="booth" and 1 or 0,machine=s=="vendor" and 1 or 0,outside=s=="gate" and 1 or 0,pile=y}
end
function set.moving(m,f)
    local s=d.shot(f)
    if s.set=="vendor" then food.draw(m,f) end
    if s.set=="aisle" then c.meal(m,f) end
    b.draw(m,f,s)
end
function set.maps()
    local t={}
    vendor.signs(t)
    post.signs(t)
    c.signs(t)
    return t
end
function set.extra(f)
    local s=d.shot(f).set
    if s=="aisle" then return {d.shadow({-.084,0,5.841},{.832,.617},.82)} end
    return array{}
end
return set
