local d=require("house.drawing")
local h={}
--- Use the performer's own fingers for the macro lens and carry the sleeve past the edge.
function h.at(m,k,s,target,fwd,palm,shape,point,way)
    local p=d.perform({x=0,y=.96,z=0,seat=0})
    local arm=d.touching(s,O,{0,-1,0},fwd,palm,shape or "hold",point or "pinch")
    local w=vec(target)+arm.wrist
    arm.wrist=vec(s=="L" and .21 or -.21,1.28,.24)
    d.repose(p,{[s]=arm})
    m:at(w-p.P["wrist."..s],function() m:hands(k,p,s) end)
    local n=norm(way and vec(way) or -vec(fwd))
    local cloth=k=="M" and "1a1923" or "efe8dc"
    m:tube({w-.012*n,w+.025*n,w+.12*n,w+.52*n},{.03,.042,.051,.065},cloth,"cloth",14,.6)
    m:tube({w+.002*n,w+.037*n},{.043,.046},cloth,"rib",12,.4)
    return w
end
return h
