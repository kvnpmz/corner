local g=require("house.guest")
local staff=require("customs")
local officer={paint=g.paint,pose=g.pose,build=g.build}
function officer.cast(id,maps)
 return {id=id,fit={adapter="formal",seed=7903,tie=false,ring=false}}
end
--- Match the old guard to his passport portrait, even at postage stamp size.
function officer.dress(m,actor,p)
 g.dress(m,actor,p)
 staff.uniform(actor.id,m,p)
 m:at(p.H,p.R.head,function()
  for _,s in ipairs{-1,1} do
   for i=1,4 do
    local z=.013*i
    m:tube({{s*.093,.056,z},{s*.093,.005,z},{s*.089,-.036,z+.008}},{.011,.013,.005},i%2==0 and "90847a" or "a99983","grain")
   end
   m:tube({{s*.011,.017,.109},{s*.03,.022,.106},{s*.054,.019,.094},{s*.067,.012,.086}},{.005,.008,.006,.002},"847361","grain")
   for i=1,5 do
    m:tube({{s*.002,-.04-.003*i,.127},{s*.023,-.048-.003*i,.129},{s*.041,-.061-.003*i,.116},{s*.05,-.071-.003*i,.103}},{.003,.004,.003,.001},i%2==1 and "b0a492" or "837465")
   end
  end
 end)
end
return officer
