// The unused area of a tab in percent, with the largest hole: every card is a filled box down to its last words, 7 points round it belong to it.
t => {
  const root = document.querySelector('#tab-' + t), CARD = '.fig,.tile,.set,.ci,.mm,.sc,details', S = 6, G = 7, vis = e => e.getClientRects().length && getComputedStyle(e).visibility !== 'hidden' && getComputedStyle(e).position !== 'fixed'
  const R = root.getBoundingClientRect(), W = Math.ceil(R.width / S), H = Math.ceil(R.height / S), a = new Uint8Array(W * H)
  const fill = (l, t, r, b) => { for (let y = Math.max(0, Math.floor((t - G - R.top) / S)); y < Math.min(H, Math.ceil((b + G - R.top) / S)); y++) a.fill(1, y * W + Math.max(0, Math.floor((l - G - R.left) / S)), y * W + Math.min(W, Math.ceil((r + G - R.left) / S))) }
  const tail = e => { let b = 0; const w = document.createTreeWalker(e, 1); for (let n = w.nextNode(); n; n = w.nextNode()) if (!n.firstElementChild && n.getClientRects().length) b = Math.max(b, n.getBoundingClientRect().bottom); return b }
  const go = e => {
    if (getComputedStyle(e).display === 'contents') { for (const c of e.children) go(c); return }
    if (!vis(e)) return
    const over = e.matches('.fig') && e.querySelector(':scope>.tv[data-over]')   // the table lies over the drawing: filled down to its last row
    if (over) { const r = e.getBoundingClientRect(), w = over.querySelector('.tw'), s = over.getBoundingClientRect(); fill(r.left, r.top, r.right, Math.min(w.getBoundingClientRect().bottom, w.firstElementChild.getBoundingClientRect().bottom) + 12); return fill(r.left, s.top, r.right, r.bottom) }
    const r = e.getBoundingClientRect(), leaf = !e.querySelector(CARD) || ![...e.querySelectorAll(CARD)].some(vis)
    if (leaf) { const b = e.matches('.fig,.mm,.set') ? Math.min(r.bottom, Math.max(tail(e) + 16, r.top + 20)) : r.bottom; return fill(r.left, r.top, r.right, b) }
    if (e.matches('.fig,details')) { const c = getComputedStyle(e); if (parseFloat(c.borderTopWidth)) { fill(r.left, r.top, r.right, r.top + 2) } }
    for (const c of e.children) go(c)
  }
  go(root)
  let un = 0; for (const x of a) un += !x
  // the largest hole
  let best = 0, bx = ''; const hh = new Int32Array(W)
  for (let y = 0; y < H; y++) { const st = []; for (let x = 0; x <= W; x++) { if (x < W) hh[x] = a[y * W + x] ? 0 : hh[x] + 1; const h = x < W ? hh[x] : 0; let s0 = x; while (st.length && st.at(-1)[1] >= h) { const [s, k] = st.pop(); s0 = s; if (k * (x - s) > best) { best = k * (x - s); bx = `${(x - s) * S}x${k * S} at ${s * S},${(y - k + 1) * S}` } } st.push([s0, h]) } }
  return { p: 100 * un / a.length, w: bx, h: R.height }
}
