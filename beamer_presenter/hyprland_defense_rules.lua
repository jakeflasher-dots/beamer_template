-- =============================================================================
-- Hyprland 0.55–0.57+ Native Lua Rules for HyprBeamer (`~/.config/hypr/hyprland.lua`)
--
-- Note: HyprBeamer automatically applies these exact rules at runtime via
-- `hyprctl eval "hl.window_rule(...)"`, so manual config editing is NOT required.
-- Runtime handles are kept in `_G._hyprbeamer_rules`: re-applying first disables
-- the previous handles (`r:set_enabled(false)`), and quitting HyprBeamer disables
-- and clears them. `hyprctl reload` wipes runtime rules; HyprBeamer re-applies
-- them on the `configreloaded` event from `.socket2.sock`.
-- If you want permanent rules in `~/.config/hypr/lua/window_rules.lua`, paste below
-- (permanent rules are not stored in `_G._hyprbeamer_rules`, so HyprBeamer never
-- disables them).
-- =============================================================================

hl.window_rule({
    name             = "hyprbeamer-audience",
    match            = { title = "^(HyprBeamer Audience)$" },
    float            = true,
    border_size      = 0,
    rounding         = 0,
    no_anim          = true,
    no_blur          = true,
    no_shadow        = true,
    no_dim           = true,
    opaque           = true,
    render_unfocused = true,
    idle_inhibit     = "always",
    no_initial_focus = true,   -- keep keyboard focus on the Console
})

hl.window_rule({
    name         = "hyprbeamer-console",
    match        = { title = "^(HyprBeamer Presenter Console)$" },
    no_dim       = true,
    opaque       = true,
    idle_inhibit = "always",
})
