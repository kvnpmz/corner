local d=require("house.drawing")
local o=require("objects")
local g=require("guests")
local x=require("business")
local b=require("ballroom")
local set={sets={stage=b.stage,room=b.room,split=function() end,street=b.window,memory=function() end,ceiling=b.ceiling},maps=o.maps,paint="footlights.glsl",light={cool={.52,.47,.55},warm={.59,.46,.32},sun={-.56,.7,.52},sky={.054,.104,.223},haze={.04,.07,.22,.28},far={5,17},car={1.04,.88,.99},street=0},dress=g.dress,
 car={room={pos={.23,-.1,-9.8},rot=ry(-18)},street={pos={.23,-.1,-9.8},rot=ry(-18)}}}
function set.values(f)
    return {house=d.shot(f).set=="stage" and 1 or 0,spark=(f==1229 and .19 or 0)}
end
function set.moving(m,f)
    local cut=d.shot(f)
    if cut.id=="rush" or cut.id=="alone" then require("tables").rows(m,f) end
    if cut.set=="memory" or cut.set=="split" then require("memory").draw(m,f) end
    if cut.set=="stage" and cut.id~="stake" then b.board(m,f) end
    if cut.id=="armour" or cut.id=="kick" then x.drop(m,f) end
    if cut.id=="stake" then x.keydrop(m,f) end
    if f>=1229 and f<1301 and cut.set=="stage" then m:at({-.356,1.127,.296},rx(-84),function() o.keys(m,-16) end) end
    if cut.id=="terms" then
        m:at({-.365,.725,1.484},rz(13+2*sin(f*.13)),function() o.paddle(m,4) end)
    end
    if cut.id=="holes" then
        for i=1,9 do
            local t=((f-1256)+i*3)%26
            m:ball({.346-.004*t+.016*cos(t*.68),3.58-t*.009,.025*sin(i*1.44)},{.014+t*.0011,.025,.015+t*.0009},i%2==1 and "a78d81" or "d8c3a5","plaster",7,.72,60)
        end
    end
    if cut.id=="duck" or cut.id=="alone" then
        local u=ease(f,1519,1531)
        local wide=cut.id=="alone"
        local at=wide and {.375,1.196,-.793} or {.165,.391+.218*u,1.342}
        m:at(at,rx(wide and 69 or 87)*ry(-26*u),function()
            m:tube({{0,-.58,0},{0,.159,0}},.014,"d99943","elm",9,.6,60)
            for i=1,10 do
                local function rim(j) return {.397*u*cos(j*pi/5),-.23*(1-u),.397*u*sin(j*pi/5)} end
                m:quad({rim(i),rim(i+1),{.017,.123,0},{-.017,.123,0}},i%2==1 and "11787f" or "243550","cloth",nil,nil,60)
                m:tube({{0,.123,0},rim(i)},.006,"d4a356","metal",6,.7,60)
            end
        end)
    end
end
function set.pose(k,f)
    local p=d.crew(k,f)
    if k=="B" or k=="P" or k=="H" or k=="W" then return g.pose(k,p,f) end
    return ({M=x.marv,G=x.gus,A=x.auctioneer})[k](p,f)
end
function set.details(k,m,p)
    local f=p.frame
    if k=="M" then x.show(m,p,f)
    elseif k=="G" then x.inventory(m,p,f)
    elseif k=="A" then x.gavel(m,p,f)
    else g.details(k,m,p) end
end
return set
