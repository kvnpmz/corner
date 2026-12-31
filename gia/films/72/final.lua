-- The trophy replaces the last 16 frames of the pin hold and adds 33.
-- Everything from Gus looking up to the last tap plays on its original clock.
local final={salute=1288,pop=1298,award=1306,land=1316,extra=33}
function final.original(f)
    if f<final.salute then return f end
    return math.max(final.salute,f-final.extra)
end
return final
