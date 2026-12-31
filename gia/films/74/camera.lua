local call=require("call")
local cam={}
local phone={press=1,thumb=1,flag=1,confirm=1,four=1,hangup=1,breakin=1,secondkey=1}
--- Keep the line of travel under the lens but leave the runner's footfall visible.
local function track(k,f)
 local function at(t) return spot(k..".nose",t) end
 local p=(at(math.max(f-4,0))+at(math.min(f+4,1620))+2*at(f))*.25
 return vec(p.x,0,p.z)
end
local lens={
 report={.17,1.61,-1.14,1.485,43},
 need={-.38,1.4,-1.09,1.45,46},
 waiter={.219,1.65,-1.23,1.536,38},
 plea={-.19,1.5,-1.024,1.529,41},
 operator={.079,1.57,-1.052,1.51,41},
 correct={-.209,1.618,-.929,1.568,40},
 turn={-.209,1.523,-1.177,1.501,42},
 suspicion={-.182,1.45,-1.26,1.505,43},
 proof={.339,1.57,-1.007,1.541,39}
}
function cam.shoot(f,shot)
 local id=shot.id
 if phone[id] then return call.insert(f,shot) end
 local l=lens[id]
 if l then
  local g=track("G",f)
  local u=id=="suspicion" and ease(f,1022,1088) or 0
  return g+vec(l[1],l[2],l[3]+.248*u),g+Y*(l[4]+.04*u),l[5]
 end
 local t=track("T",f)
 local g=track("G",f)
 if id=="robber" then
  local u=ease(f,0,46)
  return t+vec(.91,.97+.35*u,-2.65+.54*u),t+vec(.336,1.19+.145*u,0),46
 end
 if id=="customer" then
  return g+vec(.74,1.84,1.61),g+vec(-.43,1.22,-1.45),42
 end
 if id=="onhold" then
  return t+vec(.84,.40,-3.285),t+vec(.321,1,0),43
 end
 if id=="left" then
  local u=ease(f,633,696)
  return vec(17.13,3.19,46.48),mix(g,t,.57)+1.42*Y,55
 end
 if id=="lost" then
  return g+vec(-1.22,1.45,.429),g+1.48*Y,44
 end
 if id=="other" then
  return vec(1.55,6.37,51.15),mix(g,t,.53)+Y,54
 end
 if id=="sighting" or id=="closing" then
  local u=id=="sighting" and 1 or 0
  return g+vec(-.87,2.32+u*.12,1.704),t+vec(-.41,1.198+u*.21,-1.4),42+u*4
 end
 error("missing lens "..id)
end
return cam
