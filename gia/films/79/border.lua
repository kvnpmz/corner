local d=require("house.drawing")
local b={}
local dark,mid,lip="173340","28535b","577876"
local butter,red,gold,iron="ffedc0","b83533","ebb655","332e38"
local function facade(m,i,h)
 local paint=({"bd7750","ad6247","eab576","dc9a62","8c6558"})[1+i%5]
 m:box({0,h/2,0},{3.95,h,3},paint,"plaster",1.8)
 for _,s in ipairs{-1,1} do
  m:box({s*1.91,h*.5,1.509},{.132,h,.149},"e5b782","plaster",1.6)
  m:at({0,h+.69,s*.76},rx(s*38),function()
   m:box(O,{4.23,.18,2.19},"833f37","elm",2)
   for j=0,7 do m:box({0,.097,-.98+.28*j},{4.2,.038,.055},"a4563d","elm") end
  end)
 end
 m:box({0,h,1.51},{4.18,.16,.43},"faaf73","plaster")
 m:box({1.1,h+1.02,.1},{.42,1.91,.42},"884538","plaster")
 m:box({1.1,h+1.982,.1},{.59,.1,.57},"553132","plaster")
 for j=0,math.floor(h/1.86)-1 do
  local y=j*1.86+1.1
  for k=-1,1 do
   local x=k*1.182
   m:box({x,y,1.512},{.776,1.247,.114},"5a3830","elm")
   m:box({x,y,1.576},{.698,1.174,.02},(k*i+j)%5==3 and "ffc061" or "324152","grain")
   m:box({x,y,1.594},{.033,1.182,.031},"d59a68","elm")
   m:box({x,y+.211,1.594},{.7,.045,.033},"e6b479","elm")
   m:box({x,y-.626,1.606},{.93,.102,.28},"e2af75","plaster")
   for _,s in ipairs{-1,1} do
    m:box({x+.485*s,y,1.557},{.17,1.17,.07},i%3==1 and dark or "734739","elm",2)
   end
  end
 end
end
local function post(m,h)
 m:tube({O,{0,h,0}},.064,iron,"metal",10)
 m:tube({O,{0,.42,0}},.119,dark,"metal",10)
 m:ball({0,h,0},.11,iron,"metal")
 m:box({0,h+.24,0},{.257,.39,.257},"ffb85c","grain",1,-1)
 for _,i in ipairs{-1,1} do
  for _,j in ipairs{-1,1} do m:box({i*.13,h+.24,j*.13},{.026,.41,.026},iron,"metal") end
 end
 m:lathe({0,h+.44,0},{{0,.253},{.19,.035},{.3,0}},iron,"metal",6)
end
local function town(m)
 m:box({0,-.062,0},{48,.12,80},"6b6161","plaster",.6)
 for i=-3,3 do
  m:at({i*4.0,0,-12-.6*(i%3)},function() facade(m,i,5.85+1.86*(i%3)) end)
 end
 for _,s in ipairs{-1,1} do
  for i=-2,1 do
   m:at({s*8.3,0,i*4.0},ry(-s*90),function() facade(m,i+s,5.84+1.86*((i+2*s)%2)) end)
  end
  m:box({2.8*s,.042,0},{1.92,.084,17},"ab876b","plaster",.8)
  for j=-10,10 do
   m:box({1.779*s,.067,.822*j},{.178,.135,.812},j%2==0 and dark or "e6bd8c","plaster")
  end
  m:box({s*1.49,.002,0},{.094,.009,17},"e4bd75","plaster",.9)
  for j=-1,1 do m:at({s*2.11,.06,-2.96+j*4.7},function() post(m,3.03) end) end
 end
 for j=0,2 do
  local pts={}
  for i=-10,10 do pts[#pts+1]={i*.696,3.9+.014*i*i+.19*j,-6-j*.19} end
  m:tube(pts,.009,"37313b","metal",4)
 end
end
local function striped(m,height)
 m:box({0,height/2,0},{.191,height,.21},butter,"plaster")
 for j=0,math.floor(height/.432)-1 do
  m:at({0,j*.432+.228,.107},rz(29),function()
   m:box(O,{.216,.17,.014},red,"grain")
  end)
 end
end
--- The road curves out of a worn customs arch. The foreground opening is always free.
function b.road(m)
 town(m)
 for _,s in ipairs{-1,1} do
  m:at({1.97*s,.09,-3.74},function()
   m:box({0,1.62,0},{.37,3.24,.32},dark,"metal")
   m:at({0,0,.164},function() striped(m,2.71) end)
   m:box({0,.26,.12},{.486,.52,.54},mid,"metal")
   m:box({0,2.82,.16},{.318,.59,.16},iron,"metal")

  end)
 end
 m:box({0,3.352,-3.74},{4.55,.78,.36},mid,"metal")
 m:box({0,3.78,-3.75},{4.86,.163,.8},dark,"metal")
 m:hang("customs",4.345,.674,{0,3.352,-3.55},false,-1)
 m:box({0,2.845,-3.72},{2.2,.295,.23},red,"metal")
 m:hang("exit",2.164,.254,{0,2.843,-3.59},false,-1)
 for j=0,8 do
  m:at({-1.65+.412*j,1.044,-5.68},function() m:box(O,{.415,.135,.128},j%2==0 and red or butter,"metal") end)
 end
end
function b.lamps(m,f)
 local go=f>=1436
 for _,s in ipairs{-1,1} do
  for k=0,1 do
   local lit=(k==1)==go
   m:ball({s*1.97,3.023-k*.229,-3.49},{.105,.105,.05},k==0 and (lit and "ff5442" or "6e3332") or (lit and "57f9a3" or "31645c"),"grain",14,.63,lit and -1 or 0)
  end
 end
end
function b.outside(m)
 town(m)
 m:at({-1.55,0,-2.44},function() striped(m,3) end)
 m:box({0,2.59,-2.39},{3.66,.67,.21},mid,"metal")

 m:box({0,1.059,-2.47},{3.41,2.31,.18},"815446","elm")
 m:box({0,1.817,-2.319},{2.17,.061,.042},"6b382e","elm")
 for _,s in ipairs{-1,1} do
  m:box({s*.69,1.49,-2.22},{.34,2.176,.09},red,"cloth",2)
  m:box({s*.69,1.49,-2.165},{.06,2.18,.036},butter,"cloth")
  m:box({s*.69,1.49,-2.14},{.036,2.18,.021},gold,"cloth")
 end
end
--- A single booth with a key in the stile, a roller blind and an open service hatch.
function b.post(m)
 town(m)
 m:box({0,1.22,-.719},{1.66,2.47,.135},"613a32","elm",1.8)
 for i=-5,5 do m:box({.145*i,1.22,-.634},{.141,2.47,.095},i%2==1 and "874d36" or "985a41","elm",2) end
 for _,s in ipairs{-1,1} do
  m:box({s*.695,1.23,-.108},{.115,2.46,1.241},mid,"elm")
  m:box({s*.621,1.23,.378},{.189,2.44,.14},mid,"elm")
  m:box({s*.533,1.58,.453},{.037,1.21,.059},lip,"elm")
  m:at({s*.79,0,.385},function() striped(m,2.37) end)
 end
 m:box({0,.532,.355},{1.56,1.064,.141},mid,"elm")
 for j=0,4 do m:box({0,.128+j*.191,.429},{1.41,.009,.013},lip,"elm") end
 m:box({0,1.037,.434},{1.61,.095,.348},dark,"elm")
 m:box({0,1.079,.432},{1.63,.039,.371},"97613d","elm")
 m:box({0,2.28,.402},{1.57,.387,.117},dark,"elm")
 m:box({0,2.485,-.057},{1.96,.139,1.673},"903835","elm")
 m:box({0,2.422,.649},{1.958,.047,.034},"e7a05c","elm")
 m:box({0,2.551,.677},{1.96,.065,.028},"c45336","elm")
 m:hang("control",1.434,.29,{0,2.285,.471},false,-1)
 m:hang("number",.399,.253,{0,.752,.446},false,-1)
 m:tube({{-.538,2.052,.295},{.538,2.052,.295}},.059,butter,"cloth",12)
 m:box({.624,1.414,.451},{.142,.304,.054},iron,"metal")
 m:box({.624,1.414,.48},{.123,.282,.011},"b67d3c","metal")
 for _,s in ipairs{-1,1} do m:ball({.624,1.414+.116*s,.488},.009,gold,"metal") end
 m:tube({{.624,1.422,.486},{.624,1.422,.512}},.052,"6a402b","metal",16)
 m:tube({{.624,1.422,.512},{.624,1.422,.518}},.038,gold,"metal",16)
 m:box({.624,1.422,.519},{.011,.036,.004},iron)
 m:box({-.33,1.124,.449},{.239,.052,.164},"512c2c","elm")
 for i=0,4 do m:box({-.33,1.154+i*.008,.448},{.232,.007,.152},i%2==0 and "fff0c1" or "bb9e78") end
 m:box({-.33,1.194,.449},{.243,.014,.164},"853531","elm")
 m:box({-.255,1.232,.461},{.084,.045,.074},dark,"metal")
 m:ball({-.251,1.278,.47},{.032,.04,.032},"873331","elm")
end
local function ring(m,at,radius,width,col)
 local pts={}
 for i=0,24 do pts[#pts+1]=vec(at)+vec(radius*cos(pi*i/12),radius*sin(pi*i/12),0) end
 m:tube(pts,width,col,"metal",8)
end
function b.key(m)
 ring(m,O,.019,.0052,gold)
 m:box({0,-.051,0},{.011,.069,.01},gold,"metal")
 m:box({.009,-.081,0},{.022,.014,.01},gold,"metal")
 m:box({.007,-.064,0},{.016,.007,.01},gold,"metal")
end
function b.blind(m,f)
 if f<1413 then
  m:at({.624,1.422,.516},function()
   m:tube({O,{0,0,.07}},.007,gold,"metal")
   ring(m,{0,0,.077},.025,.0063,gold)
   m:at({0,-.021,.08},rz(11*sin(f*.181)),function()
    ring(m,O,.019,.0033,"efe4aa")
    m:at({0,-.035,0},ry(-17),b.key)
    m:at({-.025,-.061,-.012},rz(-21),function()
     m:box(O,{.042,.099,.01},red,"elm")
     m:hang("tag",.038,.039,{0,-.016,.006},false,-1)
    end)
   end)
  end)
 end
 local h=.025+.939*ease(f,1564,1586)-.022*pulse(f,1589,2)
 m:box({0,2.043-h/2,.318},{1.094,h,.031},"eac67f","cloth",3)
 for i=0,14 do
  if .055*i+.096<h then m:box({0,1.999-.055*i,.335},{1.07,.003,.004},"c9955c","cloth") end
 end
 m:box({0,2.045-h,.317},{1.102,.04,.065},"502f29","elm")
 m:ball({0,2.016-h,.336},.023,gold,"metal")
 if h>.42 then m:hang("closed",.667,.189,{0,2.293-h,.346},false,-1) end
end
function b.maps()
 return {customs=d.sign("CUSTOMS",1054,163,dark,butter,gold):grain(3),exit=d.sign("BORDER CROSSING",955,111,red,butter):grain(3),
  office=d.sign("CUSTOMS",800,142,dark,butter,gold):grain(3),chief=d.sign("CHIEF OF CUSTOMS",800,118,dark,butter,gold):grain(3),
  control=d.sign("BORDER PATROL",829,167,dark,butter,gold):grain(3),number=d.sign("07",228,140,dark,butter,gold):grain(3),tag=d.sign("7",96,96,red,butter):grain(3),
  closed=d.sign("ON BREAK",615,168,red,"fff7dc",butter):grain(3),cab=d.sign("TAXI",430,167,"ffcb3c","271a26"):grain(3)}
end
return b
