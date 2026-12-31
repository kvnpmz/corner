local flight={}
local tread,rise=.36,.166
function flight.set(m)
    m:box({0,0,-1.15},{13,8,.1},"326465","plaster")
    for j=-9,14 do
        local x,y=j*tread,-j*rise
        m:box({x,y-.095,-.011},{.361,.187,2.189},"7c4631","elm")
        m:box({x,y-.018,0},{.382,.034,2.214},"a96848","cloth")
        m:box({x+.176,y-.009,0},{.027,.019,2.222},"ddb46a","metal")
        m:box({x,y-.263,1.082},{.363,.22,.082},"5b3223","elm")
        if j%2==0 then
            m:tube({{x,y,-.925},{x,y+.94,-.925}},.031,"2b3037","metal")
            m:ball({x,y+.94,-.925},.049,"bf8e47","metal")
        end
    end
    m:tube({{-8*tread,.94+rise*8,-.925},{14*tread,.94-rise*14,-.925}},.048,"d29c4c","metal")
end
function flight.shoe(t,s)
    local k=math.floor((t-s)*.5)*2+s
    local u=math.max(0,t-k-1)
    local v=ease(u,.02,.82)
    return k*tread+2*tread*v,-k*rise-2*rise*ease(u,.36,1)+.101*sin(math.pi*u),u
end
local function legs(m,t,z,color,trouser)
    local h=vec((t-.48)*tread,.868-rise*(t-.42)+.013*cos(2*math.pi*t),z)
    m:ball(h,{.143,.16,.177},trouser,"thread",9)
    for s=0,1 do
        local x,y,u=flight.shoe(t,s)
        local side=(s*2-1)
        local hip=h+{0,0,.099*side}
        local ankle=vec(x,y+.098,z+side*.102)
        local bone=ankle-hip
        local knee=(ankle+hip)*.5+norm(vec(-bone.y,bone.x,0))*math.sqrt(math.max(.001,.452^2-dot(bone,bone)*.25))
        m:tube({hip,knee,ankle},{.108,.084,.073},trouser,"thread",9,.22)
        m:tube({ankle,ankle+norm(knee-ankle)*.058},{.084,.082},trouser,"thread",10,.21)
        m:at(ankle,rz(-19*sin(2*math.pi*u)),function()
            m:ball({.026,-.043,0},{.149,.056,.066},"35222b","elm",10,.22)
            m:box({.027,-.083,0},{.277,.03,.123},"231b25","elm")
            m:ball({-.026,-.005,0},{.072,.069,.066},"3d2426","elm",9,.24)
            for k=1,3 do m:box({.03+k*.019,.006-k*.005,0},{.009,.012,.091},"86644e","cloth") end
        end)
        local shoulder=h+{.04,.424,.186*side}
        local arm=rz(side*19*cos(math.pi*t))
        local wrist=shoulder+arm*{.046,-.5,.046*side}
        m:tube({shoulder,shoulder+arm*{-.035,-.27,.018*side},wrist},{.079,.061,.049},color,"thread",8)
        m:ball(wrist+arm*{.014,-.045,0},{.049,.072,.039},"cb8051","skinwash",8)
    end
    m:tube({h+{0,-.052,0},h+{.015,.22,0},h+{.04,.47,0}},{.182,.166,.206},color,"thread",9,.17)
    m:tube({h+{0,.02,0},h+{0,.059,0}},.184,"2e2130","elm",9)
end
function flight.move(m,f,shot)
    local t=(f-shot.start)/13
    legs(m,t+.76,-.347,"813246","393449")
    legs(m,t,.262,"43395c","354860")
end
return flight
