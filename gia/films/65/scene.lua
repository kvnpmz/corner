local scene={version=1,title="Going Twice",["end"]=1764,actors=ordered{
"M",{stand={.155,0,0},idle="still"},"G",{stand={.85,.12,-18},idle="calm"},"A",{stand={-.485,-.04,4},idle="still"},
"B",{sit={-.375,0,0},idle="calm"},"P",{sit={-.375,-1.26,0},idle="still"},"H",{sit={.375,0,0},idle="still"},"W",{sit={.375,-1.26,0},idle="calm"}
},moments={bang=1211,final=1698,knock=1634},cameras={},shots=array{},actions=array{}}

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
local scope={0,0,1.5,0,0,0,49}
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
shot("lamp",442,"",scope,"memory",1035)
shot("rail",485,"",scope,"memory",1035)
shot("rotor",525,"",scope,"memory",1035)
shot("cover",563,"P",patch,"past")
shot("retirement",595,"P",patch,"room")
shot("curtains",616,"M",marv)
shot("tonight",672,"G",gus)
shot("stick",690,"H",{.102,1.29,1.889,.334,1.001,.549,42},"room",1036)
shot("pride",727,"M",{.271,1.544,1.532,.155,1.414,0,38})
shot("bid",778,"G",{.631,1.538,1.771,.928,1.476,.123,42},nil,725)
shot("price",816,"A",{-.492,1.367,2.206,-.48,1.29,.149,35},nil,753)
shot("savings",848,"G",gus)
shot("week",898,"M",marv)
shot("dollar",936,"A","price",nil,753)
shot("knit",966,"B",mom,"room",1034)
shot("mother",991,"G",gus)
shot("once",1018,"A",{-.37,1.591,1.208,-.472,1.546,0,41},nil,1021)
shot("letters",1042,"M",shirt,nil,260)
shot("twice",1101,"G",gus)
shot("coupe",1132,"",pan({0,1.67,-2.11,0,1.31,-8.3,56},{-.04,1.62,-2.95,0,1.23,-8.68,53},1132,18),"street")
shot("stake",1174,"",{-.162,1.52,1.065,-.378,1.097,.339,36})
shot("shock",1211,"M",pan({.155,1.56,1.094,.155,1.527,0,36},{.155,1.444,1.124,.155,1.381,0,39},1221,15))
shot("holes",1242,"",{.006,2.25,.19,.006,3.65,0,65},"ceiling")
shot("sale",1264,"A",{-.756,1.76,1.31,-.592,1.52,0,44},nil,641)
shot("keys",1287,"A",{-.33,1.353,1.672,-.445,1.039,.431,42},nil,246)
shot("buyer",1310,"G",gus)
shot("answer",1348,"A",{-.374,1.586,1.344,-.437,1.505,0,43})
shot("waiting",1373,"M",{.373,1.533,1.235,.155,1.438,0,41})
shot("command",1390,"G",pan(gus,{.481,1.584,.937,.85,1.567,.12,38},1401,36))
shot("draw",1458,"M",{-.204,1.523,1.896,.075,1.404,.164,41})
shot("duck",1479,"W",{.376,1.267,.05,.375,1.135,-1.26,43},"room")
shot("swap",1497,"P",patch,"room")
shot("kick",1522,"M",shoes,nil,263)
shot("rhyme",1548,"M",{.161,1.572,1.65,.082,1.536,.194,34})
shot("alone",1624,"BPHW",hall,"room")
shot("flinch",1643,"G",{-.268,1.376,1.018,.128,1.214,.09,38},"room")
shot("glasses",1658,"B",{-.408,1.332,1.61,-.456,1.184,0,43},"room")
shot("blind",1684,"A",{-.621,1.795,1.594,-.558,1.671,.055,47})
shot("pat",1705,"BG",{-.109,1.327,1.852,-.141,1.142,.046,51},"room")
scene.subtitles={terms={"The highest bidder","gets Marv all evening,","and he's promised","not to goon."},alive={"Marv,","gooning is the only","reason you're alive."},clean={"Every time they had","a clean shot,","you were gooning."},vest={"You can keep your curtains.","You can keep your vest."},rest={"I goon by the window","and God does the rest."}}

local function lead(f,rows)
    local yaw,pitch,roll=keys(f,rows)
    local y,p=keys(f+6,rows)
    return {yaw=yaw,pitch=pitch,roll=roll,gazeX=(y-yaw)*.42+yaw*.26,gazeY=(p-pitch)*.41+pitch*.24}
end

local function marvin(f)
    local t=lead(f,{{0,-4,0,1},{51,1,0,1},{79,-11,2,-2},{110,-9,1,-2},{166,27,6,1},{215,13,24,1},{239,27,3,-3},{268,26,-3,-2},{319,26,-2,0},{339,-17,6,0},{361,3,9,3},{377,-6,6,2},{390,18,1,6},{615,21,2,-3},{644,20,-5,2},{688,2,0,0},{731,-6,6,0},{742,0,25,1},{754,0,27,3},{770,4,-4,0},{851,12,1,1},{898,26,1,-3},{927,17,2,0},{1020,0,4,0},{1061,0,25,0},{1100,0,15,0},{1197,13,0,-1},{1213,1,0,1},{1224,1,24,3},{1240,-3,29,-2},{1272,-23,0,1},{1369,22,1,2},{1440,25,1,3},{1461,0,0,0},{1478,-9,2,-3},{1512,11,0,1},{1540,0,6,1},{1552,2,0,-1},{1582,-4,-3,0},{1625,-4,-3,0}})
    t.smile=.08+.29*pulse(f,274,11)+.31*pulse(f,659,18)+.24*pulse(f,768,12)+.19*ease(f,1560,1600)
    t.brow=.54*pulse(f,385,15)+.43*pulse(f,1217,9)+.23*pulse(f,924,15)
    t.bx=4*pulse(f,744,10)+5*pulse(f,1236,16)
    t.blink=pulse(f,1214,2.8)+pulse(f,248,3)
    return t
end

local function gusman(f)
    local t=lead(f,{{0,-15,1,0},{158,-16,5,2},{184,-12,13,1},{221,-8,21,2},{243,-21,0,-1},{304,-10,3,-3},{318,19,5,2},{655,-13,2,0},{682,-9,2,-3},{763,4,16,0},{795,8,-3,2},{834,7,0,2},{851,-12,0,0},{883,-19,0,-3},{946,-16,0,1},{976,22,5,2},{998,18,7,3},{1017,15,4,4},{1090,-20,2,-3},{1113,-15,2,-2},{1129,20,-6,3},{1168,-15,7,1},{1300,-11,1,-2},{1334,-13,-1,2},{1371,-15,0,2},{1399,-23,2,1},{1417,-8,4,0},{1433,3,9,-2},{1452,-3,5,1},{1660,-4,3,0},{1708,-9,7,-3},{1763,-12,4,0}})
    t.brow=.48*pulse(f,994,15)+.44*pulse(f,1338,14)-.54*pulse(f,1450,24)
    t.blink=ease(f,1416,1424)-ease(f,1646,1652)+pulse(f,1709,3)+pulse(f,1732,4)
    t.smile=-.22-.33*pulse(f,1007,37)-.52*ease(f,1380,1439)
    t.bx=12*ease(f,173,198)-12*ease(f,228,250)+2*pulse(f,1340,16)
    if f>1641 then t.x=-.683 t.y=-.393 t.z=-.07 t.yaw=t.yaw-8 t.bz=-4*pulse(f,1720,6)-5*pulse(f,1733,5) end
    return t
end

function scene.base(k,f)
    if k=="M" then return marvin(f) end
    if k=="G" then return gusman(f) end
    if k=="A" then
        local t=lead(f,{{0,0,12,-2},{25,2,4,0},{43,18,1,0},{65,18,0,1},{81,-3,5,0},{112,-5,2,-1},{832,-6,6,0},{935,-5,-1,1},{957,0,-2,1},{1030,-3,2,0},{1263,0,1,0},{1277,-3,4,0},{1290,5,9,0},{1297,9,2,0},{1303,10,-1,-1},{1310,19,0,-1},{1348,17,0,0},{1362,15,8,0},{1370,15,0,0},{1679,-4,0,0},{1696,-16,-2,3}})
        t.blink=ease(f,1461,1467)
        return t
    end
    if k=="B" then
        local u=ease(f,356,386)-ease(f,407,425)+ease(f,1560,1610)
        return {pitch=21-26*u,yaw=-5*u,roll=6*pulse(f,401,10)-2*u,brow=.34*u,gazeY=9-13*u,gazeX=-4*u,smile=.27+.36*u,blink=pulse(f,410,4)}
    end
    local a=ease(f,1460,1490)
    return {yaw=(k=="W" and 36 or k=="P" and -6-53*ease(f,1525,1560) or 61)*a,pitch=-6+15*a,blink=(k=="W" and a or 0),brow=.42*pulse(f,577,8),bx=-6*a}
end
return scene
