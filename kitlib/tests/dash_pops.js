// One tab: moves over up to `most` cells of each kind, says what is wrong with the popup that opens. In: [tab, most]. Out: {n, bad: {fault: [count, first example]}}
async ([tab, most]) => {
  const wait = ms => new Promise(r => setTimeout(r, ms)), root = document.querySelector('#tab-' + tab), pan = document.querySelector('#pop'), tip = document.querySelector('#tip'), seen = {}, bad = {}
  const fault = (k, x) => { (bad[k] = bad[k] || [0, x])[0]++ }, move = (e, type) => e.dispatchEvent(new PointerEvent(type, { bubbles: true, pointerType: 'mouse' }))
  const look = (n, from) => {
    const r = n.getBoundingClientRect(), W = document.documentElement.clientWidth, w = document.createTreeWalker(n, 4)
    if (r.left < 0 || r.top < 0 || r.right > W + 1 || r.bottom > innerHeight + 1) fault('outside the window', from)
    if (!n.innerText.trim()) fault('empty', from)
    if (n.scrollWidth > n.clientWidth + 1) fault('wider than its frame', from)
    for (let t; t = w.nextNode();) {
      const s = t.data.trim(); if (s.length < 6) continue
      const g = document.createRange(); g.selectNodeContents(t); const lines = new Set([...g.getClientRects()].filter(b => b.width).map(b => Math.round(b.top))).size
      if (lines > 2 && s.length / lines < 6) fault('letters below each other', from + ': ' + s.slice(0, 40))
    }
  }
  const cells = [...root.querySelectorAll('[data-pop],[data-tip]')].filter(e => {
    if (!(e.dataset.pop || e.dataset.tip) || !e.checkVisibility({ contentVisibilityAuto: false }) || !e.getClientRects().length || e.closest('details:not([open]) > :not(summary)')) return false
    const k = [(e.dataset.pop || 'tip').split('&')[0], (e.closest('[id]') || {}).id, e.tagName].join(); return (seen[k] = (seen[k] || 0) + 1) <= most
  })
  let n = 0
  for (const e of cells) {
    if (!e.isConnected) continue
    const o = e.closest('[data-pop]'), p = o && o.dataset.pop, from = p || e.dataset.tip.slice(0, 60), shown = () => p ? !pan.hidden : !tip.hidden   // not by the mark on the cell: a redraw takes it away. A slow panel shows a hint first
    e.scrollIntoView({ block: 'center' })
    for (let k = 0; k < 2 && !shown() && e.isConnected; k++) {   // a page in use draws itself anew now and then and closes what was open: the mouse comes a second time
      move(document.body, 'pointerover'); await wait(30); move(e, 'pointerover')
      for (let i = 0; i < 200 && !shown() && e.isConnected; i++) await wait(20)
    }
    if (!e.isConnected) continue
    n++; if (!shown()) fault(tip.hidden ? 'nothing opens' : 'only a hint, no figures', from); else look(p ? pan : tip, from)
    move(document.body, 'pointerover'); document.body.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true })); await wait(20)
  }
  return { n, bad }
}
