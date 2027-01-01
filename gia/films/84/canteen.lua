local d=require("house.drawing")
local vendor=require("vendor")
local club=require("club")
local c={}
local tile,shade,soil,steel,milk,gold,orange="386065","172e3a","733932","496370","faedc9","e6a554","c34828"
local function stripe(m,w,y,z)
    m:box({0,y,z},{w,.123,.026},shade,"metal")
    for j=1,math.floor(w/.162) do
        m:box({(j-.5)*.162-.5*w,y,z+.015},{.079,.143,.007},"e2a036","grain",1,0,nil,rz(31))
    end
end
local function light(m)
    m:tube({{0,0,0},{0,.73,0}},.014,shade,"metal")
    m:lathe(O,{{-.14,.198},{-.116,.205},{-.06,.137},{0,.049},{.08,.034},{.08,0}},tile,"metal",16)
    m:tube({{0,-.151,0},{0,-.135,0}},.208,gold,"metal",16)
    m:ball({0,-.147,0},{.12,.078,.12},"ffe3a5","grain",16,.67,-1)
end
local function chair(m)
    for _,x in ipairs{-.164,.164} do
        m:tube({{x,.014,.145},{x,.429,.139},{x,.429,-.133},{x,.017,-.168}},.017,steel,"metal")
        m:tube({{x,.373,-.131},{x,.816,-.192}},.016,steel,"metal")
    end
    m:box({0,.46,0},{.403,.054,.34},soil,"elm")
    m:box({0,.467,0},{.417,.034,.358},orange,"elm")
    m:box({0,.75,-.184},{.398,.179,.038},soil,"elm",1,0,nil,rx(-8))
    m:box({0,.755,-.169},{.404,.144,.015},orange,"elm",1,0,nil,rx(-8))
end
local function lunchroom(m)
    for _,x in ipairs{-.736,.736} do
        m:box({x,.36,0},{.13,.72,.16},steel,"metal")
        m:box({x,.037,0},{.384,.069,.56},shade,"metal")
    end
    m:box({0,.723,0},{2.36,.065,.701},"c68954","elm",1.6)
    m:box({0,.751,0},{2.376,.047,.717},milk,"grain")
    for _,x in ipairs{-.878,-.248,.4,.926} do
        for _,s in ipairs{-1,1} do
            m:at({x,0,s*.541},ry(s>0 and 180 or 0),function() m:part("seat",chair) end)
        end
    end
    m:box({0,.859,0},{.20,.17,.116},steel,"metal")
    m:box({0,.883,.055},{.117,.084,.035},milk,"grain")
    for i,c2 in ipairs{orange,gold} do
        m:lathe({-.37+i*.092,.776,0},{{0,.038},{.144,.029},{.166,.012},{.204,.003}},c2,"grain")
    end
end
local function panel(m)
    m:box({0,1.73,0},{8.76,3.61,.12},"c9a468","plaster",2.8)
    m:box({0,.67,.073},{8.75,1.34,.041},tile,"plaster",2)
    for i=0,5 do m:box({0,.2*i+.12,.096},{8.7,.011,.006},"5f8782") end
    for j=-14,14 do m:box({j*.29,.63,.097},{.011,1.24,.006},"5f8782") end
    for _,y in ipairs{.092,1.28,3.23} do
        m:box({0,y,.096},{8.7,.146,.101},shade,"elm")
        m:box({0,y+.052,.146},{8.7,.019,.013},gold,"metal")
    end
    for j=-2,2 do
        local x=j*1.75
        m:box({x,2.28,.082},{1.11,1.59,.118},shade,"metal")
        m:box({x,2.28,.147},{.972,1.447,.023},"95b4ad","grain")
        for i=0,9 do m:box({x,1.60+i*.152,.168},{.948,.048,.057},tile,"elm",1,0,nil,rx(-22)) end
        m:box({x,2.28,.207},{.046,1.48,.049},shade,"metal")
        m:box({x,1.487,.126},{1.291,.105,.277},milk,"plaster")
    end
end
function c.aisle(m)
    m:box({0,-.05,3.33},{8.42,.095,8.1},shade,"plaster")
    for i=-8,8 do
        for j=-1,13 do
            m:box({i*.475,-.016,j*.475},{.465,.031,.465},(i+j)%2==0 and "bbad8a" or "4e6669","plaster")
        end
    end
    for _,s in ipairs{-1,1} do
        m:at({s*4.13,0,3},ry(-90*s),panel)
        for _,z in ipairs{1.82,3.72,5.61} do
            m:at({s*2.193,0,z},function() m:part("meal",lunchroom) end)
        end
        m:box({s*.885,.003,3},{.055,.004,6.3},gold,"grain")
        for i=1,4 do m:at({s*1.52,2.764,i*1.78-.62},light) end
    end
    m:box({0,1.727,6.609},{8.34,3.64,.234},tile,"plaster",2)
    m:box({0,3.52,3},{8.28,.24,8.2},milk,"plaster")
    for j=0,3 do m:box({0,3.319,j*1.98},{8.28,.234,.189},"735241","elm") end
    m:at({-.037,0,5.76},ry(180),function()
        for _,s in ipairs{-1,1} do
            m:box({s*1.99,1.235,-.657},{2.1,2.402,.195},shade,"metal")
            for j=0,14 do
                m:box({s*1.99,.13+.151*j,-.506},{2.038,.139,.087},j%2==1 and "416169" or "365665","metal")
            end
            m:box({s*1.04,1.24,-.416},{.103,2.367,.071},"759190","metal")
            m:hang("shut",.88,.205,{s*1.766,1.674,-.446},false,-1)
        end
        stripe(m,5.75,2.42,-.471)
        m:hang("dining",2.396,.346,{0,2.816,-.436},false,-1)
        vendor.build(m)
    end)
    m:at({-.037,2.83,4.806},light)
end
function c.meal(m,f)
    m:at({-.037,0,5.76},ry(180),function() club.draw(m,f) end)
end
function c.signs(maps)
    maps.dining=d.sign("GIA   CAFETERIA",1386,200,"142f37","ffe1a5","e7a455"):grain(5)
    maps.shut=d.sign("CLOSED",694,159,"7b3729","ffdf98","cb9e60"):grain(5)
    maps.tel=d.sign("RADIO",526,128,"172f38","e8b06b","935842"):grain(7)
    maps.seal=d.sign("GIA",332,164,"17343d","ffcf79","f4b464",true):grain(6)
end
return c
