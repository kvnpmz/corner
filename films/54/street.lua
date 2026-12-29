local street={}
local tau=2*math.pi
local brass="ad7e54"
local slate="2c3343"
local gold="ffd793"

local function sedan(m,chrome)
    m:part(chrome and "grand" or "touring",function(m)
        local metal=chrome and "a6a29e" or "807875"
        local dark=chrome and "171b27" or "24202a"
        local glass=chrome and "353547" or "28354a"
        m:lathe({0,.18,0},{{0,.848,2.09},{.15,.898,2.13},{.46,.908,2.14},{.638,.852,2.062},{.69,.815,1.968},{.69,0}},dark,"grain",36,.22,0,nil,nil,nil,0,.2)
        m:lathe({0,.86,.04},{{0,.819,1.383},{.58,.739,.921},{.596,0}},glass,"grain",32,.29,0,nil,nil,nil,0,.21)
        m:lathe({0,1.393,.04},{{0,.75,.986},{.094,.722,.9},{.109,0}},dark,"grain",32,.25,0,nil,nil,nil,0,.27)
        m:box({0,.329,-2.124},{1.753,.082,.081},metal,"grain")
        m:box({0,.553,-2.14},{.429,.113,.018},"b4ab95","grain")
        m:box({0,.552,-2.151},{.293,.031,.007},"3a3542","grain")
        for _,k in ipairs{-1,1} do
            m:tube({{k*.761,.845,-1.309},{k*.69,1.437,-.889}},.063,dark,"grain",7)
            m:tube({{k*.801,.853,.307},{k*.73,1.439,.29}},.036,dark,"grain",6)
            m:tube({{k*.78,.854,1.395},{k*.698,1.441,.991}},.051,dark,"grain",7)
            m:box({k*.608,.641,-2.11},{.418,.167,.048},"641d32")
            m:box({k*.602,.652,-2.136},{.352,.042,.027},"992434","grain",1,-1)
            m:box({k*.732,.592,-2.136},{.115,.028,.013},metal)
            m:box({k*.874,.86,.042},{.024,.039,2.71},metal)
            m:ball({k*.942,.981,.98},{.107,.071,.112},dark)
            for _,z in ipairs{-1.281,1.29} do
                m:tube({{k*.696,.304,z},{k*.933,.304,z}},.303,"11121d","grain",16)
                m:tube({{k*.933,.304,z},{k*.941,.304,z}},.191,metal,"grain",12)
                m:tube({{k*.941,.304,z},{k*.952,.304,z}},.129,slate,"grain",10)
            end
        end
    end)
end

local function lamp(m)
    m:part("portLamp",function(m)
        m:lathe({0,0,0},{{0,.117},{.114,.121},{.522,.077},{.643,.055},{2.824,.039},{2.892,.14},{2.974,.129}},slate,"grain",8)
        m:lathe({0,2.939,0},{{0,.127},{.047,.144},{.491,.204},{.515,.209}},gold,"grain",8,.26,-1)
        for i=0,5 do
            local u=i*tau/6
            m:tube({{.145*cos(u),2.96,.145*sin(u)},{.211*cos(u),3.453,.211*sin(u)}},.011,slate,"grain",4)
        end
        m:lathe({0,3.451,0},{{0,.246},{.052,.23},{.236,.078},{.293,0}},slate,"grain",8)
        m:ball({0,3.74,0},.046,brass)
        m:lathe({0,.426,0},{{0,.108},{.052,.098}},brass,"grain",8)
    end)
end

local function window(m,lit)
    m:part(lit and "housegold" or "houseblue",function(m)
        m:box({0,0,.052},{.972,1.461,.097},"392e34","elm")
        m:box({0,0,.112},{.784,1.284,.041},lit and "df9859" or "2b364c","plaster",1,-1)
        m:box({0,0,.153},{.049,1.294,.044},"51413d","elm")
        m:box({0,.15,.153},{.777,.044,.044},"51413d","elm")
        for _,k in ipairs{-1,1} do
            m:box({k*.694,0,.039},{.381,1.389,.079},"28453f","elm")
            for i=0,5 do m:box({k*.694,.556-i*.214,.083},{.345,.044,.044},"394c47","elm") end
        end
        m:box({0,-.766,.154},{1.164,.097,.303},"cbb282","plaster")
    end)
end

local function facade(m,n)
    local stone=({"b58365","be8f6b","9a5d4a","c8b27c","94524b","c3aa8f"})[n%6+1]
    local h=9.5+(n%3)*2.35
    m:box({0,h*.5,-.214},{6.15,h,.428},stone,"plaster",.61)
    for i=0,3+n%3 do
        local y=1.54+2.375*i
        m:box({0,y+1.036,.048},{6.182,.098,.172},"dec09a","grain")
        for j=-1,1 do
            local x=j*1.913
            local lit=(n+2*i+j*3+i*j)%5<2
            m:at({x,y,0},ry(0),function(m) window(m,lit) end)
            if (i+n+j)%3==0 and i>=1 then
                m:box({x,y-.847,.283},{1.65,.131,.61},"795c50","plaster")
                for b=-3,3 do
                    m:box({x+.225*b,y-.46,.546},{.021,.793,.022},slate)
                end
                m:box({x,y-.101,.546},{1.493,.051,.052},slate)
            end
        end
    end
    m:box({0,h,.017},{6.19,.265,.385},"ba9c7e","grain")
    m:box({0,h+.184,.015},{6.17,.193,.398},"4a3543","grain")
    for i=-8,8 do
        local c=i%2==0 and "e6be8a" or n%2==0 and "384c3b" or "ac3434"
        m:at({i*.316,2.464,.54},rx(19),function(m)
            m:box({0,0,0},{.316,.047,1.003},c,"cloth")
        end)
        m:box({i*.316,2.225,1.026},{.316,.172,.045},c,"cloth")
    end
    m:box({0,.079,.528},{6.129,.161,.991},"8a7c73","plaster")
end

function street.build(m)
    m:box({0,-.054,14.555},{12.57,.108,56.49},"6d6673","plaster",1,63)
    for _,k in ipairs{-1,1} do
        m:at({k*2.64,0,k*.224},ry(k*2.1),function(m) sedan(m,k==-1) end)
        m:at({k*4.789,0,k*.125},ry(k*-3.1),function(m) sedan(m,k==1) end)
        m:box({k*5.987,.05,13.49},{.53,.11,45.187},"ad857e","plaster")
        for n=0,6 do
            m:at({k*6.23,0,-2.241+n*6.13},ry(-90*k),function(m) facade(m,n+(k==1 and 21 or 6)) end)
            m:at({k*4.841,0,2.949+6.114*n},ry(0),lamp)
        end
        for n=1,3 do
            m:at({k*4.091,0,4.813+7.23*n},ry(k==1 and 0 or 180),function(m) sedan(m,n==1) end)
        end
        for i=1,6 do
            local z=2.919+i*1.113
            m:tube({{k*4.05,0,z},{k*4.05,.729,z}},.054,slate,"grain",8)
            m:tube({{k*4.05,.58,z},{k*4.05,.678,z}},.057,brass,"grain",8)
        end
    end
    for i=-1,1 do m:at({6.117*i,0,37.673},ry(180),function(m) facade(m,11+i) end) end
    m:box({-.23,9.46,39.07},{3.642,18.934,3.411},"b49a78","plaster")
    m:lathe({-.23,18.927,39.07},{{0,2.849},{2.446,1.04},{3.569,0}},"695855","grain",8)
    for i=1,3 do m:box({-.23+(i-2)*.914,17.44,37.355},{.434,1.572,.104},"ffa24e","plaster",1,-1) end
    for i=1,4 do
        local z=1+i*7
        m:tube({{-6.11,6.51,z},{-1.84,5.714,z+.548},{.047,5.573,z+.699},{2.839,5.816,z+1.3},{6.31,6.33,z+1.6}},.012,"221f29","grain",5)
    end
end
return street
