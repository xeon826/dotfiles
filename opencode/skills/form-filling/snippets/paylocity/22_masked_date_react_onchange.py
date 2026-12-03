# Paylocity — masked date input + react-widgets dropdown + chips: PROVEN recipes
# Proven this cycle <employer> req <posting-id> (agent-browser MCP, fills-Helium).
#
# MASKED DATE (info.dateAvailableToStart, placeholder MM/DD/YYYY):
# fill tool AND trusted keystrokes BOTH revert to empty (mask directive rewrites
# the DOM value). The working bind is the input's OWN react onChange handler:
await E(`(function(){
  const el = document.getElementById('info.dateAvailableToStart');
  const rk = Object.keys(el).find(k => k.startsWith('__reactProps$'));
  if (!rk || !el[rk].onChange) return 'no onChange';
  el[rk].onChange({ target: { value: "12/14/2026" }, currentTarget: el,
    preventDefault(){}, stopPropagation(){}, persist(){} });
  return 'onChange called';
})()`)
# verify: document.getElementById('info.dateAvailableToStart').value === "12/14/2026"
# (read back via getElementById, not the CSS selector — dot-in-id trap, see 21)

# RW-DROPDOWNLIST (react-widgets; SMS consent #info.smsOptedIn):
# JS click opens the list; li options have NO react onMouseDown — plain JS click binds.
await E(`(function(){
  const w = document.getElementById('info.smsOptedIn');
  const btn = w.querySelector('.rw-widget-picker, .rw-btn, [role=button]') || w;
  btn.click && btn.click();
  return 'opened';
})()`)
await wait_ms(800)
await E(`(function(){
  const l = document.querySelector('.rw-list');
  const yes = Array.from(l.querySelectorAll('li')).find(li => (li.textContent||'').trim().startsWith('Yes'));
  yes.click();
  return 'selected: ' + (w.innerText||'').trim();   # commit proof = widget text shows the pick
})()`)

# SKILLS CHIPS (info.skills, "Type a skill and press enter"):
# per chip: click -> type -> Enter. 12/12 landed this way (delayMs ~25).
for sk in ["Python","SQL","AWS","Terraform","Docker","Machine Learning","Data Pipelines",
           "CI/CD","Monitoring & Alerting","Model Deployment","Batch Inference","GitHub Actions"]:
    await C({ selector: 'input[id="info.skills"]' })
    await T({ selector: 'input[id="info.skills"]', text: sk, delayMs: 25 })
    await P({ key: "Enter" })

# General Paylocity pattern (matches greenhouse/18 fiber doctrine): when a widget
# ignores trusted input, read its __reactProps$ and call the handler directly.
# Works for masked inputs (onChange) — FAILED for pcty-input-select option rows (see 23).
