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
    if f<1384 then return end
    local reach=ease(f,1394,1400)
    local fall=ease(f,1401,1420)
    local at,r
    if reach<1 then at,r=prop_at("white",f) end
    local lift=keys(f,{{1394,0},{1395,.005},{1396,.046},{1397,.024},{1398,.019},{1399,.003},{1400,0}})
    local tuck=.014*(ease(f,1396,1397)-ease(f,1397,1398))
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

local function ends(u,v,angle)
    local w=.104+.037*v
    local x=w*u+angle*v*v
    local y=.032-.161*v+.008*cos(8*u+v)+.005*math.sin(18*u)
    local z=-.016-.01*cos(u*17+.83*v)-.045*v
    return {x,y,z}
end

function l.wipe(m,f,at,r,phone,turn)
    local angle=.014*sin(f*.16)-.068*sin(ease(f,1627,1654)*math.pi)
    local gather=ease(f,1591,1601)
    if gather>0 then
        m:at(at,r,function(m)
            local scrunch=ease(f,1668,1711)
            m:ball({0,0,.005},{.041*gather,.023*gather,(.026-.009*scrunch)*gather},milk,"cloth",10)
            local last
            for j=0,10 do
                local line={}
                for i=0,12 do
                    local u=.5-i/12
                    local x,y,z=table.unpack(ends(u,0,0))
                    local v=j/10
                    local bend=sin(.5*v*math.pi)
                    local dip=.047*v*v+.022*bend*u*u
                    local ridge=sin(v*math.pi)*(.011+.002*sin(27*u))
                    y=y+ridge-dip
                    z=z+(.05+.007*cos(17*u+.83)-.009*scrunch)*bend
                    x=x*(1-.21*v)+.003*sin(17*u+9*v)*v
                    line[i]=vec(x,y,z)*gather
                    if i>0 and j>0 then
                        m:quad({last[i],last[i-1],line[i-1],line[i]},j==6 and "f3e7d0" or milk,"cloth",{.2,.07})
                    end
                end
                last=line
            end
        end)
    end
    weave(m,function(u,v)
        local now=at+r*vec(ends(-u,v,angle))
        if gather==1 then return now end
        local left=phone+turn*vec(drape(u,v,1))
        local reach=ease(f,1591,1601-2*v)
        return mix(left,now,reach)+vec(-.007,.011,.021)*sin(reach*math.pi)*v
    end)
end

return l
