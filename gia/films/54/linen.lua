local l={}
local red="c11322"
local milk="fff7de"
local hues={milk,milk,milk,milk,milk,"f6e6cb",milk,"c62329",milk,red,red,red,red,milk,"b31519",milk,"eadabe"}
local rows={0,.108,.22,.32,.435,.522,.591,.615,.634,.659,.708,.756,.803,.851,.875,.892,.965,1}
local function weave(m,surface)
    local points={}
    for j,v in ipairs(rows) do
        points[j]={}
        for i=0,12 do points[j][i]=surface(i/12-.5,v) end
        if j>1 then
            for i=1,12 do
                m:quad({points[j][i-1],points[j][i],points[j-1][i],points[j-1][i-1]},hues[j-1],"cloth",{.2,.07})
            end
        end
    end
    local line={}
    for i=0,12 do line[#line+1]=points[#points][i] end
    m:tube(line,.0018,milk,"cloth",4)
end

local function folded(u,v)
    local wave=.0013*sin(16*u+3*v)
    return {.695-.063*u,.749+wave+.001*sin(v*6),.522-.159*v}
end

function l.waiting(m)
    weave(m,folded)
end

local function drape(u,v,fall)
    local turn=ease(v,.293,.731)
    local width=.09+.013*sin(v*math.pi)
    local x=width*u-.112*turn
    local y=.075-.199*v+.0029*sin(u*14+v)+.006*u
    local z=.010+.0008*sin(u*17+v)+.023*ease(v,.49,.97)+.012*ease(v,.55,.99)*fall
    return x,y,z
end

function l.bundle(m,f)
    if f<1395 then return end
    local reach=ease(f,1402,1408)
    local fall=ease(f,1409,1428)
    local at,r
    if reach<1 then at,r=prop_at("white",f) end
    local lift=keys(f,{{1402,0},{1403,.005},{1404,.046},{1405,.024},{1406,.019},{1407,.003},{1408,0}})
    local tuck=.014*(ease(f,1404,1405)-ease(f,1405,1406))
    local function point(u,v)
        local x,y,z=drape(u,v,fall)
        if reach<1 then
            local delta=vec(folded(u,v))-at
            local ox=dot(delta,r*vec(1,0,0))
            local oy=dot(delta,r*vec(0,1,0))
            local oz=dot(delta,r*vec(0,0,1))
            x=mix(ox,x,reach)
            y=mix(oy,y,reach)
            z=mix(oz,z,reach)+lift+.002*v*sin(reach*math.pi)+tuck*ease(v,.27,.74)
        end
        return {x,y,z}
    end
    weave(m,point)
end

local function settle(point,f)
    local near=ease(f,1620,1626)-ease(f,1673,1682)
    if near==0 then return point end
    local normal=rx(23)*vec(0,0,1)
    local ahead=dot(point-vec(.37,.879,.318),normal)
    return point-normal*(near*math.max(0,ahead+.0164))
end

function l.folds(f,at,r)
    local width=.13
    local function tuck(u,w,flute)
        local x=width*u
        local wave=sin(22*u+.51*w)
        local cut=math.sqrt(math.max(.22,1-(x/.060)^2))
        local y=(.034+.004*wave)*cut*cos(w)
        local z=-.022*cut*sin(w)
        z=z+.0025*flute*wave
        local point=at+r*vec(x,y,z)
        return settle(point,f)
    end
    return tuck,width
end

local core={}
for j=0,10 do
    local a=math.pi*(j/10-.5)
    core[#core+1]={.032*sin(a),.058*cos(a),.022*cos(a)}
end

function l.padding(row,side)
    local b=side*math.pi/8
    local height,x,z=table.unpack(core[row])
    return vec(x*cos(b),height,z*sin(b))
end

function l.wipe(m,f,at,r,grip)
    m:at(at,r,function(m)
        m:lathe({0,0,0},core,milk,"cloth",16,.76)
    end)
    m:at(grip,r,function(m)
        m:ball({.008,.012,-.012},{.028,.017,.022},milk,"cloth",14,.72)
        m:ball({.017,.01,.01},{.015,.013,.028},milk,"cloth",14,.72)
    end)
    local press=ease(f,1687,1714)
    local tuck,width=l.folds(f,at,r)
    local previous
    for k=0,11 do
        local point={}
        for i=0,16 do
            local u=i/16-.5
            point[i]=tuck(u,math.pi*(k-5)/10,1-k/11)
            if k>0 and i>0 then
                m:quad({previous[i-1],previous[i],point[i],point[i-1]},k==10 and "ded7c5" or milk,"cloth",{.17,.07})
            end
        end
        previous=point
    end
    local angle=.014*sin(f*.16)-.068*sin(ease(f,1632,1659)*math.pi)
    weave(m,function(u,v)
        local start=tuck(u,math.pi*.6,0)
        local x=(width+.027*v)*u+angle*v*v
        local y=-(.143+.059*press)*v+.006*sin(16*u+3*v)
        local z=-.006-.004*v+.008*cos(18*u+v)
        local down=vec(x,y,z)
        local startdrag=at+mix(r*vec(x,y,z),down,ease(v,.09,.76))
        return settle(mix(start,startdrag,ease(v,0,.18)),f)
    end)
end

return l
