local checks={
 cast=ordered{"M","shirt","G","shirt","Q",{adapter="formal",seed=7901,tie=false},"B",{adapter="formal",seed=7902,tie=false},"H",{module="officer"}},
 hidden={ink="Tight overhead of the guard stamping his passport. Only his hand is in shot.",curtain="The blind rolls over Marv after his last word."}
}
function checks.floor(k,f,info)
 if f>=1492 or k=="H" and f<1400 or k=="B" and f<463 then return 0 end
 return info.car
end
checks.lands={{"foley","moment.bang"},{"foley","moment.flag"},{"foley","moment.thump"},{"foley","moment.click"},{"foley","moment.down"}}
checks.audible={{"music","line.privacy.start","line.signal.end"},{"music","shot.loaded.start+5","shot.loaded.end-1"}}
checks.silence={{"dialogue","line.eyes.end+1","line.cab.start"},{"music","shot.flare.start","shot.loaded.start"},{"dialogue","line.key.end+1"}}
checks.match={2,50,101,159,312,450,610,709,798,803,804,852,946,984,1156,1262,1478,1542,1596}
--- Given a final guard, when he hails the coupe, then only open sky lies in the flare's path.
function checks.test_hail(play)
 local staff=require("customs")
 local f=when("moment.bang")
 local sh=play.shot(f)
 assert(sh.set=="hail" and #sh.visible==1 and sh.visible[1]=="H")
 local maxgap=0
 for j=when("shot.flare.start"),when("shot.flare.end")-1 do
  local o,r,hand=staff.gun(j)
  local pose=play.pose("H",j)
  maxgap=math.max(maxgap,length(pose.P["wrist.L"]-hand))
  if j>=f and j<=f+4 then
   local tip=o+r*vec(.11,.119,0)
   assert((r*X).y>.91 and tip.y>2.01 and tip.x>pose.H.x+.31,"Keep the flare clear of the guard")
  end
 end
 assert(maxgap<.002,"Wrist drift "..maxgap)
 assert(play.shot(when("moment.flag")).id=="meter" and when("moment.flag")<when("line.cab.start"))
 return string.format("PASS one guard, isolated sky, wrist drift %.2f mm. Taxi light rises before Marv answers.",1000*maxgap)
end
--- Given the last passport, when its owner clears himself, then he replaces Marv in the car.
function checks.test_swap(play)
 local doc=require("documents")
 local p=doc.rubber(when("moment.thump"))
 assert(abs(p.y-1.093)<.0001 and play.shot(when("moment.thump")).id=="ink")
 local ridden=table.concat(play.shot(when("line.liberty.start")).visible)
 assert(ridden=="HGQB" and when("line.capacity.end")<300)
 local rhyme=play.events[#play.events]
 assert(rhyme.id=="key" and rhyme.speaker=="M" and when("moment.down")>rhyme["end"])
 local d=require("house.drawing")
 local worst=0
 for f=1492,1557 do
  local hand=d.grip(play.pose("M",f),"L",{1,2})
  worst=math.max(worst,length(hand-doc.keypoint(f)))
 end
 assert(worst<.013,"Pinch distance "..worst)
 return string.format("PASS passport on the desk, four in the car, last words in the booth. Key ring within %.1f mm.",1000*worst)
end
--- Given the medal and the ring, when each hand rises and drops, then the wrist follows the forearm.
function checks.test_cuffs(play)
 local function bend(who,side,first,last)
  local angle,at=0,first
  for f=first,last do
   local p=play.pose(who,f).P
   local wrist=p["wrist."..side]
   local arm=norm(wrist-p["lowerarm01."..side])
   local hand=norm(p["finger3-1."..side]-wrist)
   local a=deg(acos(clip(dot(arm,hand),-1,1)))
   if a>angle then angle,at=a,f end
  end
  local result=string.format("%s wrist %.1f degrees at %d",who,angle,at)
  assert(angle<55,result)
  return result
 end
 return "PASS "..bend("B","R",415,458)..", "..bend("M","L",1492,1579)
end
return checks
