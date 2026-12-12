-- From a title state (Press START): menu, Space Saga, story select screen; shots, dump, state.
local p = { { frame = 10, press = "START" }, { frame = 400, press = "CIRCLE" } }
for i = 0, 3 do p[#p+1] = { frame = 700 + i * 120, shot = string.format("sel%d", i) } end
p[#p+1] = { frame = 1100, dump = "sel" }
p[#p+1] = { frame = 1101, state = "sel" }
for i = 1, 3 do
    p[#p+1] = { frame = 1100 + i * 90, press = "RIGHT", hold = 4 }
    p[#p+1] = { frame = 1160 + i * 90, shot = string.format("r%d", i) }
end
p[#p+1] = { frame = 1500, quit = true }
return p
