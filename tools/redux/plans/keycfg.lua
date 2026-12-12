-- From the options state (cursor on Difficulty): down to Key Config, open it, shots.
local p = {}
for i = 1, 5 do p[#p+1] = { frame = i * 40, press = "DOWN", hold = 4 } end
p[#p+1] = { frame = 260, press = "CIRCLE" }
for i = 0, 3 do p[#p+1] = { frame = 400 + i * 100, shot = string.format("k%d", i) } end
p[#p+1] = { frame = 760, quit = true }
return p
