local scene={
    version=1,title="A Mile a Day",["end"]=1690,
    actors=ordered{"M",{stand={.438,0,-27},idle="calm",strength=.79},"G",{stand={-.438,0,28},idle="still",strength=.82}},
    poses={count={shape="point",wrist={-.025,.029,.208},fwd={-.101,.99,.135},palm={.98,.06,.21},elbow={.76,-1,-.32}}},
    cameras={
        warning={.21,1.56,1.123,-.405,1.586,.047,36},
        pump={.081,1.121,1.542,.344,.958,.733,33},
        teacher={-.245,1.601,1.174,.398,1.55,.041,36},
        agency={0,1.51,2.966,0,1.435,0,51},
        doubtful={.283,1.63,1.149,-.394,1.604,.054,33},
        patience={-.275,1.539,1.236,.363,1.517,.02,38},
        noon={0,0,1,0,0,0,46},
        lesson={-.096,1.531,1.536,.376,1.486,.042,39},
        machine={from={.085,.035,1.225,.01,.013,0,55},to={0,.035,1.084,0,.012,0,54},curve="ease"},
        roll={0,1.38,4.15,0,1.352,-.54,41},
        bank={.192,1.28,4.39,.173,1.29,-.981,51},
        shoes="lua",
        desk={from={.286,1.352,3.064,0,1.327,-.415,48},to={0,1.456,2.644,0,1.311,-.454,51}},
        parade="lua",medal="lua",
        puzzled={.057,1.652,1.336,-.391,1.557,0,37},
        truth={-.236,1.61,1.105,.417,1.558,.069,29},
        personal={0,.071,1.044,.004,.01,0,55},
        wait={from={.216,1.591,1.277,-.414,1.562,.053,37},to={.206,1.58,1.064,-.407,1.59,.047,37},at=1341,over=49},
        leaving={-.17,1.263,-4.064,0,1.241,.01,45},
        home={from={-.178,1.532,1.492,.408,1.52,.062,36},to={.358,1.377,2.766,.388,1.365,.179,42},at=1608,over=36},fixed={.358,1.377,2.766,.388,1.365,.179,42}
    },
    shots={},
    moments={twelve=424,first=513,second=1252,blind=1658},
    subtitles={
        fired={"Marv, if they catch you","gooning again,","you're fired."},
        lesson={"It's 1 sentence.","When you get the urge,","take a walk."},
        class={"That's why I teach the class","on how not to goon."},
        mail={"I send a little reminder","to every desk."},
    cameras={"What about the guy","watching the security cameras?"},
        cleared={"You emptied the whole building","so nobody could catch you gooning."},
        mile={"A mile a day","keeps the witnesses away."}
    },
    actions={
        {"firstblink","M","blink",139,{width=1.4}},
        {"hislesson","G","hand",203,{side="L",pose="count",wrist={.042,.029,.208},rise=15,["until"]=222,fall=13}},
        {"sure","G","blink",286,{width=1.5}},
        {"instructor","M","hand",397,{side="R",pose="count",rise=19,["until"]=418,fall=14}},
        {"quite","M","blink",470},
        {"givetime","G","blink",1102},
        {"notice","G","blink",1259},
        {"caves","G","almost",1374},
        {"capitulate","G","blink",1382,{width=1.6}},
        {"heading","G","place",1485,{stand={0,-1.745,0}}},
        {"depart","G","walk",1590,{to={0,2.42},over=103,gait="walk"}},
        {"alibi","M","blink",1579,{width=1.3}}
    }
}
local function shot(id,f,who,cam,room,cap,hold)
    local visible=who=="MG" and {"M","G"} or who and {who} or array{}
    table.insert(scene.shots,{id=id,at=f,visible=visible,camera=cam,set=room or "room",subtitles=cap,hold=hold})
end
shot("risk",0,"G","warning")
shot("evidence",47,nil,"pump","room",nil,"The pump and the name on the desk identify the offense.")
shot("fired",76,"G","warning")
shot("expert",101,"M","teacher")
shot("sentence",170,"G","warning")
shot("walk",221,"MG","agency")
shot("why",308,"G","doubtful")
shot("watch",373,"M","patience")
shot("twelve",411,nil,"noon","clock")
shot("explain",439,"M","lesson")
shot("all",506,nil,"machine","mail",1040)
shot("money",577,nil,"roll","pay")
shot("team",634,nil,"roll","fraud")
shot("bypass",701,nil,"bank","lift")
shot("down",753,nil,"shoes","steps","high")
shot("flaw",812,"G","puzzled")
shot("vacant",857,nil,"desk","watch")
shot("champion",927,nil,"parade","street",1040)
shot("bells",971,nil,"medal","street",1040)
shot("gone",1061,nil,"roll","pay",nil,"Return to the same doorway long enough to see the last witness is gone.")
shot("scheme",1127,"G","warning")
shot("correction",1204,"M","truth")
shot("last",1238,"G","puzzled")
shot("invitation",1260,nil,"personal","mail",nil,"Read the same message, now addressed to Gus.")
shot("resolve",1290,"G","wait")
shot("answer",1450,"M","teacher")
shot("out",1486,"G","leaving","exit")
shot("saying",1570,"M","home","room",914)
shot("shutter",1659,nil,"fixed","shade",nil,"Let the blind meet the sill and leave the official excuse.")
function scene.camera(f,sh)
    local u=f-915
    if sh.camera=="parade" then
        local z=u*.044
        local a=ease(f,927,970)
        return {-.27+.237*a,1.37-.57*a,z+5.46-1.59*a},{0,1.527-.501*a,z},44
    elseif sh.camera=="medal" then
        local a=ease(f,971,1059)
        return {.053,.67+a*.49,u*.044+2.497},{0,1.185+a*.077,u*.044},40
    end
    local a=(f-753)/13
    return {a*.36+.526,1.326-a*.166,2.247},{a*.36,.607-a*.166,0},35
end
local function thought(f,row)
    local head,chin,x,y,brow,tilt,lean=keys(f,row)
    return {yaw=head,pitch=chin,gazeX=x,gazeY=y,brow=brow,roll=tilt,bx=lean}
end
function scene.base(k,f)
    if k=="G" then
        if f>=1485 then return {yaw=0,pitch=1,brow=-.05} end
        return thought(f,{
            {0,16,10,6,-12,-.31,0,4},{10,17,10,8,-12,-.3,0,4},{17,18,9,23,5,-.28,1,4},
            {29,26,0,22,1,-.12,1,3},{74,25,0,22,2,-.11,1,2},{93,25,3,22,3,.12,-2,4},
            {156,24,0,25,0,-.14,-2,2},{180,24,-1,25,-1,.36,-3,1},{202,25,1,23,0,.52,0,2},
            {243,23,0,23,0,.03,2,2},{275,24,2,23,0,.12,1,2},{321,25,-1,21,-1,.32,-4,2},
            {354,28,3,21,4,-.12,-3,4},{392,24,1,24,0,.06,-1,1},{465,3,13,-9,-19,.03,0,3},
            {576,3,13,-9,-18,.21,0,3},{602,4,1,-13,-4,.28,0,2},{829,7,1,-14,-2,.12,-2,3},
            {834,8,1,24,0,.18,-2,2},{848,26,-2,22,-2,.41,-3,2},{940,9,8,-5,-17,.06,-1,3},
            {1119,8,1,-9,0,.12,0,1},{1129,11,1,22,1,.36,0,1},{1140,25,-1,23,2,.39,2,1},
            {1191,26,2,23,4,-.15,3,4},{1252,26,0,24,1,.12,2,2},{1257,23,1,-20,-21,.3,0,2},
            {1274,1,15,-11,-15,.01,0,4},{1297,1,13,-12,-15,-.21,1,4},{1304,6,10,21,6,-.3,1,3},
            {1321,24,-3,23,-1,-.18,3,1},{1344,26,-2,22,0,-.14,2,1},{1353,25,-2,22,1,-.12,2,1},
            {1359,24,-1,-18,-16,-.13,2,1},{1376,7,8,-15,-15,.13,0,3},{1384,6,8,-17,-12,.22,0,3},
            {1392,7,8,23,4,.34,0,3},{1406,25,0,24,2,.21,-2,2},{1444,27,2,22,4,.28,-2,2},{1464,26,1,21,1,.17,0,1}})
    end
    return thought(f,{
        {0,-10,14,2,-16,-.11,0,1},{88,-11,14,1,-16,-.11,0,1},
        {95,-13,13,-23,9,-.07,0,2},{107,-24,0,-24,0,.09,1,1},{135,-25,1,-22,1,.02,1,1},
        {166,-23,-2,-24,0,.06,2,0},{255,-25,1,-22,0,-.1,2,1},{324,-25,2,-22,0,.1,2,2},
        {374,-24,-1,-23,1,.19,0,1},{392,-24,-2,-21,2,.1,-1,1},{399,-21,-4,6,6,.12,-1,1},
        {417,-6,-8,3,5,.08,1,1},{447,-8,-4,-18,-3,.01,0,1},{465,-23,-1,-23,0,.12,0,1},
        {489,-24,0,-21,0,-.04,1,3},{497,-22,0,-8,-18,.01,1,3},{515,-13,9,-7,-17,.02,1,3},
        {992,-2,7,5,-11,.03,-2,1},{1150,-24,1,-23,-2,.03,0,1},{1203,-24,0,-23,1,.13,-1,1},
        {1221,-25,2,-23,1,.04,-1,2},{1235,-25,1,-23,1,.07,-1,1},{1310,-21,3,-15,-7,.05,1,1},
        {1447,-24,0,-23,0,.02,0,1},{1473,-23,-2,-24,1,.07,1,1},{1502,-22,-1,-15,0,.06,0,1},
        {1565,-13,1,-16,0,.03,1,1},{1592,-12,1,-16,0,.06,1,1},{1600,-12,1,14,-12,.08,1,1},
        {1616,5,9,10,-14,.04,1,3},{1624,6,8,14,3,.17,1,2},{1638,13,0,13,0,.08,-1,2}})
end
return scene
