-- From the story select state: choose (circle), shots every 40 frames, dump while round/planet text shows.
local p = { { frame = 10, press = "CIRCLE" } }
for i = 0, 11 do p[#p+1] = { frame = 40 + i * 40, shot = string.format("g%02d", i) } end
p[#p+1] = { frame = 140, dump = "g" }
p[#p+1] = { frame = 520, quit = true }
return p
