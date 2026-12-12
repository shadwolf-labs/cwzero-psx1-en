local p = {}
for i = 1, 40 do p[#p+1] = { frame = i * 150, shot = string.format("s%03d", i) } end
for i = 1, 30 do p[#p+1] = { frame = 900 + i * 180, press = (i % 3 == 0) and "START" or "CROSS" } end
p[#p+1] = { frame = 6000, state = "boot_end" }
p[#p+1] = { frame = 6010, quit = true }
return p
