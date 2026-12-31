local guest=require("house.guest")
local pencil={paint=guest.paint,pose=guest.pose,build=guest.build,dress=guest.dress}
--- Use the unaltered series shirt figure for M, the same design selected for Part 66.
function pencil.cast(id,maps)
    return {id=id,fit={adapter="shirt"}}
end
return pencil
