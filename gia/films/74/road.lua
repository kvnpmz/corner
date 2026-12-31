local d=require("house.drawing")
local road={}
function road.turns(x,z,lane)
 return {{x,z+1.7},{x,z},{x-1.7,z},{lane+1.7,z},{lane,z},{lane,z-1.7}}
end
function road.controls(f)
 return {door_left=76*ease(f,1317,1333)-3*ease(f,1333,1340)}
end
function road.car(f)
 if f>=888 then return {pos=O,rot=ry(0),controls=road.controls(f),omit={"glass_L"}} end
end
function road.marv(f)
 local r=d.row("M",f)
 local stop=ease(f,1301,1344)
 local catch=ease(f,937,966)
 local search=pulse(f,1300,10)
 local g={by=3+4*stop,bx=1+1.5*sin(f*.079)+3*search,yaw=4+4*catch+10*stop,pitch=-2-5*stop+6*search,roll=1.7*ease(f,1451,1468),gazeX=3+4*stop,gazeY=4+3*stop-14*search,
 blink=math.max(pulse(f,980,3),pulse(f,1288,3),pulse(f,1450,4),pulse(f,1529,3)),brow=.08+.16*pulse(f,1111,8),smile=.075*stop}
 for _,n in ipairs{"jaw","fric","round","wide"} do g[n]=r[n] end
 return d.ride(f,true,road.controls(f),O,ry(0),g)
end
return road
