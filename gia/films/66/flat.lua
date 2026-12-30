local v=require("things")
local h=require("hands")
local t=require("threshold")
local flat={}
local timber,trim,shade,gilt="84442d","ae6841","4a2624","d5a056"
function flat.panels(m)
    m:box({0,1.16,0},{1.26,2.29,.061},timber,"elm",1.34)
    for _,s in ipairs{-1,1} do
        m:at(O,ry(s==1 and 0 or 180),function()
            for _,data in ipairs{{.49,.709},{1.13,.38},{1.77,.72}} do
                local y,height=data[1],data[2]
                m:box({0,y,.03},{1.024,height,.014},shade,"elm",2)
                m:box({0,y,.041},{.986,height-.046,.028},timber,"elm",2)
                for _,a in ipairs{-1,1} do
                    for j=1,2 do
                        local w=.542-j*.04
                        local o=height*.5+.03-j*.04
                        local c=j==1 and trim or "965436"
                        m:box({w*a,y,.055},{.025,o*2,.034},c,"elm")
                        m:box({0,y+o*a,.055},{w*2+.023,.025,.034},c,"elm")
                    end
                end
            end
            local x=.525*s
            m:box({x,1.09,.077},{.116,.295,.019},gilt,"metal")
            m:ball({x,1.139,.131},.066,gilt,"metal",14)
            m:ball({x-.022,1.16,.189},{.018,.013,.007},"ffdb89","metal",10)
            m:ball({x,1.012,.089},{.015,.015,.006},shade)
            m:box({x,.993,.089},{.012,.026,.006},shade)
        end)
    end
end
function flat.build(m)
    t.floor(m)
    for _,s in ipairs{-1,1} do
        local wall=s<0 and "52778a" or "da9256"
        local panel=s<0 and "264256" or "88442a"
        m:box({2*s,1.6,-1.02},{4,3.6,.18},wall,"plaster",1.45)
        m:box({2*s,.47,-.91},{4,.94,.1},panel,"elm")
        for i=0,15 do
            local x=s*(.12+.218*i)
            m:box({x,.47,-.847},{.031,.87,.026},wall,"elm")
        end
        for _,y in ipairs{.085,.915,.993,2.52,2.59} do
            m:box({2*s,y,-.837},{4,.048,.083},panel,"elm")
            m:box({2*s,y+.023,-.791},{4,.009,.015},gilt,"metal")
        end
    end
    for i=0,4 do
        m:box({0,1.4,-.826+i*.031},{.28-.038*i,2.8,.051},i%2==0 and "60352a" or trim,"elm",.65)
    end
    for _,x in ipairs{-1.37,1.36} do
        m:box({x,1.72,-.79},{.129,.43,.078},"613535","metal")
        m:ball({x,1.61,-.69},.08,gilt,"metal")
        m:lathe({x,1.67,-.66},{{-.032,.16},{.214,.092},{.216,0}},"ffc477","rib",12,.42,-1)
        for _,y in ipairs{1.641,1.88} do m:tube({{x,y,-.66},{x,y+.017,-.66}},y<1.7 and .16 or .096,gilt,"metal",12) end
    end
    for _,x in ipairs{-2.55,2.55} do m:box({x,1.4,0},{.09,3,4},"966d58","plaster") end
    m:box({-.83,.538,.036},{.35,1.064,.61},"5f6878","plaster")
    m:box({-.83,1.074,.036},{.39,.066,.653},"9ba5ab","plaster")
    m:box({-.83,1.014,.036},{.367,.043,.635},"495464","plaster")
end
function flat.door(m,f)
    local close=ease(f,370,387)-ease(f,466,477)
    m:at({0,0,-.65},ry(-90*close),function()
        m:at({.63,0,0},function()
            m:part("apartment",flat.panels)
        end)
    end)
end
function flat.leaf(m,f)
    m:at({0,0,-.083},function() m:part("apartment",flat.panels) end)
    local lift=ease(f,1550,1566)
    local pos=vec(-.001,.0,.007)+vec(.065,.062,.091)*lift
    local r=rz(-12*lift)*ry(-28*lift)
    m:at(pos,r,function() v.page(m,false,true) end)
    m:ball({0,.212,.019},.009,"3a2822","metal")
    if f>=1530 then
        local c=pos+r*vec(.229,.175,0)
        local reach=1-ease(f,1534,1550)
        h.at(m,"M","L",c+vec(.23*reach,.03*reach,.09*reach),{-1,.16,-.11},{0,-.34,-1},"hold","pinch",{1,-.45,.3})
    end
end
function flat.time(m,f)
    local r=rz(5-8*ease(f,318,348)+6*ease(f,477,496))*ry(11-16*ease(f,318,348))
    m:at({0,0,0},r,function()
        m:tube({{0,-.47,0},{0,-.09,0},{0,.21,0}},{.065,.043,.035},"ab714e","grain",18)
        m:tube({{0,-.48,0},{0,-.078,0},{0,-.031,0}},{.071,.061,.053},"191824","cloth",12)
        m:tube({{0,-.071,0},{0,-.032,0}},{.062,.054},"23212a","rib",12)
        v.watch(m,f)
    end)
end
return flat
