-- From power-on: START every 150 frames from 1750 (skips the prologue, then the title), screenshots in between.
local p = {}
for i = 0, 5 do
    p[#p+1] = { frame = 1750 + i * 150, press = "START" }
    p[#p+1] = { frame = 1830 + i * 150, shot = string.format("title%d", i) }
end
p[#p+1] = { frame = 2700, quit = true }
return p
