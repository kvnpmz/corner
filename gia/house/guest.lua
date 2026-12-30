local d = require("house.drawing")
local guest = {}

--- Use the standard maps without painting additional surfaces.
function guest.paint(id)
    return {}
end

--- Solve the fitted skeleton from the named animation channels.
function guest.pose(row, frame)
    return d.perform(row, frame)
end

--- Add the fitted face, eyes, hair and hands to this guest's mesh.
function guest.build(m, actor, p)
    gia("guest.draw", "build", actor.id, p.id)
end

--- Add the outfit selected by the guest's fit.
function guest.dress(m, actor, p)
    gia("guest.draw", "dress", actor.id, p.id)
end

return guest
