--- The race replaces the hold after shotgun. Keep the rest of the performances on their original clock.
local r={line=1524,ready=1550,pop=1566,gone=1572,win=1580,click=1581,reaction=1609,late=1612,extra=84}
function r.before(f)
    if f>=1548+r.extra then return f-r.extra end
    if f>=r.line then return 1524 end
    return f
end
return r
