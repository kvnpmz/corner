local d = require("house.drawing")
local shops = require("house.street")
local wall,box = shops.wall,shops.box
local street = {}
local sides = {-1,1}

--- Centre a bank name in its brass frame with a dropped shadow.
local function legend(maps,name,caption,w,h,colour,ink,serif)
    local p = d.page(w,h,colour)
    p:rectangle({6,6,w-7,h-7},nil,"e6bf80",3)
    p:rectangle({12,12,w-13,h-13},nil,"b69467")
    local a,b,c,e,width
    local size = h-12
    repeat
        a,b,c,e,width = table.unpack(p:measure(caption,size,"la",serif))
        if width<w-48 or size==11 then break end
        size = size-1
    until false
    local x,y = (w-c-a)//2,(h-e-b)//2
    p:text(caption,x+2,y+4,"161f24",size,nil,"la",serif)
    p:text(caption,x,y,ink,size,nil,"la",serif)
    maps[name] = p:noise(rng(w),.046)
end

function street.paint_signs(maps)
    shops.textures(maps)
    legend(maps,"home","SPERM BANK",864,192,"145054","fff1c3")
    legend(maps,"away","FIRST NATIONAL",1056,188,"372331","ffda8a",true)
    legend(maps,"number","47",128,118,"163645","fff5cf")
    legend(maps,"fifth","FIFTH ST",344,100,"163645","fff5cf")
    legend(maps,"police","POLICE",372,102,"253145","fff5cf")
end

--- Put the two banks on opposite sides of Fifth Street.
local function entrance(m,bank)
    local broad = bank and 1.38 or .84
    local color = bank and "45313a" or "154545"
    local brass = "e7b265"
    box(m,0,1.55,.33,7.47,3.12,.125,bank and "dbba93" or "ffc793")
    for j=0,12 do box(m,0,.115+j*.245,.398,7.46,.009,.012,"c49673") end
    for _,s in ipairs(sides) do
        m:at({s*(broad+1.4),1.34,.401},function()
            box(m,0,0,0,1.29,1.948,.11,color)
            wall(m,0,0,.068,1.173,1.815,"d3e6de","window2")
            box(m,0,-.979,.1,1.48,.11,.33,"edbd8f")
            for _,i in ipairs(sides) do
                m:at({i*.61,0,.075},ry(-i*14),function()
                    wall(m,i*.22,0,0,.428,1.932,"ffffff",bank and "slats1" or "slats0")
                end)
            end
        end)
        box(m,s*(broad+.061),1.13,.455,.172,2.26,.227,color)
        box(m,s*(broad+.108),1.13,.576,.018,2.25,.021,brass,"metal")
        box(m,s*broad/2,1.1,.42,broad,2.2,.07,color)
        wall(m,s*broad/2,1.379,.461,broad-.084,1.534,bank and "baa39a" or "88aba9","window0")
        box(m,s*broad/2,.309,.48,broad-.132,.426,.072,bank and "67423a" or "276361")
        box(m,s*broad/2,.062,.511,broad-.064,.08,.022,brass,"metal")
        box(m,s*.086,1.075,.524,.04,.53,.06,brass,"metal")
        for _,y in ipairs{.852,1.30} do box(m,s*.086,y,.49,.05,.04,.064,brass) end
    end
    box(m,0,2.219,.515,2*broad+.28,.105,.174,color)
    local w = bank and 4.08 or 2.43
    box(m,0,2.591,.524,w+.122,.692,.245,color)
    for _,y in ipairs{2.247,2.926} do box(m,0,y,.56,w+.162,.047,.28,"ab7546","elm") end
    wall(m,0,2.588,.657,w,.622,"ffffff",bank and "away" or "home",-14)
    if bank then
        for _,x in ipairs{-2.35,2.35} do
            m:tube({{x,0,.73},{x,.38,.73},{x,2.82,.73},{x,3.18,.73}},{.36,.29,.24,.36},"f1dbb6","plaster",12,.24,-11)
            for _,y in ipairs{.17,.37,2.77,3.04} do box(m,x,y,.73,.69,.164,.719,"dac2a4") end
        end
    else
        wall(m,.003,2.028,.502,.213,.196,"ffffff","number",-14)
        wall(m,-1.36,1.853,.419,.61,.182,"ffffff","fifth",-14)
        for _,i in ipairs(sides) do
            shops.bouquet(m,{i*1.39,0,.81},rng(i+7),i<0 and "dd4233" or "e29825",.43,10)
            m:at({i*1.147,1.51,.516},function()
                m:ball({0,0,0},{.104,.194,.108},"ffe2a1","grain",8,.7,-14)
                for _,y in ipairs{-.174,.174} do box(m,0,y,0,.198,.043,.191,color) end
            end)
        end
    end
end

--- Park the patrol car at the far curb and tag its two beacons for the shader.
local function patrol(m)
    m:at({3.75,0,8.93},ry(-83),function()
        shops.car(m,{0,0,0},"263648")
        for _,s in ipairs(sides) do box(m,.871*s,.647,-.11,.016,.551,1.72,"e8dfca") end
        m:at({.884,.66,-.1},ry(90),function() wall(m,0,0,0,1.334,.364,"ffffff","police",-14) end)
        box(m,0,1.507,-.21,1.39,.052,.268,"2b3033")
        for _,s in ipairs(sides) do box(m,.45*s,1.61,-.21,.456,.163,.258,"ffffff","grain",s==1 and 61 or 62) end
    end)
end

function street.avenue(m)
    local random = rng(47)
    m:quad({{-58,0,16},{58,0,16},{58,0,-6},{-58,0,-6}},"ffffff","setts",{32,6},nil,-12)
    for _,row in ipairs{{1,-1.03,.36},{-1,12.97,4.1}} do
        local sign,z,cx = table.unpack(row)
        for i=-5,5 do
            m:at({cx+8*i,0,z},ry(sign==1 and 0 or 180),function()
                shops.building(m,i==0 and 1 or (i+sign*2)%9,random,math.abs(i)>2)
                if i==0 then entrance(m,sign==-1) end
            end)
        end
        local curb = sign==1 and 2.32 or 10.14
        for j=-43,44 do
            box(m,j,-.084,curb-sign*1.847,.994,.17,3.68,"bd9d80","plaster",-13)
            box(m,j,-.045,curb,.989,.102,.18,"f4cd9e")
            if j%4==2 and math.abs(j)>3 then
                m:at({j,0,curb-sign*.16},function()
                    m:tube({{0,0,0},{0,.57,0},{0,.65,0}},{.088,.061,.048},"243342","metal",8,.46,-11)
                    m:tube({{0,.419,0},{0,.495,0}},.071,"dbaa53","metal",8,.33,-11)
                end)
            end
            if (j+sign*5)%12==0 then
                m:at({j,0,curb-sign*.47},function()
                    box(m,0,1.96,0,.09,3.97,.09,"303336")
                    box(m,0,3.943,sign*.32,.106,.102,.67,"222c37")
                    box(m,0,3.83,sign*.65,.51,.186,.318,"cca576")
                end)
            end
        end
    end
    for _,sign in ipairs(sides) do
        for j=-2,2 do
            m:at({sign*42,0,j*8+4},ry(-90*sign),function() shops.building(m,(j+sign)%9,random,true) end)
        end
    end
    local function parked(xs,z,turn,palette,van)
        for j,x in ipairs(xs) do
            m:at({x,0,z},ry(turn),function() shops.car(m,{0,0,0},palette[(j-1)%3+1],j-1==van) end)
        end
    end
    parked({-28,-21,-13,-7,10,18,25,32},8.93,-90,{"b36844","d1ad78","345764"},2)
    parked({-32,-25,-14,-8,24,30},3.54,90,{"918258","46616a","c17f43"},1)
    patrol(m)
    for _,x in ipairs{-50,50} do
        m:at({x,0,0},ry(90),function() wall(m,0,28,0,93,60,"90b7e7","grain",-14) end)
    end
end

return street
