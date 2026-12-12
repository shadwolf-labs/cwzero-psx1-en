-- From the first-battle state: put the English font block, hooks and a test line into memory, then watch.
local b = os.getenv("YM_B")
local p = {
  { frame = 2, load = b .. "/t_home.bin", addr = 0x800E0000 },
  { frame = 2, load = b .. "/t_krom.bin", addr = 0x800634C8 },
  { frame = 2, load = b .. "/t_b51.bin", addr = 0x8005D918 },
  { frame = 2, load = b .. "/t_text.bin", addr = 0x800BE0A4 },
}
for i = 1, 8 do p[#p+1] = { frame = 60 + i * 30, shot = string.format("e%02d", i) } end
p[#p+1] = { frame = 400, quit = true }
return p
