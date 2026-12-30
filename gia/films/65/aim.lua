local a={}
a.views={
    {id="lamp",person="H",first=463,draw=493,start=508,last=554,direction=1},
    {id="rail",person="P",first=554,draw=573,start=589,last=631,direction=-1},
    {id="flinch",person="H",first=1483,start=1488,last=1506,direction=1},
    {id="duck",person="W",first=1506,start=1510,last=1532,direction=1},
    {id="swap",person="P",first=1532,start=1539,last=1559,direction=-1}
}
function a.pair(f)
    for _,v in ipairs(a.views) do
        if f>=v.first and f<v.last then return v end
    end
end
function a.recoil(v,f)
    return ease(f,v.start,v.start+(v.draw and 13 or 11))
end
function a.blink(v,f)
    return ease(f,v.start-1,v.start+4)
end
function a.skip(v,f)
    local u=a.recoil(v,f)
    return -.186*v.direction*u+.004*cos(.31*f),-.581*u+.004*sin(.22*f)
end
function a.height(v)
    return v.draw and 1.348 or 1.019
end
function a.floor(k,f)
    local v=a.pair(f)
    if v and k==v.person then
        local drop=v.draw and 0 or k=="W" and .042 or .018
        return a.height(v)-1.465-drop
    end
    if v and v.draw and k=="M" then local _,y=a.skip(v,f) return y end
    if k=="G" and f>=1715 then return -.393 end
    return 0
end
function a.guest(v,f)
    local k=v.person
    local u=a.recoil(v,f)
    local side=v.direction
    local shift=k=="P" and .375 or -.375
    local z=k=="H" and .785 or 2.045
    local turn=k=="P" and (v.draw and 14 or 8) or k=="W" and 46 or 64
    local cringe=pulse(f,v.start+5,9)
    return {x=shift+.155+.016*side,y=a.floor(k,f),z=z,bx=-4*u,bz=-side*6*u,
        yaw=side*turn*u,pitch=-5-7*cringe+11*u,roll=side*11*cringe,
        blink=a.blink(v,f),brow=.57*pulse(f,v.start-3,4)-.81*cringe,smile=-.92*u}
end
function a.dot(i,f)
    local x=({-.116,-.078,-.04,0,.04,.078,.116,-.078,-.04,0,.04,.078})[i]
    local y=i<=7 and -.13 or -.185
    local group=(i==4 or i==10) and 5 or (i==2 or i==6 or i==8 or i==12) and 4 or 3
    local v=a.views[group]
    local at=770+math.floor((i-1)*1.85)
    local show=ease(f,at,at+9)
    local u=a.recoil(v,f)
    local side=group==5 and -1 or (i%2==0 and -1 or 1)
    local dx=side*(.34+.12*abs(sin(i*5)))
    local dy=(i<=7 and 1 or -1)*(.14+.19*abs(cos(3*i)))
    return x-(1-show)*.13+dx*u,y+.089*(1-show)+dy*u,.191-x*x*1.54,show*(1-ease(u,.84,1))
end
return a
