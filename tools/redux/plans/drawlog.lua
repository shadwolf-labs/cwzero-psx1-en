-- From a state: log calls of the GPU list-DMA start $80062064 (a0 = first packet) and their callers, a few frames.
local p = { { frame = 5, bp = 0x80062064, max = 12, a0bytes = 32 } }
p[#p+1] = { frame = 8, pc = true }
p[#p+1] = { frame = 40, quit = true }
return p
