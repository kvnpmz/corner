local d=require("house.drawing")
local st=require("house.street")
local B=require("brass")
local A={}
local function district(m)
    local r=rng(835)
    m:quad({{-23,-.113,12},{22,-.113,12},{22,-.113,-21},{-23,-.113,-21}},"9b9291","setts",{9,7})
    m:box({0,-.072,-6.76},{34,.144,3.4},"ac927c","plaster",1.2)
    for i=-9,9 do
        m:box({i*1.31,-.051,-5.02},{1.296,.105,.214},"d1b48c","plaster",1.2)
    end
    for i=-1,1 do
        m:at({8*i-.61,0,-7.7},function() st.building(m,4+i,r) end)
    end
    for _,x in ipairs{-9.68,9.68} do
        m:at({x,0,-2.86},ry(-x/math.abs(x)*90),function() st.building(m,x>0 and 7 or 5,r) end)
    end
    for _,x in ipairs{-3.48,3.78} do
        m:at({x,0,-5.45},function()
            m:tube({O,{0,.3,0},{0,.8,0},{0,.94,0},{0,3.21,0}},{.141,.1,.091,.05,.042},"183334","metal")
            m:box({0,3.35,0},{.33,.4,.32},"ffd07f","grain",1,-1)
            for _,s in ipairs{-1,1} do
                m:box({0,3.35+s*.22,0},{.44,.07,.42},"183334","metal")
                for _,t in ipairs{-1,1} do m:box({s*.16,3.35,t*.16},{.025,.451,.025},"1e3738","metal") end
            end
            m:ball({0,3.65,0},{.29,.131,.27},"284244","metal")
            m:ball({0,3.817,0},.06,"c39552","metal")
        end)
        st.bouquet(m,{x+.27,0,-5.45},r,"d14839",.34)
        st.bouquet(m,{x-.3,0,-5.47},r,"e7b040",.42)
    end
end
local function sidewalk(m)
    district(m)
    m:box({0,-.078,.935},{30,.156,3.71},"b3967e","plaster",.83)
    for i=-9,9 do
        m:box({i*1.08,-.06,-.963},{1.071,.116,.2},"d7bb95","plaster",1.2)
        m:box({i*1.08,.0002,.512},{.009,.001,2.86},"73574f","plaster")
    end
end
function A.bakery(m)
    sidewalk(m)
    m:box({-.03,.492,.59},{6,.98,.157},"275554","elm")
    for _,y in ipairs{.958,1.006,2.18,2.27} do
        m:box({-.03,y,.578},{6,.047,.217},"713631","elm")
        m:box({-.03,y+.013,.696},{6,.009,.02},"edb963","metal")
    end
    for _,x in ipairs{-2.08,-.823,.063,1.181,2.29} do
        m:box({x,1.58,.573},{.058,1.171,.111},"713329","elm")
        m:box({x+.006,1.58,.638},{.021,1.171,.024},"d69554","elm")
        m:box({x-.027,1.58,.638},{.009,1.171,.024},"3a292a","elm")
    end
    for i=-16,16 do
        local x=.176*i
        local color=i%2==0 and "a03423" or "ffe1a3"
        m:at({x,2.359,.021},rx(-14),function()
            m:box(O,{.176,.027,1.152},color,"cloth",.41)
        end)
        m:box({x,2.163,-.527},{.176,.154,.035},color,"cloth",.31)
        m:ball({x,2.081,-.527},{.088,.055,.018},color,"cloth",7)
    end
    for i=-9,9 do
        local x=i*.21
        m:at({x,1.063,.783},ry(i*23),function()
            m:ball(O,{.095,.06,.069},"be6627","plaster",8,.28)
            for j=-1,1 do m:at({j*.041,.054,0},ry(-24),function()
                m:ball(O,{.009,.009,.038},"ffce78","plaster",6,.21)
            end) end
        end)
    end
    m:hang("bread",.478,.103,{-.376,1.867,.592},false,-1)
    m:at({-5,-.112,-3.96},ry(76),function() m:vehicle("van",2) end)
    m:at({5.21,-.112,-3.87},ry(82),function() m:vehicle("car",3) end)
end
function A.curb(m)
    sidewalk(m)
    st.bouquet(m,{-1.82,0,-.524},rng(326),"d74141",.46)
    m:at({-6.5,-.11,-3.84},ry(77),function() m:vehicle("car",1) end)
end
function A.car(f)
    if d.shot(f).set~="curb" then return end
    local throb=math.max(0,sin((f-393)*pi/9))^4
    return {pos={.11,-.112+.004*throb,-2.48},rot=ry(59)*rz(.25*throb)}
end
local function barricade(m,x,z,w)
    for _,s in ipairs{-1,1} do
        m:box({x+s*w*.39,.44,z},{.096,.88,.16},"be6731","elm")
        m:box({x+s*w*.39,.08,z},{.28,.14,.49},"392d2a","elm")
    end
    for _,y in ipairs{.39,.79} do
        m:box({x,y,z+.116},{w,.201,.076},"f8dfb1","elm")
        for i=0,math.floor(w/.36)-1 do
            m:quad({{x-w*.5+.36*i,y-.1,z+.156},{x-w*.5+.36*i+.19,y-.1,z+.156},{x-w*.5+.36*i+.32,y+.1,z+.156},{x-w*.5+.36*i+.13,y+.1,z+.156}},"e8542a","grain")
        end
    end
end
local function cone(m,x,z)
    m:box({x,.017,z},{.27,.032,.27},"432e27","grain")
    m:tube({{x,.033,z},{x,.46,z}},{.118,.018},"ee5627","grain",11)
    m:tube({{x,.217,z},{x,.293,z}},{.079,.061},"fff4d6","plaster",11)
end
local function site(m)
    district(m)
    local r=rng(831)
    m:box({0,-.071,.25},{25,.14,9.7},"967053","plaster",.8)
    for i=-4,4 do
        m:box({i*2.315,1.126,-2.71},{2.314,2.259,.091},i%2==0 and "305462" or "375463","rib",1.1)
        m:box({i*2.315+1.147,1.124,-2.64},{.056,2.332,.066},"213746","metal")
        m:box({i*2.315,2.268,-2.7},{2.313,.05,.122},"75594a","metal")
    end
    for _,x in ipairs{-3.16,3.91,5.47} do
        for i=1,4 do
            m:box({x,i*.923,-4.657},{.112,7.5,.113},"895032","metal")
            m:box({x,1.47*i,-4.657},{3,.115,.114},"825437","metal")
        end
    end
    m:hang("works",.91,.52,{3.47,1.52,-2.635},false,-1)
    for _,x in ipairs{-4.36,3.33} do
        barricade(m,x,-1.29,2.53)
        cone(m,x-.72,-.83)
        cone(m,x-.08,-.68)
    end
    for i=1,66 do
        local x=r:uniform(-3.7,4.51)
        local z=r:uniform(-2.13,1.632)
        if math.abs(x)>.93 or z<-.37 then
            m:ball({x,.005,z},{.035,.018,.029},i%2==0 and "684941" or "ba8659","plaster",5)
        end
    end
end
function A.lot(m)
    site(m)
    local h=B.impact()
    local r=rng(8318)
    m:ball(h-vec(-.22,.708,0),{.88,.74,.76},"a45c36","plaster",11,.41)
    for j=1,64 do
        local a=r:uniform(0,6.28)
        local y=r:uniform(-.11,.61)
        local v=math.sqrt(1-(y/.74)^2)
        local w=r:uniform(.036,.114)
        m:ball(h+vec(.22+.86*v*cos(a),y-.708,.736*v*sin(a)),{w,w*.8,w*1.3},j%2==1 and "965131" or "bc723e","plaster",6,.28)
    end
    B.bench(m)
    cone(m,1.76,-.413)
    barricade(m,-2.12,-1.55,2.16)
end
function A.yard(m)
    site(m)
    barricade(m,-1.53,-1.66,1.91)
    cone(m,.977,-1.013)
    cone(m,.467,-1.56)
    m:at({-1.728,0,-1.639},ry(6),function()
        for i=0,6 do
            m:box({0,.096+i*.187,0},{.928,.158,.462},"a85233","plaster")
            m:box({0,.161+i*.187,0},{.943,.022,.468},"ce8352","plaster")
        end
    end)
    for i=0,3 do
        m:box({2,.071+i*.144,-1.74},{2.088,.142,.472},"b37a48","elm")
    end
end
function A.maps(a)
    st.textures(a,"CAFÉ DES AMIS")
    a.bread=d.sign("BAKERY",990,204,"36554b","ffdc96","e5aa54",true):grain(6)
    local p=d.page(900,520,"f4b43d")
    p:rectangle({11,11,887,509},nil,"33272a",15)
    p:fit("SITE",{76,43,824,236},"352c34")
    p:rectangle({27,258,872,493},"372735")
    p:fit("CLOSED",{55,279,845,460},"fff4d5")
    a.works=p:grain(6)
end
return A
