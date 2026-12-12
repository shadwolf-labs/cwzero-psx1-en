-- From power-on: skip the prologue; shots + states every 100 frames to catch the title screen.
local p = { { frame = 1750, press = "START" } }
for i = 0, 5 do
    p[#p+1] = { frame = 1900 + i * 100, shot = string.format("m%d", i) }
    p[#p+1] = { frame = 1901 + i * 100, state = string.format("m%d", i) }
end
p[#p+1] = { frame = 2500, quit = true }
return p
