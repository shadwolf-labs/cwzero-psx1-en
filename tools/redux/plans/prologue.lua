-- From power-on: the prologue scroll (shots every 300 frames), then the title (shots + states every 200 frames).
local p = {}
for i = 0, 15 do p[#p+1] = { frame = 1900 + i * 300, shot = string.format("p%02d", i) } end
for i = 0, 7 do
    p[#p+1] = { frame = 6500 + i * 200, shot = string.format("t%d", i) }
    p[#p+1] = { frame = 6501 + i * 200, state = string.format("t%d", i) }
end
p[#p+1] = { frame = 8100, quit = true }
return p
