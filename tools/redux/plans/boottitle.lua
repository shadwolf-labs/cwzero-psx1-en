-- From power-on: skip the prologue with START at frame 2200, save state "title" at 2480 (title screen, as the
-- captures/t13b/s3.sstate used by pause.lua / bvoice.lua).
return { { frame = 2200, press = "START" }, { frame = 2480, shot = "title", state = "title" }, { frame = 2490, quit = true } }
