local p = {}
for i = 1, 180 do p[#p+1] = { frame = 50 + i * 100, press = "CIRCLE" } end
for _, f in ipairs({9820, 9880, 9900, 9940}) do p[#p+1] = { frame = f, shot = "b" .. f }; p[#p+1] = { frame = f, dump = "b" .. f } end
p[#p+1] = { frame = 9800, state = "battle1" }
p[#p+1] = { frame = 9950, quit = true }
return p
