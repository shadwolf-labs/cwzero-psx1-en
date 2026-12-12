-- VRAM/RAM survey through story2 (same presses as story2.lua), dumps every 150 frames.
local p = {}
p[#p+1] = { frame = 30, press = "START" }
for i = 1, 60 do p[#p+1] = { frame = 50 + i * 100, press = "CIRCLE" } end
for i = 1, 40 do p[#p+1] = { frame = i * 150, dump = string.format("v%04d", i * 150) } end
p[#p+1] = { frame = 6060, quit = true }
return p
