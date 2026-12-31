local d=require("house.drawing")
local call=require("call")
local runner={}
function runner.pose(p,f)
 local arms={}
 for _,s in ipairs{-1,1} do
  local hand=call.pump(p,f,"T",s)
  local up=ease(f,1340+s*2,1364+s*2)
  local lift=d.spec(p.S+p.C*vec(.342*s,.212+.009*cos(.11*f),.128),p.C*vec(.49*s,-1,-.22),p.C*vec(.12*s,.98,0),p.C*Z,"flat")
  arms[s==1 and "L" or "R"]=d.blend(hand,{up,lift})
 end
 return d.repose(p,arms)
end
local function balaclava(m)
 m:ball({0,-.09,-.01},{.115,.087,.133},"222431","rib",18,.58)
 m:ball({0,-.079,.084},{.093,.065,.048},"212333","rib",18,.72)
 m:ball({0,-.012,-.049},{.124,.13,.095},"232432","rib",16)
 for _,s in ipairs{-1,1} do
  m:ball({.092*s,-.016,0},{.031,.092,.097},"232432","rib",12,.35)
 end
 m:lathe({0,0,-.021},{{.05,.138,.145},{.104,.137,.149},{.153,.105,.126},{.18,.052,.078},{.19,0}},"d92511","cloth",18,.48)
 m:lathe({0,0,-.013},{{.039,.128,.14},{.046,.142,.15},{.087,.142,.152},{.092,.132,.144}},"ff381a","rib",20,.5)
 m:box({0,.067,.138},{.038,.028,.004},"ffcf7f","cloth")
end
function runner.details(m,p)
 m:at(p.H,p.R.head,function() m:part("cap",balaclava) end)
 local swing=sin(p.frame*.359)*.06*(1-ease(p.frame,1331,1358))
 m:at(p.S,p.C,function()
  local at=vec(-.037,-.253+swing*.46,-.212)
  for _,s in ipairs{-1,1} do
   m:tube({at+vec(s*.09,.108,0),{s*.135,.019,-.091},{s*.147,.049,.035},{s*.152,-.08,.135},{s*.15,-.28,.131},{s*.183,-.37,.011},at+vec(s*.06,-.132,0)},.022,"a7672e","elm")
  end
  m:at(at,rz(swing*63),function()
   m:lathe(O,{{-.224,0},{-.21,.16,.114},{-.142,.212,.163},{.03,.19,.16},{.108,.146,.127},{.189,.055,.055},{.25,.128,.099},{.251,0}},"f7bb55","cloth",14,.48)
   m:tube({{0,.165,0},{0,.195,0}},.088,"773522","elm",12)
   m:at({0,-.052,-.16},ry(180),function() m:hang("loot",.175,.158,{0,0,.004}) end)
  end)
 end)
end
return runner
