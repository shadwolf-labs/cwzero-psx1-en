-- From a title-screen state (Press START): menu, Options (4th item), then its rows.
local p = { { frame = 10, press = "START" }, { frame = 280, shot = "menu" } }
for i = 1, 3 do p[#p+1] = { frame = 300 + i * 60, press = "DOWN", hold = 4 } end
p[#p+1] = { frame = 520, shot = "menu4" }
p[#p+1] = { frame = 540, press = "CIRCLE" }
p[#p+1] = { frame = 700, state = "opt" }
for i = 0, 9 do
    p[#p+1] = { frame = 760 + i * 60, shot = string.format("opt%d", i) }
    p[#p+1] = { frame = 790 + i * 60, press = "DOWN", hold = 4 }
end
p[#p+1] = { frame = 1400, quit = true }
return p
