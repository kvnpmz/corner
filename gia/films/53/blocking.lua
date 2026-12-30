local b = {
    MON=vec(-.20,1.021,1.02), GRIP=vec(-.163,.055,.03), REST=vec(-.167,.77,.522),
    KEYS={1706,1714,1720,1731,1737,1745,1752,1765}, CHANGE={315,768,899,1167,1550}
}
b.TARGET = b.MON + vec(-.55*550/1200,.55*402/1200,0)
b.MUZZLE = vec(.108,.1197,0)

--- Keep the wall and the personal monitor on a single clock.
function b.profile(f)
    local i = 1
    for _,t in ipairs(b.CHANGE) do if f >= t then i = i+1 end end
    return ("4321HF"):sub(i,i)
end

function b.distance(f)
    return 1.8*(math.max(0,f-1495)/30)^2
end

function b.door(f)
    return 61*(1-ease(f,1459,1478))
end

function b.camera(f,shot)
    if shot.id == "wall" then
        local a = ease(f,6,60)
        return mix({0,3.81,-.16},{0,2.66,1.58},a),mix({0,3.57,-6},{0,3.042,-6},a),66-4*a
    end
    if shot.id == "ride" then
        local d = b.distance(f)
        return vec(-.25,1.436,5.99+.479*d),vec(.01,1.015,d),34
    end
    local u = ease(f,1369,1420)
    return vec(.1,1.38,2.76+.52*u),vec(.015,1.2+.153*u,1.28*u),48
end

--- Line up the bore with the close button throughout the draw.
function b.prop(name,f)
    assert(name == "pistol",name)
    local R0 = ry(-102)*rx(-90)
    if f <= 673 or f >= 729 then return b.REST,R0 end
    local u = ease(f,673,699)
    local snap = ease(f,709,711)-ease(f,711,720)
    local wrist = vec(-.017,1.107,.36)
    local p = b.TARGET-wrist
    local off = b.MUZZLE-b.GRIP
    local az = deg(atan2(-p.z,p.x)+asin(off.z/sqrt(p.x^2+p.z^2)))
    local el = deg(atan2(p.y,(ry(az).T*p).x)-asin(off.y/sqrt(dot(p,p)-off.z^2)))
    local R = ry(-102+(az+102)*u)*rz(el*u+12*snap)*rx(-90*(1-u))
    local at = mix(b.REST+R0*b.GRIP,wrist,u)+vec(.025,.085,-.077)*sin(u*pi)-.047*snap*R:col(1)
    return at-R*b.GRIP,R
end

return b
