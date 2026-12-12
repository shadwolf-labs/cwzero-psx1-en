-- From a title state: Duel; dumps at the select screen and the VS screen; fine shots around the fight start.
local p = { { frame = 10, press = "START" }, { frame = 360, press = "DOWN", hold = 4 }, { frame = 480, press = "CIRCLE" } }
p[#p+1] = { frame = 690, dump = "sel" }
for i = 0, 12 do p[#p+1] = { frame = 700 + i * 120, press = "CIRCLE" } end
p[#p+1] = { frame = 1200, dump = "vs" }
for i = 0, 40 do p[#p+1] = { frame = 2300 + i * 20, shot = string.format("f%02d", i) } end
p[#p+1] = { frame = 2600, dump = "fight" }
p[#p+1] = { frame = 3110, quit = true }
return p
