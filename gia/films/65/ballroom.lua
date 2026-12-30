local o=require("objects")
local b={}
local brass,rose,oak="db9b51","771838","492439"

local function lamp(m,x,y,z)
    m:tube({{x,y-.45,z},{x,y+.23,z}},.029,brass,"metal",8,.7,60)
    m:ball({x,y-.4,z},.06,brass,"metal",9,.56,60)
    m:lathe({x,y,z},{{-.13,.013},{-.12,.115},{.154,.087},{.155,0}},"ffd380","rib",10,.3,-1)
    for _,h in ipairs{-.13,.145} do m:tube({{x,y+h,z},{x,y+h+.017,z}},h<0 and .119 or .091,brass,"metal",10,.54,60) end
end

local function drape(m,x,z,w)
    for j=-5,5 do
        local x0=x+w*j/11
        m:tube({{x0,.01,z},{x0-w*.035,1.17,z-.052},{x0+w*.055,3.45,z},{x0,5,z}},{w*.103,w*.075,w*.113,w*.148},
           j%2==0 and "861738" or "b12d41","cloth",9,.78,60)
    end
    m:box({x,1.2,z+.04},{w*1.13,.097,.12},brass,"rib",2,60)
end

local function boards(m)
    m:box({0,-.04,0},{13,.08,13},"ab6046","elm",5,30)
    for i=-8,8 do m:box({0,.001,i*.31},{12,.001,.004},oak,"elm",1,60) end
end

local function panels(m,z,x,w)
    m:box({x,2.2,z},{w,5,.09},"21505e","plaster",3,60)
    for j=-1,1 do
        for _,s in ipairs{-1,1} do
            m:box({x+j*1.15+.49*s,1.96,z+.06},{.018,1.91,.02},"ae754c","elm",1,60)
            m:box({x+j*1.15,1.96+.95*s,z+.06},{.99,.018,.02},"ae754c","elm",1,60)
        end
        lamp(m,x+j*1.15,1.97,z+.21)
    end
    m:box({x,.42,z+.058},{w,.89,.06},oak,"elm",3,60)
    for _,h in ipairs{.096,.86,3.08,3.19} do m:box({x,h,z+.102},{w,.052,.1},brass,"elm",3,60) end
end

function b.stage(m)
    boards(m)
    panels(m,-1.3,0,10)
    for i=-11,11 do
        m:tube({{i*.097,0,-1.036},{i*.097,4.8,-1.036}},.086,i%2==0 and "661030" or "841831","cloth",10,.85,61)
    end
    for _,s in ipairs{-1,1} do
        drape(m,s*1.49,-.88,.83)
        lamp(m,s*.948,1.54,-.754)
        m:at({s*4,0,1.8},ry(-s*90),function() panels(m,0,0,9) end)
    end
    m:box({-.14,2.364,-.728},{1.77,.607,.04},brass,"metal",1,60)
    m:hang("sale",1.76,.587,{-.14,2.364,-.705},false,-1)
    for _,s in ipairs{-1,1} do
        m:ball({-.14+s*.91,2.652,-.73},.048,brass,"metal",9,.6,60)
        m:tube({{-.14+s*.77,2.66,-.73},{-.14+s*.77,4,-.73}},.014,brass,"rib",6,.5,60)
    end
    m:at({-.485,0,.322},function()
        m:box({0,.55,0},{.49,1.1,.317},oak,"elm",2,60)
        m:box({0,1.065,0},{.608,.069,.393},"843e2a","elm",1,60)
        for _,h in ipairs{.1,.824,1.03} do m:box({0,h,0},{.53,.036,.345},brass,"metal",1,60) end
        for _,x in ipairs{-.181,.181} do m:box({x,.464,.164},{.023,.684,.023},"a25836","elm",1,60) end
        for i=0,2 do m:box({0,.491,.181+i*.006},{.196-i*.056,.196-i*.056,.011},i==1 and oak or brass,"elm",1,60,nil,rz(45)) end
        m:tube({{-.205,1.081,.01},{-.224,1.343,.029},{-.173,1.455,-.027}},.01,brass,"metal",8,.56,60)
        m:tube({{-.186,1.434,-.016},{-.145,1.502,-.06}},.027,"211f2b","metal",9,.58,60)
    end)
end

function b.bid(f)
    return f<879 and "85" or f<993 and "212" or f<1298 and "213" or "sold"
end

function b.board(m,f)
    if f<842 then return end
    local n=b.bid(f)
    m:at({-.48,.927,.553},rx(-6),function()
        m:box({0,0,0},{.467,.333,.029},oak,"elm",1,60)
        m:hang("bid"..n,.46,.318,{0,0,.016},false,-1)
    end)
end

function b.table(m,x,z,w)
    m:at({x,0,z},function()
        m:lathe({0,0,0},{{0,w*.85},{.66,w*.98},{.729,w},{.737,w-.012},{.737,0}},"723040","cloth",30,.5,60)
        m:lathe({0,0,0},{{.6,w*.99},{.726,w+.009},{.748,w},{.749,0}},"edc597","cloth",30,.3,60)
        m:tube({{0,.619,0},{0,.638,0}},w+.007,brass,"rib",30,.4,60)
        for _,s in ipairs{-1,1} do
            m:lathe({s*w*.97,.751,.068},{{0,.06},{.007,.059},{.01,.008},{.107,.006},{.121,.034},{.182,.049},{.195,0}},"bd8f57","metal",8,.66,60)
            m:tube({{s*w*.97,.927,.068},{s*w*.63,.95,.068}},.049,"6f1237","grain",9,.5,60)
        end
    end)
end

function b.chair(m,x,z)
    m:at({x,0,z},function()
        m:box({0,.417,0},{.465,.063,.459},rose,"cloth",2,60)
        for _,s in ipairs{-1,1} do
            m:box({.208*s,.569,-.23},{.033,1.116,.034},brass,"elm",2,60)
            m:box({.208*s,.205,.207},{.033,.418,.034},oak,"elm",1,60)
        end
        m:ball({0,.883,-.243},{.238,.267,.048},rose,"cloth",12,.59,60)
    end)
end

function b.window(m)
    for _,s in ipairs{-1,1} do
        panels(m,-5.6,s*3.515,3.79)
        drape(m,s*1.875,-5.24,.805)
        m:box({s*1.425,1.76,-5.53},{.095,3.56,.15},brass,"elm",1,60)
    end
    for _,h in ipairs{.145,2.78,3.19} do m:box({0,h,-5.52},{3.36,.104,.19},"a86540","elm",2,60) end
    m:box({0,4.64,-5.63},{4,2.86,.14},oak,"elm",1,60)
    m:box({0,-.154,-10},{21,.108,10},"364562","plaster",7,30)
    for i=-3,3 do
        m:at({i*3.2,0,-14+.19*(i%3)},function()
            m:box({0,3,0},{3.23,7,.3},i%2==0 and "353758" or "583f52","plaster",3,60)
            for j=0,2 do
                m:box({0,.15+j*2,.2},{3.24,.13,.16},"835568","elm",1,60)
                for q=-1,1 do
                    m:box({q,.962+j*2,.17},{.64,1.22,.1},"171533","elm",1,60)
                    m:box({q,.962+j*2,.25},{.49,1.09,.1},(i+j+q)%3==0 and "ffb860" or "30456e","grain",1,-1)
                    m:box({q,.962+j*2,.324},{.038,1.09,.06},"151632","elm",1,60)
                    m:box({q,1.22+j*2,.324},{.54,.046,.06},"151632","elm",1,60)
                end
            end
        end)
    end
    m:tube({{1.44,-.13,-10},{1.44,3.05,-10},{1.16,3.23,-10},{.52,3.23,-10},{.52,3,-10}},.047,"101728","metal",8,.6,60)
    m:lathe({.52,3,-10},{{-.29,0},{-.26,.136},{-.04,.192},{0,0}},"ffe49b","grain",8,.4,-1)
    m:lathe({.52,3,-10},{{-.057,.262},{.075,.127},{.12,0}},"172332","metal",8,.4,60)
end

function b.room(m)
    boards(m)
    b.window(m)
    m:box({0,0,-2},{6,.012,6},"492544","cloth",6,60)
    for j=0,3 do
        b.table(m,0,.692-1.26*j,.516)
        for _,s in ipairs{-1,1} do b.chair(m,.375*s,-1.26*j) end
    end
    for _,x in ipairs{-1.446,1.446} do
        for _,z in ipairs{-2.52,-3.78} do b.table(m,x,z+.534,.465) b.chair(m,x,z) end
    end
end

function b.ceiling(m)
    m:box({0,3.75,0},{7,.18,6},"b69b83","plaster",3,60)
    for _,z in ipairs{-.33,.35} do m:box({0,3.61,z},{4,.12,.068},oak,"elm",2,60) end
    for k=1,11 do
        local x=-.43+(k-1)*.063
        m:tube({{x,3.662,0},{x,3.648,0}},.023,"77513c","plaster",7,.5,60)
        m:tube({{x,3.652,0},{x,3.647,0}},.016,"190f19","grain",8,.5,60)
    end
    m:at({.346,3.647,0},function()
        m:tube({{0,.008,0},{0,-.031,0}},.121,brass,"metal",18,.6,60)
        m:tube({{0,-.032,0},{0,-.034,0}},.109,"252438","metal",18,.6,60)
        for i=-5,5 do m:box({0,-.036,i*.018},{.192-.003*i*i,.004,.006},"867674","metal",1,60) end
        m:ball({0,-.038,0},{.034,.006,.029},"171220","grain",8,.2,60)
    end)
end

return b
