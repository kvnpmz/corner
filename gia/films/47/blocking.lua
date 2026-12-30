local b = {}

--- Pull the coupe door out in two movements, then bring it home.
function b.doorangle(f)
    local line,close = when("line.you.start"),when("shot.exit.start")
    return (24*ease(f,line+21,line+59)+22*ease(f,line+71,close-4))*(1-ease(f,close,close+13))
end

local sheet = {
    {0,-.442,1.237,1.953,58,29,-5},
    {83,-.442,1.237,1.953,58,29,-5},
    {112,-.499,1.155,1.991,55,33,-4},
    {242,-.499,1.155,1.991,55,33,-4},
    {273,-.516,1.388,2.209,29,57,8},
    {304,-.516,1.388,2.209,29,57,8},
    {357,-.475,1.211,1.939,54,34,5},
    {"line.welcome.end-50",-.475,1.211,1.939,54,34,5},
    {"line.welcome.end-14",-.258,1.295,1.815,87,63,7},
    {"line.count.start+4",-.431,1.315,1.944,53,29,2},
    {"line.today.start-3",-.431,1.315,1.944,53,29,2},
    {"line.today.end-9",-.477,1.221,1.963,54,34,6},
    {"line.hands.start+22",-.477,1.221,1.963,54,34,6},
    {"line.hands.start+49",-.452,1.276,1.933,55,29,2},
    {"line.gooning.start+1",-.452,1.276,1.933,55,29,2},
    {"line.gooning.start+27",-.583,1.06,2.035,37,12,-33}
}

--- Keep the pistol's turn on the grip throughout its lift from the tray.
function b.prop(name,f)
    if name=="tray" then
        local back = ease(f,56,72)
        return vec(-.106-.061*back,1.152-.043*back,.184-.041*back),ry(45)
    elseif name=="pistol" then
        local flat,down = ry(-133)*rx(-90),ry(-12)*rx(90)*ry(-90)
        local wrist = vec(-.163,.055,.03)
        local start = b.prop("tray",0)+vec(0,.041,0)-flat*vec(0,.067,0)
        local rot = slerp(flat,down,ease(f,55,65))
        local finish = vec(.133,.936,.067)
        local hand = mix(start+flat*wrist,finish+down*wrist,ease(f,54,70))
        hand = hand+vec(-.01,.185,0)*math.sin(math.pi*ease(f,53,70))
        hand = hand+vec(0,0,.219*math.sin(math.pi*ease(f,53,66)))
        return hand-rot*wrist,rot
    elseif name=="doorframe" then
        local r = ry(-b.doorangle(f))
        return vec(.382,1.16,2.614)+r*vec(-1.197,0,.145),r
    elseif name=="sheet" then
        local x,y,z,yaw,tilt,roll = keys(f,sheet)
        return vec(x,y,z),ry(yaw)*rx(tilt)*rz(roll)
    end
end

return b
