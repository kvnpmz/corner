local stock=require("house.guest")
--- Keep the Part 66 series figure, before the later forehead, profile and hair changes.
local pencil={paint=stock.paint,pose=stock.pose,build=stock.build,dress=stock.dress}
function pencil.cast(id,maps)
    return {id=id,fit={adapter="shirt"}}
end
return pencil
