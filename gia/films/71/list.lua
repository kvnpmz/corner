local d=require("house.drawing")
local list={rows={"IDENTIFY","DEADLINE","PRIVACY","LEVERAGE","COUNTER"},ticks={"desk","over","maid","keys","worth"}}
local ink="153438"
local red="c02b26"
local width,height=.174,.291
local function y(i) return 368+170*(i-1) end
function list.paper()
    local p=d.page(696,1164,"f6e7bd")
    p:rectangle({16,18,679,1146},nil,ink,4)
    p:rectangle({31,32,664,214},ink)
    p:text("G. I. A.",348,88,"efd593",46,nil,"mm")
    p:fit("NEGOTIATION",{54,130,642,200},"ffefc7")
    p:fit("FIELD CHECKLIST",{152,227,544,263},ink)
    p:line({42,247,128,247},ink,3)
    p:line({568,247,654,247},ink,3)
    for i,label in ipairs(list.rows) do
        local at=y(i)
        p:rectangle({64,at-47,158,at+47},"ffefcc",ink,7)
        p:text(label,196,at-5,ink,68,nil,"lm")
        p:line({41,at+84,652,at+84},"a18667",3)
    end
    return p:grain(71,.05)
end
function list.check(i)
    return when("line."..list.ticks[i]..".end")-3
end
function list.row(i) return height*.5-y(i)/4000 end
function list.push(f)
    return ease(f,when("line.list.start+8"),when("line.list.end-10"))
end
local function point(i,pos)
    return vec(-width*.5+111/4000,list.row(i),.001)+pos
end
--- The pen heel leads the long upstroke. A tiny wobble varies with the row.
function list.write(m,f,i)
    local u=f-list.check(i)
    local a=point(i,vec(-.012,.003,0))
    local b=point(i,vec(-.001,-.009,0))
    local c=point(i,vec(.018,.019+.0016*sin(i*5),0))
    local p=mix(a,b,ease(u,0,4))
    local q=mix(b,c,ease(u,4,10))
    if u>0 then m:tube({a,p},{.0014,.0026},red,"grain",6) end
    if u>4 then m:tube({b,q},{.0026,.0014},red,"grain",6) end
    if u < -14 or u>21 then return end
    local tip=u<4 and p or q
    tip=tip+vec(-.061,.04,.04)*(1-ease(u,-14,0))+vec(-.089,.061,.063)*ease(u,10,21)
    local slope=norm(vec(-.91,-.54+.06*sin(u*.16),.97))
    local function segment(x,z,w,v,color)
        m:tube({tip+x*slope,tip+z*slope},{w,v},color,"grain",9)
    end
    segment(0,.008,.0009,.003,"96172b")
    segment(.008,.019,.003,.0068,"f9c572")
    segment(.019,.061,.0068,.007,"af1c22")
    segment(.061,.065,.0072,.0072,"ffc571")
    segment(.065,.153,.007,.0065,"611c29")
end
function list.draw(m,f)
    local push=list.push(f)
    m:at({.012+.39*(1-push),.765,.55},ry(180+3+8*(1-push))*rx(-90),function(m)
        m:box({0,0,-.009},{width+.016,height+.026,.012},"452725","elm")
        m:box({0,0,-.00185},{width,height,.0034},"d6b88b")
        m:hang("memo",width,height,{0,0,0})
        m:box({0,.149,.001},{.075,.015,.006},"a47131")
        m:tube({{-.042,.147,.004},{.042,.147,.004}},.004,"f1b367")
        for i=1,#list.rows do list.write(m,f,i) end
    end)
end
return list
