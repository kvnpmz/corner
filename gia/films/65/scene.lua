local aim=require("aim")
local scene={version=1,title="Going Twice",["end"]=1799,actors=ordered{
"M",{stand={.155,0,0},idle="still"},"G",{stand={.85,.12,-18},idle="calm"},"A",{stand={-.485,-.04,4},idle="still"},
"B",{sit={-.375,0,0},idle="calm"},"P",{sit={-.375,-1.26,0},idle="still"},"H",{sit={.375,0,0},idle="still"},"W",{sit={.375,-1.26,0},idle="calm"}
},moments={bang=1229,knock=1708,clear=1559},cameras={},shots=array{},actions=array{}}

local function shot(id,f,people,lens,set,sub)
    local cast=array{}
    for k in people:gmatch(".") do cast[#cast+1]=k end
    local camera=type(lens)=="string" and lens or id
    if camera==id then scene.cameras[camera]=lens end
    scene.shots[#scene.shots+1]={id=id,at=f,visible=cast,camera=camera,set=set or "stage",subtitles=sub}
end
local function pan(a,b,at,over) return {from=a,to=b,at=at,over=over,curve="ease"} end

local master={-.149,1.45,2.8,-.149,1.44,0,53}
local hall={0,3.15,3.88,0,1.33,-1.4,54}
local mom={-.421,1.35,1.74,-.451,1.116,0,42}
local gus={.392,1.585,1.12,.85,1.546,.12,41}
local marv={.49,1.627,1.12,.155,1.536,0,38}
local patch={-.375,1.25,-.29,-.375,1.174,-1.26,36}
local shirt={.155,1.39,1.14,.155,1.328,0,36}
local shoes={.435,1.105,1.459,.233,.047,.354,42}

shot("terms",0,"AM",pan(master,{-.148,1.41,2.7,-.148,1.46,0,52},23,75))
shot("rush",110,"BPHW",pan(hall,{0,2.87,3.51,0,1.21,-1.32,54},115,21),"room")
shot("warning",154,"G",{.331,1.451,1.71,.842,1.357,.168,46})
shot("armour",196,"M",shoes,nil,259)
shot("doctor",240,"M",marv)
shot("charge",285,"G",gus)
shot("targets",321,"P",{-.46,1.32,-.13,-.375,1.154,-1.26,40},"room")
shot("cane",343,"H",{.15,1.27,1.35,.355,1.109,.023,40},"room")
shot("question",364,"M",{.197,1.582,.967,.155,1.565,0,36})
shot("wave",390,"B",mom,"room",1034)
local function pair(index)
    local v=aim.views[index]
    local h=aim.height(v)
    shot(v.id,v.first,"M"..v.person,{.155,h,4.5,.155,h,0,13.8},v.draw and "memory" or "split",674)
end
shot("report",437,"G",gus,nil,674)
pair(1)
pair(2)
shot("retirement",631,"P",patch,"room")
shot("curtains",654,"M",marv)
shot("tonight",704,"G",gus)
shot("stick",738,"H",{.102,1.29,1.889,.334,1.001,.549,42},"room",245)
shot("pride",769,"M",{.271,1.544,1.532,.155,1.414,0,38},nil,1038)
shot("bid",843,"G",{.631,1.538,1.771,.928,1.476,.123,42},nil,725)
shot("price",879,"A",{-.492,1.367,2.206,-.48,1.29,.149,35},nil,753)
shot("savings",905,"G",gus)
shot("week",958,"M",marv,nil,1035)
shot("dollar",993,"A","price",nil,753)
shot("knit",1020,"B",mom,"room",1034)
shot("mother",1045,"G",gus)
shot("once",1074,"A",{-.37,1.591,1.208,-.472,1.546,0,41},nil,1021)
shot("letters",1096,"M",shirt,nil,260)
shot("twice",1143,"G",gus)
shot("coupe",1168,"",pan({0,1.67,-2.11,0,1.31,-8.3,56},{-.04,1.62,-2.95,0,1.23,-8.68,53},1168,18),"street")
shot("stake",1194,"",{-.162,1.52,1.065,-.378,1.097,.339,36})
shot("shock",1229,"M",pan({.155,1.56,1.094,.155,1.527,0,36},{.155,1.444,1.124,.155,1.381,0,39},1238,15))
shot("holes",1258,"",{.006,2.25,.19,.006,3.65,0,65},"ceiling")
shot("sale",1278,"A",{-.756,1.76,1.31,-.592,1.52,0,44},nil,641)
shot("keys",1302,"A",{-.33,1.353,1.672,-.445,1.039,.431,42},nil,246)
shot("buyer",1322,"G",gus)
shot("answer",1363,"A",{-.374,1.586,1.344,-.437,1.505,0,43})
shot("waiting",1389,"M",{.373,1.533,1.235,.155,1.438,0,41},nil,1036)
shot("command",1400,"G",pan(gus,{.481,1.584,.937,.85,1.567,.12,38},1411,36),nil,1036)
shot("draw",1466,"M",{-.204,1.523,1.896,.075,1.404,.164,41},nil,1036)
pair(3)
pair(4)
pair(5)
shot("clear",1559,"M",{.146,1.44,1.61,.155,1.402,.109,36},nil,1035)
shot("kick",1597,"M",shoes,nil,263)
shot("rhyme",1625,"M",{.161,1.572,1.65,.082,1.536,.194,34})
shot("alone",1699,"BPHW",hall,"room")
shot("peek",1718,"G",{-.268,1.376,1.018,.128,1.214,.09,38},"room")
shot("glasses",1732,"B",{-.375,1.298,1.25,-.409,1.187,0,41},"room")
shot("pat",1761,"BG",{-.109,1.327,1.852,-.141,1.142,.046,51},"room")
scene.subtitles={
    terms={"Win an evening with Marv.","You give the orders.","He's promised not to goon."},
    alive={"Marv,","gooning is the only","reason you're alive."},
    lined={"Every time they","lined up a shot,","you were gooning."},
    shut={"You can't aim","with your eyes shut."},
    tonight={"Tonight you promised to stop.","Now they can aim."},
    vest={"You can keep your curtains.","You can keep your vest."},
    rest={"I goon by the window","and God does the rest."}
}

local function lead(f,rows)
    local yaw,pitch,roll=keys(f,rows)
    local y,p=keys(f+6,rows)
    return {yaw=yaw,pitch=pitch,roll=roll,gazeX=(y-yaw)*.42+yaw*.26,gazeY=(p-pitch)*.41+pitch*.24}
end

local function marvin(f)
    local v=aim.pair(f)
    if v and v.draw then
        local x,y=aim.skip(v,f)
        return {x=.057+x,y=y,yaw=-4,pitch=3,roll=1,smile=.09,blink=pulse(f,v.first+6,3)}
    end
    local t=lead(f,{{0,-4,0,1},{51,1,0,1},{79,-11,2,-2},{110,-9,1,-2},{166,27,6,1},{215,13,24,1},{239,27,3,-3},{268,26,-3,-2},{319,26,-2,0},{339,-17,6,0},{361,3,9,3},{377,-6,6,2},{390,18,1,6},{650,21,2,-3},{681,20,-5,2},{720,2,0,0},{772,-6,6,0},{789,0,25,1},{815,0,27,3},{835,4,-4,0},{912,12,1,1},{958,26,1,-3},{985,17,2,0},{1071,0,4,0},{1107,0,25,0},{1140,0,15,0},{1216,13,0,-1},{1231,1,0,1},{1242,1,24,3},{1258,-3,29,-2},{1288,-23,0,1},{1386,22,1,2},{1450,25,1,3},{1467,0,0,0},{1483,-9,2,-3},{1520,11,0,1},{1559,0,0,0},{1585,11,3,0},{1617,0,6,1},{1629,2,0,-1},{1659,-4,-3,0},{1702,-4,-3,0}})
    t.smile=.08+.29*pulse(f,274,11)+.31*pulse(f,697,18)+.24*pulse(f,833,12)+.19*ease(f,1637,1677)
    t.brow=.54*pulse(f,385,15)+.43*pulse(f,1235,9)+.23*pulse(f,982,15)
    t.bx=4*pulse(f,790,10)+5*pulse(f,1254,16)
    t.blink=pulse(f,1232,2.8)+pulse(f,248,3)
    return t
end

local function gusman(f)
    local t=lead(f,{{0,-15,1,0},{158,-16,5,2},{184,-12,13,1},{221,-8,21,2},{243,-21,0,-1},{304,-10,3,-3},{318,19,5,2},{433,-15,0,0},{459,-12,4,0},{699,-13,2,0},{722,-9,2,-3},{830,4,16,0},{861,8,-3,2},{898,7,0,2},{910,-12,0,0},{942,-19,0,-3},{1002,-16,0,1},{1030,22,5,2},{1053,18,7,3},{1073,15,4,4},{1131,-20,2,-3},{1154,-15,2,-2},{1167,20,-6,3},{1189,-15,7,1},{1317,-11,1,-2},{1351,-13,-1,2},{1386,-15,0,2},{1409,-23,2,1},{1427,-8,4,0},{1443,3,9,-2},{1462,-3,5,1},{1720,-4,3,0},{1732,-13,4,0},{1765,-18,4,0},{1784,-18,2,-4},{1797,-9,2,-3}})
    t.brow=.48*pulse(f,1050,15)+.44*pulse(f,1355,14)-.54*pulse(f,1460,24)+.86*ease(f,1725,1731)
    t.blink=ease(f,1426,1434)-ease(f,1720,1726)+pulse(f,1770,3)+pulse(f,1783,3)
    t.smile=-.22-.33*pulse(f,1063,37)-.52*ease(f,1390,1449)
    t.bx=12*ease(f,173,198)-12*ease(f,228,250)+2*pulse(f,1357,16)
    if f>=1715 then t.x=-.683 t.y=-.393 t.z=-.07 t.yaw=t.yaw-8 t.bz=-4*pulse(f,1770,5)-5*pulse(f,1783,5) end
    return t
end

function scene.base(k,f)
    if k=="M" then return marvin(f) end
    if k=="G" then return gusman(f) end
    if k=="A" then
        local t=lead(f,{{0,0,12,-2},{25,2,4,0},{43,18,1,0},{65,18,0,1},{81,-3,5,0},{112,-5,2,-1},{898,-6,6,0},{994,-5,-1,1},{1015,0,-2,1},{1085,-3,2,0},{1277,0,1,0},{1291,-3,4,0},{1305,5,9,0},{1312,9,2,0},{1318,10,-1,-1},{1325,19,0,-1},{1363,17,0,0},{1377,15,8,0},{1385,15,0,0}})
        t.blink=ease(f,1471,1477)
        return t
    end
    if k=="B" then
        local u=ease(f,356,386)-ease(f,407,425)+ease(f,1670,1696)
        local settle=pulse(f,1744,9)
        return {pitch=21-26*u+6*settle-4*ease(f,1744,1757),yaw=-5*u,roll=6*pulse(f,401,10)-2*u,brow=.34*u+.42*ease(f,1743,1754),gazeY=9-13*u,gazeX=-4*u,smile=.27+.36*u+.18*ease(f,1746,1757),blink=pulse(f,410,4)+pulse(f,1745,3)}
    end
    local v=aim.pair(f)
    if v and v.person==k then return aim.guest(v,f) end
    local a=ease(f,1488,1555)
    return {yaw=(k=="W" and 48 or k=="P" and -59 or 61)*a,pitch=-6+15*a,blink=a,brow=.42*pulse(f,631,8),bx=-6*a}
end
return scene
