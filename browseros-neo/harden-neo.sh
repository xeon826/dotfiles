#!/usr/bin/env bash
# Harden BrowserOS neo profile: pre-seed telemetry-off prefs.
# MUST run with neo fully closed (running instance overwrites Preferences on exit).
# Usage: harden-neo.sh [profile-dir]   (default: ~/.config/browser-claw/Default)
set -euo pipefail

PROFILE_DIR="${1:-${HOME}/.config/browser-claw/Default}"
PREFS="${PROFILE_DIR}/Preferences"

if pgrep -f '/usr/lib/browserclaw/browserclaw' >/dev/null 2>&1; then
  echo "ERROR: neo (browserclaw) is still running. Close it fully, then re-run."
  exit 1
fi

[[ -f "$PREFS" ]] || { echo "ERROR: $PREFS not found"; exit 1; }

cp "$PREFS" "${PREFS}.bak-$(date +%Y%m%d-%H%M%S)"
echo "backup written"

python3 - "$PREFS" <<'EOF'
import json, sys
p = sys.argv[1]
d = json.load(open(p))
d.setdefault('safebrowsing', {}).update({'enabled': False, 'enhanced': False, 'backup_checker_enabled': False})
d.setdefault('user_experience_metrics', {}).update({'reporting_enabled': False, 'crash_reporting_enabled': False})
d.setdefault('url_keyed_anonymized_data_collection', {})['enabled'] = False
d.setdefault('spellcheck', {})['use_spelling_service'] = False
d.setdefault('search', {})['suggest_enabled'] = False
d.setdefault('dns_over_https', {}).update({'mode': 'secure', 'templates': 'https://dns.quad9.net/dns-query'})
d.setdefault('profile', {})['cookie_controls_mode'] = 1
d.setdefault('privacy_sandbox', {})['apis_enabled_v2'] = False
json.dump(d, open(p, 'w'), separators=(',', ':'))
print('prefs merged OK')
EOF

echo "done. Relaunch neo (desktop launcher picks up hardened flags automatically)."
