assert(io == nil and os == nil and debug == nil and package == nil)
assert(load == nil and loadfile == nil and dofile == nil and string.dump == nil)
assert(math.randomseed == nil and collectgarbage == nil and print == nil)
assert(not pcall(require, "../probe"))
assert(not pcall(require, "/probe"))
assert(not pcall(require, "io"))
assert(not pcall(require, "os"))
assert(not pcall(require, "debug"))
assert(rawget(_G, "package") == nil)
assert(not _G.already_ran)
_G.already_ran = true
return {
    version = _VERSION,
    sealed = true,
    draw = {math.random(), math.random(1, 100), math.random(-10, -1)}
}
