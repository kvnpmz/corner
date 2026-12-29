local d=require("house.drawing")
local room={}
local olive="264f46"
local black="211b21"
local gilt="d89b51"
local amber="ffcb77"
local walnut="502b26"
local brass="ab6836"
local velvet="782631"
local tau=2*math.pi

local function trim(m,width,y,z,t,base)
    m:box({0,y,z},{width,t,t},base,"elm")
    m:box({0,y+t*.28,z+t*.52},{width,t*.16,t*.12},gilt,"grain")
end

local function panel(m,width,count)
    m:box({0,1.7,-.055},{width,3.5,.1},"c3875d","plaster",1,61)
    m:box({0,.495,0},{width,.99,.036},"3e201e","elm")
    local spacing=width/count
    for i=1,count do
        local x=(i-.5-count*.5)*spacing
        m:box({x,.501,.02},{spacing-.048,.76,.037},"793923","elm")
        m:box({x,.501,.021},{spacing-.098,.71,.039},"5f3128","elm")
        m:box({x,.502,.024},{spacing-.225,.599,.04},"703425","elm")
        m:box({x,.82,.041},{spacing-.162,.012,.01},brass)
    end
    trim(m,width,.919,.035,.089,walnut)
    trim(m,width,.985,.03,.047,brass)
    trim(m,width,.061,.03,.11,walnut)
    trim(m,width,3.11,.03,.093,walnut)
    trim(m,width,3.193,.027,.068,brass)
end

local function blinds(m)
    m:part("shutters",function(m)
        m:box({0,0,0},{1.32,1.52,.07},black,"elm")
        m:box({0,0,.037},{1.23,1.41,.016},"425471","plaster",1,-1)
        for i=0,19 do
            local y=(i-9.5)*.069
            m:at({0,y,.092},rx(-16),function(m)
                m:box({0,0,0},{1.257,.068,.03},i%3==0 and "295151" or "2d5050","elm")
                m:box({0,.024,.015},{1.25,.007,.002},"5d7064","elm")
                m:box({0,-.029,.015},{1.25,.009,.002},"1d3437","elm")
            end)
        end
        for _,side in ipairs{-1,1} do
            m:box({.645*side,0,.072},{.06,1.58,.112},walnut,"elm")
            m:box({.636*side,0,.135},{.008,1.52,.009},brass)
            m:box({.369*side,0,.121},{.017,1.41,.012},"a1825c","cloth")
        end
        for i=-1,1,2 do trim(m,1.41,.741*i,.118,.094,walnut) end
        m:tube({{.557,.684,.141},{.558,.216,.153},{.562,.011,.16}},.003,gilt)
        m:ball({.562,.002,.16},{.014,.026,.014},brass)
    end)
end

local function drape(m,side)
    for i=0,5 do
        local t=i/5
        local x=side*.082*i
        local z=.011*sin(2*t)
        m:tube({{x,2.86,.132},{x,2.57,.19+z},{x*.74+side*.078,2.06,.19+z},{x*.26+side*.219,1.437,.153},{x*.47+side*.163,1.14,.19+z},{x*.83+side*.054,.81+sin(i)*.037,.17+z}},{.065,.092,.078,.039,.05,.072},i%2==0 and velvet or "90313b","cloth",9)
    end
    m:tube({{side*.178,1.442,.188},{side*.25,1.422,.206},{side*.35,1.432,.18}},.021,gilt)
    m:tube({{side*.21,1.44,.205},{side*.171,1.29,.221}},.006,brass)
    m:tube({{side*.171,1.29,.221},{side*.171,1.21,.235}},{.012,.025},gilt,"cloth")
end

local function sconce(m)
    m:part("sconce",function(m)
        m:ball({0,.007,.03},{.117,.167,.047},brass,"grain",12)
        m:ball({0,.007,.047},{.102,.143,.042},walnut,"elm",12)
        m:tube({{0,-.044,.073},{0,-.105,.164},{0,-.088,.237},{0,-.018,.251}},.017,gilt,"grain")
        m:lathe({0,-.01,.251},{{-.076,0},{-.074,.035},{-.031,.022},{-.006,.066},{.02,.053},{.021,.02}},brass,"grain",16)
        m:lathe({0,-.01,.251},{{.015,0},{.015,.052},{.05,.068},{.193,.041},{.214,0}},"ffee9c","grain",12,.5,-1)
        m:lathe({0,0,.251},{{.057,.151},{.203,.081}},"efa649","cloth",20,.25,-1)
        for _,k in ipairs{{.053,.153},{.2,.088}} do
            m:lathe({0,0,.251},{{k[1],k[2]},{k[1]+.014,k[2]-.005}},brass,"grain",20)
        end
    end)
end

local function entrance(m)
    m:box({0,1.29,0},{1.286,2.58,.225},"311920","elm")
    m:box({0,1.209,.089},{1.073,2.418,.092},olive,"elm")
    m:box({0,1.76,.135},{.834,.986,.05},black,"elm")
    m:box({0,1.76,.16},{.769,.919,.02},"43506d","plaster",1,-1)
    for i=1,13 do
        m:at({0,1.758+(i-7)*.069,.188},rx(-19),function(m)
            m:box({0,0,0},{.807,.066,.015},"704128","elm")
            m:box({0,.026,.007},{.807,.009,.009},brass)
        end)
    end
    for _,side in ipairs{-1,1} do
        m:box({.579*side,1.235,.163},{.074,2.496,.105},walnut,"elm")
        m:box({.554*side,1.244,.225},{.014,2.487,.021},brass)
        m:box({.385*side,1.758,.213},{.043,.949,.045},olive,"elm")
        m:box({.169*side,1.758,.207},{.013,.938,.011},"c69867","cloth")
        m:box({.22*side,.492,.153},{.378,.722,.046},"1c342e","elm")
        m:box({.22*side,.492,.185},{.272,.594,.029},"315345","elm")
    end
    trim(m,1.27,2.447,.179,.13,walnut)
    trim(m,1.05,1.252,.153,.087,olive)
    m:box({-.379,.965,.173},{.119,.173,.05},brass)
    m:tube({{-.378,.966,.168},{-.378,.966,.277}},.039,gilt,"grain",14)
    m:ball({-.378,.966,.277},{.061,.061,.05},"f4b861","grain",14)
    for _,x in ipairs{-.588,-.475,-.272,-.097} do
        m:box({x,1.127,.207},{.086,.128,.046},brass,"grain")
        m:box({x,1.127,.252},{.046,.079,.085},"794426","grain")
        m:box({x,1.127,.258},{.044,.061,.084},gilt,"grain")
        for _,y in ipairs{1.077,1.177} do m:ball({x,y,.232},.008,"321e22","grain",6) end
    end
end

function room.bolt(m)
    m:tube({{-.231,0,0},{.265,0,0}},.023,"e4a649","grain",12)
    m:tube({{-.229,.016,.014},{.262,.016,.014}},.004,"ffea90","grain",6)
    m:tube({{.22,.002,.002},{.22,.003,.083}},.018,brass)
    m:tube({{.22,.003,.069},{.22,-.066,.085}},.018,gilt)
    m:ball({.22,-.068,.085},.027,"e5b559","grain",10)
end

local function fresco(m)
    local function patch(x,y,z,w,h,c)
        m:box({x,y,z},{w,h,.006},c,"plaster")
    end
    patch(0,0,.068,1.48,.96,walnut)
    patch(0,0,.071,1.43,.91,gilt)
    patch(0,0,.074,1.398,.878,"55231b")
    patch(0,0,.077,1.323,.803,"e29759")
    m:ball({-.318,.11,.084},{.102,.102,.006},"f6c865","grain",24)
    for _,cloud in ipairs{{-.189,.28,.25},{.23,.202,.378},{-.48,.124,.301},{.467,.074,.199}} do
        patch(cloud[1],cloud[2],.093,cloud[3],.012,"ebc487")
    end
    for j=1,4 do
        local color=({"ac6441","825038","687052","3d5545"})[j]
        local a=-.66
        local function height(x) return .131-.098*j+.052*sin(x*6+j*1.5)+.036*cos(x*8+j*3) end
        for i=1,45 do
            local b=-.66+1.32*i/45
            local z=.096+.003*j
            m:quad({{a,-.4,z},{b,-.4,z},{b,height(b),z},{a,height(a),z}},color,"plaster")
            a=b
        end
    end
    for _,x in ipairs{-.531,-.45,.327,.511,.565} do
        patch(x,-.158,.112,.011,.16,"422c29")
        m:ball({x,-.056,.124},{.025,.14+.056*cos(x*25),.006},"314338","plaster",9)
    end
    for _,house in ipairs{{.15,-.14,.121,.098},{.22,-.114,.043,.17},{.237,-.163,.115,.081}} do
        local x,y,w,h=table.unpack(house)
        patch(x,y,.135,w,h,"d89c68")
        patch(x,y+h*.5,.14,w+.018,.019,"973b2a")
        patch(x,y+.019,.145,.012,.021,"402b29")
    end
end

local function lamp(m)
    m:part("libraryLamp",function(m)
        m:tube({{0,0,0},{0,.99,0}},.009,walnut)
        m:lathe({0,0,0},{{-.016,.077},{.037,.067},{.059,.022},{.102,.011}},brass,"grain",16)
        m:lathe({0,0,0},{{-.202,.246},{-.141,.237},{-.054,.153},{-.012,.068}},"246150","grain",16)
        m:lathe({0,0,0},{{-.217,.241},{-.21,.254},{-.199,.246}},gilt,"grain",16)
        m:lathe({0,0,0},{{-.215,0},{-.213,.237}},"fdcf85","grain",16,.4,-1)
        m:ball({0,-.18,0},.079,"fff1b4","grain",16,.7,-1)
    end)
end

function room.build(m)
    m:box({0,-.03,1.5},{8,.06,6.5},"7b4338","elm")
    m:box({0,3.42,1.5},{8,.08,6.5},"9d7e65","plaster")
    for i=-3,3 do m:box({0,3.322,1.5+i},{7.92,.143,.115},walnut,"elm") end
    m:at({0,0,-1.689},ry(0),function(m)
        panel(m,7.91,14)
        for _,side in ipairs{-1,1} do
            m:at({.19+side*.666,1.835,.012},ry(0),blinds)
            m:at({.19+side*1.13,0,0},ry(0),function(m) drape(m,side) end)
        end
        for _,x in ipairs{-3.102,3.202} do m:at({x,2.133,.014},ry(0),sconce) end
    end)
    m:at({0,0,4.61},ry(180),function(m)
        panel(m,7.91,14)
        m:at({0,1.643,.017},ry(0),fresco)
        for _,x in ipairs{-.949,.949,2.931} do m:at({x,1.603,.01},ry(0),sconce) end
        m:at({2.021,0,.09},ry(0),entrance)
        m:at({-2.223,1.858,.046},ry(0),blinds)
    end)
    for _,side in ipairs{-1,1} do
        m:at({side*3.91,0,1.461},ry(-side*90),function(m)
            panel(m,6.31,11)
            for _,x in ipairs{-1.933,0,1.933} do
                m:at({x,1.762,0},ry(0),blinds)
                m:at({x+.909,1.579,.027},ry(0),sconce)
            end
        end)
    end
    for _,z in ipairs{.443,2.552} do m:at({0,2.994,z},ry(0),lamp) end
end

return room
