local d=require("house.drawing")
local r=require("sprint")
local b={base=require('acting')}
function b.pose(k,f)
    local atLine=k=="G" and f>=r.ready and f<r.late
    local p=d.crew(k,atLine and r.ready-1 or f)
    f=r.before(f)
    if k=="M" then
        local arms,feet={},{}
        for i,side in ipairs{"L","R"} do
            local s=i==1 and 1 or -1
            feet[side]={{.37+s*(s==1 and .101 or .138),.295,s==1 and .534 or .586},ry(s*4),rx(-90)}
            local wheel=vec(.37,.879,.318)+rx(23)*vec(.171*s,.029,0)
            arms[side]=d.touching(side,wheel,{s*.34,-.86,-.24},{-.28*s,.72,.76},{-s,.14,-.32},"wheel","palm")
        end
        return d.repose(p,arms,feet)
    end
    local turn=p.C
    local h=keys(f,{{0,.036},{17,.077},{25,.062},{56,.083},{132,.036},{155,.095},{198,.099},{222,.067},{277,.052},{308,.096},{361,.08},{397,-.025},{441,-.154},{530,-.189},{695,-.205},{808,-.265},{913,-.13},{1003,-.163},{1165,-.167},{1224,-.18},{1301,-.254},{1424,-.221},{1525,-.114},{1642,-.127},{1661,.054},{1687,.102},{1711,.093}})
    if f>=1661 then
        local at=p.S+turn*vec(.026,h-.107,.265+.011*sin(f*.05))
        local arm=d.touching("R",at,turn*vec(-1.08,-1,-.78),turn*vec(.49,.73,.22),turn*vec(.63,-.58,.4),"pinch","pinch")
        local feet={L={{.147,.295,-.185},ry(3),rx(-90)},R={{-.147,.295,-.185},ry(-3),rx(-90)}}
        return d.repose(p,{R=arm,L=d.thigh(p,1,"rest",.155,.12,.216,.15)},feet)
    end
    local low=1-ease(h,-.21,.012)
    local at=p.S+turn*vec(-.155,h,.289+.014*sin(f*.05))
    local forward=mix(vec(.275,.80,.312),vec(.22,.305,.84),low)
    local arm=d.touching("R",at,turn*vec(-.57,-1,-.24),turn*forward,turn*vec(.63,-.58,.4),"pinch","pinch")
    return d.repose(p,{R=arm})
end
function b.details(k,m,p)
    if k=="G" then
        local t=r.before(p.frame)
        if t>=1661 then
            local pull=1-ease(t,1664,1679)
            m:belt(p,1,{-.345,-.032+.025*pull,-.421+.043*pull},ry(0))
        end
        local a=mix(d.grip(p,"R",{1}),d.grip(p,"R",{2}),.37)
        local path={}
        for i=-1,28 do
            local t=i/28
            path[#path+1]=a+p.C*vec(.03*sin(t*6)+t*.009*sin(r.before(p.frame)*.16),-.208*t,.013*sin(t*10)+.012*t)
        end
        m:tube(path,.00193,"ffd564","grain",7,.5,-1)
    else m:belt(p,1,{.026,.027,.09},ry(0)) end
end
return b
