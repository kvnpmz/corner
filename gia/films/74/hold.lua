local d=require("house.drawing")
local hold={start=492,pop=499,open=505,back=529}
local ink,steel,shine,gold,red="081625","55829b","fff6d6","ffc34d","ea4236"
local field="194451"
--- One drawing for each exposure, on the glass of the handset.
local function page(kick,flash,height,spread,wave)
 local p=d.page(360,720,field)
 local function poly(points,fill,rim,width)
  p:polygon(points,fill,rim,width)
 end
 local function dot(x,y,r,c)
  p:ellipse({x-r,y-r,x+r,y+r},c)
 end
 local function line(x,y,u,v,c,w)
  p:line({x,y,u,v},c,w)
 end
 local function star(x,y,r,c)
  local path={}
  for i=0,9 do
   local a=math.pi*(.2*i-.5)
   local l=i%2==0 and r or .45*r
   path[#path+1]={x+l*math.cos(a),y+l*math.sin(a)}
  end
  poly(path,c)
 end
 local a=.18+.075*kick
 local function at(x,y)
  return {106+x+a*y-14*kick,326+y-a*x+31*kick}
 end
 local function shape(points,c,border,w)
  local path={}
  for i,v in ipairs(points) do path[i]=at(v[1],v[2]) end
  poly(path,c,border,w)
 end
 local function stroke(x,y,u,v,c,w)
  local l,r=at(x,y),at(u,v)
  line(l[1],l[2],r[1],r[2],c,w)
 end
 local function pin(x,y,r,c)
  local v=at(x,y)
  dot(v[1],v[2],r,c)
 end
 if flash then
  local burst={{0,12},{-28,-37},{-73,-51},{-41,-74},{-66,-142},{-27,-122},{-22,-246},{14,-137},{75,-201},{56,-114},{152,-135},{70,-75},{124,-50},{49,-39},{61,6},{23,-12}}
  for _,paint in ipairs{{1,"ff6722"},{.83,"ffcf28"},{.57,"ffffc0"},{.37,"ffffff"}} do
   local sparks={}
   for i,v in ipairs(burst) do
    local s=flash*paint[1]
    sparks[i]={v[1]*s,v[2]*s-72*(1-paint[1])*flash}
   end
   shape(sparks,paint[2])
  end
  stroke(114,-180,148,-218,shine,8)
  stroke(187,-78,230,-85,gold,9)
  stroke(50,-212,64,-268,gold,7)
  star(260,160,19,shine)
  star(285,303,12,gold)
 end
 if height then
  local top=at(0,-270*height)
  local x,y=top[1],top[2]
  stroke(0,6,0,-270*height,ink,20)
  stroke(0,6,0,-270*height,gold,13)
  stroke(-3,6,-3,-270*height,shine,4)
  dot(x,y,14,ink)
  dot(x,y,10,gold)
  dot(x-2,y-3,5,shine)
  if spread then
   local edge=101+239*spread
   local fold=wave or 0
   poly({{62,82},{81,74},{91,259},{93,270},{74,254}},"94213a",ink,6)
   poly({{62,82},{104,59},{edge-34,57+fold},{edge,46+fold},{edge-10,153},{edge+3,249-fold},{edge-39,260-fold},{104,257},{75,270},{82,171}},red,ink,8)
   poly({{63,84},{105,62},{edge-37,61+fold},{edge-4,52+fold},{edge-8,68+fold},{110,74},{88,97}},"ff8861")
   poly({{79,265},{101,242},{edge-35,249-fold},{edge,236-fold},{edge,246-fold},{edge-40,257-fold},{102,253}},"a11e35")
   poly({{edge-21,100},{edge-4,62+fold},{edge-14,156},{edge-4,225-fold},{edge-21,207}},"be2631")
   if spread>=1 then
    p:fit("PLEASE",{92,91,312,146},shine)
    p:fit("HOLD",{96,156,312,228},"ffeb80")
   else
    for i=1,3 do
     local v=88+i*spread*50
     poly({{v,81},{v+13,72},{v+7,228},{v-2,248}},"ba2331")
    end
   end
  end
 end
 --- Draw the toy in muzzle coordinates so the barrel, hammer, trigger and handle kick together.
 local function revolver()
  shape({{-29,9},{-46,31},{-44,48},{-27,49}},gold,ink,6)
  shape({{-32,1},{29,1},{30,81},{45,93},{44,168},{-34,169}},steel,ink,8)
  stroke(-21,10,-21,145,shine,8)
  stroke(-7,18,-7,146,"a7d9df",12)
  stroke(15,16,15,137,"2e4a64",9)
  stroke(34,94,34,144,gold,7)
  shape({{-36,0},{34,0},{34,21},{-36,21}},red,ink,6)
  stroke(-27,7,10,7,"ffb169",4)
  shape({{-29,224},{-34,261},{-64,291},{-50,305},{-12,284},{2,237}},steel,ink,8)
  shape({{34,150},{113,150},{136,170},{142,202},{135,231},{114,254},{37,255}},"abc5ca",ink,8)
  shape({{57,168},{105,168},{119,180},{123,202},{115,223},{102,235},{59,235}},field,ink,5)
  shape({{52,196},{73,202},{93,201},{108,187},{106,206},{92,218},{55,224}},gold,ink,5)
  shape({{-38,136},{37,136},{66,156},{65,229},{83,246},{129,246},{156,232},{169,246},{157,344},{124,350},{82,311},{24,294},{-23,279},{-39,237}},"7599ac",ink,9)
  shape({{-29,235},{42,235},{62,254},{18,278},{-15,273}},"394e68")
  shape({{36,277},{65,243},{86,254},{125,254},{157,244},{148,336},{126,341},{85,303},{39,291}},"bf3529",ink,6)
  shape({{49,278},{70,254},{85,264},{145,261},{139,324},{94,294}},"fa6341")
  stroke(73,285,120,320,"e04b2d",6)
  stroke(105,324,126,345,ink,5)
  pin(116,290,25,ink)
  pin(116,290,20,"9d2632")
  local badge=at(116,290)
  star(badge[1],badge[2],18,gold)
  pin(9,258,13,ink)
  pin(9,258,8,gold)
  stroke(5,263,13,253,ink,3)
  shape({{-40,137},{49,137},{61,148},{61,224},{52,235},{-40,235},{-50,225},{-50,148}},"abccd1",ink,8)
  shape({{18,142},{47,142},{56,151},{56,222},{47,230},{20,230}},steel)
  stroke(-35,144,-35,228,shine,9)
  for i=-1,1 do
   stroke(i*32+5,159,i*32+5,210,ink,15)
   stroke(i*32+7,162,i*32+7,208,"2d536d",8)
   stroke(i*32-1,211,i*32+11,211,shine,4)
  end
 end
 revolver()
 return p:grain(4,.055)
end
function hold.maps(t)
 t.ready=page(0)
 t.burst=page(.23,1)
 t.kick=page(1,.57)
 t.spring=page(.54,nil,.44)
 t.pole=page(.07,nil,1)
 t.roll=page(0,nil,1,.29)
 t.unfurl=page(0,nil,1,.7)
 t.flag=page(0,nil,1,1)
 t.wave=page(0,nil,1,1,9)
end
local stages={"burst","kick","spring","pole","roll","unfurl"}
function hold.display(f)
 if f<hold.start or f>=hold.back then return end
 if f<hold.pop then return "ready" end
 if f<hold.open then return stages[f-hold.pop+1] end
 return (f-hold.open)%10<6 and "flag" or "wave"
end
return hold
