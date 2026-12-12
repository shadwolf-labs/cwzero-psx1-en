-- From a title state: Duel as in duel.lua, then log writes to the sound chip's key-on register (who starts samples).
local p = { { frame = 10, press = "START" }, { frame = 360, press = "DOWN", hold = 4 }, { frame = 480, press = "CIRCLE" } }
for i = 0, 12 do p[#p+1] = { frame = 700 + i * 120, press = "CIRCLE" } end
p[#p+1] = { frame = 1900, bp = 0x8006a4f8, max = 400, ifreg = "a0", ifval = 1 }
for i = 0, 40 do p[#p+1] = { frame = 2300 + i * 30, press = (i % 3 == 0) and "SQUARE" or ((i % 3 == 1) and "CIRCLE" or "TRIANGLE") } end
p[#p+1] = { frame = 2400, shot = "k1" }
p[#p+1] = { frame = 3600, quit = true }
return p
