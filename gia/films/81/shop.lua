local d=require("house.drawing")
local mobile=require("mobile")
local shop={}
local walnut,enamel,cream,brass,lip,ink="6c3726","205958","f0ce92","cf8940","ad623a","182733"
local colors={"b14030","ffc470","317371","4b6377","d9793c","964344"}
local function pendant(m,x,y,z)
    m:tube({{x,3.5,z},{x,y+.12,z}},.009,ink)
    m:lathe({x,y,z},{{-.06,.157},{-.035,.158},{.037,.092},{.077,.038},{.16,.032},{.161,0}},enamel,"metal",16)
    m:tube({{x,y-.063,z},{x,y-.05,z}},.16,brass,"metal",18)
    m:ball({x,y-.079,z},{.075,.082,.075},"ffdf98","grain",16,.5,-1)
end
local function stock(m,x,y,z,t)
    m:at({x,y,z},ry((t%5-2)*5),function()
        local c=colors[1+t%#colors]
        m:box(O,{.131,.22,.052},cream,"grain",2)
        m:box({0,.115,0},{.13,.038,.01},"bc8a55","grain")
        m:box({0,.12,.006},{.034,.009,.004},"241929","grain")
        m:box({0,0,.028},{.122,.206,.005},c,"grain")
        m:box({0,-.006,.04},{.08,.156,.024},"1e2a37","grain")
        m:box({0,-.003,.054},{.069,.128,.004},colors[1+(t+3)%#colors],"metal")
        m:box({-.019,.045,.06},{.022,.022,.008},ink,"grain")
        m:box({.021,-.086,.057},{.052,.014,.005},"ffedb5","grain")
    end)
end
local function shelves(m)
    m:box({0,1.65,-.12},{2.42,3.3,.2},"261f25","elm")
    for i=-11,11 do m:box({i*.101,1.57,0},{.097,2.85,.04},i%2==1 and "6b3c35" or "713e31","elm",1.45) end
    for _,i in ipairs{0,1,2,3} do
        local y=.887+.343*i
        m:box({0,y,.121},{2.35,.046,.27},walnut,"elm",1.7)
        m:box({0,y+.012,.26},{2.32,.009,.012},brass,"metal")
        for j=-5,5 do
            local t=13*i+j+10
            if t%11~=1 then stock(m,j*.193,y+.134,.158,t) end
        end
        if i==1 or i==3 then m:hang("price",.17,.057,{i==1 and -.67 or .675,y-.01,.27}) end
    end
    for _,x in ipairs{-1.134,0,1.134} do
        m:box({x,1.46,.136},{.072,1.69,.26},walnut,"elm")
        m:box({x,1.46,.274},{.016,1.69,.02},lip,"elm")
    end
    m:box({0,2.328,.06},{2.43,.41,.388},walnut,"elm")
    m:box({0,2.328,.263},{2.35,.37,.026},brass,"metal")
    m:hang("board",2.32,.35,{0,2.328,.283})
end
local function glass(m)
    m:box({0,1.4,0},{2.54,2.8,.06},"638892","plaster")
    for j=-2,2 do
        local x=j*.513
        m:box({x,1.91,.04},{.465,1.812,.02},"7ea1a0","plaster",1.2)
        for i=0,2 do
            m:box({x+.131,1.06+i*.46,.055},{.14,.27,.005},(i+j)%3==0 and "edac6c" or "536e7b","grain")
        end
    end
    for _,x in ipairs{-1.22,-.63,.63,1.22} do
        m:box({x,1.33,.141},{.094,2.66,.17},enamel,"elm")
        m:box({x,1.33,.23},{.012,2.66,.02},brass,"metal")
    end
    for _,y in ipairs{1,2.16} do m:box({0,y,.14},{2.49,.092,.158},enamel,"elm") end
    for i=-8,8 do
        local tint=i%2==1 and "c54931" or "e9b277"
        m:box({i*.147,2.36,.071},{.147,.59,.042},tint,"cloth")
        m:ball({i*.147,2.076,.071},{.074,.074,.02},tint,"cloth")
    end
    m:box({0,.505,.104},{2.44,1.01,.14},enamel,"elm")
    m:box({0,1,.149},{2.55,.06,.307},walnut,"elm")
    m:tube({{-.37,2.18,.195},{-.37,1.9,.195}},.005,ink)
    m:tube({{.37,2.18,.195},{.37,1.9,.195}},.005,ink)
    m:box({0,1.819,.211},{1.11,.294,.061},walnut,"elm")
    m:hang("sell",1.078,.261,{0,1.819,.245})
end
local function register(m)
    m:box({.08,1.041,.03},{.44,.038,.283},ink,"metal")
    m:at({.08,-.145,0},function()
    m:box({0,1.215,.001},{.16,.09,.171},"885949","metal")
    m:box({0,1.315,.008},{.466,.302,.254},"9f8461","grain")
    m:box({0,1.32,.116},{.52,.358,.107},"ddbf88","grain")
    m:box({0,1.33,.176},{.46,.289,.015},"422e34","grain")
    m:box({0,1.33,.19},{.447,.278,.018},"193437","metal")
    for i=1,8 do
        m:box({-.185+i*.041,1.415,-.12},{.012,.065,.006},"473536","grain")
        m:box({-.056,1.443-.028*i,.202},{.216+.043*(i%3),.008,.004},"70b493","grain",1,-1)
    end
    end)
    m:box({.05,1.038,.295},{.382,.033,.132},"503b30","metal")
    for i=0,3 do for j=0,11 do m:box({-.113+j*.0295,1.061,.255+i*.027},{.025,.02,.023},j==11 and "ba3928" or cream,"grain") end end
end
function shop.build(m)
    m:box({0,-.052,.15},{6,.1,8},"925f4c","elm",1.3)
    m:box({0,3.46,0},{6,.1,8},"946648","plaster")
    for _,s in ipairs{-1,1} do
        m:box({s*2.61,1.69,.16},{.18,3.38,7.2},s==1 and "c28a56" or "316265","plaster")
        for i=0,4 do m:box({s*2.487,1.6,-2+i*1.19},{.073,3.2,.078},walnut,"elm") end
        m:at({s*2.4,0,.3},ry(-s*90),shelves)
    end
    m:box({0,1.73,-1.91},{5.45,3.47,.08},"bb8758","plaster")
    m:at({-1.24,0,-1.78},shelves)
    m:at({1.222,0,-1.81},glass)
    m:box({0,1.73,3.44},{5.45,3.47,.08},enamel,"plaster")
    m:at({0,0,3.18},ry(180),shelves)
    for _,x in ipairs{-1.77,1.77} do m:at({x,0,3.38},ry(180),glass) end
    for _,s in ipairs{-1,1} do
        pendant(m,s*.89,2.174,-.854)
        pendant(m,s*.767,2.112,2.31)
    end
    m:box({0,.49,.692},{4.87,.98,.601},walnut,"elm",1.4)
    m:box({0,.978,.692},{4.98,.082,.714},lip,"elm",1.3)
    m:box({0,1.014,.692},{4.91,.016,.625},"37706a","grain",1.7)
    for _,z in ipairs{.353,1.026} do m:box({0,.992,z},{4.99,.013,.05},brass,"metal") end
    m:at({.439,0,.617},ry(-19),register)
    m:at({-.69,1.127,.777},ry(20),function()
        m:box(O,{.339,.204,.018},walnut,"elm")
        m:hang("price",.322,.118,{0,0,.01})
        m:box({0,-.094,0},{.37,.02,.091},brass,"metal")
    end)
    for j=0,2 do
        m:box({-.446,1.042+j*.04,.66},{.117,.039,.212},j==2 and "fce0aa" or "c56c41","grain")
    end
end
return shop
