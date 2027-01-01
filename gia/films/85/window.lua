local b=require("service")
local w={}
local gilt,brass,sill,red="ebbc6b","ad6837","432122","992434"
local function rail(m,x,y,z,a,c)
    m:box({x,y,z},{a,.063,.075},c,"elm")
end
function w.wall(m)
    m:box({0,4.54,-.836},{13,10.3,.181},"a77a5f","plaster")
    for i=0,34 do
        for j=-10,10 do
            local color=({"823e2c","a5573a","7f402f","8d4834","924c34"})[(j*7+i*i)%5+1]
            m:box({.406*j+.203*(i%2),.091+.181*i,-.704},{.394,.173,.097},color,"plaster")
        end
    end
    m:box({-.069,1.658,-.621},{1.359,1.594,.119},sill,"elm")
    m:box({-.069,1.66,-.557},{1.199,1.427,.014},"506379","grain",1,2)
    for i=-1,1 do
        m:box({-.069+.622*i,1.671,-.523},{.044,1.525,.082},brass,"elm")
    end
    for _,y in ipairs{.907,1.51,2.298} do rail(m,-.069,y,-.514,1.34,brass) end
    for i=0,2 do rail(m,-.069,2.372+.058*i,-.468,1.36+i*.054,i%2==1 and brass or sill) end
    m:box({.706,2.265,-.626},{.188,.262,.068},sill,"elm")
    m:ball(b.target,{.084,.088,.029},gilt,"metal",16)
    m:ball({.705,2.268,-.55},{.056,.056,.016},red,"grain",16)
    m:tube({{.6,2.379,-.453},{.689,2.379,-.498},{.703,2.255,-.53}},.017,gilt,"metal",10)
    m:ball({.702,2.262,-.523},{.028,.028,.019},gilt,"metal",12)
end
function w.blind(m,f)
    local t=f-when("moment.bang")
    local drop=ease(t,3,26)-.038*pulse(t,28,2)
    local height=2.324-1.352*drop
    m:tube({{-.72,2.348,-.431},{.583,2.348,-.431}},.058,"fcdb94","cloth",14)
    if drop>0 then
        m:box({-.069,(2.36+height)/2,-.446},{1.254,2.36-height,.016},"bec9aa","cloth",2)
        for _,x in ipairs{-.633,.491} do m:box({x,(2.36+height)/2,-.432},{.021,2.36-height,.009},red,"cloth") end
        if drop>.25 then m:hang("closed",1.012,.327,{-.067,height+.173+.441*ease(t,10,26),-.424}) end
    end
    rail(m,-.069,height,-.418,1.313,sill)
    m:tube({{-.067,height,-.397},{-.067,height-.071,-.397}},.008,brass,"metal")
    m:ball({-.067,height-.075,-.394},.026,gilt,"metal")
    if t>=1 then
        m:ball({.704,2.266,-.501},.031,"331623","grain",8)
        if t<=11 then
            for j=1,14 do
                local a=j*pi/7
                local r=.035+t*.017*(1+j%3)
                local p=vec(.703,2.269-.001*t*t,-.468)+vec(r*cos(a),r*sin(a),.009*t)
                m:tube({p,p+vec(.037*cos(a),.034*sin(a),.018)},.007*(1-t/13),"ffcb63","grain",5,.4,-1)
            end
        end
    end
end
return w
