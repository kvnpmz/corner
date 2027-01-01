local chase=require("chase")
local shots={}
local cameras={
    section="lua",road="lua",wheel="lua",
    portrait={-.148,1.66,2.551,.397,1.529,1.415,37},
    office={.185,1.643,2.582,-.375,1.55,1.403,38},
    check={-.302,1.632,2.449,.379,1.551,1.409,32},
    listen={.283,1.531,2.59,-.37,1.573,1.403,35},
    knob={.358,1.482,2.326,.319,1.181,1.814,38},
    lot={from={0,8.162,.46,0,0,0,63},to={0,8.822,.45,0,0,0,63},at=506,over=45},
    mine={from={1.48,-1.53,7.174,1.275,-1.732,1.421,49},to={1.91,-1.415,6.331,1.451,-1.761,1.44,51}},
    horn={1.592,-1.371,5.374,1.081,-1.454,1.45,52},
    spin={from={1.692,-.968,6.082,1.428,-1.19,1.416,53},to={1.829,-1.216,7.672,1.347,-1.636,1.435,50}},
    draw={1.15,1.43,3.361,.798,1.194,1.526,45},
    sight={.352,1.726,1.746,1.62,2.147,1.817,65},
    ring={5.64,5.23,7.26,6.75,5.65,2.335,37},
    court={1.178,1.476,2.525,.472,1.531,1.396,38},
    dock={-10.04,1.89,4.471,-10.1,1.132,-1.135,55},
    lift={-10.016,1.675,2.641,-10.1,1.359,-1.205,47},
    report={-10.003,1.623,0.665,-10.895,1.533,-.275,39}
}
local function cut(id,f,who,cam,set,h)
    local names=array{}
    for k in (who or ""):gmatch(".") do names[#names+1]=k end
    if not h and (cam=="office" or cam=="portrait" or cam=="listen" or cam=="court") then h=831 end
    shots[#shots+1]={id=id,at=f,visible=names,camera=cam,set=set or "road",subtitles=h}
end
cut("burglary",0,"GM","section","section",240)
cut("accusation",78,"G","office")
cut("privacy",114,"M","portrait")
cut("over",158,"G","listen")
cut("direction",232,"GM","section","section",240)
cut("experiment",294,"M","check")
cut("switch",322,"M","knob")
cut("lost",343,nil,"mine","section",240)
cut("leak",405,"M","portrait")
cut("weary",451,"G","office")
cut("painted",506,"MG","lot","plan",1016)
cut("proposal",594,"G","listen")
cut("alternative",641,"M","check")
cut("size",685,nil,"horn","section",1024)
cut("rooftop",750,"M","court")
cut("clear",784,"G","office","road",1036)
cut("raise",818,"M","draw","law")
cut("bang",841,"M","sight","law")
cut("chime",857,nil,"ring","law")
cut("weathervane",873,nil,"spin","section",240)
cut("destination",966,"M","court")
cut("reverse",998,nil,"dock","quay",1030)
cut("breaktime",1049,"M","portrait")
cut("parade",1101,"M","road","section",240)
cut("patient",1240,"M","wheel","ride")
cut("brake",1274,"M","road","section",240)
cut("hatch",1332,nil,"dock","quay")
cut("visitors",1359,nil,"lift","quay")
cut("custody",1421,nil,"dock","quay",1028)
cut("arrest",1463,"G","report","quay",820)
cut("credit",1525,"M","wheel","ride")
local s={version=1,title="Catch a Case",["end"]=1611,shots=shots,cameras=cameras,
    moments={mute=333,fire=851,clang=858,tune=1102,slam=1453},
    actors=ordered{"M",{stand={.429,1.39,-22},idle="calm"},"G",{stand={-.429,1.39,26},idle="still",tempo=.96}},
    subtitles={dig={"Marv, thieves are digging into our vault","to your goon music."},bass={"You park right over the vault.","They follow the bass from your radio."},
        paint={"Marv,","the city painted the parking space","around your car."},mobile={"I'm taking my goon break","around the block."},caught={"Both thieves just dug their way","into my prison van."},pace={"Slow down, Marv.","They're on foot."},rhyme={"I drop the bass.","They catch a case."}},
    actions={
        {"facecourt","M","place",712,{stand={.429,1.39,34}}},
        {"facegus","M","place",1031,{stand={.429,1.39,-22}}},
        {"listenin","G","place",1401,{stand={-10.85,-.313,23}}},
        {"marvblink","M","blink",141},{"low","G","blink",209},{"lookdown","M","blink",304},
        {"pity","G","blink",471},{"mused","M","blink",626},{"ruling","G","blink",790},
        {"recoil","M","blink",854},{"settled","M","blink",1025},{"charge","G","blink",1499}
    }}
function s.camera(f,shot)
    if shot.camera=="section" then
        local u=shot.id=="burglary" and ease(f,0,77) or 1-ease(f,207,292)
        local x=.384-.234*u
        local dist=14.21-1.08*u
        return vec(x,-.287,dist),vec(x,-.423,0),43
    end
    if shot.camera=="road" then
        local x=mix(-chase.travel(f),chase.rig(f),.63)+.083
        if f>1260 then x=mix(-8.62,-10.23,ease(f,1271,1310)) end
        return vec(x,-.423,14.84),vec(x,-.43,0),45
    end
    local car=chase.car(f)
    local e=car.pos+car.rot*vec(.145,1.164,.564)
    local t=car.pos+car.rot*vec(.367,1.081,-.141)
    return e,t,51
end
function s.base(k,f)
    local a,b,c,e,g,h
    if k=="M" then
        a,b,c,e,g,h=keys(f,{
        {0,-18,4,-18,-7,.05,1},{28,-11,11,3,-18,.02,2},{73,-16,5,-19,-4,.02,2},
        {109,-21,0,-22,1,.08,0},{130,-24,-1,-20,1,.22,-2},{156,-23,1,-21,0,.02,0},
        {198,-22,1,-18,0,0,0},{233,-4,14,-3,-18,.1,4},{286,-12,9,-14,-7,0,0},
        {309,-19,3,-22,1,.14,-2},{324,-16,9,-6,-13,.02,0},{338,-9,15,-5,-18,.01,1},
        {404,-12,11,-10,-12,0,-2},{413,-13,7,-23,4,.14,-1},{426,-23,-1,-22,2,.18,1},
        {465,-23,0,-20,1,.09,1},{568,-10,12,-19,-16,0,2},{631,-19,4,-18,2,.04,0},
        {653,-21,1,-23,2,.08,-2},{677,-12,-3,12,12,.14,1},{741,9,-8,22,10,.12,2},
        {767,14,-14,19,9,.2,-1},{788,18,-15,24,15,0,0},{811,30,-21,19,13,0,1},
        {848,35,-22,18,16,-.07,0},{857,37,-19,17,18,-.14,-3},{919,18,-9,16,1,0,1},
        {961,0,3,-19,-5,0,0},{983,-14,5,-22,-11,.16,0},{1010,-25,2,-20,1,.1,2},
        {1048,-22,0,-22,0,.02,1},{1073,-22,-2,-21,2,.16,0},{1097,-19,3,3,-13,0,-2}})
    else
        a,b,c,e,g,h=keys(f,{
        {0,5,12,1,-18,.09,0},{18,12,8,20,-4,.18,0},{41,24,-1,20,1,.18,1},{74,24,0,20,1,.14,0},
        {96,28,2,19,0,-.14,2},{123,25,1,23,2,.01,1},{167,25,-1,24,0,.15,0},{184,23,3,7,-18,0,1},
        {211,12,13,2,-12,-.17,3},{240,15,8,17,-7,0,2},{270,23,3,23,-3,.05,0},
        {434,24,-1,21,0,.01,0},{457,23,0,23,1,.14,-2},{482,19,8,9,-11,-.18,0},
        {511,7,19,2,-21,0,2},{591,19,8,21,2,0,1},{614,26,-1,22,1,.09,2},{636,28,2,22,1,-.18,0},
        {760,23,1,19,2,0,1},{786,27,-8,22,11,.15,0},{811,23,-4,20,3,.03,-1},
        {1459,13,5,21,4,.03,2},{1478,24,1,23,1,.32,1},{1494,24,2,21,-2,.08,0},{1518,25,-2,23,0,-.03,0}})
    end
    return {yaw=a,pitch=b,gazeX=c,gazeY=e,brow=g,roll=h,bx=1.2+2.4*pulse(f,k=="M" and 328 or 491,21)}
end
return s
