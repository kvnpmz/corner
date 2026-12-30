local b = require("blocking")

--- The first frame, the principle and the last frame are the same picture.
local glass = {.05,1.42,1.40,-.03,1.0,-.10,58}

local scene = {
    version=1, title="Gooners Anonymous", ["end"]="line.rhyme.end+272",
    moments={
        door="line.poor.end+3", scope="line.poor.end+27", out="line.poor.end+45", bang="line.poor.end+54",
        buzz="line.years.start-11", off="line.director.start-42",
        stick="line.rhyme.end-12", first="line.rhyme.end+48", beams="line.rhyme.end+110", swap="line.rhyme.end+208"
    },
    marks={
        own={-1.60,1.21,.80}, ahead={.10,1.38,5.0}, crowd={.15,1.50,4.8}, palm={.235,.900,.250}, given={.10,1.00,.11},
        entrance={6.9,1.55,2.6}, screen={0,1.03,.69}, offer={-.15,.96,.15}, sheet={-.35,.86,.06}
    },
    poses={
        wide={shape="loose",wrist={-.420,.095,.160},fwd={-.74,.50,.45},palm={.42,.24,.87},elbow={-.6,-1,-.3}}
    },
    grips={
        press={shape="flat",wrist={.070,-.046,.032},fwd={-.89,.45,.02},palm={0,0,-1},elbow={.8,-1,.35},sink=.004},
        pat={shape="flat",wrist={-.078,-.034,.034},fwd={.90,.42,.04},palm={0,0,-1},elbow={.1,-.45,1},sink=.001}
    },
    props={
        mine={at="M.chest.R",spots={on={-.010,.124,.012},off={-.010,.118,.075}}},
        his={at="G.chest.R",spots={on={-.010,.124,.012},off={-.022,.116,.070}}},
        switch={at={.165,.825,.462},spots={knob={0,0,-.018}}}
    },
    actors=ordered{
        "M", {sit={-.345,-.239,0},seat=.26,idle="calm",rest={bx=-13}},
        "G", {sit={.345,-.239,0},seat=.26,idle="still",rest={bx=-13}},
        "D", {stand={.30,4.78,180},idle="calm"}
    },
    base=b.base,
    cameras={
        glass=glass,
        dash={.02,1.12,.52,-.345,1.078,-.20,50},
        gusnear={.045,1.12,.52,.345,1.078,-.20,50},
        gusout={.50,1.12,.52,.356,1.078,-.20,50},
        mychest={.02,1.12,.52,-.345,1.02,-.20,50},
        hischest={-.02,1.12,.52,.345,1.02,-.20,50},
        across={.62,1.22,-.05,6.9,1.45,2.6,34},
        scope="lua",
        window={-3.4,1.22,.50,-.94,1.80,-.14,38},
        phone={-.05,1.15,.34,0,1.03,.70,40},
        marvdark={.03,1.075,.42,-.345,1.055,-.19,47},
        gusdark={-.03,1.075,.42,.345,1.055,-.19,47},
        offer={.05,1.11,.63,-.25,1.01,-.10,54},
        radio={-.20,1.03,.06,.030,.735,.43,46},
        peel={.02,1.12,.52,-.345,.92,-.20,56},
        call={.15,1.13,.67,.195,1.02,-.15,57},
        hand={.03,1.08,.62,.318,.965,-.10,54},
        over={0,1.47,-3.7,0,1.52,5,27},
        near={.02,1.46,1.10,.00,1.50,4.7,57}
    },
    shots={
        {id="open",at=0,visible={"M","G"},camera="glass",set="street"},
        {id="gripe",at="line.anonymous.start-5",visible={"M"},camera="dash",set="street"},
        {id="watch",at="line.month.start-7",visible={"G"},camera="gusout",set="street"},
        {id="door",at="word.month.to-3",visible=array{},camera="across",set="street",hold="Nothing has moved at the black door for a month."},
        {id="luck",at="line.luck.start-5",visible={"M"},camera="dash",set="street"},
        {id="whoever",at="line.luck.end+5",visible={"G"},camera="gusnear",set="street"},
        {id="poor",at="line.poor.start-5",visible={"M"},camera="dash",set="street"},
        {id="opens",at="moment.door",visible=array{},camera="across",set="street"},
        {id="scope",at="moment.scope",visible=array{},camera="scope",set="street"},
        {id="bang",at="moment.out",visible={"M","G"},camera="window",set="street"},
        {id="night",at="line.lamp.start-8",visible={"M","G"},camera="glass",set="street"},
        {id="phone",at="moment.buzz-2",visible=array{},camera="phone",set="street"},
        {id="years",at="word.years.and-2",visible={"G"},camera="gusdark",set="street"},
        {id="quit",at="line.quit.start-4",visible={"M"},camera="marvdark",set="street"},
        {id="why",at="line.why.start-4",visible={"G"},camera="gusdark",set="street"},
        {id="claps",at="line.claps.start-4",visible={"M"},camera="marvdark",set="street"},
        {id="hugs",at="line.hugs.start-12",visible={"G"},camera="gusdark",set="street"},
        {id="offered",at="line.hugs.end+4",visible={"M","G"},camera="offer",set="street"},
        {id="radio",at="moment.off-9",visible={"G"},camera="radio",set="street"},
        {id="call",at="moment.off+9",visible={"M","G"},camera="call",set="street"},
        {id="peel",at="line.name.end+3",visible={"M"},camera="peel",set="street"},
        {id="reads",at="line.rhyme.end+26",visible={"G"},camera="hand",set="street"},
        {id="dark",at="line.rhyme.end+66",visible={"M","G"},camera="over",set="street"},
        {id="reveal",at="moment.beams",visible={"M","G","D"},camera="over",set="street"},
        {id="crowd",at="line.rhyme.end+158",visible={"D"},camera="near",set="street"},
        {id="chest",at="line.rhyme.end+194",visible={"M"},camera="mychest",set="street"},
        {id="pat",at="moment.swap",visible={"M","G"},camera="hischest",set="street"},
        {id="last",at="line.rhyme.end+232",visible={"M","G"},camera="glass",set="street"}
    },
    actions={
        -- Marv
        {"m_first","M","look",0,{to={-6,-3},already=true}},
        {"m_named","M","look","word.joined.marv+7",{to="screen",manner="turn"}},
        {"m_gripe","M","look","word.anonymous.supposed-4",{to="G",manner="turn",cheat=36}},
        {"m_mild","M","expression","word.anonymous.supposed",{values={brow=.55},hold=22}},
        {"m_luck","M","look","shot.luck.start",{to="G",manner="turn",cheat=36,already=true}},
        {"m_hopes","M","expression","line.luck.start+3",{values={brow=.75,smile=.15},hold=60}},
        {"m_poor","M","look","shot.poor.start",{to="entrance",manner="turn",already=true,cheat=24}},
        {"m_pity","M","feel","shot.poor.start-6",{mood="worry",strength=.8,["until"]="shot.opens.start"}},
        {"m_other","M","look","shot.bang.start",{to={-52,4},manner="turn",already=true}},
        {"m_turned","M","look","shot.night.start",{to="own",manner="turn",already=true}},
        {"m_back","M","look","line.quit.start-1",{to="G",manner="turn",cheat=28}},
        {"m_after","M","glance","word.quit.right",{values={gazeX=-7,gazeY=-4},hold=9}},
        {"m_asked","M","look","shot.claps.start",{to="G",manner="turn",cheat=28,already=true}},
        {"m_content","M","feel","line.claps.start-3",{mood="warm",strength=.5,over=14,["until"]="shot.hugs.start"}},
        {"m_club","M","look","word.claps.everybody-6",{to={6,4},manner="turn"}},
        {"m_looks","M","look","line.hugs.end+9",{to="offer",manner="turn"}},
        {"m_kind","M","look","line.manners.start-2",{to="G",manner="turn",cheat=14}},
        {"m_sheet","M","look","shot.peel.start",{to="sheet",manner="turn",already=true}},
        {"m_level","M","look","word.rhyme.out-6",{to="G",manner="turn",cheat=28}},
        {"m_stick","M","hand","moment.stick",{side="L",to="mine.on",grip="press",rise=10}},
        {"m_drop","M","hand","line.rhyme.end+8",{side="L",to="lap",rise=10}},
        {"m_ahead","M","look","line.rhyme.end+70",{to="ahead",manner="turn",already=true}},
        {"m_mine","M","hand","line.rhyme.end+202",{side="L",to="mine.on",grip="press",rise=10}},
        {"m_eyes","M","look","line.rhyme.end+192",{to="G.chest.R",manner="turn",already=true}},
        {"m_his","M","hand","moment.swap",{side="L",to="his.on",grip="pat",rise=0}},
        {"m_off","M","hand","moment.swap+5",{side="L",to="his.off",grip="pat",rise=4,arc=0}},
        {"m_on","M","hand","moment.swap+9",{side="L",to="his.on",grip="pat",rise=4,arc=0}},
        {"m_off2","M","hand","moment.swap+14",{side="L",to="his.off",grip="pat",rise=4,arc=0}},
        {"m_on2","M","hand","moment.swap+18",{side="L",to="his.on",grip="pat",rise=4,arc=0}},
        {"m_away","M","hand","shot.last.start",{side="L",to="lap",rise=0}},
        {"m_own","M","look","line.rhyme.end+232",{to="own",manner="turn",already=true}},

        -- Gus
        {"g_first","G","look",0,{to="screen",manner="turn",already=true}},
        {"g_marv","G","look","word.joined.marv-3",{to="M",manner="turn",cheat=14}},
        {"g_out","G","look","shot.watch.start",{to="entrance",manner="turn",already=true,cheat=42}},
        {"g_phone","G","look","shot.whoever.start",{to="screen",manner="turn",already=true}},
        {"g_him","G","look","line.desert.start-9",{to="M",manner="turn",cheat=36}},
        {"g_lotion","G","nod","word.desert.no+3",{strength=.6}},
        {"g_door","G","look","shot.bang.start",{to="entrance",manner="turn",already=true}},
        {"g_street","G","look","shot.night.start",{to={5,1},manner="turn",already=true}},
        {"g_lower","G","look","line.lamp.end+2",{to="M",manner="slow",cheat=10}},
        {"g_reads6","G","look","shot.years.start",{to="screen",manner="turn",already=true}},
        {"g_quit","G","look","word.years.havent-5",{to="M",manner="turn",cheat=28}},
        {"g_why","G","expression","line.why.start",{values={brow=.6},hold=20}},
        {"g_think","G","look","shot.hugs.start",{to={-21,-2},manner="turn",already=true}},
        {"g_hurt","G","feel","line.hugs.start-10",{mood="worry",strength=.55,["until"]="shot.radio.start"}},
        {"g_palm","G","look","word.hugs.nobody+2",{to="offer",manner="turn"}},
        {"g_dial","G","look","shot.radio.start",{to={0,-24},manner="turn",already=true}},
        {"g_heavy","G","feel","shot.call.start",{mood="hurt",strength=.42}},
        {"g_front2","G","look","shot.call.start",{to={4,-6},manner="turn",already=true}},
        {"g_given","G","look","shot.call.start+4",{to="given",manner="turn"}},
        {"g_phone2","G","look","shot.call.start+14",{to={7,-3},manner="turn"}},
        {"g_asks","G","look","line.name.start-8",{to="M",manner="turn",cheat=48}},
        {"g_reads","G","look","line.rhyme.end+20",{to="mine.on",manner="turn",already=true}},
        {"g_doubt","G","feel","line.rhyme.end+24",{mood="doubt",strength=.8,over=8}},
        {"g_open","G","hand","line.rhyme.end+48",{side="R",pose="open",wrist={.055,-.085,.300},fwd={.34,.16,.93},palm={.20,.95,-.24},rise=16}},
        {"g_down","G","look","line.rhyme.end+46",{to="palm",manner="turn"}},
        {"g_up","G","look","line.rhyme.end+62",{to="ahead",manner="snap"}},
        {"g_switch","G","hand","moment.beams-1",{side="R",to="switch.knob",grip="pinch",offset={0,-.002,-.0235},rise=20}},
        {"g_alarm","G","feel","moment.beams+3",{mood="alarm",strength=1,over=6}},
        {"g_back","G","settle","moment.beams+14",{values={bx=-4},rise=10}},
        {"g_let","G","hand","line.rhyme.end+156",{side="R",to="lap",rise=16}},
        {"g_front","G","look","line.rhyme.end+192",{to="crowd",manner="turn",already=true}},
        {"g_help","G","look","line.rhyme.end+246",{to="M",manner="turn",cheat=22}},
        {"g_plead","G","feel","line.rhyme.end+236",{mood="worry",strength=1.3,over=8}},

        -- The Director
        {"d_open","D","hand",0,{side="both",pose="wide",rise=0}},
        {"d_warm","D","feel",0,{mood="warm",strength=.7}},
        {"d_see","D","look","moment.beams",{to="G",already=true}},
        {"d_nod","D","nod","moment.beams+60",{strength=.7}}
    }
}

--- Through the binoculars, from Gus's eyes to the man's hat.
function scene.camera(f,shot)
    return vec(.40,1.14,-.05),b.aim(f),16.5
end

return scene
