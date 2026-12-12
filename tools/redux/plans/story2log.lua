-- story2.lua plus a log of CdIntToPos calls (sector numbers asked for). Needs -debugger.
local p = dofile(os.getenv("YM_PLANDIR") .. "/story2.lua")
table.insert(p, 1, { frame = 1, bp = 0x800710d8, max = 500 })
return p
