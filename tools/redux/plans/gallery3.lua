-- From a title state: Design Archive -> Characters -> Warrius Zero -> first picture; memory of each step in shots.
local p = { { frame = 10, press = "START" } }
for i = 1, 2 do p[#p+1] = { frame = 300 + i * 60, press = "DOWN", hold = 4 } end
p[#p+1] = { frame = 480, press = "CIRCLE" }
p[#p+1] = { frame = 800, shot = "a_menu" }
p[#p+1] = { frame = 820, press = "CIRCLE" }
p[#p+1] = { frame = 1000, shot = "b_chars" }
p[#p+1] = { frame = 1020, press = "CIRCLE" }
p[#p+1] = { frame = 1200, shot = "c_zero" }
p[#p+1] = { frame = 1220, press = "CIRCLE" }
for i = 0, 3 do p[#p+1] = { frame = 1400 + i * 100, shot = string.format("d_pic%d", i) } end
p[#p+1] = { frame = 1720, press = "RIGHT", hold = 4 }
p[#p+1] = { frame = 1850, shot = "e_pic2" }
p[#p+1] = { frame = 1900, press = "CIRCLE" }
for i = 0, 4 do p[#p+1] = { frame = 2100 + i * 90, shot = string.format("f_full%d", i) } end
p[#p+1] = { frame = 2600, quit = true }
return p
