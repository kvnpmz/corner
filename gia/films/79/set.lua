local doc=require("documents")
local signal=require("signal")
local d=require("house.drawing")
local staff=require("customs")
local day={
 cool={.61,.595,.635}, warm={.64,.478,.31}, sun={-.45,.68,.63},
 haze={.89,.77,.64,.78}, far={3.4,36}, sky={.52,.715,.78},car={1.04,.97,1.03},street=0
}
local b=require("border")
local function travel(f)
 return 1.05*clip((f-1436)/55)^2
end
local function car(f)
 if d.shot(f).set=="road" then
  local z=travel(f)
  return {glass=false,omit={"shelf"},pos={0,0,z},controls={travel=z}}
 end
end
local set={maps=function() return doc.maps(b.maps()) end,sets={road=b.road,post=b.post,outside=b.outside,hail=function() end,paper=doc.desk},light=day,car=car}
local channel={"pitch","yaw","roll","blink","gazeX","gazeY","jaw","fric","round","wide","brow","smile","by","bz"}
--- Keep the performance channels while solving hands and feet in the car.
local function seated(k,f)
 local row=d.row(k,f)
 local c={bx=-11+row.bx}
 for _,name in ipairs(channel) do c[name]=row[name] end
 local pos=O
 if k=="B" or k=="Q" then
  local drop=ease(f,585,604)
  if k=="Q" then
   local enter=1-ease(f,302,335)
   local behind=ease(f,578,605)
   pos=vec(.355-.09*behind-.063*enter,-.015+.055*enter-.043*behind-.032*pulse(f,609,5)-.021*pulse(f,339,5),-.641)
   c.roll=-9*enter+7*behind
   c.bx=-6-9*behind+8*enter
  else
   pos=vec(.432+.175*(1-drop),.01+.063*(1-drop)-.03*pulse(f,606,4),-.401)
   c.roll=8*(1-drop)
   c.bx=-9
  end
 end
 c.y=.378+pos.y
 pos=vec(pos.x,0,pos.z+travel(f))
 return d.ride(f,k=="G",{},pos,identity(),c)
end
function set.pose(k,f)
 local scene=d.shot(f).set
 if scene=="road" then return seated(k,f) end
 local p=d.crew(k,f)
 if scene=="outside" then return staff.rank(p,f) end
 if scene=="paper" then return doc.pose(p,f) end
 if scene=="post" and k=="M" then return doc.hold(p,f) end
 if scene=="hail" and k=="H" then return staff.shooter(p,f) end
 return p
end
function set.details(k,m,p)
 if k=="B" or k=="Q" then staff.uniform(k,m,p) end
 if d.shot(p.frame).set=="road" and k~="Q" and k~="B" then
  local driver=k=="G"
  local anchor=vec(.522,.975,-.21)
  local turn=driver and ry(-23)*rx(15) or identity()
  local shift=driver and vec(.024,.007,0)+anchor-turn*anchor or O
  m:at(driver and {-.009,.01,.019} or O,function()
   m:belt(p,driver and 1 or -1,shift+vec(0,0,travel(p.frame)),turn)
  end)
 end
end
function set.moving(m,f)
 if d.shot(f).set=="road" then
  b.lamps(m,f)
  m:at({0,0,travel(f)},function() signal.oncar(m,f) end)
 end
 if d.shot(f).set=="paper" then doc.moving(m,f) end
 if d.shot(f).set=="post" then
  b.blind(m,f)
  if f>=1492 and f<1586 then doc.show(m,f) end
  if f>=1492 then m:at({-.575,1.95,.524},rz(2),function() signal.sock(m,f) end) end
 end
 if d.shot(f).set=="hail" then staff.flare(m,f) end
end
return set
