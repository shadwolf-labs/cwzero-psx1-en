-- Find the game's button memory: RAM dumps with no button, with CIRCLE held, with CROSS held (from a state).
local p = {}
p[#p+1] = { frame = 20, dump = "none" }
p[#p+1] = { frame = 30, press = "CIRCLE", hold = 20 }
p[#p+1] = { frame = 45, dump = "circle" }
p[#p+1] = { frame = 70, press = "CROSS", hold = 20 }
p[#p+1] = { frame = 85, dump = "cross" }
p[#p+1] = { frame = 120, dump = "none2" }
p[#p+1] = { frame = 125, quit = true }
return p
