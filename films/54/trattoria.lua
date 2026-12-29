local o=require("objects")
local t={}
local walnut="512826"
local gilt="ddad60"
local brass="bd7a3a"
local bone="ffebc9"
local olive="366452"
local oxblood="903237"
local tau=2*math.pi

function t.chair(m)
    m:part("bentwood",function(m)
        for _,x in ipairs{-.192,.192} do
            for _,z in ipairs{-.187,.187} do
                m:tube({{x*1.16,.002,z*1.21},{x,.3,z},{x,.44,z}},{.014,.022,.024},walnut,"elm")
                m:tube({{x*1.16,.002,z*1.21},{x*1.14,.036,z*1.18}},.016,brass)
            end
            m:tube({{x,.44,-.187},{x,.59,-.235},{x,.92,-.274},{x,.988,-.252},{x,.999,-.24}},.023,walnut,"elm")
            m:tube({{x,.91,-.274},{x,.94,-.263}},.024,brass)
        end
        m:lathe({0,.424,0},{{-.026,0},{-.026,.223,.218},{0,.226,.218},{.016,.224,.218},{.016,0}},walnut,"elm",22,.25,nil,nil,nil,nil,0,.61)
        m:lathe({0,.439,0},{{0,.22,.214},{.016,.218,.206},{.022,.202,.197},{.023,0}},"8c2c2e","cloth",22,.25,nil,nil,nil,nil,0,.61)
        m:box({0,.934,-.26},{.4,.132,.033},walnut,"elm")
        m:box({0,.933,-.259},{.346,.097,.042},oxblood,"cloth")
        for i=-2,2 do
            m:box({i*.066,.748,-.25},{.017,.262,.021},walnut,"elm")
            m:ball({i*.066,.93,-.236},.0053,gilt)
        end
    end)
end

function t.plate(m)
    m:part("porcelainPlate",function(m)
        m:lathe({0,0,0},{{0,.08},{.004,.096},{.02,.121},{.027,.139},{.032,.139},{.033,.132},{.023,.115},{.011,.092},{.011,0}},bone,"grain",36)
        m:lathe({0,0,0},{{.030,.126},{.0335,.132},{.033,.135}},olive,"grain",36)
        m:lathe({0,0,0},{{.027,.119},{.0282,.122}},brass,"grain",36)
    end)
end

local function pasta(m)
    m:part("carbonara",function(m)
        local sauces={"b53f22","a32e1d","a9381e","c44920"}
        local wheat={"ffc273","f0b154","e49940","ffd279"}
        m:ball({0,.017,0},{.092,.026,.084},"bf5523","grain",18)
        for i=1,25 do
            local path={}
            local r=.08-.0023*i
            for j=0,16 do
                local a=j*tau/16+i*1.14
                path[#path+1]={r*cos(a)+.012*sin(3*a+i),.019+.0013*i+.0038*cos(i+a*3),r*sin(a)+.009*cos(i+a*2)}
            end
            m:tube(path,.0033,wheat[i%4+1],"grain",5)
        end
        for i=1,19 do
            local a=i*2.4
            local rad=.014+.0028*i
            local x,z=rad*cos(a),rad*sin(a)
            m:ball({x,.05-.00088*i,z},{.019,.009,.014},sauces[i%4+1],"grain",7)
            m:ball({x-.004,.057-.00088*i,z},.0029,bone,"grain",6)
        end
        for i=0,2 do
            m:at({0,.061,-.008},ry(i*109),function(m)
                m:ball({0,0,.012},{.007,.0025,.016},"639735","grain",7)
                m:tube({{0,.002,0},{0,.002,.027}},.001,"9cb856","grain",4)
            end)
        end
    end)
end

function t.glass(m)
    m:part("chianti",function(m)
        m:lathe({0,0,0},{{0,.002},{.004,.031},{.006,.031},{.011,.008},{.074,.004},{.082,.016},{.092,.027},{.109,.036},{.156,.032},{.157,.031},{.114,.031},{.113,0}},"a8847b","grain",16)
        m:lathe({0,0,0},{{.083,.018},{.093,.03},{.107,.037},{.134,.035},{.135,.032},{.135,0}},"681635","grain",16)
        m:lathe({0,0,0},{{.155,.0325},{.158,.0325},{.158,.031}},"ffefd6","grain",16)
        m:tube({{-.018,.095,.023},{-.019,.111,.031},{-.018,.148,.028}},{.001,.0025,.001},"ffdeb9","grain",5)
    end)
end

function t.twirl(f)
    local clink=ease(f,579,588)-ease(f,618,630)
    return 185*sin(math.min(f,665)*.126)*(1-clink)*(1-ease(f,717,740))
end

function t.fork(m)
    m:part("silverFork",function(m)
        m:tube({{0,0,0},{0,.015,0},{0,.056,0},{0,.126,-.008},{0,.143,-.015}},{.007,.008,.004,.003,.006},"b19c83","grain",8)
        m:box({0,.142,-.015},{.022,.012,.003},"ebe3d4")
        for i=0,3 do
            local x=.006*i-.009
            m:tube({{x,.147,-.015},{x,.17,-.012},{x,.181,-.008}},{.002,.0015,.0007},"fff4d6","grain",5)
        end
    end)
end

local function knife(m)
    m:part("silverKnife",function(m)
        m:tube({{0,.006,-.097},{0,.006,-.032},{0,.006,-.012}},{.0065,.006,.004},"937b6b","grain",8)
        m:box({-.004,.005,.036},{.014,.002,.098},"e0d4c2")
        m:ball({-.003,.005,.084},{.006,.001,.014},"e0d4c2","grain",8)
    end)
end

local seats={{-.326,-.075,6},{.326,-.075,-6},{0,3.095,180},{-1.11,1.66,90},{1.11,1.18,-90}}
local settings={{-.367,.572,0},{.367,.572,0},{0,2.493,180},{-.497,1.67,90},{.497,1.18,-90}}

local function lay(m,i)
    t.plate(m)
    pasta(m)
    if i~=3 then
        m:at({-.166,.009,-.013},rx(87),t.fork)
        m:at({.163,0,0},ry(0),knife)
        m:at({.141,0,.171},ry(i*56),t.glass)
    else
        m:at({-.151,0,.152},ry(16),t.glass)
    end
    if i>=4 then
        m:at({-.224,.0078,0},ry(i*8)*rx(-90),function(m) o.phone(m,false) end)
    end
end

function t.surface(m)
    m:box({0,.701,1.525},{1.45,.08,2.392},walnut,"elm")
    for _,x in ipairs{-.626,.626} do
        for _,z in ipairs{.446,2.604} do
            m:lathe({x,0,z},{{0,.05},{.04,.043},{.055,.024},{.32,.037},{.48,.06},{.66,.046}},walnut,"elm")
        end
    end
    m:box({0,.739,1.525},{1.46,.012,2.4},"e1b990","cloth",1,60)
    for _,side in ipairs{-1,1} do
        m:box({.727*side,.611,1.525},{.006,.256,2.399},"dbb894","cloth",1,60)
        m:box({0,.611,1.525+1.197*side},{1.46,.256,.006},"dbb894","cloth",1,60)
        m:box({.73*side,.51,1.525},{.004,.025,2.399},oxblood,"cloth")
        m:box({0,.51,1.525+1.20*side},{1.46,.025,.004},oxblood,"cloth")
    end
end

local function tablecloth(m)
    t.surface(m)
    for i,p in ipairs(seats) do m:at({p[1],0,p[2]},ry(p[3]),t.chair) end
    for i,p in ipairs(settings) do m:at({p[1],.745,p[2]},ry(p[3]),function(m) lay(m,i) end) end
    m:at({-.334,.746,2.478},ry(-8),o.basket)
end

local walls=require("panelling")

function t.room(m)
    walls.build(m)
    tablecloth(m)
end

return t
