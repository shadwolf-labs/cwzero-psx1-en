-- Boot to the first battle pressing Circle (as battle1.lua) and log every CdIntToPos call (0x800710d8, a0 = sector)
-- with its caller. Needs YM_REDUX_ARGS="-interpreter -debugger".
local p = { { frame = 1, bp = 0x800710d8, max = 5000 } }
for i = 1, 100 do p[#p+1] = { frame = 50 + i * 100, press = "CIRCLE" } end
p[#p+1] = { frame = 9800, state = "battle1" }
p[#p+1] = { frame = 9810, quit = true }
return p
