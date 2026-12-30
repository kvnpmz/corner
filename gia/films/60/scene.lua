local b = require("blocking")

local scene = {
    version=1, title="Arms Deal", ["end"]="line.teach.end+105",
    moments={
        bang="line.happens.start-78",
        first="line.happens.start-150",
        second="line.happens.start-114"
    },
    actors=ordered{
        "M", {stand={0,0,0},idle="calm"},
        "G", {stand={0,0,0},idle="still"},
        "B", {stand={0,0,0},idle="still"},
        "W", {stand={0,0,0},idle="still"}
    },
    cameras={
        open={from={.36,1.79,-4.78,-.22,1.18,.05,38},to={.30,1.75,-4.36,-.23,1.21,.05,38},curve="linear"},
        tuck={-.50,1.28,-.92,-.30,.62,.02,34},
        car={6.60,1.64,.02,0,1.36,.02,25},
        lie={.42,1.44,-1.78,-.235,1.36,.18,37},
        pov={.02,1.30,.22,1.861,1.505,-.560,33},
        finger={.12,1.06,-1.10,.45,.76,-.02,36},
        inspect={.10,1.50,-3.90,.17,1.50,0,44},
        eyes={.98,2.03,.02,-.66,1.655,-.105,35},
        bottle={from={.44,1.04,-2.30,.98,1.66,-.26,43},to={.44,.90,-1.86,.72,1.04,-.26,42},at="shot.bottle.start+11",over=25},
        lotion={1.56,1.04,-.14,-.62,1.105,-.14,45},
        respect={-2.25,1.20,.10,.95,1.375,-.26,41},
        offer={.10,1.50,-3.90,.17,1.50,0,44},
        righthere={1.52,1.50,-.10,-.66,1.50,-.08,37},
        gold={.90,.92,-2.42,1.395,.90,-1.06,40},
        whisper={.62,.40,-3.35,1.01,.936,-1.24,62},
        ear={.97,1.62,-2.66,1.105,1.775,-1.15,35},
        deliver={.06,1.46,-2.42,.90,1.74,-.62,40},
        oneeye={.42,1.62,-2.0,.48,1.66,-.80,26},
        villa={-.08,1.32,-6.95,-.10,1.62,0,48},
        dot={.985,1.075,1.58,.985,1.040,2.10,52},
        neither={1.28,1.29,3.32,1.30,1.10,1.45,54},
        free={-.95,1.50,-16.2,-.95,1.05,-10.5,44},
        give={-.72,1.50,-14.25,-.74,.47,-9.30,43},
        teach={-.15,1.60,-11.05,-.46,1.485,-9.05,32},
        roof={-1.02,1.62,-11.95,-.90,1.46,-9.45,36},
        away={4.62,1.95,-8.7,3.36,1.02,0,40}
    },
    shots={
        {id="open",at=0,visible={"M","G"},camera="open",set="street"},
        {id="tuck",at="line.tracker.start-6",visible={"M","G"},camera="tuck",set="street"},
        {id="car",at="line.dead.start-3",visible={"M","G"},camera="car",set="street"},
        {id="lie",at="line.solie.start-3",visible={"M","G"},camera="lie",set="street"},
        {id="pov",at="line.mychair.end+14",visible={"B"},camera="pov",set="across",subtitles=262},
        {id="finger",at="line.cleaned.start-14",visible={"B"},camera="finger",set="street"},
        {id="inspect",at="line.finish.start-4",visible={"M","B"},camera="inspect",set="street"},
        {id="eyes",at="line.eyes.start-9",visible={"G"},camera="eyes",set="street"},
        {id="bottle",at="line.eyes.end+3",visible={"B"},camera="bottle",set="street",subtitles=1020},
        {id="lotion",at="line.lotion.start-3",visible={"M","G"},camera="lotion",set="street"},
        {id="respect",at="line.goes.end+6",visible={"B","M"},camera="respect",set="across"},
        {id="offer",at="line.million.end+4",visible={"M","B"},camera="offer",set="street"},
        {id="righthere",at="line.righthere.start-4",visible={"M","G"},camera="righthere",set="street"},
        {id="gold",at="line.no.end+4",visible={"B"},camera="gold",set="street"},
        {id="whisper",at="line.no.end+42",visible={"M","G","B"},camera="whisper",set="street"},
        {id="ear",at="moment.first-6",visible={"M","B"},camera="ear",set="street"},
        {id="rise",at="moment.first+26",visible={"M","G","B"},camera="whisper",set="street"},
        {id="deliver",at="line.happens.end+22",visible={"M","B"},camera="deliver",set="street"},
        {id="oneeye",at="line.deliver.end+6",visible={"G"},camera="oneeye",set="street"},
        {id="villa",at="line.month.start-22",visible={"M","G"},camera="villa",set="villa"},
        {id="dot",at="word.month.hasnt-2",visible=array{},camera="dot",set="villa"},
        {id="neither",at="line.month.end+1",visible={"M","G"},camera="neither",set="cabin"},
        {id="free",at="line.neither.end+8",visible={"M","G"},camera="free",set="villa",hold="Leave time to read FREE on the missile before Marv speaks."},
        {id="give",at="line.give.start-5",visible={"M","G"},camera="give",set="villa"},
        {id="teach",at="line.teach.start-5",visible={"M","G"},camera="teach",set="villa"},
        {id="roof",at="line.teach.end+3",visible={"G"},camera="roof",set="villa"},
        {id="away",at="line.teach.end+33",visible={"M","G"},camera="away",set="home"}
    },
    base=b.base,
    actions=array{}
}

return scene
