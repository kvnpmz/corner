local bird=require("mallard")
local l={}
function l.outside(m)
    m:box({0,-.11,0},{27,.22,24},"645260","plaster",2)
    m:box({0,.054,-2.13},{26,.105,1.37},"a09082","plaster")
    for i=-5,5 do
        local x=i*3.334
        local h=6+(i*11%3)
        m:box({x,h/2,-4.35},{3.32,h,3.12},({"a8563b","d28d5b","7a766c","a75b47"})[i%4+1],"plaster",2)
        for j=0,3 do
            for k=-1,1 do
                local y=1.37+1.783*j
                local u=x+k*.99
                m:box({u,y,-2.723},{.765,1.25,.144},"452726","elm")
                m:box({u,y,-2.632},{.629,1.113,.06},(j+k+i)%3==1 and "f8bd6a" or "3e4b61","grain")
                m:box({u,y,-2.58},{.039,1.103,.052},"693e2e","elm")
                m:box({u,y+.187,-2.58},{.631,.044,.052},"693e2e","elm")
                m:box({u,y-.642,-2.639},{.853,.087,.332},"ebc29d","plaster")
            end
        end
    end
    m:at({-2.74,0,-2.313},function()
        m:box({0,1.29,0},{1.757,2.56,.393},"773c27","elm")
        m:box({0,1.22,.135},{1.56,2.365,.292},"253b3b","elm")
        m:box({0,2.524,0},{1.914,.15,.552},"f9b27b","plaster")
        m:box({0,1.923,.308},{1.483,.612,.066},"5a241c","elm")
        m:hang("sale",.712,.266,{0,1.923,.347},false,-1)
        m:ball({.531,1.144,.305},.061,"f0b761","metal")
    end)
end
--- Three conflicting interiors with exactly the same carving at the same scale.
local function perch(m,c)
    m:box({0,-.04,0},{2,.08,.61},c,"elm")
    m:box({0,-.12,0},{2,.14,.523},c,"elm")
    bird.draw(m,O,-4)
end
function l.sea(m)
    m:box({0,.11,-.74},{2.4,2,.1},"6590b2","plaster")
    for i=-5,5 do m:box({i*.147,.11,-.671},{.012,2,.009},"457697","elm") end
    m:box({0,.456,-.517},{1.41,.622,.09},"eee8bd","elm")
    m:quad({{-.65,.19,-.46},{.65,.19,-.46},{.65,.71,-.46},{-.65,.71,-.46}},"fff5d5","lakes")
    perch(m,"c89157")
end
function l.lodge(m)
    for i=-6,6 do m:tube({{-1,i*.173,-.576},{1,i*.173,-.576}},.095,i%2==1 and "924229" or "c0733f","elm",10) end
    for i=-2,2 do
        m:box({i*.18,-.169,.05},{.157,.234,.544},"5f3125","elm")
    end
    for i=-2,2 do m:ball({i*.166,.34-(i%3)*.07,-.462},{.137,.242,.084},i%2==1 and "476340" or "285038","grain",6) end
    perch(m,"632e26")
end
function l.suite(m)
    m:box({0,.12,-.4},{2,1.9,.15},"91223f","plaster")
    for i=-4,4 do
        m:tube({{i*.12,-.6,-.303},{i*.127,.84,-.293}},.076,i%2==1 and "a4264a" or "d44a54","cloth",7)
    end
    for _,s in ipairs{-1,1} do
        m:lathe({s*.34,0,-.17},{{0,.115},{.035,.094},{.061,.022},{.38,.025},{.41,.076}},"e2a14d","metal",14)
    end
    perch(m,"fdc98a")
end
return l
