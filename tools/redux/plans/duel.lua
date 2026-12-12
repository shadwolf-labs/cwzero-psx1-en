-- From a title state: menu, Duel (2nd item), then circle through the setup; shots every 60 frames.
local p = { { frame = 10, press = "START" }, { frame = 360, press = "DOWN", hold = 4 }, { frame = 480, press = "CIRCLE" } }
for i = 0, 40 do p[#p+1] = { frame = 600 + i * 60, shot = string.format("d%02d", i) } end
for i = 0, 12 do p[#p+1] = { frame = 700 + i * 120, press = "CIRCLE" } end
p[#p+1] = { frame = 1500, state = "duel" }
p[#p+1] = { frame = 3100, quit = true }
return p
