local h=require("hands")
local v=require("things")
local promise={}
--- Thursday's square is under the same open fingers throughout the exchange.
function promise.positions(f)
    local put=ease(f,1600,1621)
    local take=ease(f,1629,1645)
    local give=ease(f,1653,1668)
    local write=ease(f,1679,1696)
    local angle=-41-15*give+34*write
    local R=rz(angle)*rx(31+11*write)
    local tip=vec(-.083+.052*put,.137-.040*put,.09-.082*put)
    local hold=tip+R*vec(0,.048,0)
    local empty=vec(-.004,-.012,.011)*ease(f,1633,1655)
    hold=hold+empty
    local pickup=hold-R*vec(0,.048,0)
    local ink=mix(pickup,vec(-.028,.088,.001),write)
    local hand=ink+R*vec(0,.048,0)
    local pencil=tip+vec(.187,.11,.12)*take
    local pen=ink+vec(.172,.11,.131)*(1-give)
    return hand,R,pencil,pen
end
function promise.exchange(m,f)
    v.page(m,false,false)
    local hand,r,pencil,pen=promise.positions(f)
    if f<1650 then m:at(pencil,r,function() v.pen(m,false) end) end
    if f>=1649 then m:at(pen,r,function() v.pen(m,true,pulse(f,1657,1.9)) end) end
    h.at(m,"G","R",hand,{1,-.04,-.27},{0,1,-.2},"hold","pinch",{-1,-.11,.31})
    if f>1611 and f<1692 then
        local offer=f>=1649
        local target=(offer and pen or pencil)+r*vec(0,offer and .138 or .146,0)
        local retreat=1-ease(f,1611,1629)+ease(f,1670,1692)
        h.at(m,"M","L",target+vec(.19,.04,.15)*retreat,{-1,-.15,-.35},{0,-1,-.28},"hold","pinch",{1,.33,.19})
    end
end
function promise.final(m,f)
    v.page(m,true,false)
    local k=ease(f,1696,1703)
    local lift=ease(f,1703,1710)
    local at=vec(.0247+.0026*k+.079*lift,.0859-.004*k+.032*lift,.00055+.063*lift)
    if k<.93 then
        m:box({.02685,.0819+.0019*(1-k),.00042},{.00296,.0041*(1-k),.00012},"fff4d5","grain",2,-1)
    end
    m:at(at,rz(-23-32*lift)*rx(47),function() v.pen(m,true) end)
end
return promise
