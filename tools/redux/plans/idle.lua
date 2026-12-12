-- Boot and wait on the title screen (prologue scroll, then the opening movie): a screenshot every 240 frames.
local p = {}
for i = 1, 45 do p[#p+1] = { frame = i * 240, shot = string.format("i%03d", i) } end
p[#p+1] = { frame = 10810, quit = true }
return p
