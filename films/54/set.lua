local d=require("house.drawing")
local o=require("objects")
local t=require("trattoria")
local p=require("patrons")
local car=require("car")
local linen=require("linen")
local set={
    details=function(key,m,pose)
        p.wrists(key,m,pose)
        if pose.rideFrame then car.detail(key,m,pose,pose.rideFrame) else p.details(key,m,pose) end
    end,
    paint="lamps.glsl",values=function(f) return {indoors=d.shot(f).set=="room" and 1 or 0} end,
    sets={room=t.room,street=require("street").build},
    light={room="inside",street={
        cool={.38,.4,.63},warm={.46,.37,.27},sun={.57,1,-.81},haze={.106,.13,.275,.74},
        far={3,34},sky={.029,.048,.143},car={1.03,.89,1.17},street=0
    }},
    props={
        black=function(m) o.phone(m,false) end,
        white=function(m,f) o.phone(m,true) linen.bundle(m,f) end,
        fork=function(m,f)
            local turn=t.twirl(f)
            m:at({0,-.035,0},ry(turn),function(m)
                t.fork(m)
                if f<583 or f>=628 and f<722 then
                    for j=0,3 do
                        local path={}
                        for i=0,17 do
                            local a=.81*i+j*1.47
                            path[#path+1]={.014*cos(a),.149+.0012*i-.002*j,-.01+.014*sin(a)}
                        end
                        m:tube(path,.0024,j%2==0 and "f2a544" or "ffdb8a","grain",5)
                    end
                end
            end)
        end,
        steel=o.revolver,fedora=p.hat,bolt=require("panelling").bolt
    },
    car=function(f)
        if f>=1562 then return car.plan(f) end
    end,
    pose=function(key,f)
        if f>=1562 and (key=="M" or key=="G") then
            local pose=car.pose(key,f)
            pose.rideFrame=f
            return pose
        end
        return d.crew(key,f)
    end,
    moving=function(m,f)
        if f>=1562 then car.moving(m,f) elseif f<1384 then linen.waiting(m) end
    end
}
return set
