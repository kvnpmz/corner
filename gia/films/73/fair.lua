local d=require("house.drawing")
local fair={start=1145,frames=168,aim=1171,fire=1194,flight=1201,prize=1269,
    left=1205,right=1235,rail=1.376,distance=2.9,width=.413}
--- The old house performances keep their own time on both sides of the memory.
function fair.after(f)
    return f+fair.frames
end
function fair.home(f)
    if f<fair.start then return f end
    return f-fair.frames
end
--- Looking from the side, the cork goes left to right along the row.
function fair.target(x,y,z)
    return vec(-z,fair.rail+y,fair.distance+x)
end
function fair.prop(f)
    local aim=ease(f,fair.aim,fair.fire-8)
    local kick=ease(f,fair.fire,fair.fire+2)-ease(f,fair.fire+2,fair.fire+9)
    local r=ry(-90)*rz(-13*(1-aim)+12*kick)
    local wrist=vec(-.03,1.18+.1313*aim+.022*kick,.391+.073*aim-.054*kick)
    return wrist-r*vec(-.163,.055,.03),r
end
function fair.base(f)
    local u=ease(f,fair.prize+2,fair.prize+19)
    local settle=pulse(f,fair.prize+18,4)
    return vec(-.027+.012*u,1.14+.088*u+.011*settle,.303+.036*u),ry(179+3*u)
end
--- One piece of wood. Its perch sinks and the whole carving pitches bill first.
function fair.dodge(f)
    local bow=ease(f,1207,1217)-ease(f,1236,1249)
    local spring=pulse(f,1250,3.3)
    local c=vec(-.009,-.198-.157*bow+.024*spring+.014*pulse(f,1207,2),0)
    return c,ry(180)*rz(-21*bow+5*spring-1.5*pulse(f,1256,2))
end
function fair.fall(f,start)
    if f<=start then return 0 end
    return -92*ease(f,start,start+9)+8*pulse(f,start+11,1.8)
end
function fair.dart(f)
    return fair.width*(2*(f-fair.left)/(fair.right-fair.left)-1)
end
--- The pose changes only in the two reverse angles of the flashback.
function fair.actor(f)
    if f<fair.flight then
        local u=ease(f,fair.aim,fair.fire-8)
        local flinch=pulse(f,fair.fire+3,1.9)
        local p=d.perform({y=.96,seat=0,bx=2+u,by=0,yaw=-5+3*u,pitch=3+u-2*flinch,
            brow=-.22,blink=.83*flinch,gazeY=-3,gazeX=3-2*u},f)
        local o,r=fair.prop(f)
        local trigger=d.spec(o+r*vec(-.163,.055,.03),{-.67,-1,0},r*X,r*(-Z),"trigger")
        local brace=d.spec(o+r*vec(-.134,-.001,-.08),{.9,-1,0},r*vec(.83,.08,.56),r*vec(-.41,.53,.74),"cup")
        return d.repose(p,{R=trigger,L=brace})
    end
    local a,r=fair.base(f)
    local look=ease(f,1275,1281)
    local head=ease(f,1280,1293)
    local p=d.perform({y=.96,seat=0,by=1,yaw=1-15*head,pitch=4+18*head,
        gazeX=-11*look+6*head,gazeY=-21*look+9*head,brow=.18*ease(f,1296,1303),roll=2*head},f)
    local arms={}
    for _,s in ipairs{-1,1} do
        local side=s<0 and "R" or "L"
        arms[side]=d.touching(side,a+r*vec(-s*.148,-.11,-.065),{s,-1,-.2},
            r*vec(.19*s,-.02,-.96),r*vec(.14*s,1,0),"cup","palm")
    end
    return d.repose(p,arms)
end
return fair
