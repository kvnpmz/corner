local l={}
local red="c11322"
local gold="cc9961"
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

function l.bundle(m,f)
    if f<1395 then return end
    local reach=ease(f,1392,1400)
    local fall=ease(f,1401,1420)
    local function point(u,v)
        local turn=ease(v,.07,.57)
        local width=.088-.025*sin(v*math.pi)
        local x=width*u-.112*turn
        local y=.075-.199*v+.0029*sin(u*14+v)+.006*u+.067*(1-reach)
        local z=.010+.0008*sin(u*17+v)+.023*ease(v,.49,.97)+.012*ease(v,.55,.99)*fall+.022*(1-reach)
        return {x,y,z}
    end
    weave(m,point)
end

function l.wipe(m,angle)
    m:ball({0,0,.012},{.056,.045,.035},milk,"cloth",11)
    weave(m,function(u,v)
        local w=.104+.037*v
        local x=w*u+angle*v*v
        local y=.03-.142*v+.008*cos(8*u+v)+.005*math.sin(18*u)
        local z=-.024-.01*cos(u*17+.83*v)-.045*v
        return {x,y,z}
    end)
end

return l
