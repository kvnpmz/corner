local o={}
local tau=math.pi*2
local ink="241a22"
local gold="dfaa57"

local function case(m,w,h,z,d,c)
    m:at({0,0,z},rx(90),function(m)
        m:lathe({0,0,0},{{-.5*d,0},{-.5*d,w-.001,h-.001},{-.3*d,w,h},{.3*d,w,h},{.5*d,w-.001,h-.001},{.5*d,0}},c,"grain",32,.3,0,nil,nil,nil,0,.23)
    end)
end

local function lens(m,x,y,r)
    m:tube({{x,y,.008},{x,y,.011}},r,"b59670","grain",16)
    m:tube({{x,y,.011},{x,y,.0118}},.83*r,"12111d","grain",16)
    m:tube({{x,y,.0118},{x,y,.0123}},.47*r,"324968","grain",12)
    m:ball({x-.002,y+.002,.0125},{.0018,.0018,.0004},"8cc9cf","grain",8)
end

function o.phone(m,white)
    m:part(white and "porcelain" or "ebony",function(m)
        case(m,.042,.086,0,.013,white and "174ea9" or "554450")
        case(m,.038,.082,.0065,.0025,white and "fffff8" or "18171e")
        case(m,.0405,.084,-.0067,.0015,ink)
        case(m,.036,.075,-.0075,.0008,"536674")
        m:box({0,.079,-.0075},{.012,.001,.001},"a6a7a2")
        m:box({-.042,.029,0},{.002,.022,.004},"91888d")
        m:box({.042,.045,0},{.002,.012,.004},"91888d")
        m:at({.021,.062,0},ry(0),function(m)
            case(m,.014,.017,.0082,.002,white and "1c4180" or "413d49")
            lens(m,.0045,.0065,.006)
            lens(m,-.0045,-.006,.006)
            m:ball({.006,-.007,.011},{.0028,.0028,.0015},"fff3ca","grain",8)
        end)
        if white then
            m:tube({{0,0,.0078},{0,0,.008}},.009,"c6bda8","grain",6)
            m:tube({{0,0,.008},{0,0,.0084}},.006,"2060b1","grain",6)
        end
    end)
end

local function oval(u,a,b,n)
    local function square(t) return (t<0 and -1 or 1)*math.abs(t)^n end
    return a*square(cos(u)),b*square(sin(u))
end

function o.basket(m)
    m:part("osier",function(m)
        local reeds={"cf8d48","d7904c","f4c576","e6a55d","d89953"}
        m:lathe({0,0,0},{{.001,0},{.001,.104,.141},{.049,.122,.16},{.051,.119,.158},{.013,.099,.137},{.013,0}},"ad6838","elm",52,.35,0,nil,nil,nil,0,.52)
        for i=-12,12 do
            local z=.0105*i
            local half=.096*(1-(math.abs(z)/.137)^4)^.25
            m:box({0,.013,z},{2*half,.002,.0102},reeds[i%4+1],"elm")
        end
        for i=0,55 do
            local t=tau*(i+.5)/56
            local x,z=oval(t,.102,.139,.53)
            local X,Z=oval(t,.121,.16,.53)
            m:tube({{x,.004,z},{X,.054,Z}},.004,reeds[i%5+1],"grain",6)
        end
        for j=0,7 do
            local t=j/7
            local path={}
            for i=0,112 do
                local weave=(j==7 and 0 or .0038*cos(math.pi*(i*.5+j-.5)))
                local x,z=oval(tau*i/112,.104+.017*t+weave,.141+.019*t+weave,.53)
                path[#path+1]={x,.006+.047*t,z}
            end
            m:tube(path,j==7 and .006 or .0036,reeds[j%5+1],"grain",6)
        end
    end)
end

function o.revolver(m)
    m:part("blued",function(m)
        local steel="393946"
        local edge="787383"
        local shadow="191822"
        local silver="b6a89e"
        local function barrel(a,b,z,r,c,n)
            m:tube({{a,0,z},{b,0,z}},r,c,"grain",n or 12,.36)
        end
        m:box({-.025,0,-.022},{.084,.031,.054},steel)
        m:box({-.017,0,-.051},{.089,.028,.011},edge)
        m:box({.061,0,-.05},{.116,.017,.008},steel)
        barrel(.005,.122,-.037,.014,steel)
        barrel(.025,.108,-.021,.007,edge)
        barrel(.12,.125,-.037,.014,edge)
        barrel(.125,.126,-.037,.009,shadow)
        m:box({.111,0,-.056},{.013,.006,.009},silver)
        m:box({-.048,0,-.055},{.02,.01,.008},shadow)
        m:tube({{-.08,0,-.052},{-.067,0,-.043},{-.064,0,-.029}},.008,edge)
        barrel(-.038,.016,-.022,.022,edge,16)
        barrel(-.036,.012,-.022,.0222,steel,16)
        for i=0,5 do
            local a=i*tau/6
            local y,z=.021*cos(a),-.022+.021*sin(a)
            m:tube({{-.029,y,z},{-.005,y,z}},.0028,shadow,"grain",6)
        end
        m:tube({{-.075,0,-.026},{-.056,0,-.007},{-.071,0,.021},{-.094,0,.064}},{.012,.021,.021,.024},steel,"grain",8)
        for _,y in ipairs{-.016,.016} do
            m:tube({{-.058,y,.004},{-.071,y,.021},{-.093,y,.063}},{.012,.016,.021},"8f4227","elm",8)
            m:ball({-.077,1.95*y,.039},.004,gold,"grain",8)
        end
        m:tube({{-.056,0,.018},{-.033,0,.031},{-.01,0,.029},{-.002,0,.009},{-.012,0,-.006}},.0038,edge,"grain",8)
        m:tube({{-.038,0,-.003},{-.032,0,.008},{-.022,0,.016}},{.005,.003,.002},gold,"grain",8)
        m:ball({-.051,.016,-.015},.005,silver,"grain",8)
    end)
end

return o
