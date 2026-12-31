local checks={cast=ordered{"M",{module="pencil"},"G","shirt","T",{adapter="formal",seed=7418,crown=false,tie=false,ring=false}}}
checks.hidden={thecar="Wide exterior introducing the pink coupe and driver through the windscreen.",robber="Two runners with the masked robber leading.",breakin="The name on Gus's phone fills the frame.",customer="Following the cash bag from behind Gus.",press="The dial pad and fingertip are in close view.",confirm="Second press, over the keypad.",thumb="Only the hand hitting 1 is in frame.",onhold="Low tracking shot on both sets of feet.",left="Looking down on two runners making a turn.",secondkey="Phone and the 2 key.",other="Both men turn into the alley at a distance.",sighting="Looking past the robber and down the length of the alley to the car.",closing="Follow the robber as he nears the car.",four="A close view of the driver's door key.",barrier="Straight down on the red cap and open door.",yield="A masked face behind the door frame, with Gus arriving behind him.",hangup="The disconnect button is the final subject."}
checks.hidden.flag="Gus holds the screen in close view. Only the on-hold drawing fires."
function checks.floor(k,f,info)
    if k=="M" then return info.car end
    return 0
end
local call=require("call")
local d=require("house.drawing")
local road=require("road")
local hold=require("hold")
checks.match={0,42,148,321,482,hold.start,hold.pop,hold.pop+1,hold.open,hold.back-1,687,791,949,1114,1310,1325,1334,1367,1570,1613}
checks.silence={{"music",0,"moment.hard"},{"music","line.qualified.start"},{"dialogue","moment.key","line.split.start"},{"dialogue","line.more.end+1"}}
checks.audible={{"music","moment.hard+10","moment.hard+34"},{"foley","moment.pop","moment.pop+1"},{"foley","moment.key","moment.key+3"},{"foley","moment.latch","moment.full+7"}}
--- Given the hard press, when the phone answers, then a single flash precedes the flag and the chase resumes.
function checks.test_hold(play)
 local shots,read=0,0
 for f=when("moment.hard"),when("line.human.start") do
  local map=hold.display(f)
  assert((map~=nil)==(play.shot(f).id=="flag"))
  if map=="burst" then
   assert(f==when("moment.pop") and hold.display(f-1)=="ready" and hold.display(f+1)=="kick")
   shots=shots+1
  end
  if map=="flag" or map=="wave" then read=read+1 end
 end
 assert(shots==1 and read>=22 and hold.display(when("moment.flag"))=="flag")
 return string.format("PASS one handset flash at %d, PLEASE HOLD open for %d frames",hold.pop,read)
end
function checks.crossings(f,people)
 local pairs={}
 if people.T and people.G then
  pairs[#pairs+1]={"Bank robber",people.T.mesh,"Gus",people.G.mesh}
 end
 if people.G and (f==321 or f==414 or f==482 or f==791 or f==982 or f==1310 or f==1610) then
  local p=people.G.pose
  local at,r=call.mobile(p.S,p.C,f)
  local phone=d.shape(function(m) m:at(at,r,function() call.phone(m,f) end) end)
  local hands=d.hand_shapes("G")
  pairs[#pairs+1]={"Index",hands.R,"Phone",phone,.006}
  pairs[#pairs+1]={"Carrying hand",hands.L,"Case",phone,.005}
 end
 return pairs
end
--- Given a prompt, when the tone sounds, then Gus has put his fingertip on the corresponding digit.
function checks.test_tones(play)
 local worst=0
 for _,tap in ipairs(call.keys) do
  local f,n=tap[1],tap[2]
  local p=play.pose("G",f)
  local o,r=call.mobile(p.S,p.C,f)
  local miss=length(r.T*(d.grip(p,"R",{2})-o)-call.target(n))
  worst=math.max(worst,miss)
  assert(miss<.01,"Check finger at "..f.." by "..miss)
 end
 return string.format("PASS 7 taps, worst index distance %.2f mm",1000*worst)
end
--- Given two turns, when the robber reaches the one person gap, then the door opens first and he raises both hands behind it.
function checks.test_cutoff(play)
 local left=play.row("T",641)
 local right=play.row("T",795)
 assert(left.x>13 and right.x<2 and left.z>50 and right.z<50,"Both turns before the car")
 local closest=100
 for f=1315,1373 do
  local p=play.pose("T",f)
  local a=road.controls(f).door_left
  if f<=1317 then assert(a==0) end
  if f>=1333 then assert(a>70 and a<=76) end
  for _,side in ipairs{"L","R"} do
   local h=d.grip(p,side)
   closest=math.min(closest,h.z-.863)
   assert(h.z>.902,"Hand too close to the door at "..f)
   if f>=1366 then assert(h.y>p.H.y,"Hand still down at "..f) end
  end
 end
 assert(when("moment.key")<when("moment.latch") and when("moment.full")<when("cue.escape.peak"))
 return string.format("PASS both turns, door across before the stop, hands %.1f cm or more behind the door envelope",100*closest)
end
--- Given a purported recording, when the speaker denies being live, then his mouth opens in frame and he has the final word.
function checks.test_voice(play)
 local jaw=0
 for f=1108,1119 do
  assert(play.shot(f).id=="no")
  jaw=math.max(jaw,play.pose("M",f).talk)
 end
 assert(jaw>.04,"Make the denial visible")
 local a,b=play.events[#play.events-1],play.events[#play.events]
 assert(a.speaker=="M" and b.speaker=="M" and a.text:find("door%.$") and b.text:find("more%.$") and b["end"]<1610)
 return string.format("PASS denial opens to %.3f and door rhymes with more before disconnect",jaw)
end
return checks
