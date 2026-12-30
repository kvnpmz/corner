--- Barbara's car. Longer than anything on the street, low and black, with a white ring on every tire.
--- It faces +Z. The curb is on its +X side in this film.
local limo = {FRONT=1.95, REAR=-1.90, SIDE=.955, RADIUS=.350, HALF=2.98}
local sides = {-1,1}
local BLACK,GLASS,CHROME,RUBBER = 66,67,68,69
local ink,bright = "14151d","d8d6d0"

--- Loft closed sections along the car. Each row is z, half the width, the bottom, the top and how square it is.
local function loft(m,rows,c,tex,mat,power)
    local rings = {}
    for i,v in ipairs(rows) do
        local z,w,low,high = table.unpack(v)
        local mid,half = (low+high)*.5,(high-low)*.5
        local ring = {}
        for j=0,35 do
            local a = 2*pi*j/36
            local s,k = sin(a),cos(a)
            ring[j+1] = {w*(s<0 and -1 or 1)*math.abs(s)^power,mid+half*(k<0 and -1 or 1)*math.abs(k)^power,z}
        end
        rings[i] = ring
    end
    m:rings(rings,c,tex,.6,mat,{1,3})
end

--- The dark opening over a wheel, cut off level with the sill, and its bright lip.
local function arch(m,s,z)
    local x = s*(limo.SIDE+.022)
    local rim,hub,lip = {},{},{}
    for i=0,24 do
        local a = 2*pi*i/24*s
        rim[i+1] = {x,math.max(.205,limo.RADIUS+.436*cos(a)),z+.436*sin(a)}
        hub[i+1] = {x,limo.RADIUS,z}
    end
    m:rings({rim,hub},"060609","grain",.3,RUBBER)
    for i=0,18 do
        local a = -1.92+3.84*i/18
        lip[i+1] = {x+s*.004,limo.RADIUS+.440*cos(a),z+.440*sin(a)}
    end
    m:tube(lip,.0085,bright,"metal",6,.5,CHROME)
end

local function body(m)
    loft(m,{{-2.98,.70,.42,.74},{-2.93,.84,.34,.82},{-2.70,.925,.27,.875},{-1.9,.965,.215,.910},{-.6,.975,.205,.925},{.9,.975,.205,.925},
        {1.9,.965,.215,.905},{2.70,.925,.27,.860},{2.93,.85,.34,.81},{2.98,.72,.42,.74}},ink,"grain",BLACK,.34)
    m:lathe({0,.885,-.52},{{0,.800,1.62},{.10,.795,1.50},{.36,.700,1.12},{.40,.690,1.08},{.40,0,0}},"232b38","grain",40,.4,GLASS,nil,nil,nil,nil,.30)
    m:lathe({0,1.262,-.55},{{0,.715,1.15},{.025,.722,1.16},{.105,.690,1.06},{.145,.560,.86},{.155,0,0}},ink,"grain",40,.5,BLACK,nil,nil,nil,nil,.34)
    for _,s in ipairs(sides) do
        m:tube({{s*.755,.900,.93},{s*.685,1.285,.52}},.036,ink,"grain",7,.5,BLACK)
        m:tube({{s*.768,.900,-1.98},{s*.690,1.285,-1.53}},{.10,.075},ink,"grain",9,.5,BLACK)
        for _,z in ipairs{-.02,-1.02} do m:tube({{s*.798,.900,z},{s*.708,1.285,z+.01}},.028,ink,"grain",7,.5,BLACK) end
        m:box({s*.978,.640,-.02},{.018,.024,5.10},bright,"metal",3,CHROME)
        m:box({s*.972,.900,-.10},{.020,.020,4.70},bright,"metal",3,CHROME)
        m:box({s*.965,.232,0},{.022,.040,3.02},bright,"metal",3,CHROME)
        for _,z in ipairs{.62,-.42,-1.40} do m:tube({{s*.984,.26,z},{s*.986,.62,z},{s*.975,.888,z}},.0045,"030305","grain",4,.4,RUBBER) end
        for _,z in ipairs{.46,-.58} do m:tube({{s*.985,.775,z},{s*1.012,.775,z-.02},{s*1.012,.775,z-.16},{s*.985,.775,z-.18}},.011,bright,"metal",6,.5,CHROME) end
        m:tube({{s*.93,.925,.86},{s*1.05,.985,.88}},.012,bright,"metal",6,.5,CHROME)
        m:ball({s*1.085,.995,.885},{.062,.045,.040},bright,"metal",12,.6,CHROME)
        for i=0,1 do
            local x = s*(.500+i*.225)
            m:at({x,.640,2.925-.05*i},rx(90),function()
                m:lathe({0,0,0},{{-.05,.108,.108},{.030,.112,.112},{.046,.102,.102},{.046,0,0}},bright,"metal",20,.5,CHROME)
                m:lathe({0,0,0},{{.047,.086,.086},{.062,.060,.060},{.068,0,0}},"fff3cf","grain",18,.6,GLASS+3)
            end)
        end
        m:box({s*.64,.655,-2.965},{.34,.090,.050},"7a1620","grain",3,GLASS+3)
        arch(m,s,limo.FRONT)
        arch(m,s,limo.REAR)
    end
    m:box({0,.640,2.975},{.70,.215,.050},"0a0a0e","grain",2,RUBBER)
    for i=-8,8 do m:box({i*.040,.640,3.002},{.012,.205,.020},bright,"metal",3,CHROME) end
    m:box({0,.752,3.000},{.74,.026,.040},bright,"metal",3,CHROME)
    m:box({0,.528,3.000},{.74,.026,.040},bright,"metal",3,CHROME)
    for _,e in ipairs(sides) do
        local z = e*2.98
        m:tube({{-.97,.415,z-e*.42},{-.93,.415,z-e*.10},{-.62,.415,z+e*.065},{0,.415,z+e*.095},{.62,.415,z+e*.065},{.93,.415,z-e*.10},{.97,.415,z-e*.42}},.062,bright,"metal",12,.5,CHROME)
    end
    m:tube({{0,.905,1.02},{0,.890,2.72}},.010,bright,"metal",6,.5,CHROME)
    m:tube({{0,.862,2.84},{0,.925,2.80},{0,.945,2.72}},{.012,.010,.004},bright,"metal",7,.5,CHROME)
    m:box({0,.235,0},{1.50,.12,5.2},"060608","grain",1,RUBBER)
end

--- A wheel around its axle. Sink is how far the axle has come down. Rubber that would go into the ground
--- flattens against it and swells out to the side, and so does the white ring.
local function wheel(m,s,z,sink,spin)
    local R = limo.RADIUS
    local cy = R-sink
    local function hoop(x,r)
        local ring = {}
        for i=0,43 do
            local a = 2*pi*i/44*s
            local y = cy+r*cos(a)
            local out = x+s*sink*(.16+.42*exp(-(math.max(y,0)/.085)^2)*(r/R)^2)
            ring[i+1] = {out,math.max(y,.003),z+r*sin(a)*(1+(y<.003 and .10*(sink/.13) or 0))}
        end
        return ring
    end
    local face = s*(limo.SIDE+.030)
    local back = s*(limo.SIDE-.185)
    m:rings({hoop(back,.20),hoop(back,.305),hoop(back+s*.020,R-.012),hoop(back+s*.055,R),hoop(face-s*.055,R),hoop(face-s*.018,R-.012),hoop(face,.318),hoop(face+s*.004,.290)},"101014","grain",.5,RUBBER)
    m:rings({hoop(face+s*.0045,.292),hoop(face+s*.0060,.286),hoop(face+s*.0060,.236),hoop(face+s*.0045,.230)},"f2ead8","grain",.4,RUBBER+1)
    m:rings({hoop(face+s*.004,.231),hoop(face-s*.004,.204)},"101014","grain",.4,RUBBER)
    m:at({face+s*sink*.16,cy,z},rz(-90*s),function()
        m:lathe({0,0,0},{{-.012,.206,.206},{.006,.205,.205},{.010,.190,.190},{-.004,.168,.168},{.006,.120,.120},{.026,.082,.082},{.036,.050,.050},{.038,0,0}},bright,"metal",28,.5,CHROME)
        for i=0,9 do
            m:at({0,0,0},ry(36*i+spin),function() m:box({.145,.004,0},{.052,.006,.013},"5b5c60","metal",4,CHROME) end)
        end
    end)
end

--- Where the shot goes in, on the white ring, seen from the middle of the wheel.
limo.HOLE = vec(0,.220,.143)

--- How the body settles when the front tire on the curb side has gone down.
function limo.lean(sink)
    return vec(0,-.40*sink,0),rx(deg(asin(.40*sink/limo.FRONT)))*rz(-deg(asin(.20*sink/limo.SIDE)))
end

--- Draw it. Travel is the distance driven and sink the drop of the front axle on the +X side.
function limo.build(m,travel,sink)
    local spin = (travel or 0)/limo.RADIUS*180/pi
    local o,R = limo.lean(sink or 0)
    m:at(o,R,function() m:part("limo",body) end)
    for _,s in ipairs(sides) do
        wheel(m,s,limo.FRONT,s==1 and sink or 0,spin)
        if s==1 and (sink or 0)>0 then
            local o = vec(limo.SIDE+.036+sink*.16,limo.RADIUS-sink,limo.FRONT)+limo.HOLE
            m:ball(o,{.004,.017,.017},"0c0b0d","flat",9,.5,RUBBER)
            for i=0,5 do
                local a = i*pi/3+.4
                m:tube({o+vec(.001,.012*cos(a),.012*sin(a)),o+vec(.003,.030*cos(a),.030*sin(a))},{.0045,.0008},"191820","flat",5,.4,RUBBER)
            end
        end
        wheel(m,s,limo.REAR,0,spin)
    end
end

--- The middle of the tire that gets it, in the car's own space.
limo.TIRE = vec(limo.SIDE+.02,limo.RADIUS,limo.FRONT)

return limo
