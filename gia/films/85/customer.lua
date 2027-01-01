local g=require("house.guest")
local patron=require("patron")
local c={paint=g.paint,pose=g.pose}
function c.cast(id,maps)
    return {id=id,fit={adapter="formal",seed=8503,ring=false,tie=false}}
end
function c.build(m,actor,p)
    m:at(p.H,p.R.head,function(m) patron.head(m,p.frame) end)
    m:hands(actor.id,p)
end
function c.dress(m,actor,p)
    patron.cape(m,p)
end
return c
