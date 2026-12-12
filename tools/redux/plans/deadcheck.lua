-- Exec breakpoints on functions that nothing seems to call (candidates for new code), while mashing buttons.
local p = {}
for _, a in ipairs({ 0x8003d184, 0x8001fd90, 0x80020774, 0x80055b90, 0x80055744, 0x8005535c }) do
    p[#p+1] = { frame = 1, bp = a, max = 3 }
end
local keys = { "CIRCLE", "CROSS", "UP", "LEFT", "SQUARE", "RIGHT", "TRIANGLE", "DOWN", "R1", "L1", "CIRCLE", "START" }
for i = 1, 300 do p[#p+1] = { frame = 20 + i * 20, press = keys[(i % #keys) + 1], hold = 12 } end
p[#p+1] = { frame = 6100, shot = "end" }
p[#p+1] = { frame = 6110, quit = true }
return p
