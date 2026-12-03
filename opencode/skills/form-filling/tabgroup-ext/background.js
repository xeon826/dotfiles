// OpenCode tab anchor.
//
// agent-browser opens fill tabs via CDP; Chromium always drops CDP tabs into
// the LAST-ACTIVE window, which may be the one the user is working in. The
// fill recipe therefore appends a `#opencode` fragment to every agent-opened
// URL (see form-filling SKILL.md §1). This worker watches for tabs whose URL
// first commits with that marker and relocates them into a dedicated agent
// window + a cyan tab group named "OpenCode". Group membership persists
// across all later navigations, so one identification moment per tab is all
// that is needed.
//
// Safety rule: only UNGROUPED marker tabs are touched. Tabs the user grouped
// manually are never re-homed, and the marker fragment never appears in a
// user's tabs unless the agent recipe put it there.

const MARKER = "#opencode";
const HOME_MARK = "#agent-home";
const GROUP_TITLE = "OpenCode";
const GROUP_COLOR = "cyan";

// MV3 service workers are ephemeral: persist the agent window/group ids in
// session storage. storage.session clears on browser restart, so a fresh
// agent window is created on the first marker tab of each session.
async function state() {
  return chrome.storage.session.get(["agentWindowId", "groupId"]);
}
async function setState(patch) {
  await chrome.storage.session.set(patch);
}

const inFlight = new Set();

chrome.tabs.onUpdated.addListener(async (tabId, changeInfo, tab) => {
  const url = changeInfo.url || tab.pendingUrl || tab.url || "";
  if (!url.includes(MARKER)) return;
  if (inFlight.has(tabId)) return;
  inFlight.add(tabId);
  try {
    // Re-read the tab: changeInfo can race the group state. Never touch a tab
    // that is already in any group (ours from a previous event, or the user's).
    const fresh = await chrome.tabs.get(tabId);
    if (fresh.groupId !== -1) return;

    let { agentWindowId, groupId } = await state();
    let windowAlive = false;
    if (agentWindowId != null) {
      try {
        await chrome.windows.get(agentWindowId);
        windowAlive = true;
      } catch {
        // User closed the agent window; a new one is created below.
      }
    }

    if (!windowAlive) {
      // No recorded agent window: prefer ADOPTING a pre-opened "agent home"
      // window (see dotfiles agent-browser/agent-home.sh — it carries a
      // sentinel tab whose URL contains #agent-home). Adopting maps nothing,
      // so the user's focus and workspace never move. Fallback (no home
      // window found): spin up a window FROM this tab so it lands there
      // directly — that creation still STEALS compositor focus at map time
      // (Hyprland focuses every new window; Chromium minimize APIs are
      // no-ops on Wayland, verified this cycle), which the fill workflow
      // then relocates + refocuses afterwards (see form-filling SKILL.md).
      const wins = await chrome.windows.getAll({ populate: true });
      const home = wins.find(
        (w) => w.tabs && w.tabs.some((t) => (t.url || "").includes(HOME_MARK))
      );
      if (home) {
        agentWindowId = home.id;
        await chrome.tabs.move(tabId, { windowId: home.id, index: -1 });
        // Marker tab is in: drop the sentinel so it never resurfaces (the
        // marker tab now keeps the home window alive).
        for (const t of home.tabs) {
          if (t.id != null && t.id !== tabId && (t.url || "").includes(HOME_MARK)) {
            chrome.tabs.remove(t.id);
          }
        }
      } else {
        const win = await chrome.windows.create({ tabId, focused: false });
        agentWindowId = win.id;
      }
      groupId = null;
      await setState({ agentWindowId, groupId: null });
    } else {
      await chrome.tabs.move(tabId, { windowId: agentWindowId, index: -1 });
    }

    // Reuse the group when it survived; recreate when it didn't.
    if (groupId == null) {
      // Create the group WITH the tab in it — Chromium dissolves empty
      // groups, so create-empty-then-add is unreliable.
      groupId = await chrome.tabs.group({
        tabIds: [tabId],
        createProperties: { windowId: agentWindowId },
      });
    } else {
      await chrome.tabs.group({ groupId, tabIds: [tabId] });
    }
    await chrome.tabGroups.update(groupId, {
      title: GROUP_TITLE,
      color: GROUP_COLOR,
    });
    await setState({ groupId });
  } catch (e) {
    // Tab closed mid-flight, group churned, window closed between checks —
    // the next onUpdated for this tab (any SPA navigation re-fires it) retries
    // cleanly. Swallow and log.
    console.warn("[opencode-anchor]", e);
  } finally {
    inFlight.delete(tabId);
  }
});
