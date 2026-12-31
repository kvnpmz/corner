local d=require("house.drawing")
local hold=require("hold")
local call={keys={{321,1},{414,1},{482,1},{791,2},{982,3},{1310,4},{1610,0}}}
local cream,night,sun="fff4d4","0f2232","ffb94a"
local function screen(active)
 local p=d.page(600,1200,night)
 p:rectangle({0,0,600,249},"205154")
 p:fit("MARV",{44,21,556,148},cream,true)
 p:fit(active==10 and "CALL ENDED" or "SPEAKER",{107,169,493,223},active==10 and "f9af88" or "98e2bc")
 for i=1,12 do
  local x,y=114+186*((i-1)%3),363+173*((i-1)//3)
  local hot=active==i and i<10
  p:ellipse({x-75,y-75,x+75,y+75},hot and sun or "304457")
  p:text(({"1","2","3","4","5","6","7","8","9","*","0","#"})[i],x,y-1,hot and night or cream,91,nil,"mm")
 end
 p:rounded_rectangle({99,998,501,1154},74,active==10 and "334451" or "c9342c")
 p:fit("END",{171,1027,429,1123},cream)
 return p:grain(4)
end
function call.maps(t)
 for _,n in ipairs{0,1,2,3,4,10} do t["pad"..n]=screen(n) end
 hold.maps(t)
end
local function mark(f)
 local best=call.keys[1]
 for _,k in ipairs(call.keys) do if abs(f-k[1])<abs(f-best[1]) then best=k end end
 return best[2],f-best[1]
end
function call.target(n)
 if n==0 then return vec(0,-.062,.007) end
 return vec(((n-1)%3-1)*.0242,.0308-((n-1)//3)*.0225,.007)
end
function call.mobile(S,C,f)
 local show=keys(f,{{0,.66},{87,.72},{122,1},{200,.65},{272,.74},{294,1},{495,1},{522,.57},{575,.75},{635,.31},{749,.74},{772,1},{815,.48},{948,.54},{975,1},{998,.56},{1140,.22},{1275,.44},{1296,1},{1322,.46},{1380,.08},{1575,.08},{1599,1}})
 local n,t=mark(f)
 local o=S+C*mix(vec(.19,-.26,.255),vec(.068,.012,.398),show)
 local r=C*ry(174+5*show)*rx(-28-9*show)*rz(-6+5*show)
 return o-r*Z*(n==1 and f>460 and .014 or .004)*pulse(t,1,2.6),r
end
function call.insert(f,shot)
 local base,C=spot("G.front",f)
 local o,R=call.mobile(base-C*vec(0,-.2,.17),C,f)
 if shot.id=="flag" then
  local push=ease(f,hold.start,hold.open)
  return o+R*vec(.004,.003,.212-.010*push),o,45
 end
 local near=shot.id=="thumb" or shot.id=="four"
 local lens=near and .202 or .285
 local above=shot.id=="hangup" and -.032 or -.019
 return o+R*vec(.028,.017,lens),o+R*vec(0,above,0),45
end
function call.phone(m,f)
 local n,t=mark(f)
 local active=f>=1610 and 10 or t>=0 and t<=6 and n or 0
 m:box(O,{.087,.172,.013},"183445","grain")
 m:box({0,0,.002},{.084,.168,.01},"131526","metal")
 m:hang(hold.display(f) or "pad"..active,.078,.156,{0,0,.0074},false,-1)
 m:box({.043,.036,0},{.002,.026,.006},"e49d59","metal")
 m:box({0,0,-.0068},{.08,.165,.002},"245462","grain")
 for _,y in ipairs{.037,.062} do
  m:ball({-.024,y,-.009},{.011,.011,.003},"091b29","metal",12)
  m:ball({-.024,y,-.0115},{.007,.007,.002},"485570","metal",10)
 end
 m:box({0,-.021,-.008},{.052,.009,.001},"cd965c","metal")
end
function call.arms(p,f)
 local o,R=call.mobile(p.S,p.C,f)
 local grip=d.spec(o+R*vec(-.074,-.084,-.04),p.C*vec(.86,-1,.69),R*vec(.56,.83,-.058),R*Z,"slab")
 local n,t=mark(f)
 local reach=ease(t,-19,-7)-ease(t,7,18)
 local hit=ease(t,-6,0)-ease(t,1,6)
 local point=o+R*(call.target(n)+(1-hit)*vec(.015,.003,.037))
 local tap=d.touching("R",point,p.C*vec(-.62,-1,.1),R*vec(-.43,.28,-.85),R*vec(-.12,-1,-.25),"point","index")
 local arm=call.pump(p,f,"G",-1)
 return d.repose(p,{L=grip,R=d.blend(arm,{reach,tap})})
end
--- The off hand counters the leading foot and coasts to a stop after the last step.
function call.pump(p,f,k,s)
 local r=d.row(k,f)
 local go=1-ease(f,k=="T" and 1337 or 1362,k=="T" and 1358 or 1386)
 local a=r.walk*s
 if k=="G" then
  --- Swing the elbow behind the ribs and align the free fist with the forearm.
  local wrist=p.S+p.C*mix(vec(-.235,-.55,.109),vec(-.178+.082*a,-.146+.123*a,.216+.157*a),go)
  local arm=d.spec(wrist,p.C*vec(-.43,-.67,-1),p.C*Z,p.C*vec(.75,-.52,.24),"fist")
  d.repose(p,{R=arm})
  local forearm=p.P["wrist.R"]-p.P["lowerarm01.R"]
  arm.fwd=forearm/length(forearm)
  arm.thumb=vec(18,63,46)
  arm.oppose=46
  return arm
 end
 local wrist=p.S+p.C*vec(s*(.235-.061*a*go),mix(-.55,-.178+.153*a,go),mix(.109,.195+.189*a,go))
 return d.spec(wrist,p.C*vec(s*.58,-1,-.56),p.C*vec(-s*.39,.71*go-.9*(1-go),.8),p.C*vec(-s,0,.15),"fist")
end
return call
