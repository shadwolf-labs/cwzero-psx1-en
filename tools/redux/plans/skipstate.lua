-- From a prologue state: START (skip), then shots + states every 60 frames to catch the title screen.
local p = { { frame = 10, press = "START" } }
for i = 0, 5 do
    p[#p+1] = { frame = 100 + i * 60, shot = string.format("s%d", i) }
    p[#p+1] = { frame = 101 + i * 60, state = string.format("s%d", i) }
end
p[#p+1] = { frame = 500, quit = true }
return p
