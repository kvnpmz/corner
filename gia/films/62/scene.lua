local b = require("blocking")

--- The first frame, the principle and the last frame are the same picture.
local glass = {.05,1.42,1.40,-.03,1.0,-.10,58}

local scene = {
    version=1, title="Gooners Anonymous", ["end"]="line.rhyme.end+269",
    moments={
        door="line.tonight.end+3", scope="line.tonight.end+27", out="line.tonight.end+45", bang="line.tonight.end+54",
        buzz="line.joined.start-14", anniversary="line.joined.end+6", off="line.claps.end+15",
        first="line.rhyme.end+55", beams="line.rhyme.end+118"
    },
    marks={
        own={-1.60,1.21,.80}, ahead={.10,1.38,5.0}, crowd={.37,1.50,4.5}, palm={.219,.944,.162},
        entrance={6.9,1.55,2.6}, screen={0,1.03,.69}, offer={-.15,.96,.15}, sheet={-.35,.73,.06},
        copy={.121,1.004,.702}, id={-.249,.957,.13}
    },
    poses={
        wide={shape="loose",wrist={-.420,.095,.160},fwd={-.74,.50,.45},palm={.42,.24,.87},elbow={-.6,-1,-.3}}
    },
    props={switch={at={.165,.825,.462},spots={knob={0,0,-.018}}}},
    actors=ordered{
        "M", {sit={-.345,-.239,0},seat=.26,idle="calm",rest={bx=-13}},
        "G", {sit={.345,-.239,0},seat=.26,idle="still",rest={bx=-13}},
        "D", {stand={.37,4.54,180},idle="calm"}
    },
    subtitles={mail={"Gooners Anonymous","mailed the Director","my 6 year award."}},
    base=b.base,
    cameras={
        glass=glass,
        dash={.02,1.12,.52,-.345,1.078,-.20,50},
        gusnear={.045,1.12,.52,.345,1.078,-.20,50},
        gusout={.50,1.12,.52,.356,1.078,-.20,50},
        paper={from={.153,1.162,.503,.121,.980,.686,67},to={.144,1.14,.523,.121,.981,.688,67}},
        across={.62,1.22,-.05,6.9,1.45,2.6,34},
        scope="lua",
        window={-3.4,1.22,.50,-.94,1.80,-.14,38},
        phone={-.019,1.14,.408,0,1.006,.698,35},
        marvdark={.03,1.075,.42,-.345,1.055,-.19,47},
        gusdark={-.03,1.075,.42,.345,1.055,-.19,47},
        offer={.05,1.11,.63,-.25,.967,-.10,54},
        radio={-.20,1.03,.06,.030,.735,.43,46},
        both={.055,1.183,.457,.077,1.002,.696,84},
        proud={.02,1.12,.52,-.283,.995,-.20,56},
        pass={-.041,1.05,.415,-.249,.957,.13,55},
        hand={.03,1.08,.62,.318,.965,-.10,54},
        over={0,1.47,-3.7,0,1.52,5,27},
        near={from={.34,1.34,2.04,.570,1.49,4.37,46},to={.38,1.39,2.38,.606,1.49,4.37,46}}
    },
    shots={
        {id="open",at=0,visible={"M","G"},camera="glass",set="street",subtitles=1040},
        {id="award",at="word.mail.mailed-4",visible=array{},camera="paper",set="street",subtitles=1040},
        {id="congrats",at="line.congrats.start-4",visible={"M"},camera="dash",set="street"},
        {id="never",at="line.never.start-4",visible={"G"},camera="gusnear",set="street"},
        {id="door",at="word.never.there+3",visible=array{},camera="across",set="street",hold="The anonymous black door Gus is watching stays closed."},
        {id="gripe",at="line.anonymous.start-5",visible={"M"},camera="dash",set="street"},
        {id="form",at="line.form.start-4",visible={"G"},camera="gusnear",set="street"},
        {id="print",at="word.form.name-2",visible=array{},camera="paper",set="street",subtitles=1040},
        {id="hugs",at="line.hugs.start-6",visible={"G"},camera="gusnear",set="street"},
        {id="offered",at="line.hugs.end+1",visible={"M","G"},camera="offer",set="street",subtitles=1040},
        {id="watch",at="line.tonight.start-6",visible={"G"},camera="gusout",set="street"},
        {id="opens",at="moment.door",visible=array{},camera="across",set="street"},
        {id="scope",at="moment.scope",visible=array{},camera="scope",set="street"},
        {id="bang",at="moment.out",visible={"M","G"},camera="window",set="street"},
        {id="night",at="line.lamp.start-8",visible={"M","G"},camera="glass",set="street"},
        {id="network",at="moment.buzz-2",visible=array{},camera="phone",set="street"},
        {id="caught",at="word.joined.joined-2",visible={"M"},camera="marvdark",set="street"},
        {id="phone",at="moment.anniversary",visible=array{},camera="phone",set="street",hold="Let us read the club and the anniversary on Marv's screen before Gus says the number."},
        {id="years",at="word.years.and-2",visible={"G"},camera="gusdark",set="street"},
        {id="quit",at="line.quit.start-4",visible={"M"},camera="marvdark",set="street"},
        {id="why",at="line.why.start-4",visible={"G"},camera="gusdark",set="street"},
        {id="claps",at="line.claps.start-4",visible={"M"},camera="marvdark",set="street"},
        {id="radio",at="moment.off-9",visible={"G"},camera="radio",set="street"},
        {id="compare",at="moment.off+9",visible=array{},camera="both",set="street",hold="Keep both gold seals and both dates still while Gus works out what to ask."},
        {id="ask",at="word.name.put-7",visible={"G"},camera="gusdark",set="street"},
        {id="answer",at="line.name.end+3",visible={"M"},camera="proud",set="street",subtitles="high"},
        {id="member",at="line.rhyme.end+1",visible={"M"},camera="pass",set="street"},
        {id="reads",at="line.rhyme.end+29",visible={"G"},camera="hand",set="street"},
        {id="dark",at="line.rhyme.end+78",visible={"M","G"},camera="over",set="street"},
        {id="reveal",at="moment.beams",visible={"M","G","D"},camera="over",set="street"},
        {id="crowd",at="moment.beams+47",visible={"D"},camera="near",set="street"},
        {id="last",at="line.rhyme.end+210",visible={"M","G"},camera="glass",set="street"}
    },
    actions={
        {"m_first","M","look",0,{to={-6,-3},already=true}},
        {"m_hears","M","look","word.mail.anonymous+4",{to="copy",manner="sidelong"}},
        {"m_polite","M","look","shot.congrats.start",{to="G",manner="turn",cheat=36,already=true}},
        {"m_praise","M","nod","word.congrats.gus",{strength=.45}},
        {"m_mild","M","expression","word.anonymous.supposed",{values={brow=.55},hold=22}},
        {"m_looks","M","look","shot.offered.start+2",{to="offer",manner="turn"}},
        {"m_kind","M","look","line.manners.start-2",{to="G",manner="turn",cheat=18}},
        {"m_other","M","look","shot.bang.start",{to={-52,4},manner="turn",already=true}},
        {"m_turned","M","look","shot.night.start",{to="own",manner="turn",already=true}},
        {"m_buzz","M","look","moment.buzz+14",{to="screen",manner="slow"}},
        {"m_blink","M","blink","word.joined.wifi+6",{width=.68}},
        {"m_back","M","look","line.quit.start-1",{to="G",manner="turn",cheat=28}},
        {"m_after","M","glance","word.quit.right",{values={gazeX=-7,gazeY=-4},hold=9}},
        {"m_asked","M","look","shot.claps.start",{to="G",manner="turn",cheat=28,already=true}},
        {"m_content","M","feel","line.claps.start-3",{mood="warm",strength=.5,over=14,["until"]="shot.radio.start"}},
        {"m_club","M","look","word.claps.everybody-6",{to={6,4},manner="turn"}},
        {"m_sheet","M","look","shot.answer.start",{to="sheet",manner="turn",already=true}},
        {"m_level","M","look","word.rhyme.out-6",{to="G",manner="turn",cheat=28}},
        {"m_ahead","M","look","line.rhyme.end+70",{to="ahead",manner="turn",already=true}},
        {"m_own","M","look","shot.last.start+21",{to="own",manner="turn"}},

        {"g_first","G","look",0,{to="M",manner="turn",cheat=14,already=true}},
        {"g_mail","G","look","word.mail.mailed-16",{to="copy",manner="turn"}},
        {"g_disbelief","G","look","shot.never.start",{to="M",manner="turn",cheat=36,already=true}},
        {"g_out","G","look","word.never.in-6",{to="entrance",manner="turn",cheat=42}},
        {"g_blunt","G","look","shot.form.start",{to="M",manner="turn",cheat=36,already=true}},
        {"g_copy","G","look","word.form.got-3",{to="copy",manner="turn"}},
        {"g_think","G","look","shot.hugs.start",{to={-21,-2},manner="turn",already=true}},
        {"g_hurt","G","feel","line.hugs.start-10",{mood="worry",strength=.55,["until"]="shot.watch.start"}},
        {"g_palm","G","look","word.hugs.nobody+2",{to="offer",manner="turn"}},
        {"g_watch","G","look","shot.watch.start",{to="entrance",manner="turn",already=true,cheat=42}},
        {"g_door","G","look","shot.bang.start",{to="entrance",manner="turn",already=true}},
        {"g_street","G","look","shot.night.start",{to={5,1},manner="turn",already=true}},
        {"g_lower","G","look","line.lamp.end+2",{to="M",manner="slow",cheat=10}},
        {"g_reads6","G","look","shot.years.start",{to="screen",manner="turn",already=true}},
        {"g_quit","G","look","word.years.havent-5",{to="M",manner="turn",cheat=28}},
        {"g_why","G","expression","line.why.start",{values={brow=.6},hold=20}},
        {"g_dial","G","look","shot.radio.start",{to={0,-24},manner="turn",already=true}},
        {"g_heavy","G","feel","shot.compare.start",{mood="hurt",strength=.42}},
        {"g_phone","G","look","shot.compare.start",{to="screen",manner="turn",already=true}},
        {"g_again","G","look","line.name.start-8",{to="copy",manner="turn"}},
        {"g_asks","G","look","shot.ask.start",{to="M",manner="turn",cheat=28}},
        {"g_reads","G","look","line.rhyme.end+20",{to="id",manner="turn",already=true}},
        {"g_doubt","G","feel","line.rhyme.end+24",{mood="hurt",strength=.94,over=8}},
        {"g_open","G","hand","line.rhyme.end+52",{side="R",pose="open",wrist={.055,-.105,.300},fwd={.35,.48,.82},palm={.28,.79,-.59},rise=16}},
        {"g_down","G","look","line.rhyme.end+43",{to="palm",manner="turn"}},
        {"g_up","G","look","moment.first+6",{to="ahead",manner="snap"}},
        {"g_switch","G","hand","moment.beams-1",{side="R",to="switch.knob",grip="pinch",offset={0,-.002,-.0235},rise=20}},
        {"g_alarm","G","feel","moment.beams+3",{mood="alarm",strength=1,over=6}},
        {"g_back","G","settle","moment.beams+14",{values={bx=-4},rise=10}},
        {"g_let","G","hand","moment.beams+43",{side="R",to="lap",rise=16}},
        {"g_front","G","look","shot.last.start-5",{to="crowd",manner="turn",already=true}},
        {"g_help","G","look","shot.last.start+12",{to="M",manner="turn",cheat=22}},
        {"g_plead","G","feel","shot.last.start+5",{mood="worry",strength=1.3,over=8}},

        {"d_open","D","hand",0,{side="L",pose="wide",rise=0}},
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
