local p = {}
for i = 1, 60 do p[#p+1] = { frame = i * 300, shot = string.format("v%03d", i) } end
for i = 1, 180 do p[#p+1] = { frame = 50 + i * 100, press = "CIRCLE" } end
p[#p+1] = { frame = 18050, state = "story3_end" }
p[#p+1] = { frame = 18060, quit = true }
return p
