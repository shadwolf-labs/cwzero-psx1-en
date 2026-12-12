-- From a battle state: log each distinct code passed to the glyph maker $8002F53C (BIOS font) with its caller.
local p = { { frame = 1, bp = 0x800634C8, max = 60 } }
p[#p+1] = { frame = 200, shot = "g200" }
p[#p+1] = { frame = 400, quit = true }
return p
