local props={}
local teal="1c665b"
function props.lotion(m)
    m:lathe({0,0,0},{{-.082,0},{-.082,.038},{-.077,.043},{.074,.043},{.09,.036},{.097,.019},{.097,0}},"f7ebc6","grain",12)
    m:tube({{0,.096,0},{0,.114,0}},.023,teal)
    m:tube({{0,.11,0},{0,.132,0}},.008,"e2dab3")
    m:box({0,.132,0},{.072,.012,.019},teal)
    m:tube({{0,.01,0},{0,.069,0}},.0435,teal,"grain",12)
    m:hang("lotion",.081,.039,{0,.045,.044})
end
function props.keys(m,angle,tilt)
    local centre=vec(0,-.014,0)
    local plane=rx(tilt)
    local loop={}
    for j=0,20 do loop[j+1]=centre+plane*vec(.022*cos(j*pi/10),.022*sin(j*pi/10),0) end
    m:tube(loop,.0028,"fed981","grain",6)
    m:at(centre+plane*vec(0,-.020,.002),rz(angle),function(m)
        m:tube({{0,.002,0},{0,-.024,0}},.004,"d39f50")
        m:box({0,-.038,.003},{.037,.041,.014},"422936")
        m:box({0,-.08,.003},{.015,.054,.005},"e1c683")
        m:box({.002,-.081,.006},{.002,.046,.001},"947446")
        for i=0,3 do m:box({-.009,-.074-.009*i,.003},{.006,.004,.005},"e1c683") end
        m:box({0,-.038,.011},{.028,.032,.004},"e95085")
        m:ball({0,-.041,.013},{.007,.008,.003},"ffd26c")
        m:box({0,-.03,.013},{.013,.009,.004},"ffd26c")
    end)
end
return props
