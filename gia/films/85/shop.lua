local d=require("house.drawing")
local shop={}
local nut,grain,base,gilt,light="74432e","a3653d","3c2122","c18d4e","ffe6a6"
local cream,green,verm,slate="f2dfb8","183f41","a42d30","192330"
local function box(m,x,y,z,w,h,b,c,t)
    m:box({x,y,z},{w,h,b},c,t or "elm",1.3)
end

--- A curled moustache and a slender pair of cutting shears on a gold leaf shop sign.
local function crest(m,x,y,z,a)
    m:at({x,y,z},function(m)
        for _,s in ipairs{-1,1} do
            local points={}
            for j=0,14 do
                local t=2*pi*j/14
                points[j+1]={s*(.071+.039*cos(t))*a,(-.073+.045*sin(t))*a,0}
            end
            m:tube(points,.009*a,gilt,"metal",7)
            m:tube({{.05*a*s,-.043*a,0},{-.012*s*a,.023*a,0},{-.14*s*a,.164*a,0}},{.009*a,.018*a,.001*a},light,"metal",6)
            m:tube({{0,-.214*a,0},{s*.057*a,-.201*a,0},{s*.163*a,-.24*a,0},{s*.233*a,-.205*a,0},{s*.225*a,-.165*a,0}},{.011*a,.041*a,.026*a,.012*a,.002*a},gilt,"grain",8)
        end
        m:ball({0,0,.014*a},.021*a,gilt,"metal")
    end)
end

--- One porcelain barber pole. The enamel helices rotate together.
function shop.pole(m,x,y,z,a,f)
    m:at({x,y,z},ry(f*2),function(m)
        m:lathe({0,0,0},{{-.553*a,.118*a},{.553*a,.118*a}},cream,"grain",22,.65,2)
        for j,c in ipairs{verm,"254671"} do
            for i=0,43 do
                local d1,d2=i/44,(i+1)/44
                local function pt(u,v)
                    local t=pi*(6*u+j+v)
                    return {.121*a*sin(t),a*(u-.5)*1.1,.121*a*cos(t)}
                end
                for k=0,5 do
                    local v=.08*k
                    m:quad({pt(d1,v),pt(d1,v+.08),pt(d2,v+.08),pt(d2,v)},c,"grain")
                end
            end
        end
        for _,s in ipairs{-1,1} do
            m:ball({0,s*.581*a,0},{.156*a,.107*a,.156*a},gilt,"metal",14)
            m:tube({{0,s*.522*a,0},{0,s*.588*a,0}},.167*a,base,"metal",18)
            m:tube({{0,s*.541*a,0},{0,s*.552*a,0}},.17*a,light,"metal",18)
        end
    end)
end

local function bottle(m,x,y,z,c,h,j)
    m:lathe({x,y,z},{{0,.042},{.026,.046},{h*.68,.046},{h*.77,.039},{h*.85,.017},{h,.017}},c,"grain",10,.49,4)
    m:lathe({x,y,z},{{.022,.047},{h*.57,.047}},j%2==0 and cream or "bb8751","grain",10,.45,2)
    m:lathe({x,y,z},{{h-.027,.023},{h,.024},{h,0}},gilt,"metal",10)
    m:ball({x,y+h*.34,z+.046},{.017,.018,.003},j%2==1 and green or verm,"grain")
    m:box({x-.022,y+h*.644,z+.039},{.006,.043,.004},"fae8b8","grain")
end

local function lamp(m,x)
    box(m,x,1.98,-1.013,.129,.348,.067,base)
    m:ball({x,1.938,-.947},.058,gilt,"metal",10)
    m:tube({{x,1.937,-.933},{x,1.88,-.858},{x,1.903,-.764},{x,1.989,-.764}},.019,gilt,"metal",9)
    m:lathe({x,1.976,-.764},{{0,.042},{.021,.101},{.046,.083}},grain,"metal",14)
    m:ball({x,2.098,-.764},{.108,.126,.108},"ffdf93","grain",12,.78,-1)
    m:lathe({x,2.218,-.764},{{0,.037},{.019,.013},{.039,0}},gilt,"metal",12)
end

--- Dark oak bays, oyster tile, lather mugs, stacked linen and cut glass on the back bar.
function shop.room(m)
    box(m,0,2.7,-1.22,11,5.6,.18,"296061","plaster")
    box(m,0,0,.14,8,.018,5,"bda685","plaster")
    for i=-10,10 do for j=-3,5 do
        if (i+j)%2==1 then box(m,i*.323,.009,j*.323,.319,.004,.319,"38464a","grain") end
    end end
    box(m,0,.47,-.949,7.2,.941,.465,nut)
    box(m,0,.931,-.921,7.26,.089,.568,base)
    box(m,0,.973,-.917,7.28,.022,.584,gilt)
    box(m,0,.994,-.917,7.31,.032,.612,"869688","plaster")
    for i=-7,7 do
        local x=i*.48
        box(m,x,.473,-.705,.448,.796,.039,base)
        box(m,x,.473,-.675,.402,.742,.03,nut)
        m:ball({x,.767,-.643},{.036,.024,.027},gilt,"metal",10)
    end
    for j=0,9 do
        for i=-11,11 do
            local c=({"3d7170","376563","366b6b","376968","397273"})[(i*i+3*j)%5+1]
            box(m,(i+.5*(j%2))*.29,1.072+.133*j,-1.131,.284,.127,.028,c,"plaster")
        end
    end
    for _,x in ipairs{-3.32,-2.2,-.96,.96,2.2,3.32} do
        box(m,x,1.704,-1.061,.155,1.407,.145,base)
        for j=-2,2 do box(m,x+j*.023,1.707,-.971,.015,1.34,.045,j%2==0 and grain or nut) end
        lamp(m,x+(x<0 and .29 or -.45))
    end
    for _,y in ipairs{1.031,1.469,2.296,2.377} do
        box(m,0,y,-1.051,7,.053,.185,base)
        box(m,0,y+.02,-.95,7,.014,.022,gilt)
        box(m,0,y-.025,-.95,7,.032,.056,nut)
    end
    for _,x in ipairs{-2.8,-1.565,0,1.565,2.8} do
        local sign=x==0
        local w=sign and 1.377 or .827
        box(m,x,1.919,-1.066,w,.697,.088,base)
        box(m,x,1.919,-1.018,w-.049,.646,.018,gilt)
        box(m,x,1.919,-1,w-.069,.62,.023,nut)
        box(m,x,1.919,-.98,w-.123,.573,.028,green,"plaster")
        if sign then
            m:hang("deluxe",1.182,.301,{x,1.939,-.963})
            for j=-1,1 do m:ball({x+j*.083,1.709,-.96},{.018,.018,.008},gilt,"metal") end
        else crest(m,x,1.963,-.946,.98) end
    end
    for i=-4,4 do
        local x=.681*i+.276
        if i%3==1 then
            for j=0,3 do
                box(m,x+.014*(j%2),1.048+j*.079,-.848,.387,.075,.3,"d4ccac","cloth")
                box(m,x-.116,1.048+j*.079,-.696,.021,.074,.004,green,"cloth")
                box(m,x-.081,1.048+j*.079,-.696,.009,.074,.004,green,"cloth")
            end
        else
            for j=0,2 do
                bottle(m,x-.194+.109*j,1.013,-.823,({"38685e","753531","385370"})[(i+j)%3+1],.235+.048*((i*7+j*2)%3),i+j)
            end
            m:lathe({x+.191,1.011,-.801},{{0,.054},{.027,.073},{.128,.085},{.128,.071},{.021,.062}},cream,"grain",14)
            m:tube({{x+.18,1.076,-.8},{x+.234,1.218,-.814}},.023,base,"elm")
            m:tube({{x+.217,1.18,-.814},{x+.261,1.29,-.823}},{.036,.06},"dea660","grain")
        end
    end
    for _,x in ipairs{-3.68,3.68} do box(m,x,2.45,.22,.18,5.4,3.26,"345355","plaster") end
end

--- The mirror insert is seen along the wall glass's return sightline, with a brass bevel in front.
function shop.glass(m)
    local z=.864
    for j=1,3 do
        local points={}
        for i=0,48 do
            local a=pi*i/24
            points[#points+1]={(.124+j*.008)*sin(a),1.262+(.184+j*.009)*cos(a),z}
        end
        m:tube(points,j==2 and .009 or .004,({light,gilt,base})[j],"metal",8,.4,4)
    end
    for s=-1,1,2 do
        m:tube({{s*.136,1.28,z},{s*.16,1.28,z},{s*.189,1.216,z},{s*.189,.95,z}},.013,gilt,"metal",9)
        m:ball({s*.146,1.28,z},.019,light,"metal")
    end
end

function shop.street(m)
    box(m,0,-.026,1,17,.052,12,"716157","plaster")
    box(m,0,.048,-1.823,15,.105,1.726,"c19e80","plaster")
    for i=-9,9 do
        box(m,i*.845,.077,-.925,.828,.121,.14,"ae8769","plaster")
    end
    box(m,0,3.41,-2.86,19,7.02,.22,"c38256","plaster")
    for _,x in ipairs{-4.6,0,4.6} do
        box(m,x,1.583,-2.584,4.43,3.105,.313,green)
        for i=-2,2 do
            box(m,x+.795*i,1.389,-2.399,.69,2.153,.058,"233844","grain")
            for _,y in ipairs{.495,2.097,2.43} do box(m,x+.795*i,y,-2.35,.771,.042,.048,gilt) end
            box(m,x+.795*i,.78,-2.35,.691,.331,.088,nut)
            for k=-2,2 do box(m,x+.795*i+k*.122,1.288,-2.351,.089,.347,.02,k%2==1 and "855136" or "b59a68") end
        end
        for _,s in ipairs{-1,1} do
            box(m,x+s*2.079,1.564,-2.336,.198,3.095,.165,base)
            box(m,x+s*2.079,1.564,-2.236,.047,3.095,.052,gilt)
            box(m,x+s*1.05,4.26,-2.602,1.27,1.92,.208,"efbf88","plaster")
            box(m,x+s*1.05,4.26,-2.461,1.091,1.78,.176,slate)
            box(m,x+s*1.05,4.26,-2.344,.053,1.78,.12,cream)
            box(m,x+s*1.05,4.26,-2.344,1.092,.046,.12,cream)
        end
    end
    for i=-10,10 do
        local c=i%2==0 and cream or verm
        m:box({i*.214,2.426,-1.99},{.215,.074,.897},c,"cloth",1,2,nil,rx(22))
        box(m,i*.214,2.204,-1.573,.216,.142,.049,c,"cloth")
        m:ball({i*.214,2.143,-1.578},{.107,.08,.029},c,"cloth",10)
    end
    box(m,0,2.958,-2.333,4.628,.7,.244,nut)
    m:hang("barber",4.516,.615,{0,2.974,-2.187})
    box(m,.392,1.361,-2.289,.052,.319,.114,gilt)
    m:hang("open",.496,.229,{0,1.705,-2.293})
    for _,y in ipairs{1.18,2.035} do m:tube({{-.755,y,-2.33},{-.755,y,-1.552}},.033,gilt,"metal") end
end
return shop
