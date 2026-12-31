local gear=require("gear")
local spray={}
local shades={"63bccc","d9f9eb","488ea8","94d2d8","f6fbdd"}
local function drop(m,p,r,h,i)
    m:ball(p,{r,h,r},shades[i%5+1],"grain",5,.54,68)
end

--- Each spray leaves a lip or the lake, follows gravity, then spreads into a broken ring.
local function burst(m,f,h,at,x,z,wide,power,n)
    if f<at or f>at+48 then return end
    local stream=rng(799+at)
    for j=1,n do
        local t=(f-at-stream:uniform(0,7))/30
        local a=stream:uniform(0,2*pi)
        local ox=x+stream:uniform(-wide,wide)
        local oz=z+stream:uniform(-.065,.065)
        local u=stream:uniform(.2,1.12)
        local y=stream:uniform(.41,1.2)*power
        local size=stream:uniform(.004,.014)
        if t>0 and y*t>4.9*t*t then
            drop(m,{ox+cos(a)*u*t,h+y*t-4.9*t*t,oz+sin(a)*u*t},size,size*(1+.92*math.abs(y-t*9.8)),j)
        end
    end
    for k=1,3 do
        local t=(f-at-k*4)/32
        if t>0 and t<1 then
            local r=.045+t*(.34+power*.19)
            for j=0,7 do
                local arc={}
                for b=1,5 do
                    local a=.7854*j+b*.138+.2*k+.11*t
                    local u=r*(1+.018*sin(a*15+k))
                    arc[b]={x+cos(a)*u*(1+wide),h+.002+.001*k,z+sin(a)*u}
                end
                m:tube(arc,(.003+.007*(1-t))*(.6+.49*sin(j*3+k)),"b0e4e4","grain",4,.5,68)
            end
        end
    end
end

local function pour(m,f,start,finish)
    if f<start or f>finish+17 then return end
    for i=-4,4 do
        local arcs,thick={},{}
        for j=0,17 do
            local launch=f-j
            if launch>=start and launch<=finish then
                local p,r=gear.pail(launch)
                local origin=p+r*vec(.025*i,-.101,-.127+.004*i*i)
                local left=(launch-start)/(finish-start)
                local u=j/30
                local pos=origin+vec(u*(.112*i-.69),u*(.56+.34*cos(i*12.4)) - 4.9*u*u,u*(1.35-.57*left+.19*sin(launch*.87+i)))
                local rad=.006+.027*(1-left)*(.69+.3*sin(launch*.51+i*2.4))
                arcs[#arcs+1]=pos
                thick[#arcs]=rad
                if j>2 and i%2==0 then
                    drop(m,pos+vec(.058*sin(i+j),.033,.04*cos(i-j)),.0065,.016,j)
                end
            end
        end
        if #arcs>=2 then m:tube(arcs,thick,shades[(i+4)%4+1],"grain",6,.62,68) end
    end
end

function spray.moving(m,f)
    local h=gear.level(f)
    if f<13 or f>177 and f<246 then
        local a,r=gear.pail(f)
        m:at(a,r,function() m:lathe(O,{{-.159,.131},{-.148,.135},{-.146,0}},"4b9cb8","grain",14,.4,68) end)
    end
    pour(m,f,8,27)
    pour(m,f,238,256)
    burst(m,f,h,20,-.35,1.023,.16,1.9,68)
    burst(m,f,h,167,-.196,.432,.095,.97,50)
    burst(m,f,h,249,-.327,1.018,.18,1.85,65)
    burst(m,f,h,353,-.156,.851,.06,1.32,36)
    burst(m,f,h,381,.045,.706,.064,1.16,40)
    burst(m,f,h,776,.3,.78,.158,1.49,46)
    burst(m,f,h,1139,-.856,.532,.135,1.04,38)
    burst(m,f,h,1211,-.5,.47,.38,1.96,88)
    burst(m,f,h,1216,.566,.55,.45,2.32,93)
    burst(m,f,h,1229,-.28,.27,.26,1.61,66)
    burst(m,f,h,1238,.265,.04,.29,1.57,83)
    burst(m,f,h,1308,-.34,.33,.12,1.12,29)
    burst(m,f,h,1590,-.53,.22,.05,.91,15)
    if f>=0 and f<373 then
        local p=gear.last(f)
        for j=1,13 do
            local a=j*.49
            local r=.119+.007*sin(f*.15+j)
            m:ball({p.x-.013+r*cos(a),h+.003,p.z+.84*r*sin(a)},{.017+.007*sin(j),.004,.009},"d3ffeb","grain",5,.4,68)
        end
    end
    if f>163 and f<219 or f>=387 and f<=419 then
        local p
        if f<219 then p=gear.pail(f)+vec(0,-.318,.07) else p=gear.last(f)+vec(0,-.243,.045) end
        for i=1,13 do
            local t=((f+3*i)%10)/30
            drop(m,p+vec(.06*sin(i*7),-4.9*t*t,.027*cos(i*3.2)+t*.163),.004,.013,i)
        end
    end
end
return spray
