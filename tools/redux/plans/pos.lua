-- From a title state (captures/t12b/s3.sstate): into the fight, pause, pause, screen position screen.
local p = { { frame = 10, press = "START" }, { frame = 360, press = "DOWN", hold = 4 }, { frame = 480, press = "CIRCLE" } }
for i = 0, 12 do p[#p+1] = { frame = 700 + i * 120, press = "CIRCLE" } end
p[#p+1] = { frame = 3100, shot = "fight" }
p[#p+1] = { frame = 1900, shot = "intro1" }
p[#p+1] = { frame = 2050, shot = "intro2" }
p[#p+1] = { frame = 3120, press = "START" }
p[#p+1] = { frame = 3180, shot = "p0" }
p[#p+1] = { frame = 3200, press = "CIRCLE" }
p[#p+1] = { frame = 3260, shot = "pos" }
p[#p+1] = { frame = 3280, press = "RIGHT", hold = 20 }
p[#p+1] = { frame = 3320, shot = "pos2" }
p[#p+1] = { frame = 3330, quit = true }
table.sort(p, function(a, b) return a.frame < b.frame end)
return p
