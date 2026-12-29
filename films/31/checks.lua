local checks = {
    cast = {
        M = {adapter="tux", band="262231", cuffs="20202c", crown=false, tie=false, ring=false, cloth="shirtWeave", print={.230,1.05}},
        G = {adapter="gus", band="f3ecde", cuffs="f8eee2", hand="b97049", crown=false, tie=false, ring=false, print={.230,1.05}}
    },
    hidden = {
        hours = "Looking straight down at the four entries between their hands.",
        across = "Both men at the desk. Frame their hands and the moving page.",
        refuse = "Marv pushes the page back with a finger. The cut stays below both faces."
    },
    principal = {desk="G"},
    sights = {
        {"M","G",{122,333,434,950,1170,1259,1677,1719},6},
        {"M","viewer",arange(1289,1514,4),3},
        {"G","M",{393,930,1231,1530,1558,1582,1605,1649},6},
        {"M","paper.people",{783,816},9}
    },
    match = {28,76,478,561,593,642,1098,1265,1289,1431,1477,1504,1585,1725}
}

--- Keep all four hands away from Marv's pistol.
function checks.crossings(f, people, order)
    local d = require("house.drawing")
    local pistol = d.shape(require("office").sidearm)
    local pairs = {}
    for _,key in ipairs(order) do
        local hands = d.hand_shapes(key)
        for _,side in ipairs{"L","R"} do
            pairs[#pairs+1] = {key.."."..side,hands[side],"desk pistol",pistol}
        end
    end
    return pairs
end

--- Project the schedule into the portrait frame and keep all four entries above the caption.
local function legible(play, f)
    local pos, rot = prop_at("paper",f)
    local eye, aim, fov = play.lens(f)
    local z = norm(eye-aim)
    local x = norm(cross(Y,z))
    local y = cross(z,x)
    local tangent = math.tan(fov*math.pi/360)
    local left, right = math.huge, -math.huge
    for _,sx in ipairs{-.152,.152} do
        for _,sz in ipairs{-.110,.110} do
            local point = rot*{sx,.001,sz} + pos - eye
            local depth = -dot(z,point)*tangent
            local px, py = dot(x,point)/(depth*9/16), dot(y,point)/depth
            assert(math.abs(px) < .91 and math.abs(py) < .91 and py > -.50, "Keep all four entries above the caption at "..f)
            left, right = math.min(left,px), math.max(right,px)
        end
    end
    assert(right-left > 1.35, "Keep the list large at "..f)
    assert(eye.x > -.25, "Stay clear of Marv as he bends over the page at "..f)
end

--- Hold the viewer's gaze through the verse and let the request break four seconds of silence.
function checks.check(play)
    local n = #play.events
    local rhyme, request, reply = play.events[n-2], play.events[n-1], play.events[n]
    assert(rhyme.text == "Some men need sunshine, some men need the moon. All I need is a quiet afternoon to goon.", "Keep the verse intact.")
    assert(request.text == "I'm requesting a new partner." and reply.text == "Good luck finding someone who works as hard as I do.", "Keep the two lines in order.")
    assert(request.start-rhyme["end"] == 120 and reply["end"] == play.N, "Wait four seconds and cut on do.")
    local viewer = play.B.stage.marks.viewer
    for f=rhyme.start,rhyme["end"]-1 do
        local eye = play.lens(f)
        for i=1,3 do
            assert(math.abs(eye[i]-viewer[i]) <= 1e-8+1e-5*math.abs(viewer[i]), "Keep his eyes on the lens at "..f)
        end
    end
    for _,shot in ipairs(play.shots) do
        if shot.id == "hours" then
            for f=shot.start,shot["end"]-1 do legible(play,f) end
        end
    end
end

function checks.check_stems(events, s)
    local a, b = events[#events-2].endSample, events[#events-1].startSample
    for _,name in ipairs{"dialogue","music"} do
        assert(s.max(s.abs(s.slice(s.stem(name),a,b))) == 0, name.." in the pause")
    end
    assert(s.std(s.slice(s.stem("atmosphere"),a,b)) > .0005, "No room tone in the pause")
end

return checks
