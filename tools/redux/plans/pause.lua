-- From a title state (captures/t12b/s3.sstate): into the fight, pause, walk the pause menu (screen position, quit question).
local p = { { frame = 10, press = "START" }, { frame = 360, press = "DOWN", hold = 4 }, { frame = 480, press = "CIRCLE" } }
for i = 0, 12 do p[#p+1] = { frame = 700 + i * 120, press = "CIRCLE" } end
p[#p+1] = { frame = 3100, shot = "fight" }
p[#p+1] = { frame = 1900, shot = "intro1" }
p[#p+1] = { frame = 2050, shot = "intro2" }
p[#p+1] = { frame = 3120, press = "START" }
p[#p+1] = { frame = 3180, shot = "p0" }
p[#p+1] = { frame = 3200, press = "DOWN" }
p[#p+1] = { frame = 3240, shot = "p1" }
p[#p+1] = { frame = 3260, press = "CIRCLE" }
p[#p+1] = { frame = 3320, shot = "pos" }
p[#p+1] = { frame = 3340, press = "CIRCLE" }
p[#p+1] = { frame = 3400, shot = "p2" }
p[#p+1] = { frame = 3420, press = "DOWN" }
p[#p+1] = { frame = 3440, press = "DOWN" }
p[#p+1] = { frame = 3480, shot = "p3" }
p[#p+1] = { frame = 3500, press = "CIRCLE" }
p[#p+1] = { frame = 3560, shot = "quit" }
p[#p+1] = { frame = 3580, press = "DOWN" }
p[#p+1] = { frame = 3620, shot = "quit2" }
p[#p+1] = { frame = 3630, dump = "m" }
p[#p+1] = { frame = 3650, quit = true }
table.sort(p, function(a, b) return a.frame < b.frame end)
return p
