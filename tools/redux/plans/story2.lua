local p = {}
p[#p+1] = { frame = 30, press = "START" }
for i = 1, 60 do p[#p+1] = { frame = i * 100, shot = string.format("u%03d", i) } end
for i = 1, 60 do p[#p+1] = { frame = 50 + i * 100, press = "CIRCLE" } end
p[#p+1] = { frame = 2000, dump = "d2000" }
p[#p+1] = { frame = 4000, dump = "d4000" }
p[#p+1] = { frame = 6000, dump = "d6000" }
p[#p+1] = { frame = 6050, state = "story2_end" }
p[#p+1] = { frame = 6060, quit = true }
return p
