local d=require("house.drawing")
local st=require("house.street")
local city={}
local iron,stone,teal="2d3238","ecc89b","175053"
local function plaque(m,name,w,h,x,y,z,border)
 m:box({x,y,z},{w+.08,h+.08,.085},border or iron,"elm")
 m:hang(name,w,h,{x,y,z+.044})
end
function city.maps(t)
 st.textures(t,"CAFÉ LUC")
 for _,r in ipairs{{"housebank","BANK",670,182,"184e4d","ffe2a6"},{"baker","BAKERY",920,162,"802922","ffdf9b"},{"deliver","DELIVERIES",488,108,"2c4552","ffefbc"},{"bread","FRESH BREAD",448,128,"6e2c21","ffdb95"},{"lane","RUE DU FOUR",445,126,"244b67","fff3cd"},{"number","14",135,104,"284856","fff5da"}} do
  t[r[1]]=d.sign(r[2],r[3],r[4],r[5],r[6],r[6],true):grain(5)
 end
 local p=d.page(280,412,"efbb66")
 p:rectangle({13,13,267,398},nil,"a43921",7)
 p:fit("CAFE",{21,17,259,103},"6f2221",true)
 p:ellipse({44,277,250,349},"7e2a22")
 p:ellipse({149,190,238,271},nil,"f8e4b7",16)
 p:rounded_rectangle({53,173,201,306},46,"fff1cd")
 p:ellipse({53,157,201,212},"faf1bf")
 p:ellipse({59,165,194,203},"663221")
 for i=1,3 do local x=60+i*30 p:line({x,151,x-7,134,x+1,112},"fff9df",6) end
 p:fit("AU LAIT",{28,342,251,384},"82251b",true)
 t.poster=p:grain(11)
end
local function lamp(m)
 m:tube({{0,0,0},{0,.2,0},{0,.28,0},{0,2.44,0},{0,2.56,0}},{.113,.098,.053,.044,.107},iron,"metal",9)
 m:lathe({0,2.55,0},{{0,.104},{.395,.178}},"ffcd75","grain",6,.18)
 m:lathe({0,2.94,0},{{0,.239},{.142,.058},{.19,0}},iron,"metal",8,.3)
 for i=0,3 do
  m:at(O,ry(90*i),function() m:tube({{.072,2.54,.072},{.124,2.958,.124}},.014,iron,"metal",5) end)
 end
end
local function ground(m)
 m:quad({{-25,-.004,138},{31,-.004,138},{31,-.004,-18},{-25,-.004,-18}},"e8d6c6","setts",{16,44},nil,-11)
 for _,x in ipairs{11.96,15.42} do
  local s=x>14 and 1 or -1
  for i=0,61 do
   local z=53.5+i
   m:box({x,0,z},{.24,.016,.991},"c6ad91","plaster",.67)
   m:box({x+s*1.44,-.012,z},{2.63,.024,.996},"b9a38f","plaster",.42)
  end
 end
end
local function bank(m)
 m:box({0,6.03,-1},{10,12.06,2},"d6ab78","plaster",1.42)
 for i=0,3 do m:box({0,3.31+i*2.64,.053},{9.84,.193,.29},"efcc98","plaster") end
 for _,x in ipairs{-4.3,-2.54,2.54,4.3} do
  m:tube({{x,0,.163},{x,.23,.163},{x,.34,.163},{x,2.85,.163},{x,3.1,.163}},{.31,.31,.235,.215,.35},stone,"plaster",12)
  for j=1,3 do m:hang("window1",1.14,1.87,{x,1.93+2.69*j,.019}) end
 end
 m:box({0,1.4,.031},{4.2,2.8,.112},teal,"elm")
 for _,s in ipairs{-1,1} do
  m:hang("window0",1.77,2.3,{s*.96,1.34,.103})
  m:tube({{s*.225,1,.19},{s*.225,1.53,.19}},.029,"ce944c","metal")
 end
 plaque(m,"housebank",3.49,.986,1.576,4.404,.39,"895836")
end
local function bakery(m,r)
 st.building(m,3,r,false)
 plaque(m,"baker",5.74,.87,0,2.928,.441,"6b3023")
 for i=-8,8 do
  local x,c=i*.416,i%2==0 and "a42f1d" or "ffe2ac"
  m:at({x,2.34,.72},rx(14),function() m:box(O,{.417,.053,1.33},c,"cloth") end)
  m:box({x,2.109,1.352},{.418,.215,.037},c,"cloth")
 end
 for _,s in ipairs{-1,1} do
  local x=s*2.46
  m:box({x,.392,.628},{1.45,.765,.802},"86502d","elm")
  for j=0,3 do
   m:box({x,.128+.18*j,1.04},{1.47,.13,.056},"af7844","elm")
   for k=0,1 do
    m:at({x-.53+j*.346,.828,.439+.342*k},rz(j*8-17),function()
     m:ball(O,{.116,.413,.122},k==1 and "e9a14c" or "c9823a","grain",9)
     for a=1,3 do m:ball({0,a*.094,.094},{.076,.024,.03},"ffd080","grain",8) end
    end)
   end
  end
  plaque(m,"bread",1.17,.31,x,.424,1.082)
 end
end
local function crossing(m,r)
 m:at({23.46,0,53.18},ry(-90),function() st.building(m,1,r,true) end)
 m:at({19.22,0,48.71},ry(-90),function() st.building(m,4,r,false) end)
 m:at({19.22,0,56.71},ry(-90),function() st.building(m,1,r,true) end)
 m:at({7.22,0,52.6},ry(180),function() bakery(m,r) end)
 m:at({-.78,0,52.6},ry(180),function() st.building(m,1,r,false) end)
 m:at({6.89,0,47.44},function() st.building(m,5,r,false) end)
 m:at({14.89,0,44.16},function() st.building(m,0,r,true) end)
 st.bouquet(m,{3.24,0,51.67},r,"f2582f",.61)
 m:at({11.41,0,51.881},lamp)
end
local function avenue(m,r)
 for i=0,6 do
  local z=56.6+8*i
  m:at({10,0,z+3.98},ry(90),function() st.building(m,({4,7,0,2,5,8,1})[i+1],r,i%2==0) end)
  m:at({17.34,0,z},ry(-90),function() st.building(m,({0,5,2,7,1,6,4})[i+1],r,i%2==1) end)
  for _,s in ipairs{1,-1} do
   local x=13.61+s*2.181
   m:at({x,0,z+s*2},function() m:part("ironlamp",lamp) end)
   st.bouquet(m,{x+s*.29,0,z+s*2-.596},r,i%2==0 and "d45c1a" or "e53832",.42)
  end
 end
 m:at({13.67,0,113.12},ry(180),bank)
 for _,z in ipairs{69.4,86.48,101.02} do st.car(m,{11.69,0,z},z<73 and "923d31" or "496f70",z>100) end
 for i=1,5 do
  local z=59+i*10.58
  m:box({16.73,.787,z},{.063,1.61,1.15},iron,"elm")
  m:at({16.696,.854,z},ry(-90),function() m:hang("poster",1.025,1.389,O) end)
 end
end
local function wall(m,i,r,close)
 local tint=({"c9885b","d6a47e","b96e53","d7a561","bc7960","c98666","b8614b","db9865"})[i+1]
 m:box({0,5.5,-.76},{8.01,11,1.52},tint,"plaster",.51)
 m:box({0,.289,.008},{8,.582,.08},"97725a","plaster")
 for _,y in ipairs{.593,3.41,6.258,9.406} do m:box({0,y,.071},{8,.115,.14},stone,"plaster") end
 for j=0,2 do
  local x=(j-1)*2.51
  for k=0,2 do
   local y=2.11+3.06*k
   m:box({x,y,.019},{1.412,2.163,.09},"714839","elm")
   m:hang("window"..((i+j+k)%4),1.221,1.962,{x,y,.068})
   for _,s in ipairs{-1,1} do m:hang("slats"..(i%4),.418,2.142,{x+s*.884,y,.088}) end
   m:box({x,y-1.032,.09},{1.65,.115,.205},stone,"plaster")
  end
 end
 m:tube({{3.81,.06,.123},{3.81,2.98,.123},{3.59,3.453,.121},{3.59,11,.12}},.067,"61463b","metal")
 for _,y in ipairs{.426,2.775,5.637,8.42} do m:tube({{3.81,y,.123},{3.81,y+.069,.123}},.079,"bc8457","metal") end
 for j=1,31 do
  local x,y=r:uniform(-3.87,3.87),r:uniform(.07,.505)
  m:box({x,y,.05},{r:uniform(.08,.55),.061,.016},j%2==1 and "8f6554" or "ac8567","plaster")
 end
 if i%2==0 then
  m:box({0,1.37,.107},{1.65,2.75,.123},"713a29","elm")
  m:box({0,1.31,.166},{1.42,2.59,.053},teal,"elm")
  for _,s in ipairs{-1,1} do m:box({s*.316,1.16,.207},{.531,2.012,.041},"216063","elm") end
  plaque(m,"number",.254,.195,1.043,1.517,.184)
  plaque(m,"deliver",1.27,.25,0,2.435,.218)
  m:ball({.49,1.063,.237},.063,"e6b05d","metal")
 else
  m:hang("poster",.892,1.29,{1.266,1.647,.132})
  if not close then st.bouquet(m,{-2.28,0,.267},r,"dd5846",.51) end
 end
end
local function canyon(m,r)
 m:box({2.476,2.8,.32},{.473,5.64,.79},"b88161","plaster")
 for i=0,12 do m:box({2.407,.19+.408*i,.32},{.405,.391,.863},"d7a779","plaster") end
 for i=0,6 do
  local z=43.449-8*i
  local narrow=i>=5
  m:at({narrow and 2.62 or 3.28,0,z},ry(-90),function() wall(m,i,r,narrow) end)
  m:at({narrow and -1.52 or -2.22,0,z},ry(90),function() wall(m,i+1,r,narrow) end)
  if i<5 then
   m:tube({{-2.18,5.98,z},{.075,5.25,z},{3.28,5.59,z}},.014,iron,"grain",6)
   m:tube({{.075,5.25,z},{.075,4.817,z}},.027,iron)
   m:lathe({.075,4.64,z},{{0,.251},{.133,.115},{.18,.052}},"1f4342","metal",9)
   m:ball({.075,4.592,z},.081,"ffe9ad","grain")
   for j=1,4 do
    local x=-1.937+.546*j
    m:at({x,5.61-.162*j,z},rz(-13),function()
     m:box(O,{.433,.67,.027},({"b44933","fff1cf","387682","ffe19b"})[j],"cloth")
    end)
   end
  end
 end
 m:at({.441,0,-9.01},function() st.building(m,7,r,false) end)
 m:at({3.157,2.64,46.817},ry(-90),function() plaque(m,"lane",1.234,.369,0,0,.098) end)
end
function city.strip(m)
 local r=rng(7440)
 ground(m)
 avenue(m,r)
 crossing(m,r)
end
function city.cross(m)
 local r=rng(7440)
 ground(m)
 avenue(m,r)
 crossing(m,r)
 canyon(m,r)
end
function city.alley(m)
 local r=rng(7440)
 ground(m)
 crossing(m,r)
 canyon(m,r)
end
function city.life(m,f)
 if f<633 then
  for i=1,7 do
   local dir=i%2==1
   local z=64.25+i*5.98+(dir and -1 or 1)*(f-302)*.032
   m:walker(74+i,f,{dir and 15.29 or 10.49,0,z},dir and 180 or 0,false,33+i)
  end
 elseif f<880 then
  m:walker(11,f,{7.2,0,51.84},180,true,42)
 end
end
return city
