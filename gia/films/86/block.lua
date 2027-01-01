local d=require("house.drawing")
local street=require("house.street")
local b={}
function b.maps()
    local maps={}
    street.textures(maps)
    for _,v in ipairs{
        {"bank","G I A",560,140,"203342","ffdc87"},
        {"law","COURTHOUSE",1080,150,"154249","ffe2ae"},
        {"jail","PRISON",740,176,"152733","ffe6ae"},
        {"lock","GIA VAULT",860,173,"182532","ffd18b"},
        {"parking","P",180,210,"255a77","fffada"}
    } do
        maps[v[1]]=d.sign(v[2],v[3],v[4],v[5],v[6],v[6]):grain(4)
    end
    return maps
end
local function standard(m)
    m:lathe(O,{{0,.105},{.22,.087},{.31,.054},{.36,.035},{2.09,.035},{2.14,.078},{2.22,0}},"243b40","metal",9)
    m:box({0,1.86,.05},{.45,.52,.04},"c2ac83","metal")
    m:hang("parking",.414,.487,{0,1.86,.072},false,-1)
end
local function streetfront(m)
    local r=rng(8609)
    for i=-3,1 do
        m:at({8*i-.4,0,-4.53},function()
            street.building(m,({0,7,5,4,1})[i+4],r,i==-3)
            if i==0 then m:hang("bank",3.05,.665,{0,2.874,.302},false,-1) end
        end)
    end
    m:box({-5,.086,-3.67},{35,.17,2.97},"a28268","plaster",.69)
    for i=-20,9 do
        m:box({i,.117,-2.143},{.992,.21,.18},i%3==1 and "c5a67e" or "d1b68d","plaster")
    end
    m:at({-2.39,.185,-2.51},standard)
    m:at({3.04,.185,-2.48},standard)
    for _,x in ipairs{-3.37,2.61,-11.61,-14.1} do
        m:at({x,.16,-2.96},function()
            street.bouquet(m,{0,0,0},r,"bc333e",.71,10)
        end)
    end
end
function b.street(m)
    m:box({-6,-.111,-2.04},{36,.22,8},"62596a","plaster",.66)
    m:box({-6,-.231,1.907},{36,.108,.11},"b28965","plaster")
    m:box({-6,-.363,1.827},{36,.162,.17},"693931","plaster")
    for j=-20,8 do
        m:box({j,-.084,1.977},{.985,.153,.075},"94776a","plaster")
        m:box({j,-.02,-1.774},{.54,.045,.092},"edc477","plaster")
    end
    streetfront(m)
    local path={{-2.21,-.752},{-2.04,-.985},{-.63,-1.014},{-.54,-1.245},{-.31,-1.245},{-.241,-1.022},{1.91,-.988},{2.214,-.78},{2.234,.729},{2.056,.962},{-.241,1.027},{-.31,1.249},{-.54,1.249},{-.63,1.021},{-2.026,.994},{-2.21,.719},{-2.21,-.752}}
    for j=1,#path-1 do
        local a,c=path[j],path[j+1]
        local dx,dz=c[1]-a[1],c[2]-a[2]
        m:at({(a[1]+c[1])*.568,.003,(a[2]+c[2])*.565},ry(-deg(atan2(dz,dx))),function()
            m:box(O,{1.135*sqrt(dx*dx+dz*dz)+.056,.006,.13},"ffce54","plaster",.44)
        end)
    end
end
return b
