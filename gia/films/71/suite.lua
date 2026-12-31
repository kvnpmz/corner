local d=require("house.drawing")
local suite={}
local honey="da9245"
local nut="6a3021"
local sides={-1,1}
--- Interlocking fans screen printed in faded copper on the hotel wallpaper.
function suite.wallpaper()
    local p=d.page(384,384,"214947")
    for i=-1,2 do
        for j=-1,2 do
            local x,y=i*192+(j%2)*96,j*192+96
            p:polygon({{x-82,y},{x-38,y-94},{x,y-141},{x+38,y-94},{x+82,y},{x,y+30}},"295553")
            for k=-3,3 do
                local u=k*.235
                p:line({x,y+26,x+112*sin(u),y+26-129*cos(u)},"527361",3)
            end
            for _,w in ipairs{70,82} do
                p:arc({x-w,y-w-32,x+w,y+w-32},201,339,"768565",4)
            end
            p:polygon({{x,y-20},{x-11,y+8},{x,y+31},{x+11,y+8}},"978358")
        end
    end
    return p:grain(871,.072)
end
local function lamp(m,x,y,z)
    m:lathe({x,y,z},{{0,.084},{.022,.092},{.033,.052},{.054,.024},{.23,.018},{.256,.057},{.282,.01}},honey,"grain",14)
    m:ball({x,y+.115,z},{.056,.074,.056},"30595a")
    m:lathe({x,y,z},{{.239,.186},{.482,.122}},"ffd487","rib",18,.25,-1)
    for _,w in ipairs{{.187,.242},{.124,.48}} do
        m:lathe({x,y,z},{{w[2]-.006,w[1]},{w[2]+.006,w[1]}},"c88243","grain",18)
    end
    m:ball({x,y+.494,z},.018,"efbb73")
end
local function bed(m)
    m:box({0,.33,-1.38},{2.62,.68,1.44},"f4d6ab","cloth")
    m:box({0,.71,-1.1},{2.65,.13,.98},"f5e3bd","cloth")
    m:box({0,.77,-.9},{2.69,.06,.38},"a43c32","rib")
    m:box({0,1,-2.1},{2.84,1.16,.16},nut,"elm")
    for j=-9,9 do
        m:box({j*.144,1.095,-2},{.137,.84,.087},"702731","rib")
        m:ball({j*.144,1.48,-2},{.07,.085,.043},"852e31","rib")
        m:ball({j*.144,1.3,-1.957},.012,honey)
    end
    m:box({0,1.582,-2.01},{2.84,.027,.1},honey)
    for _,i in ipairs(sides) do
        m:at({.584*i,.895,-1.69},rx(-32)*rz(i*6),function(m)
            m:ball({0,0,0},{.592,.328,.19},"fff2d7","cloth",12)
            m:ball({0,-.01,.164},{.38,.222,.121},"c69359","rib",12)
        end)
        m:box({1.65*i,.39,-1.78},{.62,.78,.59},"6f3829","elm")
        m:box({1.65*i,.782,-1.78},{.66,.03,.628},"bc7043","elm")
        lamp(m,1.65*i,.8,-1.76)
    end
end
local function curtains(m,x)
    m:box({x,1.765,-2.194},{1.35,2.53,.095},"ebc488","elm")
    m:box({x,1.765,-2.13},{1.20,2.37,.056},"b0cfcd","plaster",1,-1)
    for j=-2,2 do
        m:box({x,1.76+.44*j,-2.086},{1.22,.025,.06},"c08752","elm")
    end
    m:box({x,1.76,-2.06},{.045,2.42,.06},"efd097","elm")
    for _,s in ipairs(sides) do
        for j=-2,2 do
            local at=x+s*(.613+.092*j)
            m:tube({{at,.14,-1.97},{at+s*.04,.98,-1.94},{at+s*.075,1.22,-1.9},{at-.046*s,2.37,-1.94},{at-.058*s,3,-1.96}},
                {.118,.084,.073,.104,.125},j%2==0 and "862934" or "aa4233","rib",10)
        end
    end
end
local function travel(m,x,z)
    m:at({x,0,z},ry(-18),function(m)
        m:box({0,.36,0},{.57,.6,.278},"904832","elm")
        for _,s in ipairs(sides) do
            m:box({s*.19,.36,0},{.045,.608,.283},"4c2523","rib")
            m:box({s*.19,.488,.146},{.048,.065,.012},honey)
            m:ball({s*.21,.054,0},{.05,.054,.056},"301f1e")
            m:box({s*.077,.841,0},{.018,.396,.022},"ab9482")
        end
        m:box({0,1.035,0},{.2,.032,.034},"412523")
        m:at({.055,.42,.146},rz(12),function(m) m:hang("hotel",.225,.106) end)
    end)
end
function suite.room(m)
    m:box({0,-.03,-.3},{10,.06,6},"803e33","rib")
    m:quad({{-5,0,-2.3},{5,0,-2.3},{5,3.7,-2.3},{-5,3.7,-2.3}},"ffffff","fans",{17,6})
    for _,y in ipairs{.62,2.88,2.94} do m:box({0,y,-2.26},{10,.025,.05},honey) end
    bed(m)
    for _,i in ipairs(sides) do
        curtains(m,i*2.64)
        m:box({3.9*i,1.55,-.12},{.12,3.1,4.66},"4f7368","plaster")
        m:at({.44*i,0,i>0 and .04 or 0},ry(i>0 and -25 or 21),function(m)
            m:box({0,.415,0},{.53,.065,.48},"482529","elm")
            m:box({0,.767,-.26},{.55,.68,.064},"803525","elm")
            m:box({0,.769,-.215},{.49,.602,.067},"853938","rib")
            for _,s in ipairs(sides) do
                m:ball({s*.252,1.105,-.256},.028,honey)
                for _,z in ipairs(sides) do m:box({s*.214,.21,z*.21},{.045,.42,.045},nut,"elm") end
            end
        end)
    end
    m:box({0,2.163,-2.23},{1.38,.706,.062},honey)
    m:hang("hotel",1.33,.648,{0,2.163,-2.19})
    travel(m,1.12,-.385)
    m:box({0,.71,.6},{1.92,.08,.63},"754132","elm")
    m:box({0,.715,.918},{1.93,.012,.008},"e2ab64")
    for _,i in ipairs(sides) do
        for _,j in ipairs(sides) do m:box({i*.876,.345,.6+j*.239},{.083,.69,.083},nut,"elm") end
    end
    m:box({-.28,.784,.586},{.248,.068,.194},"a22a23","grain")
    m:box({-.28,.83,.586},{.203,.035,.17},"bc3924")
    for i=-1,1 do
        for j=-1,1 do m:box({-.28+.027*i,.851,.586+.03*j},{.022,.012,.022},"eddfa0") end
    end
    for _,i in ipairs(sides) do m:box({-.28+.084*i,.862,.586},{.028,.04,.054},"d4412a") end
end
return suite
