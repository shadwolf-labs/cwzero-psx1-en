-- Boot to GAME START and open the hidden debug menu (DIP_SW.BIN): hold L2 and roll the D-pad
-- Right, Down, Left, Up twice while GAME.EXE starts (table in DIP_SW, NOTES.md). Then YM_KEYS (optional).
local p = {}
for i, f in ipairs({ 2700, 3060, 3420 }) do p[#p + 1] = { frame = f, press = "START" } end
-- (GAME.EXE starts soon after the third START)
local s0 = tonumber(os.getenv("YM_S0") or "3430")
p[#p + 1] = { frame = s0, press = "L2", hold = 1500 }
local seq = { "RIGHT", "DOWN", "LEFT", "UP" }
local f = s0 + 10
while f < s0 + 1450 do
    for _, k in ipairs(seq) do p[#p + 1] = { frame = f, press = k, hold = 4 }; f = f + 10 end
end
for g = s0, s0 + 1800, 120 do p[#p + 1] = { frame = g, shot = string.format("s%05d", g) } end
p[#p + 1] = { frame = s0 + 1802, quit = true }
table.sort(p, function(a, b) return a.frame < b.frame end)
return p
