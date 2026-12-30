local o=require("objects")
local crowd={}
local seats={{1,-1.446,-2.52},{3,-.375,-2.52},{4,.375,-2.52},{7,1.446,-2.52},{9,-1.446,-3.78},{10,-.375,-3.78},{11,.375,-3.78},{12,1.446,-3.78}}

local function face(m,i,c)
    local white=i%3==0 and "eee4da" or "aba3ab"
    m:ball({0,.014,0},{.105,.135,.108},c,"grain",10,.7,60)
    m:ball({0,-.039,.104},{.019,.028,.027},c,"grain",8,.54,60)
    m:ball({0,.082,-.022},{.119,.089,.107},white,"rib",10,.79,60)
    for _,s in ipairs{-1,1} do
        m:ball({s*.101,.011,-.023},{.026,.069,.085},white,"rib",9,.71,60)
        m:ball({s*.04,0,.101},{.021,.011,.008},"e8ceac","grain",8,.7,60)
        m:ball({s*.04,0,.107},.008,"501a22","grain",8,.7,60)
        m:ball({s*.041,.018,.1},{.028,.007,.007},white,"rib",8,.7,60)
        if i%2==0 then o.oval(m,s*.042,-.005,.116,.032,.026,.004,"302138") end
    end
    m:ball({0,-.068,.097},{.032,.006,.007},"612433","grain",8,.6,60)
end

function crowd.rows(m,f)
    for j,q in ipairs(seats) do
        local i,x,z=table.unpack(q)
        local s=x>0 and 1 or -1
        local a=114+j%6
        local u=ease(f,a,a+10)-ease(f,143+j,157+j)
        local hide=ease(f,1462+j*2,1482+j*2)
        local skin=({"a46146","d78c61","804635"})[i%3+1]
        local suit=({"231e32","376671","63244a","121c33"})[i%4+1]
        m:at({x,0,z},ry(-s*8+s*hide*47),function()
            m:at({0,1.22+.04*sin(j)+.003*sin(f*.12+j),.065},ry(hide*s*75)*rx(-9+hide*28),function()
                m:part("face"..i,function() face(m,i,skin) end)
            end)
            m:ball({0,.901,0},{.226,.301,.17},suit,"cloth",11,.68,60)
            m:ball({0,.98,.107},{.111,.156,.067},"fff1d1","grain",8,.68,60)
            m:ball({0,1.081,.168},{.074,.032,.027},"241229","cloth",8,.59,60)
            local pt=vec(s*.235, .827+u*.449,.328-.184*u)
            m:tube({{s*.148,1.039,0},{s*.236,.819,.078},pt},{.081,.062,.039},suit,"cloth",8,.54,60)
            m:ball(pt,.062,skin,"grain",8,.69,60)
            m:at(pt,rz(-s*(6+2*(i%5)))*rx((1-u)*78),function() o.paddle(m,i) end)
        end)
    end
end
return crowd
