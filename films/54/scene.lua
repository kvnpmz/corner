local cut=require("cut")
local phone={at={0,-.086,0},box={.084,.172,.014}}
local scene={
    version=1,title="Clean History",["end"]="line.family.end+252",
    moments={ping=600,click=1692,leave=1747,shut=1588,brass=1548},
    actors=ordered{
        "M",{sit={-.326,-.075,6},idle="calm"},
        "G",{stand={.305,.125,-6},idle="still"},
        "B",{sit={0,3.095,180},idle="calm"},
        "H",{sit={-1.11,1.66,90},idle="still"},
        "S",{sit={1.11,1.18,-90},idle="still"},
        "D",{stand={-1.078,3.91,157},idle="still"}
    },
    marks={cheek={.213,1.757,.242},salute={.695,1.701,.146},host={.887,1.701,.215},receiving={.305,1.766,.125},plate={0,.803,2.495}},
    manners={reader={eyes=4,lag=2,head=11,share=.57,free=0,body=.06,twist=6,dip=1}},
    grips={
        read={shape="slab",wrist={.0063,-.146,.0477},fwd={-.24,.92,0},palm={.06,0,-1},flip={-1,1,1},elbow={.35,-1,.41},sink=.0045},
        readerleft={shape="slab",wrist={.034,-.141,.046},fwd={-.39,.92,0},palm={0,0,-1},flip={-1,1,1},elbow={.35,-1,.41},sink=.0045},
        scroll={shape="point",wrist={.135,-.07,-.078},fwd={-.88,.42,.322},palm={0,-.45,.85},flip={-1,1,1},sink=.004},
        pull={shape="hold",wrist={-.106,-.095,.086},fwd={.716,.623,-.317},palm={.075,-.33,-.884},flip={1,1,1},sink=.004},
        take={shape="slab",wrist={-.103,-.103,-.047},fwd={.69,.71,0},palm={0,0,1},flip={-1,1,1},sink=.0045},
        pick={shape="slab",wrist={.021,.129,.051},fwd={-.12,-1,0},palm={0,0,-1},flip={-1,1,1},sink=.0045},
        hover={shape="loose",wrist={.01,.21,.233},fwd={-.04,-1,-.06},palm={0,0,-1},flip={-1,1,1},sink=.0045},
        present={shape="slab",wrist={.011,.174,.051},fwd={-.04,-1,0},palm={0,0,-1},flip={-1,1,1},sink=.0045}
    },
    surfaces={table={0,1.525,1.46,2.4,.745}},
    props={
        bolt={at={-1.63,1.127,4.266},turn={0,180,0},set="room",spots={lever={.22,-.028,.074}}},
        fedora={at="H.brow",turn={6,0,5},by="brim",spots={brim={0,-.034,.103},edge={-.105,.01,.109}},set="room"},
        black={at={.055,1.43,.564},turn={20,-15,2},set="room",solid=phone},
        white={at={-.334,.769,2.478},turn={-90,172,0},set="room",solid=phone,spots={low={-.01,-.031,-.008},high={-.01,.024,-.008}}},
        steel={at={.31,.777,2.488},turn={0,7,0},set="room",solid={at={0,-.021,.01},box={.229,.042,.113}},spots={handle={-.061,.018,.025},heel={-.093,.037,.063}}},
        fork={at="lua",set="room",solid={at={0,-.035,0},box={.016,.18,.018}}}
    },
    cameras=cut.cameras(),shots=cut.shots(),actions=require("action"),
    subtitles={invent={"When you read mine,","make something up."},locked={"He locked us in.","Says 1 of his goons is a fed."},toast={"1 man goons","and 1 man cleans."}}
}

function scene.prop(name,f)
    if name=="fork" then
        local lift,clink,drop=keys(f,{{0,0,0,0},{579,0,0,0},{591,1,0,0},{600,1,1,0},{605,1,.46,0},{613,1,0,0},{631,0,0,0},{714,0,0,0},{731,.55,0,0},{746,0,0,1}})
        local spin=math.min(f,667)*.14
        local rest=vec(.088+.008*cos(spin),.923+.006*sin(spin),2.551+.006*sin(spin))
        local raised=mix(rest,vec(.103,1.026,2.481),lift)+vec(-.003,-.0296,-.011)*clink
        local dir=norm(mix(vec(-.47,-.8,-.37),vec(.11,-.69,-.72),lift))
        local spinmat=align(dir,{0,0,1})
        local flat=align({0,0,-1},{1,-.32,0})
        return mix(raised,vec(.159,.756,2.666),drop)+vec(.0,.041,.038)*sin(drop*math.pi),slerp(spinmat,flat,drop)
    end
end

function scene.base(key,f)
    if key=="G" then
        local whisper=ease(f,153,218)-ease(f,597,619)
        local lower=ease(f,799,826)-ease(f,834,867)
        local greeting=ease(f,1327,1346)-ease(f,1372,1397)
        local first=pulse(f,1352,9)
        local second=pulse(f,1373,9)
        local space=ease(f,1380,1396)-ease(f,1404,1425)
        local waist=ease(f,1375,1384)-ease(f,1402,1421)
        local turn=-2*(1-ease(f,153,211))-ease(f,588,614)-4*ease(f,658,711)+5*ease(f,779,816)+11*ease(f,1403,1425)
        return {hips=turn+16*waist-3*(ease(f,153,218)-ease(f,648,696))-4.5*lower,x=-.106*space,bz=5*space+16*whisper+7*lower-5*greeting,bx=-3*(ease(f,589,613)-ease(f,648,696))-3*whisper-2*lower+4*greeting-4*space,roll=-5*whisper+5*first-6*second}
    elseif key=="M" then
        local complaint=ease(f,1118,1169)-ease(f,1207,1290)
        local ask=ease(f,222,255)-ease(f,578,617)
        local change=ease(f,815,836)-ease(f,841,874)
        return {bz=-12*complaint-5*ask-9*change,bx=-1*complaint-2*change}
    elseif key=="D" then
        return {bx=10*ease(f,1537,1545)}
    elseif key=="B" then
        local kiss=pulse(f,1353,11)+pulse(f,1372,11)
        local near=ease(f,1333,1346)-ease(f,1373,1388)
        local bundle=ease(f,1378,1393)-ease(f,1400,1418)
        local lift=ease(f,1385,1393)-ease(f,1394,1398)
        local side=ease(f,1356,1369)-ease(f,1376,1391)
        return {x=-.025*kiss+.083*near-.087*pulse(f,1353,8)-.086*pulse(f,1372,8)+.108*pulse(f,1362,6)+.179*bundle+.118*lift+.093*ease(f,1428,1462),z=.251*side+.079*bundle-.083*pulse(f,1353,9),bx=5*near+6*kiss+24*bundle+28*lift,bz=5*kiss-4*bundle,roll=7*pulse(f,1353,10)-6*pulse(f,1372,10)}
    end
end

scene.camera=cut.camera
return scene
