local d=require("house.drawing")
local doc={}
local teal,paper,red="153f41","f5e5b8","bb2d27"
local function page(used)
 local p=d.perform({y=.96,seat=0,yaw=1,smile=-.15,rx=-.23,ry=.9,lx=.23,ly=.9},0)
 local center=p.H+vec(0,.008,0)
 local photo=d.portrait("H",p,center+vec(0,0,1.1),center,23,{.45,.61,.63},316)
 local q=d.page(656,972,paper)
 q:rectangle({10,10,645,959},nil,"ae9263",7)
 q:rectangle({18,15,638,112},teal)
 q:fit("PASSPORT",{29,23,626,108},"ffe7a1")
 q:paste(photo,30,128)
 q:fit("BORDER",{360,154,622,218},teal)
 q:fit("GUARD",{361,220,621,283},teal)
 q:line({366,303,621,303},teal,5)
 q:fit("NO. 07",{370,332,605,421},teal)
 for i=0,7 do q:line({33,541+i*47,625,541+i*47},"d7bf8e",3) end
 q:rectangle({7,474,650,487},"bea471")
 for i=0,84 do local x=33+i*7 q:rectangle({x,899,x+.7+(i*11)%5,935},teal) end
 if used then
  q:rectangle({94,591,562,814},nil,red,14)
  q:rectangle({110,606,546,798},nil,red,4)
  q:fit("EXIT",{133,623,522,785},red)
 end
 return q:grain(5)
end
function doc.maps(maps)
 maps.clearpage=page(false)
 maps.leave=page(true)
 return maps
end
function doc.desk(m)
 m:box({0,1.02,.475},{1.5,.11,.42},"795032","elm",2)
 m:box({0,1.079,.48},{.334,.008,.33},"213f43","cloth",2)
 m:box({0,1.085,.466},{.133,.006,.203},"962d31","elm")
 m:box({0,1.09,.466},{.126,.005,.195},paper,"paper")
end
function doc.rubber(f)
 local u=keys(f,{{923,1},{930,.93},{938,1.15},{946,0},{950,0},{962,1.24},{976,1.4}})
 return vec(.09*u*u,1.093+.137*u,.508-.021*u),ry(4*u)*rz(-8*u)
end
function doc.pose(p,f)
 local o,r=doc.rubber(f)
 local hand=d.touching("L",o+r*vec(-.001,.062,.006),{1,-.64,-.3},r*vec(-.67,-.25,.75),r*vec(-.71,-.18,-.7),"hold","fingers")
 return d.repose(p,{L=hand})
end
function doc.moving(m,f)
 m:at({0,1.093,.466},rx(-90),function()
  m:hang(f>=946 and "leave" or "clearpage",.125,.189,O,false,-1)
 end)
 local pos,rot=doc.rubber(f)
 m:at(pos,rot,function()
  m:box({0,.003,0},{.095,.006,.047},"201d26","grain")
  m:box({0,.014,0},{.1,.019,.051},"a45330","elm")
  m:box({0,.018,0},{.101,.005,.052},"ecaf52","metal")
  m:lathe(O,{{.022,.029},{.032,.014},{.047,.016},{.061,.026},{.082,.023},{.09,.008},{.09,0}},"7a1820","elm",14)
 end)
end
--- The key hangs below a pinch, with its teeth in front of the shirt.
function doc.keypoint(f)
 local u=ease(f,1500,1536)
 local settle=pulse(f,1537,6)
 local down=ease(f,1553,1574)
 local swing=.047*pulse(f,1518,7)
 return vec(.237-.055*u+.03*down+swing,1.307+.357*u+.012*settle-.31*down,.29+.019*u-.098*down)
end
function doc.hold(p,f)
 local a=doc.keypoint(f)
 local lift=ease(f,1500,1536)-ease(f,1553,1574)
 local along=vec(-.65+.2*lift,.32+.55*lift,.68-.48*lift)
 local palm=vec(-.68-.2*lift,-.43,-.51+.33*lift)
 local fingers=d.touching("L",a,{1,-1,-.39},along,palm,"pinch","pinch")
 return d.repose(p,{L=fingers})
end
function doc.show(m,f)
 local at=doc.keypoint(f)
 m:at(at,rz(4+16*sin((f-1524)*.24)*pulse(f,1531,19)),function()
  local points={}
  for i=0,24 do points[#points+1]={.029*sin(pi*i/12),-.026+.029*cos(pi*i/12),.003} end
  m:tube(points,.004,"f7d277","metal")
  m:at({-.023,-.091,-.008},rz(-15),function()
   m:box(O,{.044,.102,.01},red,"elm")
   m:hang("tag",.039,.044,{0,-.021,.006},false,-1)
  end)
  m:at({.003,-.068,.014},ry(-6),require("border").key)
 end)
end
return doc
