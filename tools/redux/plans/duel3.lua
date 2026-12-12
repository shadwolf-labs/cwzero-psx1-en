-- From the duel state (VS screen): circle through, fine shots around the fight start, dumps.
local p = {}
for i = 0, 8 do p[#p+1] = { frame = 10 + i * 120, press = "CIRCLE" } end
for i = 0, 59 do p[#p+1] = { frame = 900 + i * 15, shot = string.format("s%02d", i) } end
for i = 0, 5 do p[#p+1] = { frame = 1000 + i * 120, dump = string.format("m%d", i) } end
p[#p+1] = { frame = 1800, quit = true }
return p
