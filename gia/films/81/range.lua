local d=require("house.drawing")
local mobile=require("mobile")
local lane={target=vec(-.337,1.4547,2.64),muzzle=vec(.108,.1197,0)}
--- No one down range. The phone sits on a peg between the lane and the sand bank.
function lane.build(m)
    m:box({0,-.09,2},{15,.18,12},"a1794b","plaster",1.4)
    m:box({0,1.7,4.51},{15,3.4,.45},"694738","elm",1.2)
    for i=-12,12 do
        local x=i*.446
        m:box({x,1.745,4.19},{.435,3.49,.19},i%2==0 and "794e39" or "684237","elm",1.4)
        m:ball({x,.07,3.99},{.85,2.54+.17*cos(i*7.33),1.007},"c99d62","plaster",11,.62)
    end
    for _,x in ipairs{-1.513,.839} do
        m:box({x,1.03,1.52},{.096,2.06,3.43},"5d5145","elm")
        m:box({x,1.08,1.52},{.102,.119,3.43},"b78d4c","grain")
    end
    m:at(lane.target,ry(180),function()
        m:box({0,-.786,0},{.066,1.386,.056},"985e36","elm",3)
        m:box({0,-.1,0},{.212,.016,.071},"b88a53","elm",4)
        m:box({0,-.185,.052},{.453,.113,.043},"512e25","elm")
        m:hang("range",.436,.091,{0,-.185,.075})
    end)
end
function lane.gun(f)
    local t=f-when("moment.bang")
    local kick= t<=0 and 0 or ease(t,0,2)*(1-ease(t,2,10))
    local aim=ease(t,-19,-6)
    local rot=ry(-90)*rz(14*kick-9*(1-aim))
    return vec(-.337,1.335-.056*(1-aim)+.009*kick,.608-.058*kick),rot
end
function lane.pose(f,p)
    local o,r=lane.gun(f)
    local fire=d.spec(o+r*vec(-.155,.028,-.033),{1,-1,-.46},r*X,r*Z,"trigger")
    local brace=d.touching("R",o+r*vec(-.068,.041,.009),{-.89,-1,-.21},r*vec(.94,.35,-.31),r*vec(-.33,.22,-1),"hold","fingers")
    return d.repose(p,{L=fire,R=brace})
end
function lane.draw(m,f)
    local from=f-when("moment.bang")
    if d.shot(f).id=="fire" then
        local o,r=lane.gun(f)
        m:at(o,r,function() d.pistol("moment.bang",.94)(m,f) end)
    end
    local t=math.max(0,from)/30
    local ring=f%9<5
    local pose=lane.target+vec(t*.39,-4.91*t*t+.957*t,.586*t)
    local spin=ry(180+419*t)*rz(-692*t+1.88*sin(f*2.8))*rx(-426*t)
    m:at(pose,spin,function() mobile.draw(m,"267f83",from<=0 and (ring and "ringing" or "ringdim") or "shattered") end)
    if from>0 then
        for i=1,39 do
            local a=i*2.412
            local v=vec(sin(a),cos(a)+.46,(i%5-2)*.23)*(.5+.41*(i%4))
            local p=lane.target+t*v-4.91*t*t*Y
            local c=({"d69534","304048","cbdbcd","2e8786","53372a"})[i%5+1]
            m:at(p,rx(618*i*t)*ry(i*13),function()
                m:box(O,{.004+.002*(i%3),.018,.006},c,"metal")
            end)
        end
    end
end
return lane
