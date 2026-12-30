local b = require("blocking")

--- One setup for each man while they talk. The camera is over the other one's shoulder.
local on_gus = {-.66,1.64,.72,.50,1.585,1.62,38}
local on_marv = {.33,1.64,2.20,-.10,1.60,.78,38}
local lens = {b.LENS[1][1],b.LENS[1][2],b.LENS[1][3],b.LENS[2][1],b.LENS[2][2],b.LENS[2][3],b.LENS[3]}
local peek = {b.PEEK[1][1],b.PEEK[1][2],b.PEEK[1][3],b.PEEK[2][1],b.PEEK[2][2],b.PEEK[2][3],b.PEEK[3]}

local LENS = {b.LENS[1][1],b.LENS[1][2],b.LENS[1][3]}
local PEEK = {b.PEEK[1][1],b.PEEK[1][2],b.PEEK[1][3]}
local WIFE = {.695,1.555,.04}
local NINE = {.80,1.75,.04}
local SEAT = {.80,1.25,.90}

--- Degrees left and up from straight ahead to a point, for eyes at a known place.
local function toward(eye,heading,to)
    local x,y,z = to[1]-eye[1],to[2]-eye[2],to[3]-eye[3]
    local left = (math.deg(math.atan(x,z))-heading+540)%360-180
    return {left,math.deg(math.atan(y,math.sqrt(x*x+z*z)))}
end

local scene = {
    version=1, title="Inside Job", ["end"]="line.rhyme.end+155",
    moments={
        take="line.cheat.start+8", drop="line.cheat.end+9", clunk="line.cheat.end+29", bang="line.cheat.end+47",
        land="line.cheat.end+58", lit="line.cheat.end+74",
        shut="line.hear.end+5", mop="line.wasnt.end+27", out="line.wasnt.end+33",
        tap="line.wife.start-2", one="line.wife.end+26", bolt="line.ago.start+4", slide="line.ago.end-1",
        four="line.beat.start+14",
        leave="line.rhyme.end+2", brake="line.rhyme.end+42", fling="line.rhyme.end+70", back="line.rhyme.end+87"
    },
    actors=ordered{
        "M", {stand={-.20,.66,126},idle="calm"},
        "G", {stand={.52,1.72,8},idle="still"}
    },
    cameras={
        probe={1.60,1.52,.80,.06,1.57,.30,56},
        pair={.30,1.56,4.35,.25,1.52,.80,42},
        gus=on_gus, marv=on_marv,
        rule={.24,1.555,1.10,.24,1.545,0,34},
        cheat={.36,1.62,2.35,-.08,1.54,.78,40},
        slot={.47,1.40,.66,.225,.955,.15,40},
        peek=peek,
        aim={1.60,1.50,.62,.10,1.47,.52,60},
        coin={.70,.115,.50,.345,.022,.565,40},
        good={.10,1.63,.22,.535,1.575,1.72,46},
        thanks={1.20,1.64,2.10,.185,1.60,.45,40},
        become={-1.35,1.50,2.72,.34,1.36,1.10,42},
        goon={-.34,1.655,.98,.635,1.585,1.375,38},
        without={.50,1.655,1.86,.135,1.60,.83,36},
        closet={.95,1.45,5.40,.95,1.45,0,42},
        mom={from={1.40,1.60,2.20,1.44,1.585,0,31},to={.98,1.60,2.24,1.04,1.585,.30,40},curve="ease",at="shot.mom.start+10",over=25},
        wife={from={.50,1.56,2.30,.86,1.50,.20,42},to={.46,1.56,2.34,.60,1.50,.20,42},curve="ease",at="moment.tap+3",over=20},
        seat={.15,1.42,.10,.87,1.21,.90,38},
        type={.30,1.47,.98,.24,1.475,0,40},
        slide={-.45,.17,1.45,.40,.055,.74,40},
        vault={-.90,1.295,-3.20,-.90,1.355,.40,17},
        beat={-.10,1.60,.28,.60,1.50,1.40,42},
        imhim={.42,1.64,2.00,-.06,1.61,.70,36},
        lens=lens,
        curb={-.35,1.50,1.75,.15,1.44,-1.60,58},
        window={-.86,1.27,-17.20,.26,1.15,-16.16,37}
    },
    shots={
        {id="probe",at=0,visible={"M"},camera="probe",set="hall"},
        {id="pair",at="line.tell.start-2",visible={"M","G"},camera="pair",set="hall"},
        {id="why",at="line.why.start-4",visible={"G"},camera="gus",set="hall",subtitles=850},
        {id="clear",at="line.clear.start-2",visible={"M"},camera="marv",set="hall",subtitles=850},
        {id="quit",at="line.quit.start-2",visible={"G"},camera="gus",set="hall",subtitles=850},
        {id="hequit",at="line.hequit.start-2",visible={"M"},camera="marv",set="hall",subtitles=850},
        {id="ask",at="line.code.start-2",visible={"G"},camera="gus",set="hall",subtitles=850},
        {id="talk",at="line.talk.start-2",visible={"M"},camera="marv",set="hall",subtitles=850},
        {id="rule",at="word.talk.1-2",visible=array{},camera="rule",set="hall",hold="The keypad states its rule and stays put so we can read it."},
        {id="try",at="line.try.start-3",visible={"G"},camera="gus",set="hall",subtitles=850},
        {id="insult",at="line.insult.start-2",visible={"M"},camera="marv",set="hall",subtitles=850},
        {id="key",at="line.insult.end+1",visible={"G"},camera="gus",set="hall",subtitles=850},
        {id="cheat",at="line.key.end+1",visible={"M","G"},camera="cheat",set="hall",subtitles=850},
        {id="slot",at="line.cheat.end+2",visible={"M"},camera="slot",set="hall"},
        {id="listen",at="moment.drop+9",visible={"M","G"},camera="peek",set="hall"},
        {id="aim",at="moment.clunk+7",visible={"M"},camera="aim",set="hall"},
        {id="coin",at="moment.bang+7",visible=array{},camera="coin",set="hall"},
        {id="morning1",at="line.put.start-7",visible={"M"},camera="lens",set="morning"},
        {id="lower",at="line.put.end",visible={"M"},camera="aim",set="hall"},
        {id="morning2",at="line.hi.start-2",visible={"M"},camera="lens",set="morning"},
        {id="good",at="line.hi.end-3",visible={"G"},camera="good",set="hall",subtitles=815},
        {id="thanks",at="line.thanks.start-2",visible={"M"},camera="thanks",set="hall"},
        {id="become",at="line.thanks.end+4",visible={"M","G"},camera="become",set="hall"},
        {id="goon",at="line.goon.start-3",visible={"G"},camera="goon",set="hall",subtitles=850},
        {id="without",at="line.without.start-2",visible={"M"},camera="without",set="hall",subtitles=850},
        {id="hear",at="line.hear.start-4",visible={"M","G"},camera="closet",set="hall"},
        {id="wait",at="line.wasnt.end+6",visible={"G","M"},camera="closet",set="hall"},
        {id="mom",at="line.mom.start-7",visible={"M"},camera="mom",set="hall"},
        {id="wife",at="line.wife.start-7",visible={"M","G"},camera="wife",set="hall"},
        {id="nine",at="line.wife.end-2",visible={"G"},camera="seat",set="hall"},
        {id="type",at="moment.one-7",visible={"M"},camera="type",set="hall"},
        {id="ago",at="moment.one+41",visible={"G"},camera="seat",set="hall"},
        {id="slide",at="line.ago.end-2",visible={"G"},camera="slide",set="hall"},
        {id="vault",at="line.imgood.start-15",visible={"M"},camera="vault",set="vault",subtitles=1040},
        {id="beat",at="line.beat.start-2",visible={"G"},camera="beat",set="hall"},
        {id="next",at="moment.four-4",visible={"M"},camera="type",set="hall"},
        {id="imhim",at="line.imhim.start-2",visible={"M"},camera="imhim",set="hall",subtitles=850},
        {id="last",at="line.higus.start-8",visible={"M","G"},camera="lens",set="hall"},
        {id="leaves",at="line.rhyme.end+6",visible={"G","M"},camera="curb",set="street"},
        {id="fling",at="line.rhyme.end+59",visible={"M"},camera="window",set="street"},
        {id="returns",at="line.rhyme.end+85",visible={"G","M"},camera="curb",set="street"}
    },
    base=b.base,
    actions={
        -- Marv tonight
        {"m_keys","M","look",0,{to={.24,1.42,.09},already=true}},
        {"m_low","M","look","word.hook.lives",{to={.24,1.02,.05},manner="turn"}},
        {"m_far","M","look","word.hook.had-2",{to={1.9,1.60,1.05},manner="turn"}},
        {"m_pad","M","look","shot.pair.start",{to={.24,1.50,.09},already=true}},
        {"m_gus","M","look","line.me.start-3",{to="G",manner="turn"}},
        {"m_face","M","look","shot.clear.start",{to="G",already=true}},
        {"m_key","M","look","shot.cheat.start",{to={.27,1.52,1.30},already=true}},
        {"m_rule","M","look","line.cheat.start+3",{to="G",manner="turn"}},
        {"m_slot","M","look","shot.slot.start",{to={.24,.95,.05},already=true}},
        {"m_hears","M","look","shot.listen.start",{to=PEEK,already=true}},
        {"m_aim","M","look","shot.aim.start",{to={.26,1.42,.09},already=true}},
        {"m_lens1","M","look","shot.morning1.start",{to=toward({.30,1.67,.72},186,LENS),already=true}},
        {"m_screen","M","look","shot.lower.start",{to={.24,1.555,.10},already=true}},
        {"m_lens2","M","look","shot.morning2.start",{to=toward({.30,1.67,.72},186,LENS),already=true}},
        {"m_thanks","M","look","shot.thanks.start",{to={.62,1.66,1.66},already=true}},
        {"m_grave","M","look","shot.become.start",{to="G",already=true}},
        {"m_closet","M","look","line.without.end-1",{to={38,-3},manner="sidelong"}},
        {"m_warns","M","look","shot.hear.start",{to="G",already=true}},
        {"m_ahead","M","look","shot.wait.start",{to={0,0},already=true}},
        {"m_bottle","M","look","shot.vault.start",{to=toward({-.86,1.69,1.24},184,{-.94,1.27,-.96}),already=true}},
        {"m_him","M","look","shot.imhim.start",{to=toward({.02,1.70,.76},60,{.49,1.70,1.37}),already=true}},
        {"m_lens3","M","look","shot.last.start",{to=toward({.30,1.67,.72},186,LENS),already=true}},

        {"m_works","M","feel",0,{mood="quizzical",strength=.35}},
        {"m_admits","M","feel","line.me.start-2",{mood="hurt",strength=.30}},
        {"m_blinks","M","blink","word.me.morning+6",{rise=4,fall=6}},
        {"m_recalls","M","feel","shot.clear.start",{mood="proud",strength=.30}},
        {"m_clear","M","nod","word.clear.clearly+3",{strength=.9}},
        {"m_denies","M","feel","line.hequit.end-14",{mood="affront",strength=.55,over=6}},
        {"m_beaten","M","feel","shot.talk.start",{mood="strain",strength=.55}},
        {"m_pad2","M","look","word.talk.he.1-3",{to={46,-4},manner="turn"}},
        {"m_loyal","M","feel","shot.insult.start",{mood="glare",strength=.55}},
        {"m_face2","M","look","shot.insult.start",{to="G",already=true}},
        {"m_shocked","M","feel","shot.cheat.start",{mood="affront",strength=.60}},
        {"m_calm1","M","feel","shot.listen.start",{mood="neutral",over=2}},
        {"m_pro","M","feel","shot.aim.start",{mood="cold",strength=.60}},
        {"m_plain1","M","feel","shot.morning1.start",{mood="neutral",over=1,life=0,["until"]="shot.lower.start"}},
        {"m_caught","M","feel","shot.lower.start",{mood="hurt",strength=.55,over=8}},
        {"m_plain2","M","feel","shot.morning2.start",{mood="neutral",over=1,life=0,["until"]="shot.good.start"}},
        {"m_pleased","M","feel","shot.thanks.start",{mood="warm",strength=.55}},
        {"m_resolve","M","feel","shot.become.start",{mood="cold",strength=.45}},
        {"m_dread","M","feel","line.goon.end-8",{mood="hurt",strength=.70,over=12}},
        {"m_steels","M","feel","shot.hear.start",{mood="strain",strength=.50}},
        {"m_level","M","feel","shot.wait.start",{mood="neutral",over=1,life=0}},
        {"m_sure","M","nod","word.mom.mom+2",{strength=.6}},
        {"m_polite","M","turn","word.imgood.good-2",{strength=.45}},
        {"m_shuts","M","look","line.imgood.end-2",{to={24,-10},manner="turn"}},

        -- Gus, on his way home since 11
        {"g_tired","G","feel",0,{mood="strain",strength=.32}},
        {"g_asks","G","feel","shot.why.start",{mood="doubt",strength=.60}},
        {"g_follows","G","feel","shot.quit.start",{mood="quizzical",strength=.45}},
        {"g_wants","G","feel","shot.ask.start",{mood="neutral"}},
        {"g_helps","G","feel","shot.try.start",{mood="quizzical",strength=.30}},
        {"g_offers","G","feel","shot.key.start",{mood="amused",strength=.25}},
        {"g_robbed","G","feel","moment.take+3",{mood="doubt",strength=.80,over=8}},
        {"g_waits","G","feel","shot.listen.start",{mood="neutral",over=2}},
        {"g_side","G","look","moment.clunk+1",{to={24,-3},manner="eyes"}},
        {"g_charmed","G","feel","shot.good.start",{mood="amused",strength=.60}},
        {"g_agrees","G","nod","word.good.good-1",{strength=.8}},
        {"g_warns","G","feel","shot.become.start",{mood="worry",strength=.55}},
        {"g_flat","G","feel","shot.hear.start",{mood="neutral"}},
        {"g_firm","G","nod","word.wasnt.going",{strength=.5}},
        {"g_rest","G","feel","shot.wait.start",{mood="strain",strength=.25}},
        {"g_starts","G","feel","moment.mop+2",{mood="alarm",strength=.45,over=4}},
        {"g_stares","G","feel","shot.wife.start",{mood="quizzical",strength=.55,over=8}},
        {"g_years","G","feel","shot.nine.start+12",{mood="hurt",strength=.55,over=8}},
        {"g_wronged","G","feel","shot.ago.start",{mood="affront",strength=.45}},
        {"g_regret","G","feel","shot.beat.start",{mood="hurt",strength=.50}},
        {"g_shakes","G","nod","word.beat.him",{strength=.6}},
        {"g_dead","G","feel","shot.last.start",{mood="neutral",over=1}},
        {"g_home","G","feel","shot.leaves.start",{mood="strain",strength=.40}},
        {"g_down","G","look","shot.leaves.start",{to={0,-24},already=true}},
        {"g_sighs","G","blink","moment.brake+5",{rise=6,fall=8,["until"]="moment.brake+15"}},
        {"g_out","G","look",0,{to={.62,1.60,6},already=true}},
        {"g_round","G","look","line.me.end-8",{to={-58,0},manner="turn"}},
        {"g_marv","G","look","shot.why.start",{to="M",already=true}},
        {"g_hears","G","look","shot.listen.start",{to=PEEK,already=true}},
        {"g_screen","G","look","shot.good.start",{to={.24,1.555,.10},already=true}},
        {"g_grave","G","look","shot.become.start",{to="M",already=true}},
        {"g_door","G","look","shot.hear.start",{to="M",already=true}},
        {"g_front","G","look","moment.shut+3",{to={0,0},manner="turn"}},
        {"g_doze","G","look","shot.wait.start",{to={0,-20},already=true}},
        {"g_sleep","G","blink","shot.wait.start",{rise=1,fall=4,["until"]="moment.mop+3"}},
        {"g_wakes","G","look","moment.mop+3",{to={0,2},manner="snap"}},
        {"g_passes","G","look","shot.wife.start+2",{to="M",manner="slow"}},
        {"g_wife","G","look","shot.nine.start",{to=toward(SEAT,236,WIFE),already=true}},
        {"g_nine","G","look","shot.nine.start+11",{to=toward(SEAT,236,NINE),manner="snap",eyes=8,lag=0,head=9,share=1,free=0}},
        {"g_typed","G","look","shot.ago.start",{to=toward(SEAT,236,{-.15,1.66,.50}),already=true}},
        {"g_beat","G","look","shot.beat.start",{to=toward({.50,1.71,1.29},222,{-.15,1.68,.50}),already=true}},
        {"g_lens","G","look","shot.last.start",{to=toward({-.09,1.70,1.93},176,LENS),already=true}}
    }
}

--- The walks, each after the mark it starts from.
local walks = {
    hear={
        {"m_back","M","walk","moment.shut-5",{to={1.46,-.46},keep=true,over=21}},
        {"g_back","G","walk","moment.shut+30",{to={.92,1.02},face=344,over=26}}
    },
    wait={
        {"m_out","M","walk","moment.out+7",{to={1.02,.50},via={{1.52,.34}},over=48,leaving=true}},
        {"m_on","M","walk","moment.tap+5",{to={.12,.55},over=42,leaving=true}}
    }
}

walks.leaves = {{"g_walks","G","walk","shot.leaves.start+2",{to={-.61,.58},face=90,over=26,leaving=true}}}

local marks = {
    pair="pair",why="why",slot="slot",listen="listen",aim="aim",lower="lower",thanks="thanks",become="become",hear="hear",wait="wait",
    nine="nine",type="type",slide="slide",vault="vault",beat="beat",next="type",imhim="imhim",morning1="morning",morning2="morning",good="good",last="last",leaves="leaves",returns="returns"
}
local route = array{}
for _,shot in ipairs(scene.shots) do
    local mark = b.MARKS[marks[shot.id] or ""]
    for _,who in ipairs{"M","G"} do
        local v = mark and mark[who]
        if v then
            local place = v[4] and {sit={v[1],v[2],v[3]},seat=v[4]} or {stand={v[1],v[2],v[3]}}
            route[#route+1] = {"at_"..shot.id.."_"..who,who,"place","shot."..shot.id..".start",place}
        end
    end
    for _,walk in ipairs(walks[shot.id] or {}) do route[#route+1] = walk end
end
for _,cue in ipairs(scene.actions) do route[#route+1] = cue end
scene.actions = route

return scene
