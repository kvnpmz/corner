local d=require("house.drawing")
local v=require("things")
local toast={}
--- Given the friends on opposite sides of the sill, the two open lips touch on its centreline.
function toast.bottle(k,f)
    local s=k=="G" and -1 or 1
    local t=f-when("moment.cheers")
    local ready=ease(t,k=="G" and -38 or -33,-13)
    local tap=ease(t,-13,0)
    local back=ease(t,0,5)
    local lower=ease(t,7,27)
    local tilt=3+4*ready+20*tap-9*back-18*lower
    local r=rz(s*tilt)
    local rim=vec(s*(.221-.087*ready-.118*tap+.028*back+.179*lower),
        .813+.165*ready+.018*tap-.011*back-.159*lower+.021*s*(1-ready+lower),
        .163+.057*ready-.042*lower)
    return rim-r*vec(0,.228,0),r
end
function toast.draw(m,f)
    for _,k in ipairs{"G","M"} do
        local o,r=toast.bottle(k,f)
        m:at(o,r,function() v.bottle(m,true) end)
    end
end
function toast.hold(k,f,p)
    local s=k=="G" and 1 or -1
    local side=s==1 and "L" or "R"
    local o,r=toast.bottle(k,f)
    local hands={}
    local hold=r*ry(s*(44+42*ease(f,1571,1594)-42*ease(f,1598,1618)))
    hands[side]=d.touching(side,o+hold*vec(.012*s,.097,.023),p.C*vec(-.3*s,-1,-.53),hold*vec(-.26*s,.24,.94),hold*vec(-s,0,-.31),"hold","fingers")
    hands[s==1 and "R" or "L"]=d.thigh(p,-s,"rest",.17,.118,.25,.12)
    return d.repose(p,hands)
end
return toast
