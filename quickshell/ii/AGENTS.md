# quickshell/ii

Symlinked from `~/.config/quickshell`. This is the end-4 style Quickshell shell.

## Icon installs

User icons go in `~/.local/share/icons/hicolor/scalable/apps/`. **Delete
`~/.local/share/icons/hicolor/icon-theme.cache` after adding files** — that
dir has no `index.theme`, so the cache can never be regenerated and GTK/Qt
serve the stale file list from it indefinitely (new icons silently don't
resolve). Verify with a fresh `python3` + `Gtk.IconTheme` lookup, and restart
quickshell to clear its in-memory icon caches. The bar's window list resolves
icons via `AppSearch.guessIcon` (desktop entry by window class → its icon
name), whose own `find` roots at `AppSearch.iconSearchRoots`: the `icons/`
tree of every `$XDG_DATA_DIRS` entry + `~/.local/share` + `/usr/share/pixmaps`
— QIcon's search universe (all themes, not just hicolor/Adwaita) without
QIcon's flakiness (~0.4s per unique name, cached). **`XDG_DATA_DIRS` in the
session env carries an unexpanded literal `$HOME/...`** (systemd
`Environment=` never expands variables) — `iconSearchRoots` expands it itself;
keep that or the flatpak export dirs silently break. `guessIcon` also matches the
window class against each entry's `StartupWMClass` (`DesktopEntry.startupClass`
— not `startupWmClass`) BEFORE the fuzzy searches; that's how Chromium-fork
window classes like `chromium-browser` resolve to `browserclaw`'s icon — keep
that lookup ahead of fuzzy or lookalike entries (brave-browser,
google-chrome) hijack the guess. A missed find is cached as `""`
in `AppSearch._resolvedIconFiles` until the next engine reload, so after
changing the search list, restart quickshell or re-save a config file so the
engine reloads with a fresh cache.

## Hot corners

`modules/ii/screenCorners/ScreenCorners.qml` filters its per-monitor corner
windows by `Config.options.sidebar.cornerOpen.screenList` (empty = all
screens; currently `["DP-3"]` in `~/.config/illogical-impulse/config.json`).
Corner windows also hide while that monitor's active workspace has a
fullscreen window — don't mistake that for the filter misbehaving.

## Lock screen temp workspaces (important)

`modules/ii/lock/Lock.qml` parks every monitor on a temporary workspace with a
huge ID (`2147483647 - <saved workspace>`) when locking, and restores each
monitor on unlock. If you touch this logic:

- Restore must be verify-and-retry (read back actual state via
  `HyprlandData.monitors`), never fire-and-forget — a single early batch races
  DPMS wake/unlock and permanently strands monitors on huge-ID workspaces
  (the "absurd workspace number" bug).
- Never save or re-park a workspace whose ID is > 1000000 — that is a temp.
- `services/HyprlandData.qml` deliberately filters workspace IDs to 1..100 to
  hide these temps from the bar; keep that filter in sync.

Hyprland 0.56.x has no `deleteworkspace` dispatcher; leftover empty temp
workspaces can only be cleared by restarting Hyprland.

## Window list sidebar (`modules/ii/windowList/`)

Super+Tab (or Super+Shift+Tab) toggles a left-docked list of windows grouped
by workspace (`quickshell:windowListToggle`; rows are drag-and-droppable
between sections). Super+Tab previously opened the overview grid — it is
rebound in `custom/keybinds.lua` via `hl.unbind("SUPER + TAB")` + rebind;
Super+R still opens the grid overview.

- Slide-in animation is a Hyprland layer rule in `~/dotfiles/hypr-custom/rules.lua`
  (`quickshell:windowList → animation "slide left"`), same mechanism as the
  framework's `quickshell:sidebarRight`/`sidebarLeft` rules — not QML code.
- The panel uses `exclusiveZone: 0` (not `ExclusionMode.Ignore`) so the
  compositor pushes it below the bar's reserved zone like the sidebars; Escape
  works because `windowListBackground` binds `focus: GlobalStates.windowListOpen`
  (without active focus the `Keys.onPressed` never fires).

- **Hyprland 0.57 special workspaces have NO `workspace.id`** in
  `hyprctl clients -j` / `hyprctl workspaces -j` — only
  `address` (`special:browser`) + `name`. Old code assuming negative ids
  silently breaks. `WindowListContent.wsKeyFor()` keys sections by numeric id
  or address accordingly; moves/focuses for specials use
  `workspace="special:browser"` / `{workspace="name:special:browser"}` (verified
  dispatch syntax).
- `StyledToolTip.extraVisibleCondition` defaults to `true` — a tooltip child of
  a plain MouseArea (no `hovered` property) is ALWAYS visible. Always pass
  `extraVisibleCondition: false` when using `alternativeVisibleCondition`.
- The panel window has no fixed `screen`: it opens on the focused monitor.
- **Kitty tabs** (`services/KittyTabs.qml`, singleton): kitty tabs are
  invisible to Hyprland (all tabs share one Wayland surface), so the sidebar
  shows them nested under their kitty row inside a grouping box (rows with
  >1 tab only, expanded by default; collapse state is keyed by kitty
  OS-window id and lives only while the panel is open). Left-click a tab =
  switch + focus + close the sidebar; middle-click = close that tab.
  `kitty.conf` has `listen_on unix:@mykitty` without `{kitty_pid}` ⇒ each
  instance listens on `unix:@mykitty-<pid>`; the service enumerates
  `pidof kitty` and polls each socket's `kitten @ ls` on open + every 1s
  while open, skipping failing instances.
- **kitty 0.50 match syntax gotchas** (verified via negative tests): tab
  commands (`focus-tab`, `close-tab`) match tabs with `--match id:<tabId>` —
  `tab_id:` is NOT a recognized location. Window-side `id:<N>` matches PANES,
  never OS-window ids: to raise an OS window, `focus-window --match
  id:<paneId>` with any pane id from that OS window (there is no
  `focus-os-window`). `kitten @ ls` top-level entries are OS windows
  `{id, wm_class, wm_name, tabs[]}`; `wm_name` is just "kitty" and the
  OS-window Wayland title (= Hyprland client title) tracks the tab last
  focused and drifts behind `is_active` — client↔OS-window matching therefore
  uses focused ∪ active tab titles (`titleCandidates`, greedy 1:1 per pid,
  display-only). Exact focus/close always go through kitty ids; failures fall
  back to a Hyprland title scan.
- Dragging a kitty row onto another kitty row of the same process MERGES the
  two OS windows: per source tab, `detach-tab --match id:<tab> --target-tab
  id:<anchorTab>` detaches the whole tab (panes + layout preserved) into the
  target OS window, appended in order; the emptied source OS window closes
  itself. Cross-instance merge is impossible over remote control (separate
  sockets) — the target row's DropArea disables for non-kitty or cross-pid
  drags and falls through to workspace-move DnD. kitty 0.50 has no
  `move-window` subcommand; `detach-window`/`detach-tab` are the only movers.
- Workspace sections are grouped by monitor (`hyprctl workspaces -j` items
  carry `monitor` name + `monitorID`), ordered by monitor x-position
  (left→right; ties by y for vertical stacks); each new group is marked by a
  heavier divider + monitor name; specials stay last, ungrouped. Divider lines
  anchor their right edge to the label (8px gap) so they never strike through
  the label text.
- Window rows can also be dragged OUT of the sidebar onto monitor space: while
  a row drag is active, a 25ms `hyprctl cursorpos -j` poll hit-tests monitor
  logical rects (monitor `width`/`height` are physical px, `cursorpos` is
  logical; the dragged row shows a `→ <monitor>` hint). Release dispatches
  `hl.dsp.window.move({window=…,workspace=<target active ws>,monitor=…,follow=false})`;
  floating windows need a follow-up `{window=…,x=…,y=…}` dispatch (x/y never
  together with workspace/monitor in one dispatch).


## Super-hold workspace deck (`modules/ii/bar/WorkspaceDeck.qml`)

While Super is held (`GlobalStates.superDown` → `Workspaces.showNumbers`),
each workspace button's main icon fades and a per-monitor overlay window
(`quickshell:workspaceDeck`) stacks the workspace's windows straight downward
under the bar flush against it — fully opaque icons, edge-to-edge (no overlap
or jitter; user preference), biggest window first, cap 5. Layout facts:

- A PanelWindow CAN be declared nested inside the bar's widget tree
  (`Workspaces.qml` instantiates it via a Loader) — it maps as an independent
  layer surface per monitor. `mask: Region {}` = fully click-through
  (mandatory: Super is held for keybinds), `exclusiveZone: -1`.
- Horizontal alignment comes from `Workspaces.deckGlobalX`
  (`mapToItem(null, 0, 0)` — scene coords == screen coords because the bar
  window spans from screen origin). Snapshot on superDown/showNumbers, not a
  live binding (mapToItem is not reactive).
- The window stays mapped 220ms past hide (`collapseDelay`) so cards animate
  out; cards reveal top→bottom via `Workspaces.revealedCount` ticking.
- **Binding-loop trap:** `AppSearch.windowIconSource()` must never mutate
  `_findQueue` during binding evaluation (read+write of the same property in
  one eval → QML loop detector permanently disables the binding). The
  service defers queueing via `Qt.callLater`; call sites keep per-item
  bindings (one call per button/card). Never call it inside an aggregate
  binding that resolves many windows (that froze `Workspaces.deckCards`
  once) — aggregate bindings there carry window objects only, and each card
  resolves its own icon.
- Multi-file edits race quickshell's hot reload (it reloads per file save;
  intermediate states fail with "Type X unavailable"). After a batch edit,
  `touch` one file and check `qs -p … log` for a clean reload line.

## Overview grid (`modules/ii/overview/`)

Super+R (`quickshell:overviewWorkspacesToggle`) opens one panel per monitor
(`Variants` over `Quickshell.screens` in `Overview.qml`; instance registry on
the Scope for IPC-driven search text). Each panel shows its own workspace
group and only its own windows — the model filter checks `win.monitor ===
monitor.id`; special workspaces (no `workspace.id` in 0.57) stay excluded.
The runner (`SearchWidget`) is instantiated only on the focused monitor's
panel: a `Loader` in `Overview.qml` gated on `Hyprland.focusedMonitor` (perf:
one results rebuild per keystroke instead of one per monitor; keep `active`
independent of `overviewOpen` so IPC clipboard/emoji toggles can prefill a
prefix before the overview opens). On focus change mid-query the runner
migrates — text survives via the shared `LauncherSearch.query` binding,
results reseed in `Component.onCompleted`, and the panel's `searchingText`
resets on loader deactivation so stale text can't keep the layout view
hidden. Keyboard contract (2026-11-26): the focused monitor's panel (the
runner owner) claims `WlrKeyboardFocus.Exclusive` while open, others go
`None`; `cursorNudgeTimer` then warps the cursor onto the input ~400ms after
open via `hl.dsp.cursor.move({x=…, y=…})` (the 0.57 Lua-era cursor dispatch —
bare `movecursor(x,y)` does not exist); the pre-nudge pointer position is
captured first with a one-shot `hyprctl cursorpos` Process (the warp is
deferred until the capture returns, so the saved position is genuine), and
`restoreCursor()` warps the pointer back when the overview closes. The nudge is the empirically reliable
mechanism: layer-shell pointer-enter grants keyboard, and it is the only grant
path that never fails — the Exclusive grant alone still loses in the
Super-hold+R flow (deck panels overlap at open; root cause not pinned down).
Wayland keyboard focus cannot be requested from QML:
`focusRetryTimer`/`forceActiveFocus` only bite once the compositor has entered
the surface, and the HyprlandFocusGrab is inert for layer surfaces (verified
live: on open `hyprctl activewindow` keeps the toplevel, and toplevel focus
changes do NOT dismiss the overview). The old `OnDemand`-everywhere setup
parked keyboard nowhere — the long-running "Super+R finder not focused" bug;
the earlier belief that Exclusive self-closes the overview via grab-clear was
wrong (no clear fires). **Never gate on QML `activeFocus`** as a "has
keyboard" test: forceActiveFocus sets it optimistically on layer surfaces
without compositor keyboard-enter (it silently ate the first nudge attempt).
The retry timer stays as QML-side polish (harmless no-ops until the window
activates; `GlobalFocusGrab.hasActive()` returns false while the window is
compositor-inactive even when the input holds internal focus). Gotcha: inside
a Loader
`sourceComponent`, a `property alias` referencing the enclosing panel's id
fails to compile (`Invalid alias reference. Unable to find id`) — mirror
panel state with plain bindings declared on the panel instead.

Cross-monitor drag & drop: QML DropAreas are scene-local, so
`services/OverviewDnd.qml` polls `hyprctl cursorpos -j` (25ms) while a pill
is dragged; non-origin monitors hit-test their cells and publish
`hoveredTarget {monitor, workspace, pctX, pctY}`; on release the origin
dispatches `hl.dsp.window.move({window=..., workspace=N, monitor="DP-X",
follow=false})` (workspace+monitor combo verified on 0.57), then a second
`{window=..., x=, y=}` dispatch for floating windows — the Lua dsp does NOT
accept x/y together with workspace/monitor. Gotchas: `hyprctl monitors -j`
width/height are physical pixels (logical = /scale), but window `at[]` and
`cursorpos` are already logical; cells register themselves with the widget
root for cursor hit-testing (`Component.onDestruction`, not `onDestroyed`).

Window icons (`OverviewWindow.iconPath`, `Workspaces.mainAppIconSource`) go
through `AppSearch.windowIconSource()`: guessIcon for the name, then a cached
filesystem lookup (`find` over hicolor/Adwaita/pixmaps, svg preferred) served
as a `file://` URL — **never route them through `Quickshell.iconPath`/QIcon**.
On this build (quickshell 0.3.2.r11.g9b0f339 + Qt 6.12.0-3), `QIcon::fromTheme`
goes per-name flaky after every engine reload: the first engine of a fresh
process resolves fine, later engines miss even stock hicolor icons (kitty,
application-x-executable, image-missing) while others (thunderbird) survive —
the 2026-11-16 red-cross saga. Rebuilding the binary does not fix it; the
file:// resolver does. Misses return "" (icon hidden; bar shows dot/number) —
never pass "image-missing" as a fallback there. `DesktopEntries.byId()` is
non-reactive and null until the async scan completes, so `AppSearch.
entriesGeneration` (8×1s bumps after each reload) re-runs icon bindings while
guesses improve.


## Screen recording (`scripts/videos/record.sh`)

gpu-screen-recorder 6.1.7 (official `extra` repo) on this 3-monitor setup (DP-1 rotated 270°, DP-3 scale 1.25). Final choice Nov 2026 after two failures: wf-recorder wedges Hyprland 0.57.0 at 100% CPU (expired screencopy-session timer, twice on this box), and wl-screenrec is hard-blocked on NVIDIA (dmabuf-only, needs LINEAR modifiers + XRGB fourccs; Hyprland/NVIDIA offers only NVIDIA_BLOCK_LINEAR — and `hl.env("AQ_NO_MODIFIERS")` is provably too late, the DRM backend initializes before config parsing).

gsr captures monitors at the **KMS/DRM level** via the setcap'd `gsr-kms-server` helper (`cap_sys_admin`, no password prompt) — it never touches Hyprland's capture protocols, so it is immune to the CScreenshareManager wedges. Verified: Hyprland utime stays ~0 during recording (vs 95–97/s in both wedge states). Encodes NVENC h264 by default.

- Fullscreen: `-w <monitor> -f 60`. Region: `-w region -region WxH+X+Y` — coords are global logical (same positional convention as slurp) and **must lie within one monitor** (cross-monitor regions exit 51; record.sh converts slurp-format `X,Y WxH` → `WxH+X+Y` into `$gsrRegion`). Output is the physical-px crop (500x400 logical at scale 1.25 → 626x500, rounded even) — crisper than requested, fine for playback.
- The region's monitor (`--screen` from the selector, or `getregionmonitor` for slurp/CLI) is only used for the indicator state file, not the recorder.
- The quickshell region selector sends global logical coords (`RegionSelection.qml` offsets by `monitorOffset`); screenshot crops keep monitor-local scaled coords.
- Audio: `-a "$(pactl get-default-sink).monitor"` — exactly one source; never enumerate all monitor sources (AudioRelay/pw-loopback add several).
- Stop = SIGINT: re-running record.sh bare does `pkill -INT -f '^gpu-screen-recorder'` — clean MP4 finalize, exit 0. The `pidof`/`pgrep` name lives in three places — record.sh, `services/ScreenRecorder.qml`, `RegionSelection.qml` (`checkRecordingProc`) — keep in sync.
- `start_recorder()` wrapper: recorder exits <2s → state file removed + "Recording failed" notification (catches gsr's exit-51 bad-region case).
- First gsr install wants one reboot for `gsr-nvidia.conf` (CUDA suspend fix; pacman installs it). `gpu-screen-recorder-ui` (optional, not installed) adds ShadowPlay-style overlay/hotkeys/replay.
- Recordings of rotated DP-1 not yet verified with gsr (wf-recorder produced transposed output; KMS capture should be rotation-correct since it grabs scanout directly, but check the first DP-1 recording).
- History: wf-recorder and wl-screenrec are both still installed but unused — **don't launch wf-recorder** (re-wedges the compositor). wl-screenrec could be revived only by setting `AQ_NO_MODIFIERS=1` in the pre-launch session environment (e.g. `~/.config/environment.d/` or shell profile — NOT `hl.env`), at the cost of compositor-wide linear buffers.
- `snip()` dismisses the selector on every monitor for all actions. The
  dashed-border indicator is `RecordingIndicator.qml` (per-screen, click-through),
  driven by `services/ScreenRecorder.qml`, which polls `pidof gpu-screen-recorder` and
  `$XDG_RUNTIME_DIR/quickshell-recorder-state.json` — the state file that
  record.sh writes on start (`write_state`: monitor + global logical region,
  whole monitor rect for fullscreen) and removes on stop. gpu-screen-recorder is
  stopped by re-running record.sh bare (pgrep branch) — overlay Stop button,
  Super+Shift+Ctrl+R (`record.sh --stop`), or any record trigger while live.

## Tracked runtime config (`config.json`)

`~/.config/illogical-impulse/config.json` is a dotbot symlink to the repo-root
`config.json` (`install.conf.yaml:19`) — shell settings live in the tracked
copy; edit there. Quickshell's `FileView` (`modules/common/Config.qml`) writes
in place through the link, so any settings-app toggle dirties the repo working
tree (expected; the openclaw.json atomic-rename trap does NOT apply — link
survived a quickshell restart + config write, verified 2026-12-05). If the
path ever turns back into a regular file, a write replaced the symlink: sync
live → repo and re-link. Desktop widgets (clock/weather) are gated by
`Config.options.background.widgets.clock.*` in the same file; the clock
disable flag is `background.widgets.clock.enable`.
