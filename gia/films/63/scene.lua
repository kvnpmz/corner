local b = require("blocking")

local scene = {
    version=1, title="Question 2", ["end"]="line.rhyme.end+221",
    moments=b.moments,
    marks={
        inside={0,.815,-.860}, latch={-1.37,1.02,-.62}, gone={-1.99,1.10,.58}, page={.012,.764,-.395}, lens={.75,1.34,.49}
    },
    base=b.base,
    gaits={
        shuffle={speed=.98,step=.19,lift=.045,bob=.008,sway=.014,swing=.05,lean=1,crouch=.008},
        amble={speed=.71,step=.34,lift=.055,bob=.011,sway=.018,swing=.10,lean=1.2,crouch=.012}
    },
    actors=ordered{
        "M", {sit=b.MARV,seat=.46,idle="calm",rest={bx=-9}},
        "G", {stand=b.GUS,idle="still"},
        "K", {sit=b.CHAIR,seat=.46,idle="still"},
        "R", {stand={-1.52,-.24,0},idle="still"}
    },
    cameras={
        table={-.03,1.66,3.44,-.05,1.20,-.60,54},
        listens={-.38,1.54,-.73,.76,1.46,-.02,42},
        gus={-.38,1.59,.46,.76,1.48,-.02,44},
        marv={.40,1.34,.60,-.84,1.13,.08,38},
        page={-.44,1.52,.03,.76,1.296,-.005,50},
        writes={.838,1.600,.045,.470,1.142,.022,44},
        keith={.05,1.46,.92,0,1.13,-1.20,37},
        lamp={.26,1.24,-1.10,-.78,1.13,.10,40},
        answers={-.16,1.43,.14,0,1.015,-1.38,38},
        mirror={.75,1.34,.49,-1.15,1.27,.055,51},
        inside={-1.36,1.04,-.24,-1.36,.03,.035,32},
        blyat={-.02,1.60,.86,-1.50,1.42,-.17,37},
        book={0,1.74,.16,0,1.39,-2.40,49},
        rhyme={from={.75,1.34,.49,-1.15,1.27,.055,51},to={.64,1.31,.46,-1.15,1.26,.064,43},curve="linear"},
        desk={.02,1.28,.105,.00,.966,-.75,59},
        car={.30,1.24,4.90,.24,1.60,0,40}
    },
    shots={
        {id="open",at=0,visible={"M","G","K"},camera="table",set="room"},
        {id="walk",at="word.open.walk-3",visible={"G"},camera="gus",set="room"},
        {id="goon",at="line.goon.start-3",visible={"M"},camera="marv",set="room",subtitles=1040},
        {id="after",at="line.after.start-3",visible={"G"},camera="gus",set="room"},
        {id="tomorrow",at="line.tomorrow.start-3",visible={"M"},camera="marv",set="room",subtitles=1040},
        {id="tonight",at="line.tonight.start-9",visible={"G"},camera="gus",set="room"},
        {id="two",at="line.two.start-3",visible={"M"},camera="marv",set="room",subtitles=1040},
        {id="page",at="line.nobody.start-13",visible={"G"},camera="page",set="room",subtitles=1040},
        {id="copy",at="line.copy.start-3",visible={"M","G","K"},camera="table",set="room"},
        {id="lunch",at="line.lunch.start-4",visible={"K"},camera="keith",set="room"},
        {id="where",at="line.where.start-11",visible={"M"},camera="lamp",set="room"},
        {id="meeting",at="line.where.end+2",visible={"K"},camera="answers",set="room"},
        {id="about",at="line.about.start-2",visible={"M"},camera="lamp",set="room"},
        {id="next",at="line.about.end+1",visible={"K"},camera="answers",set="room"},
        {id="writes",at="line.next.end+1",visible=array{},camera="writes",set="room"},
        {id="honest",at="line.honest.start-3",visible={"M"},camera="lamp",set="room"},
        {id="spell",at="line.honest.end+2",visible={"K"},camera="answers",set="room"},
        {id="hopes",at="line.spell.end-8",visible={"G"},camera="listens",set="room"},
        {id="sounds",at="line.sounds.start+4",visible={"M"},camera="lamp",set="room"},
        {id="yes",at="line.sounds.end+2",visible={"K"},camera="answers",set="room"},
        {id="eat",at="line.yes.end+3",visible={"G"},camera="listens",set="room"},
        {id="mirror",at="line.eat.end+4",visible={"M","K"},camera="mirror",set="room"},
        {id="inside",at="moment.land-1",visible=array{},camera="inside",set="room",hold="Hold the 3 crosses, the next face and the book so all 3 clues can be read."},
        {id="blyat",at="line.blyat.start-7",visible={"R"},camera="blyat",set="room"},
        {id="book",at="line.blyat.end+5",visible={"G"},camera="book",set="room"},
        {id="rhyme",at="line.rhyme.start-5",visible={"M","K"},camera="rhyme",set="room"},
        {id="desk",at="line.rhyme.end+5",visible={"M"},camera="desk",set="desk"},
        {id="car",at="line.rhyme.end+95",visible={"G"},camera="car",set="drive"},
        {id="dawn",at="line.rhyme.end+168",visible={"G"},camera="car",set="dawn"}
    },
    actions={
        {"g_end","G","place","shot.mirror.start",{stand={.20,-1.32,-6}}},
        {"k_up","K","place","shot.mirror.start",{stand={-1.52,-1.27,0}}},
        {"k_in","K","walk","line.long.start+5",{to=b.STOP,face=0,gait="amble"}},
        {"k_on","K","walk","line.ten.end+44",{to=b.NEAR,face=0,gait="shuffle"}},
        {"k_turns","K","place","shot.rhyme.start",{stand={-1.52,-.32,55}}},
        {"r_turned","R","place","shot.blyat.start",{stand={-1.52,-.32,55}}},
        {"m_desk","M","place","shot.desk.start",{sit={0,-1.42,0},seat=.47}},

        {"m_mirror","M","look",0,{to="G",already=true}},
        {"m_keith","M","look","word.copy.keith+4",{to="K",manner="turn"}},
        {"m_us","M","look","shot.mirror.start",{to="lens",already=true}},
        {"m_desk_ready","M","look","shot.desk.start-5",{to={0,1.30,.40},already=true}},
        {"m_box","M","look","shot.desk.start+1",{to="inside",manner="snap"}},
        {"m_man","M","look","shot.desk.start+15",{to={0,1.30,.40},manner="snap"}},
        {"m_reads","M","look","moment.slide+9",{to="page",manner="turn"}},

        {"g_marv","G","look",0,{to="M",already=true}},
        {"g_watch","G","look","shot.lunch.start-7",{to="K",manner="turn"}},
        {"g_write","G","look","line.next.end-1",{to={.45,1.16,.02}}},
        {"g_hope","G","look","line.spell.end-13",{to="K",manner="turn"}},
        {"g_sign","G","feel","line.spell.end-1",{mood="warm",strength=.38}},
        {"g_sigh","G","blink","line.yes.end+11"},
        {"g_tired","G","feel","line.yes.end+19",{mood="worry",strength=.24}},
        {"g_lens","G","look","shot.book.start",{to="M",already=true}},

        {"k_marv","K","look",0,{to="M",already=true}},
        {"k_in1","K","look","line.where.end+6",{to="inside",manner="turn"}},
        {"k_out1","K","look","line.meeting.start-3",{to="M",manner="turn"}},
        {"k_in2","K","look","line.about.end+5",{to="inside",manner="turn"}},
        {"k_out2","K","look","line.next.start-3",{to="M",manner="turn"}},
        {"k_in3","K","look","line.honest.end+7",{to="inside",manner="turn"}},
        {"k_out3","K","look","line.spell.start-2",{to="M",manner="turn"}},
        {"k_in4","K","look","line.sounds.end+1",{to="inside",manner="turn"}},
        {"k_out4","K","look","line.yes.start-3",{to="M",manner="turn"}},
        {"k_ahead","K","look","shot.mirror.start",{to={0,0},already=true}},
        {"k_latch","K","look","line.long.end+10",{to="latch",manner="turn"}},
        {"k_guess","K","look","line.ten.start-4",{to="M",manner="turn"}},
        {"k_door","K","look","line.ten.end+28",{to="gone",manner="turn"}},
        {"k_us","K","look","shot.rhyme.start",{to="M",already=true}},
        {"r_us","R","look","shot.blyat.start",{to="M",already=true}}
    }
}

return scene
