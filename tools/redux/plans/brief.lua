-- From power-on (new game) to the first briefing and the hangar: nav1 + nav2 presses (NOTES.md "Game flow"),
-- then screenshots every YM_EVERY frames (default 30) from YM_S0 (10200) to YM_S1 (15300); dumps every YM_DUMP.
local p = {}
for _, f in ipairs({ 2700, 3060, 3420 }) do p[#p + 1] = { frame = f, press = "START" } end
for _, f in ipairs({ 3780, 4140, 4500, 4860 }) do p[#p + 1] = { frame = f, press = "CIRCLE" } end
local o = 7020
for _, s in ipairs({ { 60, "CIRCLE" }, { 180, "CIRCLE" }, { 300, "CIRCLE" }, { 420, "START" }, { 660, "CIRCLE" },
                     { 900, "CIRCLE" }, { 1140, "CIRCLE" }, { 1380, "CIRCLE" }, { 1620, "CIRCLE" }, { 1860, "CIRCLE" } }) do
    p[#p + 1] = { frame = o + s[1], press = s[2] }
end
local s0 = tonumber(os.getenv("YM_S0") or "10200")
local s1 = tonumber(os.getenv("YM_S1") or "15300")
local every = tonumber(os.getenv("YM_EVERY") or "30")
local dump = tonumber(os.getenv("YM_DUMP") or "0")
for f = s0, s1, every do p[#p + 1] = { frame = f, shot = string.format("s%05d", f) } end
if dump > 0 then for f = s0, s1, dump do p[#p + 1] = { frame = f + 1, dump = string.format("d%05d", f) } end end
if os.getenv("YM_STATE") then p[#p + 1] = { frame = s1 + 1, state = os.getenv("YM_STATE") } end
p[#p + 1] = { frame = s1 + 2, quit = true }
table.sort(p, function(a, b) return a.frame < b.frame end)
return p
