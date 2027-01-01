local signal={}
local blue,red,cream="234054","d32832","fffdf0"
--- Cuff fixed at the aerial, heel and toe trailing the motion of the knit.
function signal.sock(m,f)
 local wind=sin(.123*f)+.32*sin(.28*f)
 local drift=sin(.123*(f-4))
 local toe=.035*drift
 local knee=.046+.022*wind
 local heel=.062+.039*wind
 local function patch(xs,col)
  local curve={}
  for i,t in ipairs(xs) do curve[i]={t[1],t[2],t[3],t[4],t[5] or 0} end
  m:lathe(O,curve,col,"cloth",18,.69)
 end
 patch({{-.253,.047,.023,heel},{-.24,.062,.035,heel},{-.201,.053,.033,heel},{-.132,.05,.038,knee},{-.075,.055,.041,.017},{-.008,.057,.046,0},{.003,.052,.039,0}},cream)
 m:ball({heel,-.229,0},{.064,.06,.039},"e7e0cf","cloth",14)
 local r=rz(-9+12*drift)
 m:at({heel,-.232,0},r,function()
  m:tube({{-.024,0,0},{.053,0,toe*.3},{.153,0,toe}},{.052,.054,.048},cream,"cloth",16,.85)
  m:ball({.156,0,toe},{.057,.048,.047},"ebe7da","cloth",16)
 end)
 for i=0,3 do
  local y=-i*.014
  local x=.0022*i
  patch({{y-.012,.06,.046,x+.002},{y,.06,.046,x}},i==1 and red or i==2 and blue or cream)
 end
 m:box({0,-.005,.051},{.026,.067,.017},"c28546","elm",2)
 m:box({0,-.008,.061},{.03,.009,.005},blue,"metal")
end
--- Roof sign is folded down against the paint until the guard flags the coupe.
function signal.roof(m,f)
 local rise=102*ease(f,832,843)-12*ease(f,843,850)+3*pulse(f,853,2)
 m:at({0,1.45,-.195},rx(-90+rise),function()
  m:box({0,.116,0},{.586,.238,.102},"362730","metal")
  m:box({0,.121,.051},{.568,.211,.014},"ffd353","metal")
  m:hang("cab",.488,.184,{0,.12,.059},false,-1)
  for _,s in ipairs{-1,1} do
   for j=0,6 do
    m:box({.267*s,.035+j*.028,.06},{.029,.028,.006},j%2==0 and "261b20" or "ffefc8","grain")
   end
  end
 end)
 m:tube({{-.286,1.446,-.194},{.286,1.446,-.194}},.024,"41343c","metal")
end
function signal.oncar(m,f)
 if f<1413 then
  local x=-.635+.012*sin(.15*f)
  m:tube({{-.648,.666,.877},{-.648,.965,.877},{x,1.664,.812}},{.012,.009,.005},"bcb5a5","metal")
  m:ball({-.648,.862,.877},{.031,.052,.031},"323043","metal")
  m:ball({x,1.679,.812},.018,cream,"metal")
  m:at({x,1.651,.83},rz(7+4*sin(.13*f)-24*pulse(f,849,50)),function() signal.sock(m,f) end)
 end
 signal.roof(m,f)
end
return signal
