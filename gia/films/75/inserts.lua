local d=require("house.drawing")
local insert={}
--- Fit a fingertip to the object in close focus. Carry the same wrist and sleeve to the edge of the shot.
function insert.contact(m,k,side,at,fingers,palm,shape,point,forearm)
    local p=d.perform({y=.96})
    local t=d.touching(side,O,{0,-1,0},fingers,palm,shape,point)
    local w=vec(at)+t.wrist
    t.wrist=vec(side=="L" and .23 or -.23,1.29,.29)
    d.repose(p,{[side]=t})
    m:at(w-p.P["wrist."..side],function() m:hands(k,p,side) end)
    local n=norm(vec(forearm))
    local c=k=="M" and "191923" or k=="G" and "eae7db" or "448b80"
    m:tube({w-n*.013,w+n*.038,w+n*.11,w+n*.48},{.031,.04,.054,.061},c,"cloth",16)
    m:tube({w-.001*n,w+.044*n},{.044,.045},c,"rib",14,.64)
    return w
end
function insert.arc(m,p,r,a,b,t,c)
    local q={}
    for j=0,20 do
        local angle=math.rad(a+(b-a)*j/20)
        q[#q+1]=p+r*vec(cos(angle),sin(angle),0)
    end
    m:tube(q,t,c,"metal",8,.52)
end
function insert.screw(m,x,y,z)
    m:ball({x,y,z},{.004,.004,.0015},"b9c3bf","metal",10)
    m:box({x,y,z+.0016},{.006,.001,.0007},"423834","metal",1,0,nil,rz(x<0 and -24 or 24))
end
return insert
