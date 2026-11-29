# Indeed smartapply Mosaic widget recipes (browser-harness browser_exec; <employer> this cycle)
# PROVEN: Indeed's Mosaic widgets IGNORE trusted CDP clicks (click_at_xy at verified
# rects no-ops) and ignore plain .click() on wrapper DIVs. The working surface:
# radios flip via input.click() on the INPUT; combobox/dialog toggles open via a
# dispatched mousedown->mouseup->click MouseEvent sequence; text binds via native
# setter; a Continue right after a fill needs blur-first + TRUSTED coordinate click.

# RADIO: JS click on the input element (label clicks and trusted clicks fail)
js("""(() => {
  const rl = [...document.querySelectorAll('input[type=radio]')];
  const r = rl[IDX];            // index from a labeled dump
  if (!r.checked) r.click();
  return JSON.stringify(rl.map(x => x.checked));
})()""")

# SINGLE-SELECT COMBOBOX (aria-haspopup="dialog"): open with the 4-event sequence,
# then pick the [role=option] row the same way (verify aria-expanded + option text)
js("""(() => {
  const c = document.getElementById('single-select-question-<ID>');
  const o = {bubbles: true, cancelable: true, view: window};
  c.dispatchEvent(new MouseEvent('mousedown', o));
  c.dispatchEvent(new MouseEvent('mouseup', o));
  c.dispatchEvent(new MouseEvent('click', o));
  return c.getAttribute('aria-expanded');
})()""")

# TEXT INPUT: native setter + input/change. Element ids (_r_NN) SHIFT between mounts —
# find by structure (e.g. salary = last empty visible text input), never a cached id.
js("""(() => {
  const inp = [...document.querySelectorAll('input[type=text]')]
    .filter(i => i.getBoundingClientRect().height > 0).at(-1);
  const setter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set;
  setter.call(inp, '165,000');
  inp.dispatchEvent(new Event('input', {bubbles: true}));
  inp.dispatchEvent(new Event('change', {bubbles: true}));
  return inp.value;
})()""")

# CONTINUE after a just-filled field: commit the field FIRST (blur/focusout),
# then TRUSTED click on the button rect (get rect via js, click_at_xy(x, y)).
js("""(() => {
  const inp = [...document.querySelectorAll('input[type=text]')][0];
  inp.dispatchEvent(new Event('blur', {bubbles: true}));
  inp.dispatchEvent(new FocusEvent('focusout', {bubbles: true}));
  return 'blurred';
})()""")
# js(() => { const b = [...document.querySelectorAll('button')]
#   .find(x => x.textContent.trim() === 'Continue');
#   const rc = b.getBoundingClientRect();
#   return JSON.stringify({x: rc.x + rc.width/2, y: rc.y + rc.height/2}); })
# click_at_xy(x, y)

# FAILED (never retry): click_at_xy directly on Mosaic radios/comboboxes/preflight
# cards; JS .click() on the combobox DIV alone (aria-expanded stays false); label-
# element clicks for radios (question row intercepts). Preflight cards are NOT
# expandable when their section is complete — exited/entered classes are entrance
# animations, not collapsible panels.
