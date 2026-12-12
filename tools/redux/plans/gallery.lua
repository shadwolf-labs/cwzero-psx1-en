-- From a title state (Press START): menu, Design Archive (3rd item), then browse.
local p = { { frame = 10, press = "START" } }
for i = 1, 2 do p[#p+1] = { frame = 300 + i * 60, press = "DOWN", hold = 4 } end
p[#p+1] = { frame = 480, press = "CIRCLE" }
for i = 0, 3 do p[#p+1] = { frame = 650 + i * 60, shot = string.format("g%d", i) } end
p[#p+1] = { frame = 900, state = "gal" }
p[#p+1] = { frame = 901, dump = "gal" }
p[#p+1] = { frame = 920, press = "CIRCLE" }
for i = 0, 3 do p[#p+1] = { frame = 1000 + i * 80, shot = string.format("h%d", i) } end
p[#p+1] = { frame = 1300, press = "RIGHT", hold = 4 }
p[#p+1] = { frame = 1400, shot = "h4" }
p[#p+1] = { frame = 1420, press = "CIRCLE" }
p[#p+1] = { frame = 1550, shot = "h5" }
p[#p+1] = { frame = 1600, quit = true }
return p
