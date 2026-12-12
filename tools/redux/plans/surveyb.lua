-- VRAM/RAM survey through battle1 (same presses as battle1.lua), dumps every 300 frames.
local p = {}
for i = 1, 180 do p[#p+1] = { frame = 50 + i * 100, press = "CIRCLE" } end
for i = 1, 33 do p[#p+1] = { frame = i * 300, dump = string.format("v%05d", i * 300) } end
p[#p+1] = { frame = 9950, quit = true }
return p
