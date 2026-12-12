-- From a state: log malloc ($8005DDA8, a0 = size) and free calls while pressing Circle now and then.
local p = { { frame = 1, bp = 0x8005DDA8, max = 300 } }
for i = 1, 20 do p[#p+1] = { frame = i * 150, press = "CIRCLE" } end
p[#p+1] = { frame = 3000, dump = "end" }
p[#p+1] = { frame = 3001, quit = true }
return p
