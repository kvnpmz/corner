local l={goal=8.05,finish=vec(0,0,40.65),tip=34.8,foot=31.64,park=36.65,muzzle=vec(.108,.1197,0),bank=vec(1.43,1.04,34.6)}

function l.slope(z)
    return .967*clip((z-l.foot)/(l.tip-l.foot))^2
end

--- Run out onto the house at full speed, then follow the jump in slow motion.
function l.stone(f)
    local t=f-when("moment.free")
    local j=f-when("moment.fly")
    local h=0
    local pitch=0
    local z=.63
    local turn=0
    if t<0 then
        z=z+.265*clip((t+9)/9)^2+.077*(1-ease(t,-34,-10))
        turn=6*(pulse(t,-28,8)-pulse(t,-16,5))
    elseif t<45 then
        z=.895+.182*t
        turn=5*t
    elseif j<0 then
        local u=clip((t-45)/(t-45-j))
        z=9.085+(l.tip-9.085)*(1.075*u-.075*u*u)
        h=l.slope(z)
        pitch=-deg(atan2(1.934*clip((z-l.foot)/3.16),3.16))
        turn=225+650*u
    else
        local u=clip(j/48)
        local k=clip((j-48)/22)
        local s=4.9*u
        z=l.tip+s+.95*(2*k-k*k)
        turn=875+191*u+100*(2*k-k*k)
        h=math.max(0,.967+.612*s-(.967+.612*4.9)*u*u)+.043*pulse(j,50,1.4)
        pitch=-31.46*(1-ease(j,0,23))+10*ease(j,30,46)*(1-ease(j,46,49))-4*pulse(j,51,1.8)
    end
    return vec(0,h,z),rx(pitch)*ry(turn)
end

--- Aim well beyond both partners at the outboard face of the snowbank.
function l.gun(f)
    local t=f-when("moment.bang")
    local lift=ease(t,-27,-8)
    local down=ease(t,7,22)
    local kick=t>0 and pulse(t,2,2.8) or 0
    local o=vec(.90,1.325,.61)+vec(0,-.4,-.21)*(1-lift+down)+vec(0,.04,-.091)*kick
    local v=l.bank-o
    local az=deg(atan2(-v.z,v.x))
    local el=deg(atan2(v.y,sqrt(v.x^2+v.z^2))-asin(l.muzzle.y/length(v)))
    return o,ry(az)*rz(el-57*(1-lift+down)+13*kick)
end

--- Keep the two axles on the same circles as the rubber on the ice.
function l.lap(f)
    local t=clip((f-when("moment.go"))/(when("moment.stop")-when("moment.go")))
    local a=.15
    local u=t<a and t*t/(2*a) or t>1-a and 1-a-(1-t)^2/(2*a) or t-a/2
    return 378*u/(1-a)
end
function l.car(f)
    local a=l.lap(f)
    local r=ry(a)
    local steer=clip(a/17)*clip((378-a)/23)
    return {pos=l.finish+r*vec(0,0,-4),rot=ry(a-90),controls={front_steer=9*steer,travel=rad(a)*4},omit={"glass_L","glass_R"}}
end
return l
