local p = {}
p[#p+1] = { frame = 1300, press = "START" }
p[#p+1] = { frame = 1400, press = "CIRCLE" }
for i = 1, 48 do p[#p+1] = { frame = 1400 + i * 120, shot = string.format("t%03d", i) } end
for i = 1, 48 do p[#p+1] = { frame = 1460 + i * 120, press = "CIRCLE" } end
p[#p+1] = { frame = 7300, state = "story1_end" }
p[#p+1] = { frame = 7310, quit = true }
return p
