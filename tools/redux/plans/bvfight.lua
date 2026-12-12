-- From a fight state (captures/bv1/fight.sstate): breakpoints at YM_ADDR (comma-separated) (YM_KIND Exec/Write/Read, YM_W) from F2, attack
-- buttons for YM_SECS seconds (default 20), screenshot at the end.
local secs = tonumber(os.getenv("YM_SECS") or "20")
local p = {}
for a in string.gmatch(os.getenv("YM_ADDR"), "[^,]+") do  -- several addresses: comma-separated
    p[#p+1] = { frame = 2, bp = tonumber(a, 16), kind = os.getenv("YM_KIND") or "Exec",
                width = tonumber(os.getenv("YM_W") or "4"), max = tonumber(os.getenv("YM_BPMAX") or "300") }
end
local keys = { "SQUARE", "SQUARE", "CIRCLE", "SQUARE", "TRIANGLE", "SQUARE", "CROSS", "SQUARE", "CIRCLE", "SQUARE" }
for i = 0, secs * 2 - 1 do p[#p+1] = { frame = 10 + i * 30, press = keys[i % #keys + 1], hold = 4 } end
p[#p+1] = { frame = 20 + secs * 60, shot = "end", state = "end" }
p[#p+1] = { frame = 22 + secs * 60, quit = true }
return p
