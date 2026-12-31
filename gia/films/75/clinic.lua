local d=require("house.drawing")
local room={}
local trim,deep,cream,brass="8dbaae","18373f","e9d4a9","d7a957"
local function tooth(m)
    for _,s in ipairs{-1,1} do
        m:ball({.044*s,.043,0},{.073,.085,.045},"fff2cf","plaster",14)
        m:tube({{.051*s,.03,0},{.061*s,-.051,0},{.074*s,-.115,0},{.067*s,-.139,0}},{.052,.037,.019,.007},"ffedce","plaster",12,.74)
    end
    m:ball({0,-.018,0},{.088,.043,.043},"fff1cb","plaster",14)
end
local function floor(m)
    m:box({0,-.04,0},{7,.07,8},"384247","plaster")
    for i=-5,5 do for j=-4,5 do
        m:box({.322*i,-.016,.322*j},{.317,.031,.317},(i+j)%2==1 and "30535b" or "7e9d90","plaster",2,30)
    end end
end
local function roomwall(m)
    floor(m)
    m:box({0,1.7,-1.405},{9,4,.071},"235257","plaster",2.15)
    m:box({0,.655,-1.32},{8,1.31,.08},deep,"elm")
    for i=-14,14 do
        m:box({i*.184,.657,-1.266},{.164,1.251,.044},"30666b","elm",1.6)
    end
    for j=0,2 do m:box({0,1.259+.046*j,-1.234},{7,.035,.079},j==1 and brass or "448782","elm") end
    m:box({0,2.612,-1.296},{8,.127,.228},deep,"elm")
    for _,s in ipairs{-1,1} do
        m:box({s*2.9,1.73,.13},{.072,4,3.48},"28515a","plaster")
        m:box({s*2.9,1.73,.13},{.093,.16,3.48},brass,"elm")
    end
    m:box({0,3.095,.17},{7,.14,5},cream,"plaster")
end
local function cupboard(m)
    m:box({0,.447,-1.066},{.922,.879,.374},"245663","elm")
    for j=1,4 do
        m:box({0,j*.191-.016,-.856},{.868,.163,.048},j%2==0 and "48958a" or "508f89","elm",1.7)
        m:box({0,j*.191,-.816},{.167,.024,.066},brass,"metal")
    end
    m:box({0,.901,-1.042},{.962,.081,.5},cream,"plaster")
    m:box({0,1.736,-1.21},{.888,1.27,.113},deep,"elm")
    for i=0,3 do
        local y=1.192+.355*i
        m:box({0,y,-1.08},{.89,.039,.304},"97613c","elm")
        m:box({0,y+.005,-.916},{.9,.015,.015},brass,"metal")
        if i<3 then
            for j=-2,2 do
                local h=.133+.029*((i*7+j*3)%5)
                local r=.045+.009*((j+i)%3)
                local c=({"a9592e","296d74","b8653a","678573","e4c085"})[(j*3+i)%5+1]
                m:at({j*.154,y+.023,-1.032},function()
                    m:lathe(O,{{0,r},{h*.73,r},{h*.82,r*.5},{h*.95,r*.47}},c,"grain",12)
                    m:lathe(O,{{h*.19,r+.002},{h*.61,r+.002}},cream,"grain",12)
                    m:lathe(O,{{h*.85,r*.58},{h,r*.58},{h,0}},j%2==0 and brass or deep,"metal",12)
                    m:box({0,.425*h,r+.003},{.044,.012,.002},deep)
                end)
            end
        end
    end
    for _,s in ipairs{-1,1} do m:box({s*.46,1.737,-1.08},{.05,1.285,.325},"794430","elm") end
end
local function lamp(m)
    m:tube({{-.8,2.72,-.49},{-.8,2.225,-.49},{-.8,2.148,-.468},{-.762,2.079,-.434},{-.351,1.86,-.196}},.028,cream,"metal",14)
    m:ball({-.8,2.243,-.49},.075,brass,"metal",14)
    m:at({-.28,1.836,-.166},rx(20)*ry(14),function()
        m:ball(O,{.242,.148,.092},deep,"metal",16)
        m:ball({0,0,.028},{.217,.134,.09},cream,"metal",16)
        m:ball({0,0,.054},{.191,.117,.075},"ab8547","metal",16)
        for j=-2,2 do
            m:ball({.071*j,0,.111-.008*math.abs(j)},{.033,.065,.018},"ffefa8","grain",10,.48,-1)
        end
        for _,s in ipairs{-1,1} do
            m:tube({{s*.192,.031,0},{s*.277,.051,0},{s*.274,-.066,0},{s*.192,-.052,0}},.014,cream,"metal",8)
        end
    end)
end
local function chair(m)
    m:lathe(O,{{0,.291},{.06,.305},{.108,.239},{.116,.116},{.417,.113}},"4a5d65","metal",20)
    m:box({0,.434,.086},{.545,.102,.518},cream,"metal")
    m:box({0,.475,.092},{.538,.1,.526},"7e352b","cloth")
    m:box({0,.853,-.201},{.465,.733,.104},cream,"metal")
    m:box({0,.846,-.149},{.451,.712,.11},"8d352b","cloth")
    m:box({0,1.26,-.153},{.114,.322,.053},brass,"metal")
    m:ball({0,1.335,-.119},{.222,.205,.077},cream,"metal",16)
    m:ball({0,1.335,-.079},{.206,.189,.067},"79302d","cloth",16)
    for _,s in ipairs{-1,1} do
        m:box({s*.244,.619,.063},{.05,.333,.074},deep,"metal")
        m:box({s*.244,.736,.109},{.094,.072,.392},"783528","rib")
        m:box({s*.244,.693,.109},{.096,.023,.397},cream,"metal")
    end
end
function room.clinic(m)
    roomwall(m)
    for _,s in ipairs{-1,1} do
        m:at({s*1.385,0,0},cupboard)
        m:at({s*.39,0,0},ry(-14*s),chair)
        m:at({s*.731,1.954,-1.21},function()
            m:box(O,{.302,.431,.052},"915b32","elm")
            m:box({0,0,.03},{.267,.395,.022},"28444a","plaster")
            m:at({0,0,.067},tooth)
        end)
    end
    m:box({0,1.925,-1.276},{1.027,.485,.065},"ba8c4e","metal")
    m:hang("practice",.975,.439,{0,1.925,-1.236},false,-1)
    m:at({-.293,0,0},lamp)
end
function room.doctor(m)
    roomwall(m)
    m:at({1.072,0,.026},cupboard)
    m:at({-1.239,0,.026},cupboard)
    m:box({0,1.868,-1.288},{1.202,.864,.062},brass,"metal")
    m:box({0,1.868,-1.242},{1.151,.828,.046},"193842","metal")
    for i=-2,2 do
        m:at({.21*i,1.882,-1.179},rz(-6*i),function()
            m:ball({0,.054,0},{.082,.118,.018},"80a9aa","grain")
            for _,s in ipairs{-1,1} do
                m:tube({{.031*s,.017,0},{.053*s,-.084,0},{.061*s,-.177,0}},{.042,.037,.009},"91b2ae","grain",8)
            end
        end)
    end
    m:box({0,2.364,-1.19},{.89,.043,.085},"ffdfa9","grain",1,-1)
end
function room.maps()
    local q=d.page(940,411,"f5d799")
    q:rectangle({17,17,923,394},"204a4d")
    q:fit("DENTAL",{56,38,891,218},"fff2ce",true)
    q:fit("SURGERY",{143,248,793,359},"ffc676")
    local u=d.page(386,156,"f8e5c6")
    u:fit("D.D.S.",{18,11,368,145},"19474c",true)
    return {practice=q:grain(4),doctor=u:grain(4)}
end
return room
