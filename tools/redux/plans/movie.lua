-- From power-on: let the prologue run into the opening movie; shots every 30 frames around the credit.
local p = {}
for i = 0, 50 do p[#p+1] = { frame = 5800 + i * 30, shot = string.format("m%02d", i) } end
p[#p+1] = { frame = 7330, quit = true }
return p
