local d=require("house.drawing")
local r=require("rites")
local v={lands={1474,1498,1526}}
local goals={vec(-.047,1.038,.543),vec(.061,1.038,.551),vec(0,1.346,.419)}
local function shell(m)
    m:lathe(O,{{-.022,0},{-.022,.011},{-.019,.011},{-.016,.009},{-.012,.011},{.02,.011},{.02,.009}},"f4b241","metal",10,.44,60)
    m:lathe(O,{{.0196,.009},{.0196,0}},"271418","grain",10)
    m:tube({{0,-.019,0},{0,-.015,0}},.011,"ffe299","metal",10,.3,-1)
end
function v.flight(f,i)
    local start=r.shots[i]
    local o,R=r.pistol(start)
    local p=o+R*vec(-.034,.117,-.021)
    local q=goals[i]
    local landed=v.lands[i]
    if f<landed then
        local u=(f-start)/(landed-start)
        local t=(landed-start)/30
        return mix(p,q,u)+Y*(4.905*t*t*u*(1-u)),rz(i*49+u*675)*rx(u*180)
    end
    if i<3 then
        local a=clip((f-landed)/6,0,1)
        local b=clip((f-landed-6)/3,0,1)
        local sign=2*i-3
        return q+vec(.039*sign,.0,.011)*(a+.38*b)+Y*(.196*a*(1-a)+.049*b*(1-b)),ry(11*i+80*a+23*b)*rz(90+180*a)
    end
    local t=(f-landed)/30
    return q+vec(-.19*t,.33*t-4.905*t*t,1.153*t),rx(t*301)*rz(79+t*598)
end
function v.draw(m,f)
    local o,R=r.pistol(f)
    m:at(o,R,function() d.pistol(r.shots,.88)(m,f) end)
    for i,at in ipairs(r.shots) do
        local t=f-at
        if t>0 then
            local a,B=v.flight(f,i)
            m:at(a,B,shell)
        end
    end
end
return v
