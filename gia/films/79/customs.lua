local d=require("house.drawing")
local staff={}
local ink,gold,red,green="212237","edb857","ab3538","1e5551"
local function arch(m,x,y,z,w,h,r,col)
 local loop={}
 for i=0,24 do
  local phi=i*pi/12
  loop[#loop+1]={x+w*cos(phi),y+h*sin(phi),z}
 end
 m:tube(loop,r,col,"metal",6)
end
local function headgear(m,k)
 local boss=k=="B"
 local clerk=k=="Q"
 local cloth=boss and "353454" or clerk and "6c5751" or green
 local tape=boss and red or clerk and "2e5249" or "222335"
 local height=clerk and .105 or .121
 if clerk then
  for _,s in ipairs{-1,1} do
   arch(m,.035*s,-.005,.113,.031,.026,.0033,"3b2f30")
   m:tube({{s*.065,-.004,.113},{s*.084,.001,.048},{s*.09,.002,-.007}},.0037,"4a3331","metal")
  end
  m:tube({{-.006,-.004,.114},{0,.001,.119},{.006,-.004,.114}},.0035,"49342e","metal")
 end
 m:at({0,-.019,0},function()
 m:lathe(O,{{.078,.105,.119},{.113,.113,.126},{height+.03,clerk and .113 or .153,.148},{height+.045,.131,.13},{height+.055,0}},cloth,"cloth",20,.46)
 m:lathe(O,{{.079,.105,.121},{.105,.116,.128}},tape,"cloth",20,.42)
 m:ball({0,.076,.106},{.109,.011,.065},clerk and "335949" or "1a1b2b","metal",20)
 if not clerk then
  m:lathe(O,{{.084,.108,.124},{.092,.112,.126}},gold,"metal",20,.5)
  m:ball({0,.12,.138},{.023,.026,.006},gold,"metal")
  m:ball({0,.12,.145},{.013,.015,.004},boss and red or green,"grain")
  for _,s in ipairs{-1,1} do
   m:tube({{.019*s,.123,.14},{.044*s,.133,.139},{.067*s,.145,.126}},{.008,.007,.002},gold,"metal")
  end
 end
 end)
 if not clerk then
  for _,s in ipairs{-1,1} do
   m:at({s*.018,-.052,.117},rz(-s*(boss and 12 or 24)),function()
    local col=boss and "382829" or "887361"
    m:ball(O,boss and {.026,.012,.013} or {.03,.016,.014},col,"grain",12)
    if boss then
     m:tube({{s*.01,0,0},{s*.027,.003,-.004},{s*.041,.016,-.01}},{.01,.006,.001},col)
    end
   end)
  end
 end
end
function staff.uniform(k,m,p)
 m:at(p.H,p.R.head,function() headgear(m,k) end)
 m:at(p.S,p.C,function()
  for _,s in ipairs{-1,1} do
   m:at({.17*s,-.007,0},rz(-11*s),function()
    m:box(O,{.098,.023,.102},k=="B" and red or green,"cloth")
    local rank=k=="B" and 3 or k=="H" and 2 or 1
    for i=1,rank do m:box({.036*s-.021*i*s,.006,.024},{.009,.02,.079},gold,"metal") end
   end)
  end
  if k=="B" then
   for i=0,2 do
    local x=.056+.036*i
    m:box({x,-.091,.146},{.033,.056,.01},i==1 and "60958e" or red,"cloth")
    m:ball({x,-.129,.149},{.017,.018,.007},gold,"metal")
   end
  end
 end)
end
--- The chief touches his medals just as Gus gets to rank.
function staff.rank(p,f)
 local u=ease(f,401,433)-ease(f,448,468)
 local press=.025*(1-pulse(f,439,3))
 local index=d.touching("R",p.S+p.C*vec(.056,-.129,.156+press),{-.77,-1,.39},{.87,.34,-.32},{-.4,-.2,-.92},"point","index")
 local hand=d.blend(d.hang(p,-1),{u,index,{.018,-.005,.158}})
 hand.fwd=norm(hand.fwd+sin(pi*u)*vec(-.08,0,.48))
 return d.repose(p,{R=hand})
end
--- Bring the flare above the eave before the single discharge.
function staff.gun(f)
 local up=ease(f,776,797)
 local kick=f>803 and pulse(f,806,2.8) or 0
 local drop=ease(f,815,833)
 local r=rz(32+37*up+9*kick-7*drop)
 local hand=vec(.314+.055*up-.020*kick,1.205+.589*up-.026*kick-.26*drop,.278-.04*up)
 return hand-r*vec(-.144,.058,-.009),r,hand
end
function staff.shooter(p,f)
 local o,r,h=staff.gun(f)
 local a=d.spec(h,{.57,-1,-.72},r*X,r*Z,f<800 and "trigger" or "wheel")
 return d.repose(p,{L=a})
end
local shot=d.pistol("moment.bang",1.14)
function staff.flare(m,f)
 local o,r=staff.gun(f)
 m:at(o,r,function()
  shot(m,f)
  m:tube({{-.044,.119,0},{.11,.119,0}},.033,"e74a22","metal",12)
  for _,x in ipairs{-.038,.067,.105} do
   m:tube({{x-.005,.119,0},{x+.005,.119,0}},.035,x<0 and ink or gold,"metal",12)
  end
  if f>=803 and f<822 then
   local u=(f-803)/30
   local v=vec(.109,.12,0)+X*u*7.4
   m:ball(v,.042,"fffac3","grain",10,.7,-1)
   for i=1,19 do
    local a=i*2.4
    local t=vec(1.8+(i%5)*.46,2.6*sin(a),1.7*cos(a))
    local p=vec(.109,.12,0)+t*(u+.028)-u*u*X*4.4
    m:tube({p,p-t*.025},.004,"ffcd54","grain",5,.5,-1)
   end
  end
 end)
end
return staff
