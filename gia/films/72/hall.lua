local h={}
local wood,trim,edge,gold,cream="512f26","90442e","2e2625","dc9e4b","ffdda0"
local function sconce(m,x)
    m:box({x,1.818,.044},{.112,.45,.054},edge,"elm")
    m:box({x,1.86,.076},{.087,.34,.031},gold,"metal")
    m:tube({{x,1.74,0},{x,1.636,.205},{x,1.76,.207}},.026,gold,"metal",9)
    m:lathe({x,1.75,.207},{{0,.057},{.043,.125},{.064,.124},{.076,.085},{.287,.06},{.314,.093},{.34,.044}},"b7752f","metal",10)
    m:lathe({x,1.75,.207},{{.067,.118},{.114,.127},{.286,.09},{.304,.065}},cream,"grain",10,1,60)
    for _,j in ipairs{-1,1} do
        m:tube({{x+j*.104,1.805,.274},{x+j*.079,2.06,.249}},.009,"a65c2a","metal",7)
    end
end
-- A separate, velvet-backed awards stand outside the wrestling table.
function h.rostrum(m)
    m:box({-.148,1.324,-.033},{1.06,1.04,.056},"174452","plaster",1.6,61)
    for _,s in ipairs{-1,1} do
        m:box({-.148+.213*s,1.32,0},{.012,1.1,.012},gold,"metal")
        for j=0,4 do
            local x=-.148+(.268+j*.042)*s
            local z=.03+.022*sin(j*2)
            m:tube({{x,1,z},{x,1.33,z+.016},{x,1.9,z}},.044,
                j%2==0 and "832034" or "b83440","cloth",10)
        end
    end
    m:box({-.148,1.056,.48},{.75,.097,.42},wood,"elm",2)
    m:box({-.148,1.108,.48},{.754,.008,.42},"164345","cloth",3)
    m:box({-.148,1.095,.48},{.759,.008,.43},gold,"metal")
end
local function bunting(m,y,z)
    local cord={}
    for i=-10,10 do
        local x=i*.32
        local dip=.38*cos(x*2.22)
        local p=vec(x,y-dip*.48,z)
        cord[#cord+1]=p
        local r=rz(22*sin(x*2.22))
        m:at(p,r,function()
            m:quad({{-.146,-.008,0},{-.018,-.282,.023},{.021,-.28,.023},{.146,-.008,0}},i%2==1 and "c83843" or "e6aa54","cloth")
            m:ball({0,0,.02},.027,"ffe3a3","grain",8,.8,60)
        end)
    end
    m:tube(cord,.008,"82542f","cloth",6)
end
local function wall(m,color,panels)
    m:box({0,1.94,-.056},{6.84,4,.10},color,"plaster",1.4,61)
    m:box({0,.598,.01},{6.45,1.19,.046},wood,"elm")
    for i=-5,5 do
        local x=.56*i
        m:box({x,.573,.05},{.488,.957,.023},edge,"elm")
        m:box({x,.572,.06},{.451,.914,.019},trim,"elm")
        m:box({x,.572,.078},{.405,.866,.018},wood,"elm")
        if panels and i%3==0 then
            m:box({x,2.107,.027},{.104,1.86,.08},wood,"elm")
            m:box({x,2.107,.071},{.023,1.86,.009},gold,"metal")
        end
    end
    for _,y in ipairs{.1,1.07,1.136,1.224,2.695,2.78,2.89} do
        m:box({0,y,.061},{6.47,.058,.092},y>2.77 and edge or trim,"elm")
        m:box({0,y+.029,.103},{6.47,.011,.013},gold,"metal")
    end
    for _,j in ipairs{-1,1} do
        sconce(m,j*.865)
        sconce(m,j*2.51)
    end
    bunting(m,2.515,.136)
end
local function curtain(m,x)
    for i=-5,5 do
        local t=i*.062
        local z=.045*cos(2.2*i)
        m:tube({{x+t*.95,.09,z+.06},{x+t*.62,.857,z*.8},{x+t,2.746,z+.025}},
            {.077,.055,.093},i%2==1 and "7d2533" or "9d3042","cloth",8)
    end
    m:box({x,.858,.131},{.498,.065,.069},gold,"grain")
end
local function pad(m,x,z,w,y,l,color)
    m:box({x,1.122,z},{w,.023,l},edge,"elm")
    m:box({x,1.112+y*.5,z},{w-.004,y,l-.004},color,"cloth",4)
    local p={}
    for _,i in ipairs{{-1,-1},{-1,1},{1,1},{1,-1},{-1,-1}} do p[#p+1]={x+(w*.5-.002)*i[1],1.103+y,z+(l*.5-.002)*i[2]} end
    m:tube(p,.0032,"fc9962","rib",6)
end
local function tableTop(m)
    m:box({0,1.047,0},{.676,.111,.886},wood,"elm",2)
    m:box({0,1.075,0},{.682,.012,.89},gold,"metal")
    m:box({0,1.1,0},{.667,.024,.878},"175454","cloth",4)
    for _,s in ipairs{-1,1} do
        pad(m,s*.212,.039*s,.19,s>0 and .061 or .05,.224,"a52a38")
        pad(m,0,.255*s,.272,.052,.192,"c13336")
        if s>0 then
        local v={s*.197,1.112,-s*.254}
        m:lathe(v,{{0,.038},{.015,.04},{.022,.02},{.154,.02},{.16,.024},{.17,.014},{.17,0}},gold,"metal",14)
        m:lathe(v,{{.029,.021},{.141,.021}},"472d29","rib",14)
        end
        for _,t in ipairs{-1,1} do
            m:lathe({.246*s,0,.349*t},{{.003,.061},{.075,.061},{.097,.045},{.79,.06},{.83,.081},{.95,.074},{1,.057}},wood,"elm",10)
            m:lathe({.246*s,0,.349*t},{{.073,.063},{.092,.06},{.109,.049}},gold,"metal",10)
        end
        m:box({0,.879,.378*s},{.627,.24,.059},"15383c","elm")
        m:box({0,.757,.378*s},{.631,.012,.061},gold,"metal")
    end
    m:hang("finals",.477,.132,{0,.884,.409},false)
    m:box({-.217,1.119,-.314},{.179,.014,.153},"cd8d44","metal",3)
    m:box({-.217,1.125,-.314},{.168,.004,.141},"672735","cloth",4)
    m:at({.257,1.113,.318},ry(-25),function()
        m:box({0,.005,0},{.114,.01,.066},"c28947","metal")
        m:box({0,.011,.022},{.097,.02,.009},"dfab54","metal")
        m:box({0,.017,-.022},{.097,.032,.009},"995132","metal")
    end)
end
function h.build(m)
    m:box({0,3.37,0},{7,.16,7},edge,"elm")
    for i=-14,14 do
        m:box({.212*i,-.044,0},{.21,.087,6},i%3==2 and "764536" or "643b2f","elm",2)
    end
    m:box({0,1.743,-2.121},{6.33,3.49,.1},"204854","plaster",1.7,61)
    m:at({0,0,-2.08},function()
        wall(m,"205060",false)
        for _,i in ipairs{-1,1} do
            curtain(m,1.484*i)
            m:at({i*2.677,0,.1},ry(-90*i),function() wall(m,i>0 and "833140" or "215163",true) end)
        end
        m:tube({{-1.37,2.856,.256},{1.37,2.856,.256}},.021,gold,"metal",9)
        m:hang("benefit",2.32,.834,{0,2.426,.257},false)
    end)
    m:at({0,0,2.57},ry(180),function() wall(m,"1e454b",true) end)
    tableTop(m)
end
function h.road(m)
    m:box({0,-.06,0},{30,.115,26},"574651","plaster",4,30)
    for j=-5,5 do
        m:box({0,.003,j*1.69},{10,.01,.022},"89635a","plaster")
    end
    m:box({0,.088,-2.57},{24,.18,.71},"cc9c70","plaster")
    for i=-3,3 do
        local x=i*3.17
        local y=5.8+(i%3)
        m:box({x,y*.5,-3.638},{3.15,y,1},({"bd7656","9d5146","dba368"})[1+i%3],"plaster",2)
        for j=1,3 do
            local v=j*1.61-.5
            for u=-1,1 do
                local w=x+u*.994
                m:box({w,v,-3.105},{.704,1.179,.079},"522f35","elm")
                m:box({w,v,-3.056},{.584,1.052,.011},(i+u+j)%3==0 and "ffbf69" or "46455a","grain")
                m:box({w,v,-3.016},{.038,1.15,.038},wood,"elm")
                m:box({w,v+.16,-3.016},{.64,.04,.038},wood,"elm")
                m:box({w,v-.594,-3.027},{.797,.086,.237},"e2ad7a","plaster")
            end
            m:box({x,v+.677,-3.087},{3.12,.068,.239},"d69877","plaster")
        end
    end
    bunting(m,2.62,-2.26)
    m:at({-.926,0,-2.422},ry(5),function()
        m:box({0,1.59,0},{1.838,1.354,.056},"522a30","elm")
        m:hang("benefit",1.825,.712,{0,1.817,.04},false)
        for _,s in ipairs{-1,1} do
            m:box({s*.848,1.16,.057},{.05,2.28,.064},gold,"metal")
        end
    end)
end
return h
