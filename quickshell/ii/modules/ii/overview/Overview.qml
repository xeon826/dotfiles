pragma ComponentBehavior: Bound
import qs
import qs.services
import qs.modules.common
import qs.modules.common.widgets
import Qt.labs.synchronizer
import QtQuick
import QtQuick.Controls
import Quickshell
import Quickshell.Io
import Quickshell.Wayland
import Quickshell.Hyprland

Scope {
    id: overviewScope
    property bool dontAutoCancelSearch: false

    // One overview panel per monitor: each shows its own workspace group.
    property var instances: []

    function focusedPanel() {
        const focused = Hyprland.focusedMonitor?.name;
        const candidates = overviewScope.instances.filter(w => w.screen?.name === focused);
        return candidates[0] ?? overviewScope.instances[0] ?? null;
    }

    function setSearchingText(text) {
        const panel = overviewScope.focusedPanel();
        if (!panel) return;
        panel.setSearchingText(text);
    }

    // Keyboard race: the focus grab may park keyboard on a runner-less panel,
    // leaving the runner input unfocused (the "have to click to focus" bug).
    // While the overview is open, keep pulling keyboard to the focused panel's
    // runner until something inside that panel actually holds activeFocus.
    // The hasActive guard means it never fights the user once any overview
    // item (input, result row) is focused. Exclusive keyboardFocus is NOT an
    // alternative: it clears the HyprlandFocusGrab (onCleared -> dismiss).
    Timer {
        id: focusRetryTimer
        interval: 120
        repeat: true
        triggeredOnStart: true
        property int remaining: 0
        function kick() {
            remaining = 12;
            restart();
        }
        onTriggered: {
            const panel = overviewScope.focusedPanel();
            if (!GlobalStates.overviewOpen || !panel || GlobalFocusGrab.hasActive(panel.contentItem)) {
                stop();
                return;
            }
            panel.focusRunner();
            remaining -= 1;
            if (remaining <= 0) stop();
        }
    }

    // Fallback: after opening, warp the cursor onto the finder input unless a
    // probe keypress proved real focus. Layer-shell pointer-enter then grants
    // keyboard (the "hover the finder to focus it" workaround, automated).
    // NOTE: QML activeFocus is NOT a valid "has keyboard" test here —
    // forceActiveFocus sets it optimistically on layer surfaces without any
    // compositor keyboard-enter, so it cannot gate this nudge.
    Timer {
        id: cursorNudgeTimer
        interval: 400
        repeat: true
        property int attempts: 0
        function kick() {
            attempts = 0;
            restart();
        }
        onTriggered: {
            if (!GlobalStates.overviewOpen) {
                stop();
                return;
            }
            const panel = overviewScope.focusedPanel();
            if (panel && panel.cursorNudge()) {
                stop();
                return;
            }
            attempts += 1;
            if (attempts >= 3) {
                attempts = 0;
                stop();
            }
        }
    }

    // Cursor restore: remember where the pointer was before the overview
    // nudged it onto the finder input, and put it back on close.
    property var preNudgeCursor: null

    function captureCursorThenMove(gx, gy) {
        cursorPosProc.targetX = gx;
        cursorPosProc.targetY = gy;
        cursorPosProc.running = true;
    }

    function restoreCursor() {
        if (!overviewScope.preNudgeCursor) return;
        const pos = overviewScope.preNudgeCursor;
        overviewScope.preNudgeCursor = null;
        Hyprland.dispatch(`hl.dsp.cursor.move({x=${pos.x}, y=${pos.y}})`);
    }

    // One-shot cursor position capture for the nudge/restore pair. The warp
    // is deferred until the capture returns so the saved position is the
    // real pre-nudge one.
    Process {
        id: cursorPosProc
        property int targetX: 0
        property int targetY: 0
        command: ["hyprctl", "cursorpos"]
        stdout: StdioCollector {
            id: cursorPosCollector
            onStreamFinished: {
                const m = cursorPosCollector.text.match(/(-?\d+),\s*(-?\d+)/);
                if (m && !overviewScope.preNudgeCursor)
                    overviewScope.preNudgeCursor = { x: parseInt(m[1]), y: parseInt(m[2]) };
                Hyprland.dispatch(`hl.dsp.cursor.move({x=${cursorPosProc.targetX}, y=${cursorPosProc.targetY}})`);
            }
        }
    }

    Variants {
        model: Quickshell.screens

        PanelWindow {
            id: panelWindow
            required property ShellScreen modelData
            screen: modelData
            readonly property HyprlandMonitor monitor: Hyprland.monitorFor(panelWindow.screen)

            // Mirrors the runner text of this panel's SearchWidget instance;
            // unfocused panels have no instance (Loader) so this stays "",
            // keeping their layout view visible while another monitor searches.
            readonly property string searchingText: searchWidgetLoader.item ? searchWidgetLoader.item.searchingText : ""
            visible: GlobalStates.overviewOpen

            WlrLayershell.namespace: "quickshell:overview"
            WlrLayershell.layer: WlrLayer.Top
            // Keyboard contract: the focused monitor's panel (the one owning the
            // search runner) claims EXCLUSIVE keyboard while open — Wayland
            // keyboard focus can only be granted by the compositor via layer-shell
            // keyboard-interactivity; QML forceActiveFocus (focusRetryTimer) cannot
            // request it, and the HyprlandFocusGrab is inert for layer surfaces
            // (toplevel focus stays put when the overview opens — verified live:
            // activewindow kept the toplevel and focus changes did not dismiss).
            // OnDemand parks keyboard nowhere ("have to click to focus" bug).
            WlrLayershell.keyboardFocus: GlobalStates.overviewOpen
                && panelWindow.screen.name === (Hyprland.focusedMonitor?.name ?? "")
                ? WlrKeyboardFocus.Exclusive
                : WlrKeyboardFocus.None
            color: "transparent"

            mask: Region {
                item: GlobalStates.overviewOpen ? columnLayout : null
            }

            anchors {
                top: true
                bottom: true
                left: true
                right: true
            }

            Component.onCompleted: overviewScope.instances.push(panelWindow)
            Component.onDestruction: {
                const idx = overviewScope.instances.indexOf(panelWindow);
                if (idx !== -1) overviewScope.instances.splice(idx, 1);
            }

            function setSearchingText(text) {
                searchWidgetLoader.item?.setSearchingText(text);
                searchWidgetLoader.item?.focusFirstItem();
            }

            function focusRunner() {
                searchWidgetLoader.item?.focusSearchInput();
            }

            // Returns true when nudged, false when the runner/item is not
            // ready yet (caller retries). Unconditional — see timer comment.
            function cursorNudge() {
                const input = searchWidgetLoader.item?.searchField;
                if (!input) return false;
                const local = input.mapToItem(null, input.width / 2, Math.max(input.height / 2, 4));
                const gx = Math.round((monitor?.x ?? 0) + local.x);
                const gy = Math.round((monitor?.y ?? 0) + local.y);
                overviewScope.captureCursorThenMove(gx, gy);
                return true;
            }

            Connections {
                target: GlobalStates
                function onOverviewOpenChanged() {
                    if (!GlobalStates.overviewOpen) {
                        searchWidgetLoader.item?.disableExpandAnimation();
                        overviewScope.dontAutoCancelSearch = false;
                        GlobalFocusGrab.dismiss();
                        overviewScope.restoreCursor();
                    } else {
                        if (!overviewScope.dontAutoCancelSearch) {
                            searchWidgetLoader.item?.cancelSearch();
                        }
                        // Immediate attempt + bounded retries (see focusRetryTimer).
                        focusRetryTimer.kick();
                        cursorNudgeTimer.kick();
                        GlobalFocusGrab.addDismissable(panelWindow);
                    }
                }
            }

            Connections {
                target: GlobalFocusGrab
                function onDismissed() {
                    GlobalStates.overviewOpen = false;
                }
            }
            implicitWidth: columnLayout.implicitWidth
            implicitHeight: columnLayout.implicitHeight

            Column {
                id: columnLayout
                visible: GlobalStates.overviewOpen
                anchors {
                    horizontalCenter: parent.horizontalCenter
                    top: parent.top
                }
                spacing: -8

                Keys.onPressed: event => {
                    if (event.key === Qt.Key_Escape) {
                        GlobalStates.overviewOpen = false;
                    } else if (event.key === Qt.Key_Left) {
                        if (!panelWindow.searchingText)
                            Hyprland.dispatch(`hl.dsp.focus({workspace="r-1"})`);
                    } else if (event.key === Qt.Key_Right) {
                        if (!panelWindow.searchingText)
                            Hyprland.dispatch(`hl.dsp.focus({workspace="r+1"})`);
                    }
                }

                // Runner input lives only on the focused monitor's panel —
                // other panels keep just the layout view. One runner also means
                // one results rebuild per keystroke instead of one per monitor.
                // Keep active independent of overviewOpen so IPC search prefixes
                // (clipboard/emoji toggles) can prefill before the overview opens.
                Loader {
                    id: searchWidgetLoader
                    anchors.horizontalCenter: parent.horizontalCenter
                    active: panelWindow.screen.name === (Hyprland.focusedMonitor?.name ?? "")
                    sourceComponent: SearchWidget {}
                }

                Loader {
                    id: overviewLoader
                    anchors.horizontalCenter: parent.horizontalCenter
                    active: GlobalStates.overviewOpen && (Config?.options.overview.enable ?? true)
                    sourceComponent: OverviewWidget {
                        screen: panelWindow.screen
                        visible: (panelWindow.searchingText == "")
                    }
                }
            }
        }
    }

    function toggleClipboard() {
        if (GlobalStates.overviewOpen && overviewScope.dontAutoCancelSearch) {
            GlobalStates.overviewOpen = false;
            return;
        }
        overviewScope.dontAutoCancelSearch = true;
        overviewScope.setSearchingText(Config.options.search.prefix.clipboard);
        GlobalStates.overviewOpen = true;
    }

    function toggleEmojis() {
        if (GlobalStates.overviewOpen && overviewScope.dontAutoCancelSearch) {
            GlobalStates.overviewOpen = false;
            return;
        }
        overviewScope.dontAutoCancelSearch = true;
        overviewScope.setSearchingText(Config.options.search.prefix.emojis);
        GlobalStates.overviewOpen = true;
    }

    IpcHandler {
        target: "search"

        function toggle() {
            GlobalStates.overviewOpen = !GlobalStates.overviewOpen;
        }
        function workspacesToggle() {
            GlobalStates.overviewOpen = !GlobalStates.overviewOpen;
        }
        function close() {
            GlobalStates.overviewOpen = false;
        }
        function open() {
            GlobalStates.overviewOpen = true;
        }
        function toggleReleaseInterrupt() {
            GlobalStates.superReleaseMightTrigger = false;
        }
        function clipboardToggle() {
            overviewScope.toggleClipboard();
        }
    }

    GlobalShortcut {
        name: "searchToggle"
        description: "Toggles search on press"

        onPressed: {
            GlobalStates.overviewOpen = !GlobalStates.overviewOpen;
        }
    }
    GlobalShortcut {
        name: "overviewWorkspacesClose"
        description: "Closes overview on press"

        onPressed: {
            GlobalStates.overviewOpen = false;
        }
    }
    GlobalShortcut {
        name: "overviewWorkspacesToggle"
        description: "Toggles overview on press"

        onPressed: {
            GlobalStates.overviewOpen = !GlobalStates.overviewOpen;
        }
    }
    // Disabled: overview toggle on super key release
    // GlobalShortcut {
    //     name: "searchToggleRelease"
    //     description: "Toggles search on release"
    //
    //     onPressed: {
    //         GlobalStates.superReleaseMightTrigger = true;
    //     }
    //
    //     onReleased: {
    //         if (!GlobalStates.superReleaseMightTrigger) {
    //             GlobalStates.superReleaseMightTrigger = true;
    //             return;
    //         }
    //         GlobalStates.overviewOpen = !GlobalStates.overviewOpen;
    //     }
    // }
    // GlobalShortcut {
    //     name: "searchToggleReleaseInterrupt"
    //     description: "Interrupts possibility of search being toggled on release. " + "This is necessary because GlobalShortcut.onReleased in quickshell triggers whether or not you press something else while holding the key. " + "To make sure this works consistently, use binditn = MODKEYS, catchall in an automatically triggered submap that includes everything."
    //
    //     onPressed: {
    //         GlobalStates.superReleaseMightTrigger = false;
    //     }
    // }
    GlobalShortcut {
        name: "overviewClipboardToggle"
        description: "Toggle clipboard query on overview widget"

        onPressed: {
            overviewScope.toggleClipboard();
        }
    }

    GlobalShortcut {
        name: "overviewEmojiToggle"
        description: "Toggle emoji query on overview widget"

        onPressed: {
            overviewScope.toggleEmojis();
        }
    }
}
