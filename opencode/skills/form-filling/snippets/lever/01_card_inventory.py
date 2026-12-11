# Lever: server-side question inventory WITHOUT the browser — each custom-question
# card embeds a JSON payload in a hidden input (value attr comes BEFORE name).
# Proven this cycle <employer> #<tracker-row> fill (<employer-careers-domain> → jobs.lever.co/<employer>/<uuid>/apply).
# Usage: curl -sL <apply-url> -o page.html && python3 lever/01_card_inventory.py page.html
import re, html, json, sys

src = open(sys.argv[1]).read()
for val, cid in re.findall(r'value="([^"]*)"[^>]*name="cards\[([0-9a-f-]+)\]\[baseTemplate\]"', src):
    card = json.loads(html.unescape(val))
    print(f"=== CARD {cid[:8]}: {card['text']}")
    for f in card.get('fields', []):
        req = 'REQUIRED' if f.get('required') else 'optional'
        print(f"  [{f['type']}|{req}] {f['text']}")
        for o in f.get('options', []):
            print(f"      - {o['text']}")

# Plain contact/file/EEO fields live outside the cards — grep the static HTML:
#   grep -oE '<(input|textarea|select)[^>]*name="[^"]*"[^>]*>' page.html
# Standard Lever inventory: name(req), email(req), phone, location (+hidden
# selectedLocation), org (current company), urls[LinkedIn], resume (file),
# eeo[gender]/eeo[race]/eeo[veteran], consent[marketing] (optional checkbox —
# leave unchecked), h-captcha-response (submit gate).
