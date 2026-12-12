-- From captures/nav1/end.sstate: nav2's presses up to GAME.EXE start, then hold L2 + D-pad R,D,L,U x2 (debug menu).
local p = {}
local SEQ = {}
for k in string.gmatch(os.getenv("YM_SEQ") or "RIGHT,DOWN,LEFT,UP", "[^,]+") do SEQ[#SEQ + 1] = k end
for _, s in ipairs({ { 60, "CIRCLE" }, { 180, "CIRCLE" }, { 300, "CIRCLE" }, { 420, "START" }, { 660, "CIRCLE" }, { 900, "CIRCLE" } }) do
    p[#p + 1] = { frame = s[1], press = s[2] }
end
local s0 = tonumber(os.getenv("YM_S0") or "880")
p[#p + 1] = { frame = s0, press = os.getenv("YM_HOLDKEY") or "L2", hold = 900 }
local f = s0 + 30
while f < s0 + 860 do
    for _, k in ipairs(SEQ) do p[#p + 1] = { frame = f, press = k, hold = 4 }; f = f + 10 end
end
for g = 800, s0 + 1400, 60 do p[#p + 1] = { frame = g, shot = string.format("s%05d", g) } end
p[#p + 1] = { frame = s0 + 1401, state = "dipsw" }
p[#p + 1] = { frame = s0 + 1402, quit = true }
table.sort(p, function(a, b) return a.frame < b.frame end)
return p
