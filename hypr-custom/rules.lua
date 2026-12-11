-- Custom rules (converted from custom/rules.conf)
hl.window_rule({ match = { fullscreen = true }, border_size = 7, rounding = 0 })

hl.workspace_rule({ workspace = "special:form-fill", gaps_out = 30 }) -- agent-browser scratchpad (SUPER+C; no auto-launch — repurposed from the old opencode terminal scratchpad 2026-11-30)
hl.workspace_rule({ workspace = "special:browser", gaps_out = 30 })

-- Agent browser windows (bundled Chrome-for-Testing launched by agent-browser,
-- class from --class=agent-browser in ~/.agent-browser/config.json args; the
-- dedicated fills Helium instance, class from mcp-fills.zsh --class=form-fill-helium,
-- user-data-dir ~/.config/helium-fills, port 9223; and the CloakBrowser fills
-- instance, class from mcp-cloak.zsh --class=form-fill-cloak, user-data-dir
-- ~/.config/cloak-fills, port 9224): open on the special:form-fill
-- scratchpad silently, never take initial focus, and ignore activation requests —
-- so agent browsers can never grab the user's focus, cursor, or workspace.
-- (Headless runs have no window; this only bites on headed runs.)
-- Toggle the scratchpad with SUPER+C.
hl.window_rule({
    match = { class = "^(agent-browser|form-fill-helium|form-fill-cloak|form-fill-patchright)$" },
    no_initial_focus = true,
    workspace = "special:form-fill silent",
    suppress_event = "activate",
})

-- Kitty (the opencode TUI): oh-my-opencode-slim's multiplexer spawns subagent
-- panes via `kitten @ launch --keep-focus`, but kitty still fires an
-- xdg-activation request on the launch when the kitty OS window is unfocused —
-- with misc:focus_on_activate=true Hyprland honored it, ripping focus + cursor
-- from whatever app was active on every subagent pane spawn (2026-12-09).
-- Block app-initiated activation only; user focus (click, new-window spawn,
-- alt-tab, keybind dispatch — e.g. SUPER+O monitor moves with follow+warp) is
-- unaffected and must keep working.
hl.window_rule({
    match = { class = "^kitty$" },
    suppress_event = "activate",
})

-- Window list sidebar (Super+Tab): matches the sideleft/sideright slide rules
-- in framework rules.lua; namespace is set in quickshell WindowList.qml
hl.layer_rule({ match = { namespace = "quickshell:windowList" }, animation = "slide left" })
