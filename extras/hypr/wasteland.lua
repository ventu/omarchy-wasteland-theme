-- Wasteland theme extras for Hyprland. Installed to ~/.config/hypr/wasteland.lua
-- by the theme's extras/install.sh, which adds require("hypr.wasteland") to
-- ~/.config/hypr/hyprland.lua. uninstall.sh removes both.

-- Boot animation window (class org.wasteland.boot): fullscreen, opaque, no
-- blur, shadow, border or animation. No workspace is assigned, so it stays on
-- the current one.
o.window("^org\\.wasteland\\.boot$", {
  fullscreen = true,
  no_anim = true,
  opaque = true,
  no_blur = true,
  no_shadow = true,
  border_size = 0,
  rounding = 0,
  opacity = "1.0 override 1.0 override 1.0 override",
  tag = "-default-opacity",
})

-- The wasteland.lock plugin draws the CRT power effects on these layers, so
-- Hyprland must not fade them in or out.
hl.layer_rule({ match = { namespace = "^(wasteland-crt|omarchy-lock-preview)$" }, no_anim = true, animation = "none" })

-- Boot animation after login. It checks the Wasteland extras itself and exits
-- at once when BOOT is off or another theme is in use.
o.exec_on_start("sleep 1 && " .. o.launch(os.getenv("HOME") .. "/.local/bin/wasteland-boot"))

-- Lock health check after login: if wasteland.lock failed to load (say, after
-- an Omarchy update), it turns Omarchy's own lock screen back on and says so.
-- Waits for the shell itself; does nothing if the theme folder is gone.
local lock_check = os.getenv("HOME") .. "/.config/omarchy/themes/wasteland/extras/bin/wasteland-lock-check"
o.exec_on_start("sleep 5; [ -x '" .. lock_check .. "' ] && '" .. lock_check .. "'")

-- Aura watch: recolours the extras when the background changes to one of the
-- zone wallpapers (and back). Sleeps on inotify; no polling. One copy only.
local aura_watch = os.getenv("HOME") .. "/.config/omarchy/themes/wasteland/extras/bin/wasteland-aura-watch"
o.exec_on_start("sleep 3; [ -x '" .. aura_watch .. "' ] && '" .. aura_watch .. "'")

-- Update check after login: one quiet git fetch (retried while the network
-- comes up); if a newer Wasteland is waiting, a notification offers it, once
-- per login. Off with UPDATE_CHECK=0 in features.conf.
local update_check = os.getenv("HOME") .. "/.config/omarchy/themes/wasteland/extras/bin/wasteland-update-check"
o.exec_on_start("sleep 30; [ -x '" .. update_check .. "' ] && '" .. update_check .. "' --login")
