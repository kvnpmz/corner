local road=require("road")
local hold=require("hold")
local scene={
 version=1,title="Please Listen Carefully",["end"]=1621,
 actors=ordered{"M",{sit={.37,-.239,0},idle="still"},"G",{stand={14.02,109.35,180},idle="tense"},"T",{stand={13.52,106.8,180},idle="tense"}},
 gaits={chase={speed=2.61,step=.771,lift=.18,bob=.026,sway=.012,swing=.27,lean=12,crouch=.048}},
 cameras={
  track="lua", 
  driver={.54,1.135,.525,.37,1.047,-.144,57},
  answer={.545,1.145,.482,.375,1.095,-.159,48},
  far={.13,1.17,3.79,.417,1.05,-.203,34},
  overhead={1.12,5.69,1.15,1.12,0,1.5,52},
  stop={1.65,1.38,-1.67,1.63,1.00,1.38,52},
  equal={1.04,1.64,1.42,1.37,1.565,2.45,45},
  payoff={.266,1.07,.481,.412,1.027,-.157,55}
 },
 moments={first=321,again=414,hard=482,pop=hold.pop,flag=hold.open,two=791,key=1310,latch=1317,full=1333,endcall=1610},
 shots={},actions={
  {"escape","T","walk",1344,{to={1.65,1.31},via=road.turns(13.52,50.08,1.65),gait="chase",over=1344,face=187}},
  {"pursue","G","walk",1371,{to={1.39,2.55},via=road.turns(14.02,50.37,1.39),gait="chase",over=1371,face=200}},
  {"breath","G","lean",1374,{values={bx=14},rise=13,fall=28}},
  {"objection","G","expression",1430,{values={brow=.46},rise=12,hold=9,fall=18}},
  {"wait","G","blink",1584,{width=4}}
 },
 subtitles={third={"For the guy in the red hat","running toward my car,","press 3."},door={"You ran 6 blocks.","I opened a door."},more={"Same damn salary.","I goon more."}}
}
local function take(id,at,cast,cam,place,caption)
 local who={}
 for key in cast:gmatch(".") do who[#who+1]=key end
 scene.shots[#scene.shots+1]={id=id,at=at,visible=who,camera=cam or "track",set=place or "strip",subtitles=caption or 1020}
end
take("robber",0,"TG")
take("report",47,"G")
take("breakin",109,"G",nil,"strip",1040)
take("customer",158,"TG")
take("need",214,"G")
take("press",286,"G")
take("waiter",347,"G")
take("confirm",392,"G")
take("plea",421,"G")
take("thumb",464,"G")
take("flag",hold.start,"G")
take("onhold",hold.back,"TG")
take("operator",545,"G")
take("correct",597,"G")
take("left",633,"TG",nil,"cross")
take("lost",697,"G",nil,"cross")
take("secondkey",774,"G",nil,"cross")
take("other",794,"TG",nil,"cross",267)
take("turn",821,"G",nil,"cross")
take("sighting",888,"TM",nil,"alley")
take("thecar",919,"M","far","alley")
take("lipread",942,"M","driver","alley")
take("suspicion",982,"G",nil,"alley")
take("no",1095,"M","answer","alley")
take("proof",1134,"G",nil,"alley")
take("closing",1197,"TM",nil,"alley")
take("driver",1245,"M","driver","alley")
take("four",1290,"G",nil,"alley")
take("barrier",1315,"T","overhead","alley")
take("yield",1346,"TG","stop","alley")
take("wages",1382,"G","equal","alley")
take("receipt",1462,"M","driver","alley")
take("last",1532,"M","payoff","alley")
take("hangup",1595,"G",nil,"alley")
scene.camera=require("camera").shoot
local function glance(f)
 local v=keys(f,{{0,0},{106,0},{119,1},{154,.94},{184,0},{208,0},{223,.84},{237,.84},{251,0},{278,0},{296,1},{337,1},{350,0},{377,0},{394,1},{442,1},{451,.22},{464,1},{492,1},{515,0},{531,0},{542,.6},{558,0},{596,0},{606,.71},{622,0},{759,0},{775,1},{795,0},{955,0},{978,.62},{989,0},{1280,0},{1295,1},{1319,0},{1578,0},{1597,1}})
 return v
end
function scene.base(k,f)
 if k=="G" then
  local u=glance(f)
  local b=glance(f+4)
  local change=pulse(f,659,22)-pulse(f,804,15)
  local stop=ease(f,1370,1397)
  local gate=ease(f,1100,1310)
  return {pitch=13*u+8*stop+2*gate,yaw=6*u+6*(1-gate)+15*change,roll=1.9*pulse(f,603,15)-3*pulse(f,1048,26),
    gazeX=6*b+5*pulse(f,651,13)-11*pulse(f,798,15)+2*gate,gazeY=-17*b-3*stop,brow=-.11+.41*pulse(f,438,11)+.39*pulse(f,614,11)+.27*pulse(f,1075,23)}
 elseif k=="T" then return {yaw=-21*pulse(f,183,15)+12*pulse(f,642,9)-17*pulse(f,774,11)+12*ease(f,1337,1361),pitch=11*pulse(f,1330,12)+9*ease(f,1341,1361),bx=-14*pulse(f,1336,6),bz=-5*pulse(f,649,12)+6*pulse(f,780,14)} end
end
return scene
