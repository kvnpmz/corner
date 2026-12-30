local d=require("house.drawing")
local paper={post=vec(.69,1.55,.524),nail=vec(-.814,1.91,-.453)}
local ink,red,butter="2b1921","9c2521","ffe198"

--- The same two sitters as the street. Gus has kept the badge on for the picture.
local function wanted(key)
    local gus=key=="G"
    local p=d.page(600,900,butter)
    p:rectangle({13,13,586,886},"f5ce81",ink,6)
    p:rectangle({23,24,576,876},"ffdf92","aa7646",3)
    p:fit("WANTED",{34,38,566,146},red,true)
    local s=d.perform({y=.96,seat=0,by=gus and 6 or -4,yaw=gus and -7 or 3,pitch=gus and -6 or 0,smile=gus and 1.12 or 0,brow=gus and .54 or 0,rx=-.26,ry=.92,lx=.26,ly=.92},0)
    local aim=s.H+vec(0,-.054,0)
    local n=gus and 396 or 454
    local photo=d.portrait(key,s,aim+vec(0,.002,1.15),aim,gus and 25 or 23,{.28,.42,.45},n)
    local x=math.floor((600-n)/2)
    p:rectangle({x-6,157,606-x,169+n},ink)
    p:paste(photo,x,163)
    for _,side in ipairs{-1,1} do
        local a=side*249+300
        for j=0,2 do
            local y=241+j*125
            p:polygon({{a,y-19},{a+11,y},{a,y+19},{a-11,y}},red)
        end
    end
    if gus then
        p:rounded_rectangle({271,485,540,568},8,"f7f3d6",red,6)
        p:fit("JUROR",{280,498,531,555},red)
        p:fit("GUS",{72,581,528,711},ink,true)
        p:rectangle({32,722,568,869},red)
        p:fit("99 COUNTS",{47,730,553,794},"fff3cf")
        p:fit("OF GOONING",{45,799,555,859},"fff3cf")
    else
        p:fit("HANK",{43,652,557,812},ink,true)
        for _,y in ipairs{640,832,843} do p:rectangle({45,y,555,y+4},red) end
    end
    return p:grain(6)
end
function paper.maps()
    local blank=d.page(400,600,"f1d798")
    blank:rectangle({6,5,393,594},"f5dda7")
    blank:rectangle({198,3,201,596},"debf83")
    blank:rectangle({199,4,200,595},"ffedbf")
    return {gusprint=wanted("G"),hankprint=wanted("H"),reverse=blank:grain(7)}
end
function paper.sheet(m,key,w,o,r)
    m:at(o,r,function(m)
        m:box({0,0,0},{w,1.5*w,.003},"e5bf7f","grain",2,61)
        m:hang(key=="H" and "hankprint" or "gusprint",w,1.5*w,{0,0,.0023},false,60)
        m:at({0,0,-.002},ry(180),function(m)
            m:hang("reverse",w,1.5*w,{0,0,.0003},false,61)
        end)
    end)
end
function paper.pin(m,o,w)
    m:ball(o+vec(0,w*.712,.012),.012,"593533","metal")
    m:ball(o+vec(-.003,w*.712+.003,.019),.005,"fff9cc","metal")
end
--- The bottom comes away first, then the paper pivots in the fingers and settles.
function paper.flip(o,w,t)
    local a=keys(t,{{0,0},{4,.07},{14,.968},{18,1}})
    local lift=sin(a*pi)
    local r=ry(180*a)*rx(-10*lift)*rz(-5*lift)
    local at=o+vec(-.072*lift,.035*lift,.60*w*lift)
    return at,r,at+r*vec(0,-.74*w,0)
end
return paper
