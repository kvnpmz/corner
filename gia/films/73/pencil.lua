local stock=require("house.guest")
--- Keep the stock printed shirt, map set and moving face used on Part 66.
local function cast(id,maps)
    return {id=id,fit={adapter="shirt"}}
end
return {cast=cast,pose=stock.pose,build=stock.build,paint=stock.paint,dress=stock.dress}
