local stock=require("house.guest")
--- Keep the original shirt role with the unmodified series rig at every distance.
local role={KEY="M",paint=stock.paint,pose=stock.pose,build=stock.build,dress=stock.dress}
function role.cast(id,maps)
    return {id=id,fit={adapter="shirt"}}
end
return role
