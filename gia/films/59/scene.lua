local b = require("blocking")

local function camera(lens)
    local e,a = lens[1],lens[2]
    return {e[1],e[2],e[3],a[1],a[2],a[3],lens[3]}
end

local LENS = {.24,1.712,.100}
local SEAT = {.80,1.25,.90}

--- Degrees left and up from straight ahead to a point, for eyes at a known place.
local function toward(eye,heading,to)
    local x,y,z = to[1]-eye[1],to[2]-eye[2],to[3]-eye[3]
    local left = (math.deg(math.atan(x,z))-heading+540)%360-180
    return {left,math.deg(math.atan(y,math.sqrt(x*x+z*z)))}
end

local scene = {
    version=1, title="Inside Job", ["end"]="line.rhyme.end+163",
    moments={
        lit="line.message.end-9", bang="line.put.start-30",land="line.put.start-19",dark="line.put.end+2",
        give="line.goon.start-6", shut="line.without.end+35", mop="line.without.end+68", out="line.without.end+76",
        one="line.digits.start+2", bolt="line.knew.end-9", drop="line.knew.end", slide="moment.drop+16", lock="line.refuse.end+17",
        leave="line.rhyme.end+2", brake="line.rhyme.end+42", fling="line.rhyme.end+74", back="line.rhyme.end+92"
    },
    actors=ordered{
        "M", {stand={-.20,.66,126},idle="calm"},
        "G", {stand={.52,1.72,8},idle="still"}
    },
    cameras={
        probe={1.60,1.52,.80,.06,1.57,.30,56},
        pair={.30,1.56,4.35,.25,1.52,.80,42},
        gus={-.66,1.64,.72,.50,1.585,1.62,38},
        marv={.33,1.64,2.20,-.10,1.60,.78,38},
        play={from={.24,1.555,1.18,.24,1.545,0,36},to={.24,1.555,1.04,.24,1.545,0,34},curve="ease"},
        lens=camera(b.LENS), proof=camera(b.PROOF),
        aim={1.60,1.50,.62,.10,1.47,.52,60},
        coin={.70,.115,.50,.345,.022,.565,40},
        good={.10,1.63,.22,.535,1.575,1.72,46},
        thanks={1.20,1.64,2.10,.185,1.60,.45,40},
        give={-1.35,1.50,2.72,.34,1.36,1.10,42},
        goon={-.34,1.655,.98,.635,1.585,1.375,38},
        without={.50,1.655,1.86,.135,1.60,.83,36},
        closet={.95,1.45,5.40,.95,1.45,0,42},
        out={from={1.40,1.60,2.20,1.44,1.585,0,31},to={1.27,1.60,2.20,1.33,1.585,.15,35},curve="ease"},
        seat={.15,1.42,.10,.87,1.21,.90,38},
        type={.30,1.47,.98,.24,1.475,0,40},
        knew={.60,1.59,1.89,-.09,1.60,.78,42},
        certain={.69,1.64,2.13,-.05,1.60,.78,37},
        slide={from={-.53,.32,1.45,-.718,.16,-.10,44},to={-.45,.19,1.44,.33,.052,.716,37},curve="ease",at="moment.slide-3",over=19},
        open={-.35,1.43,3.43,-.98,1.29,-.2,47},
        bottle={from={-.94,1.34,.72,-.94,1.245,-.96,17},to={-.94,1.31,.58,-.94,1.245,-.96,16},curve="ease"},
        vault={-.90,1.295,-3.20,-.90,1.355,.40,17},
        again={-.10,1.60,.28,.636,1.613,1.40,34},
        last={from={.24,1.63,2.36,-.25,1.566,.79,38},to={.18,1.63,2.18,-.25,1.60,.79,36},curve="ease",at="line.rhyme.start",over=69},
        curb={-.35,1.50,1.75,.15,1.44,-1.60,58},
        window={-.86,1.27,-17.20,.26,1.15,-16.16,37}
    },
    subtitles={
        help={"Thanks.","Help me break into the evidence vault."},
        message={"I did.","I left myself a message."},
        clarity={"Right after I goon,","I get about a minute","of perfect clarity."},
        goon={"So to get your lotion back,","you have to goon."},
        take={"Well?","Take your lotion."},
        refuse={"What for?","I just gooned."},
        rhyme={"I only know the code","to that door","when I don't need","my lotion anymore."}
    },
    shots={
        {id="probe",at=0,visible={"M"},camera="probe",set="hall"},
        {id="pair",at="line.congrats.start-2",visible={"M","G"},camera="pair",set="hall"},
        {id="help",at="line.help.start-2",visible={"M"},camera="marv",set="hall",subtitles=865},
        {id="inside",at="line.inside.start-2",visible={"G"},camera="gus",set="hall",subtitles=850},
        {id="lotion",at="line.lotion.start-3",visible={"M"},camera="marv",set="hall",subtitles=850},
        {id="who",at="line.who.start-3",visible={"G"},camera="gus",set="hall",subtitles=850},
        {id="message",at="line.message.start-2",visible={"M"},camera="marv",set="hall",subtitles=895},
        {id="play",at="moment.lit",visible=array{},camera="play",set="hall",subtitles=959},
        {id="morning",at="line.spare.start-6",visible={"M"},camera="lens",set="morning",subtitles="high"},
        {id="contents",at="word.spare.key",visible=array{},camera="proof",set="vault",subtitles=1040,hold="See the spare on its pin and the sealed bottle together."},
        {id="aim",at="line.spare.end+6",visible={"M"},camera="aim",set="hall"},
        {id="coin",at="moment.bang+7",visible=array{},camera="coin",set="hall"},
        {id="put",at="line.put.start-4",visible={"M"},camera="lens",set="morning",subtitles=995},
        {id="lower",at="line.put.end",visible={"M"},camera="aim",set="hall"},
        {id="good",at="line.good.start-3",visible={"G"},camera="good",set="hall",subtitles=815},
        {id="thanks",at="line.thanks.start-2",visible={"M"},camera="thanks",set="hall",subtitles=850},
        {id="ask",at="line.code.start-3",visible={"G"},camera="gus",set="hall",subtitles=850},
        {id="clarity",at="line.clarity.start-3",visible={"M"},camera="marv",set="hall",subtitles=850},
        {id="andthen",at="line.andthen.start-2",visible={"G"},camera="gus",set="hall",subtitles=850},
        {id="only",at="line.only.start-2",visible={"M"},camera="certain",set="hall",subtitles=870},
        {id="try",at="line.try.start-3",visible={"G"},camera="gus",set="hall",subtitles=850},
        {id="genius",at="line.genius.start-2",visible={"M"},camera="marv",set="hall",subtitles=850},
        {id="give",at="moment.give-7",visible={"M","G"},camera="give",set="hall",subtitles=1030},
        {id="goon",at="word.goon.back+9",visible={"G"},camera="goon",set="hall",subtitles=850},
        {id="without",at="line.without.start-4",visible={"M"},camera="without",set="hall",subtitles=850},
        {id="shut",at="line.without.end+6",visible={"M","G"},camera="closet",set="hall"},
        {id="wait",at="moment.shut+14",visible={"G","M"},camera="closet",set="hall"},
        {id="out",at="moment.out+13",visible={"M"},camera="out",set="hall"},
        {id="type",at="line.digits.start-5",visible={"M"},camera="type",set="hall",subtitles="high"},
        {id="ago",at="line.ago.start-5",visible={"G"},camera="seat",set="hall",subtitles=850},
        {id="knew",at="line.knew.start-2",visible={"M"},camera="knew",set="hall",subtitles="high"},
        {id="unlock",at="moment.bolt-2",visible=array{},camera="proof",set="vault",subtitles=1040},
        {id="slide",at="moment.drop+11",visible={"G"},camera="slide",set="hall"},
        {id="open",at="line.take.start-8",visible=array{},camera="open",set="hall",subtitles=1040},
        {id="bottle",at="line.take.start+11",visible=array{},camera="bottle",set="hall",subtitles=1040},
        {id="vault",at="word.take.take+8",visible={"M"},camera="vault",set="vault",subtitles=1040},
        {id="again",at="line.again.start-5",visible={"G"},camera="again",set="hall",subtitles=1040},
        {id="last",at="line.forever.start-3",visible={"M"},camera="last",set="hall",subtitles=1030},
        {id="leaves",at="line.rhyme.end+8",visible={"G","M"},camera="curb",set="street"},
        {id="fling",at="moment.fling-18",visible={"M"},camera="window",set="street"},
        {id="returns",at="moment.back-3",visible={"G","M"},camera="curb",set="street"}
    },
    base=b.base,
    actions={
        {"m_keys","M","look",0,{to={.24,1.42,.09},already=true}},
        {"m_back","M","look","word.hook.morning-3",{to={.24,1.56,.09},manner="turn"}},
        {"m_pad","M","look","shot.pair.start",{to={.24,1.50,.09},already=true}},
        {"m_gus","M","look","line.congrats.end-14",{to="G",manner="turn"}},
        {"m_face","M","look","shot.help.start",{to="G",already=true}},
        {"m_screen","M","look","word.message.myself+2",{to={52,-6},manner="turn"}},
        {"m_morning","M","look","shot.morning.start",{to=toward({.30,1.67,.72},186,LENS),already=true}},
        {"m_aim","M","look","shot.aim.start",{to={.26,1.42,.09},already=true}},
        {"m_lens","M","look","shot.put.start",{to=toward({.30,1.67,.72},186,LENS),already=true}},
        {"m_caught","M","look","shot.lower.start",{to={.24,1.555,.10},already=true}},
        {"m_thanks","M","look","shot.thanks.start",{to={.62,1.66,1.66},already=true}},
        {"m_reports","M","look","shot.ask.start",{to="G",already=true}},
        {"m_count","M","look","word.clarity.minute-4",{to={-5,5},manner="eyes"}},
        {"m_direct","M","look","line.clarity.end-2",{to="G",manner="turn"}},
        {"m_give","M","look","shot.give.start",{to="G",already=true}},
        {"m_supplies","M","look","word.goon.lotion+3",{to={48,1},manner="turn"}},
        {"m_clear","M","look","shot.without.start",{to="G",already=true}},
        {"m_closet","M","look","line.without.end-3",{to={38,-3},manner="sidelong"}},
        {"m_partner","M","look","shot.shut.start",{to="G",already=true}},
        {"m_ahead","M","look","shot.wait.start",{to={0,0},already=true}},
        {"m_knows","M","look","shot.out.start+8",{to={-25,-6},manner="turn"}},
        {"m_types","M","look","shot.type.start",{to={.24,1.40,.10},already=true}},
        {"m_knew","M","look","shot.knew.start",{to={.8,1.54,1.74},already=true}},
        {"m_bottle","M","look","shot.vault.start",{to=toward({-.86,1.69,1.24},184,b.BOTTLE),already=true}},
        {"m_for","M","look","line.refuse.start-7",{to={-23,0},manner="sidelong"}},
        {"m_shuts","M","look","line.refuse.end-13",{to={24,-10},manner="turn"}},
        {"m_last","M","look","shot.last.start",{to={-15,1},already=true}},
        {"m_door","M","look","word.rhyme.door-10",{to={-43,-5},manner="sidelong"}},
        {"m_policy","M","look","word.rhyme.when-5",{to={-15,1},manner="turn"}},

        {"m_works","M","feel",0,{mood="quizzical",strength=.28}},
        {"m_pleased","M","feel","line.help.start-4",{mood="warm",strength=.33}},
        {"m_admits","M","feel","shot.lotion.start",{mood="neutral"}},
        {"m_mine","M","nod","word.message.did+3",{strength=.45}},
        {"m_proud","M","feel","shot.message.start",{mood="proud",strength=.30}},
        {"m_plain","M","feel","shot.morning.start",{mood="neutral",over=1,life=0,["until"]="shot.aim.start"}},
        {"m_pro","M","feel","shot.aim.start",{mood="cold",strength=.45}},
        {"m_plain2","M","feel","shot.put.start",{mood="neutral",over=1,life=0,["until"]="shot.lower.start"}},
        {"m_respect","M","feel","shot.lower.start",{mood="doubt",strength=.26,over=8}},
        {"m_accepts","M","nod","word.thanks.you",{strength=.5}},
        {"m_memory","M","feel","shot.clarity.start",{mood="proud",strength=.35}},
        {"m_still","M","feel","shot.only.start",{mood="neutral"}},
        {"m_sure","M","nod","word.only.time+4",{strength=.45}},
        {"m_loyal","M","feel","shot.genius.start",{mood="affront",strength=.40}},
        {"m_resolve","M","feel","shot.give.start",{mood="cold",strength=.34}},
        {"m_stoic","M","blink","line.without.end+1",{rise=4,fall=6}},
        {"m_level","M","feel","shot.wait.start",{mood="neutral",over=1,life=0}},
        {"m_reason","M","feel","shot.knew.start",{mood="proud",strength=.25}},
        {"m_what","M","feel","line.refuse.start-7",{mood="quizzical",strength=.40}},
        {"m_polite","M","turn","word.refuse.for+2",{strength=.32}},
        {"m_certain","M","feel","shot.last.start",{mood="neutral",over=2}},
        {"m_final","M","nod","word.forever.good",{strength=.60}},
        {"m_blink","M","blink","word.rhyme.door+9",{rise=3,fall=5}},
        {"m_no","M","feel","word.rhyme.when",{mood="proud",strength=.32}},

        {"g_tired","G","feel",0,{mood="strain",strength=.27}},
        {"g_out","G","look",0,{to={.62,1.60,6},already=true}},
        {"g_turn","G","look","line.congrats.end-13",{to={-52,0},manner="turn"}},
        {"g_marv","G","look","shot.help.start",{to="M",already=true}},
        {"g_asks","G","feel","shot.inside.start",{mood="doubt",strength=.5}},
        {"g_slow","G","blink","shot.who.start+6",{rise=4,fall=6}},
        {"g_screen","G","look","shot.good.start",{to={.24,1.555,.10},already=true}},
        {"g_charmed","G","feel","shot.good.start",{mood="amused",strength=.48}},
        {"g_agrees","G","nod","word.good.good-1",{strength=.7}},
        {"g_practical","G","look","shot.ask.start",{to="M",already=true}},
        {"g_wants","G","feel","shot.ask.start",{mood="neutral"}},
        {"g_needs","G","feel","shot.andthen.start",{mood="quizzical",strength=.36}},
        {"g_helps","G","feel","shot.try.start",{mood="neutral"}},
        {"g_offered","G","look","shot.give.start",{to={.34,1.36,1.10},already=true}},
        {"g_takes","G","look","moment.give+18",{to="M",manner="turn"}},
        {"g_late","G","feel","word.goon.back",{mood="worry",strength=.40}},
        {"g_blinks","G","blink","word.goon.back+12",{rise=4,fall=6}},
        {"g_flat","G","feel","shot.shut.start",{mood="neutral"}},
        {"g_door","G","look","shot.shut.start",{to="M",already=true}},
        {"g_front","G","look","moment.shut+2",{to={0,0},manner="turn"}},
        {"g_rest","G","feel","shot.wait.start",{mood="strain",strength=.25}},
        {"g_doze","G","look","shot.wait.start",{to={0,-20},already=true}},
        {"g_sleep","G","blink","shot.wait.start",{rise=1,fall=4,["until"]="moment.mop+3"}},
        {"g_wakes","G","look","moment.mop+3",{to={0,2},manner="snap"}},
        {"g_starts","G","feel","moment.mop+2",{mood="alarm",strength=.45,over=4}},
        {"g_typed","G","look","shot.ago.start",{to=toward(SEAT,236,{-.15,1.66,.50}),already=true}},
        {"g_wronged","G","feel","shot.ago.start",{mood="affront",strength=.42}},
        {"g_finds","G","look","word.ago.ago+2",{to={0,-20},manner="turn"}},
        {"g_regret","G","feel","shot.again.start",{mood="doubt",strength=.50}},
        {"g_key","G","look","shot.again.start",{to={-8,-22},already=true}},
        {"g_again","G","look","word.again.quitting-2",{to=toward({.50,1.71,1.29},222,{-.15,1.68,.50}),manner="turn"}},
        {"g_home","G","feel","shot.leaves.start",{mood="strain",strength=.40}},
        {"g_down","G","look","shot.leaves.start",{to={0,-24},already=true}},
        {"g_sighs","G","blink","moment.brake+5",{rise=6,fall=8,["until"]="moment.brake+15"}}
    }
}

local walks = {
    shut={{"m_inside","M","walk","moment.shut-8",{to={1.46,-.416},keep=true,over=20}}},
    wait={{"m_out","M","walk","moment.out+7",{to={1.42,.115},via={{1.56,-.10}},over=26,leaving=true}}},
    leaves={{"g_walks","G","walk","shot.leaves.start+2",{to={-.61,.58},face=90,over=26,leaving=true}}}
}

local marks = {help="face",ask="face",put="morning",type="type",ago="seat",knew="face"}
local route = array{}
for _,shot in ipairs(scene.shots) do
    local mark = b.MARKS[marks[shot.id] or shot.id]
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
