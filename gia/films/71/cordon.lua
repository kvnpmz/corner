local d=require("house.drawing")
local street=require("house.street")
local cordon={}
function cordon.maps(maps)
    street.textures(maps)
    maps.police=d.sign("POLICE",832,225,"153157","fff5c8","e5cf94"):grain(107)
    maps.tape=d.sign("POLICE     •     DO NOT CROSS     •     POLICE",1760,82,"ffb928","28161c"):grain(75)
end
function cordon.build(m)
    local r=rng(734)
    for j=-1,1 do
        m:at({8*j,0,-6.65},function(m) street.building(m,6+j,r) end)
    end
    m:quad({{-12,0,9},{12,0,9},{12,0,-8},{-12,0,-8}},"c3bdbe","setts",{6,5},nil,30)
    m:box({0,.055,-4.58},{23,.11,4.1},"b6a992","plaster")
    for i=-9,9 do m:box({i,.08,-2.52},{.987,.16,.215},"dcc6a3") end
    for k=-4,4 do m:box({k*2,.011,.29},{1.32,.021,.074},"ffefaf") end
    for _,s in ipairs{-1,1} do
        m:at({s*3.1,0,1.405},ry(-74*s),function(m)
            street.car(m,{0,0,0},"23344d")
            m:box({0,1.5,-.14},{1.397,.09,.33},"27323c")
            m:box({0,1.105,0},{1.559,.43,.85},"ebe2c8")
            m:at({-s*.783,1.109,0},ry(-s*90),function(m) m:hang("police",.836,.274) end)
            m:at({0,.973,1.284},rx(-90),function(m) m:hang("police",1.417,.528) end)
        end)
        m:box({s*2.825,.66,2.58},{.082,1.32,.082},"502b25")
        m:box({s*2.825,.052,2.58},{.46,.1,.46},"4b2b29")
        for i=0,2 do
            m:at({s*(1.17+i*.62),0,3.18},function(m)
                m:box({0,.026,0},{.301,.052,.301},"382c38")
                m:lathe({0,0,0},{{.046,.134},{.441,.031}},"e65521")
                m:lathe({0,0,0},{{.202,.098},{.281,.076}},"fff5e1")
            end)
        end
    end
    m:at({0,1.145,2.59},rx(-28),function(m) m:hang("tape",5.698,.249) end)
end
function cordon.blue(f)
    return .5+.5*sin((f-1087)*.407)
end
function cordon.move(m,f)
    for _,s in ipairs{-1,1} do
        m:at({s*3.1,0,1.405},ry(-74*s),function(m)
            for _,j in ipairs{-1,1} do
                local v=cordon.blue(f+4*s)
                m:box({.56*j,1.038,1.647},{.26,.09,.119},j==1 and mix(col("9b2923"),col("ff7254"),v) or mix(col("51cdff"),col("164db6"),v),"grain",1,-1)
                m:box({.34*j,1.628,-.14},{.646,.189,.344},j==1 and mix(col("462630"),col("ff4235"),v) or mix(col("3abaff"),col("192854"),v),"grain",1,-1)
            end
        end)
    end
    for j=1,12 do
        local s=j%3==0 and -1 or 1
        local size=.935+.034*(j%5)
        local stride=1.14+.097*(j%4)
        local dt=f-1114
        local x=s==1 and -6.13+.795*j or 3.3-.89*j
        local base=vec(x,.114,s==1 and (-3.37-.707*(j%2)) or -5.08)
        m:walker(j,dt,base,90*s,false,30)
        local at=base+vec(size*stride*dt*s/30,0,.209)
        if j%3==1 then
        m:at(at+vec(-.458*s,0,.018),rz(-s*24),function(m)
            m:box({0,.297,0},{.276,.519,.34},({"cb5036","368486","8e523b"})[1+(j//3)%3],"rib")
            m:box({0,.712,0},{.023,.354,.036},"dabb80")
            m:ball({0,.049,0},.057,"221d29")
        end)
        end
    end
end
return cordon
