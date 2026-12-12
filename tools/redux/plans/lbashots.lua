-- As lbalog.lua (boot to the first battle pressing Circle, log CdIntToPos calls) plus a screenshot every 200 frames.
local p = dofile(os.getenv("YM_PLANDIR") .. "/lbalog.lua")
for i = 1, 48 do p[#p+1] = { frame = i * 200, shot = string.format("w%03d", i) } end
return p
