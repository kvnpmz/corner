local mix = {gain=0}
local pi = math.pi

function mix.levels(e)
    return {pan=e.speaker == "M" and -.052 or .052}
end

--- Let the traffic through the street door, then follow the page across the desk.
function mix.design(s)
    local random = rng(31245)
    local function air(n, low, high)
        return s.filt(s.random(random,n),low,high)
    end
    local function bed(n, low, high, db, pan, fade)
        s.add("atmosphere",air(n,low,high),{db=db,pan=pan,fade=fade})
    end
    local door = when("shot.desk.start") * s.spf
    bed(door+3000,82,890,-34,-.20,.09)
    local t = s.clock(1.65)
    local phase = 2*pi*(136*t - 13*t*t)
    local motor = .5*s.sin(phase) + .28*s.sin(2*phase) + .17*s.sin(3*phase) + air(#t,100,410)*2
    s.add("atmosphere",motor/(1+((t-.48)*2.35)^2),{db=-34,pan=.2,fade=.16})
    bed(s.samples,98,559,-50,.15,.15)
    bed(s.samples,240,2750,-62,-.25,.25)
    for f=67,s.samples//s.spf-1,30 do
        t = s.clock(.125)
        local tick = air(#t,780,2880)*s.exp(-t*170) + .16*s.sin(2*pi*t*(f%60 == 7 and 931 or 746))*s.exp(-t*85)
        s.add("foley",tick,{frame=f,db=-50,pan=.12,fade=.0012})
    end
    local function paper(first, last, db, pan)
        local u = s.clock((last-first)/30)
        local sweep = s.sin(pi*u/((#u-1)/s.rate))^.68
        local x = air(#u,380,2800)*sweep*(.57+.23*s.sin(94*u)+.2*s.cos(42*u))
        x = x + .15*air(#u,2000,5380)*sweep
        s.add("foley",x,{frame=first,db=db,pan=pan,fade=.014})
    end
    for _,slide in ipairs{{"out",34,.23},{"pass",26,-.08},{"back",19,.04}} do
        local cue,frames,pan = table.unpack(slide)
        local f = when("cue."..cue..".peak")
        paper(f-frames,f+1,cue == "pass" and -40 or -44,pan)
    end
    for _,cue in ipairs{"take","finger"} do
        t = s.clock(.17)
        local x = (air(#t,115,560)*4 + .11*air(#t,540,5860))*s.exp(-46*t)
        s.add("foley",x,{frame=when("cue."..cue..".peak"),db=-43,fade=.002})
    end
end

return mix
