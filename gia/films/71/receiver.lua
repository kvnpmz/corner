local r={}
local shell="b63427"
local trim="efaf55"
--- Brass collars and a heel for the cord on an old lacquered hotel phone.
function r.handset(m)
    m:tube({{0,-.099,-.009},{0,-.073,.004},{0,-.057,.008},{0,.057,.008},{0,.073,.004},{0,.099,-.009}},
    {.023,.016,.0095,.0095,.016,.023},shell,"grain",10)
    for _,y in ipairs{-.095,.095} do
        m:tube({{0,y,.016},{0,y,.011},{0,y,-.021},{0,y,-.032},{0,y,-.039}},
               {.017,.029,.035,.036,.031},shell,"grain",16)
        m:tube({{0,y,-.026},{0,y,-.029}},.0365,trim,"grain",16)
        m:tube({{0,y,-.039},{0,y,-.04}},.026,"622622","grain",16)
        for i=1,8 do
            m:ball({.015*cos(i*pi/4),y+.015*sin(i*pi/4),-.04},.0033,"281717","grain",6)
        end
    end
    m:tube({{0,-.119,-.009},{0,-.143,-.009}},{.009,.005},"501e21")
end
function r.flex(m,f)
    local a,o=prop_at("phone",f)
    local origin=a+o*vec(0,-.143,-.009)
    local tip=vec(-.30,.82,.56)
    local coil={}
    for i=0,140 do
        local u=i/140
        local p=mix(origin,tip,u)+vec(.055*sin(pi*u),-.116*sin(pi*u),.025*sin(pi*u))
        local roll=.006*math.min(1,u*30,(1-u)*30)
        coil[i+1]=p+vec(roll*sin(u*pi*36),0,roll*cos(u*pi*36))
    end
    m:tube(coil,.0026,"6a1e23","grain",5)
end
return r
