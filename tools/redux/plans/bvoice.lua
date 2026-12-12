-- From a title state (captures/t13b/s3.sstate): into a Duel, save state "pre" before the stage intro, log writes to
-- the sound key-on masks ($800A9F98, YM_ADDR to change) from F1500, and fight a little (attack buttons) from F3100.
local a = tonumber(os.getenv("YM_ADDR") or "800A9F98", 16)
local p = { { frame = 10, press = "START" }, { frame = 360, press = "DOWN", hold = 4 }, { frame = 480, press = "CIRCLE" } }
for i = 0, 12 do p[#p+1] = { frame = 700 + i * 120, press = "CIRCLE" } end
p[#p+1] = { frame = 1500, state = "pre" }
p[#p+1] = { frame = 1501, bp = a, kind = os.getenv("YM_KIND") or "Write", width = 4, max = 400 }
local keys = { "SQUARE", "SQUARE", "CIRCLE", "SQUARE", "TRIANGLE", "SQUARE", "CROSS", "SQUARE", "CIRCLE", "SQUARE" }
for i = 0, 39 do p[#p+1] = { frame = 3100 + i * 30, press = keys[i % #keys + 1], hold = 4 } end
local every = tonumber(os.getenv("YM_EVERY") or "0")   -- screenshots every N frames from F1600 (0 = none)
if every > 0 then for f = 1600, 4290, every do p[#p+1] = { frame = f, shot = string.format("s%05d", f) } end end
p[#p+1] = { frame = 3000, shot = "f0" }
p[#p+1] = { frame = 3700, shot = "f1" }
p[#p+1] = { frame = 4300, shot = "f2", state = "fight" }
p[#p+1] = { frame = 4310, quit = true }
table.sort(p, function(x, y) return x.frame < y.frame end)
return p
