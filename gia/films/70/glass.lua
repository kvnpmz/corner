local d=require("house.drawing")
local g={}
function g.maps(t)
    t.bank=d.sign("BANK",512,94,"202a42","ffc46e","956b40",true):grain(4)
end

--- An open frame around the live eyes, in a miniature reconstruction of the night at the bank.
function g.street(m)
    m:box({.345,1.1,-.72},{3,2,.02},"21223a","plaster")
    m:box({.345,1.34,.06},{.69,.21,.015},"57303a","cloth")
    m:box({.345,1.248,.066},{.045,.163,.013},"2f2229","metal")
    m:box({.345,.984,.073},{.65,.241,.016},"37435b","plaster")
    m:box({.345,1.082,.084},{.62,.041,.01},"5d6373","plaster")
    for j=-4,4 do
        m:box({.345+j*.037,.985,.088},{.028,.14,.011},"202937","elm")
        m:box({.345+j*.037,1.006,.094},{.024,.118,.004},"d78a4b","grain")
        m:box({.345+j*.037,1,.097},{.003,.122,.003},"2a2434","metal")
        m:box({.345+j*.037,1.011,.097},{.032,.005,.003},"2a2434","metal")
    end
    m:hang("bank",.138,.026,{.345,1.057,.101})
    for _,s in ipairs{-1,1} do
        m:box({.345+.14*s,1.132,.069},{.16,.14,.016},"33364d","plaster")
        m:box({.345+.098*s,1.155,.073},{.07,.16,.019},"181a2a","cloth")
    end
    m:box({.345,1.201,.07},{.181,.109,.01},"292131","cloth")
end
function g.frame(m,f)
    local h=keys(f,{{1069,-.007},{1075,-.007},{1083,.001},{1087,0}})
    m:at({.345,1.129+h,.119},rz(-2+ease(f,1074,1085)*2),function(m)
        for _,s in ipairs{-1,1} do
            m:box({0,.026*s,0},{.143,.02,.009},"211c29","metal")
            m:box({.068*s,0,0},{.012,.053,.009},"211c29","metal")
            m:box({0,.0165*s,.005},{.126,.0016,.002},"c89167","metal")
            m:box({.063*s,0,.005},{.0015,.034,.002},"b4967d","metal")
        end
        m:box({0,-.036,0},{.028,.006,.005},"100e18","metal")
    end)
end
return g
