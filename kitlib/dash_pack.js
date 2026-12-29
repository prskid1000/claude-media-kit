// Packing: cards of different height stand in columns without holes. Needs dash.js. No order in the page changes, only the place: Tab and a screen reader go on as written.
// <div class=pack data-min=600>: least width of a column. A card may say data-full (always the whole width), data-wide (open: the whole width, at the end) or data-span=2. .xr: a row shown only when there is height left.
// [data-fit]: a wall of pictures that takes the height its column has left; as many as fill it stand there, the others wait.
// A card changes its column only when something is opened or closed, or the width changes; the card in hand keeps its place on the screen.
'use strict'
if (typeof again_ !== 'function') setTimeout(() => location.reload(), 2500)   // dash.js did not arrive: the server started anew this moment
else again_.pack = 1
;(() => {
  const GAP = 10, MOST = 40000, kept = new WeakMap(), BASE = 24, TALL = 46, LONG = '.lib2,.pl,.tw', ROW = '.gx,.gm,.mr,.pl .op'
  const through = n => n.matches('.sec,.sec>.bd,.flat') && !n.matches('details')
  const cardsOf = g => { const out = [], go = p => { for (const n of p.children) if (through(n)) go(n); else if (!n.hidden && n.nodeName !== 'I' && getComputedStyle(n).display !== 'none') out.push(n) }; go(g); const wide = c => c.hasAttribute('data-wide') && c.open; return [...out.filter(c => !wide(c)), ...out.filter(wide)] }
  const shut = x => !!x.closest('details:not([open])')   // closed: it has a height all the same
  const name = c => c.dataset.k || c.id || c.className
  const height = c => Math.ceil(c.getBoundingClientRect().height)

  // the wall of pictures: so many columns and rows that every place is full and a picture is neither tiny nor stretched
  const LEAST = 96, HIGH = 250, WIDE = 380, tilesOf = x => [...x.children].filter(t => !t.classList.contains('fo'))
  const across = x => [x.clientWidth, x.matches('.last') ? 118 : 66, x.matches('.last') ? 82 : 46]   // its width, the least width and height of a picture
  function most(x) { const [w] = across(x), n = tilesOf(x).length; return n && w ? Math.max(LEAST, Math.floor(n / Math.min(n, Math.ceil(w / WIDE))) * HIGH) : 0 }
  function fit(x, h) {
    const ts = tilesOf(x), [w, lw, lh] = across(x); let best = [1, 1], least = Infinity
    for (let c = 1; c <= ts.length && (c === 1 || (w + 6) / c - 6 >= lw); c++) for (let r = 1; r * c <= ts.length && (r === 1 || (h + 6) / r - 6 >= lh); r++) {
      const a = (w + 6) / c - 6, b = (h + 6) / r - 6, bad = Math.abs(Math.log(a / b / 1.35)) + Math.max(0, a / WIDE - 1) + Math.max(0, b / HIGH - 1) + a / 2200   // at the same shape the smaller ones: more to see
      if (bad < least) { least = bad; best = [c, r] }
    }
    x.style.height = h + 'px'; x.style.gridTemplateColumns = `repeat(${best[0]},minmax(0,1fr))`; x.style.gridTemplateRows = `repeat(${best[1]},minmax(0,1fr))`
    ts.forEach((t, i) => { const off = i >= best[0] * best[1]; if (t.classList.contains('spare') !== off) t.classList.toggle('spare', off) })
  }

  // the places for one choice of columns: [column, top] of each card, the foot of each column
  function place(col, hs, span, n) {
    const foot = Array(n).fill(0), top = []
    for (let i = 0; i < hs.length; i++) { let t = 0; for (let k = col[i]; k < col[i] + span[i]; k++) t = Math.max(t, foot[k]); top.push(t); for (let k = col[i]; k < col[i] + span[i]; k++) foot[k] = t + hs[i] + GAP }
    return { top, foot }
  }
  // how bad a choice is: the holes that no card can fill by growing (cap: how much each can), a little for the others, and the height of the whole
  function cost(col, hs, span, n, cap) {
    const { foot } = place(col, hs, span, n), all = Math.max(...foot), can = Array(n).fill(0); let used = 0, low = 0, left = 0
    for (let i = 0; i < hs.length; i++) { used += (hs[i] + GAP) * span[i]; if (span[i] === 1) can[col[i]] += cap[i] }
    for (let k = 0; k < n; k++) { low += all - foot[k]; left += Math.max(0, all - foot[k] - can[k]) }
    return all * n - used - low + left + low * .15 + all * .5
  }
  // the best columns; "hold": card -> its column must stay, and no other may slip in above it
  function choose(hs, span, n, old, hold, cap) {
    const L = hs.length, low = i => n - span[i] + 1, allowed = i => { if (hold < 0 || i > hold) return null; if (i === hold || old[i] < old[hold] + span[hold] && old[i] + span[i] > old[hold]) return [old[i]]; return Array.from({ length: low(i) }, (_, k) => k).filter(k => k + span[i] <= old[hold] || k >= old[hold] + span[hold]) }
    const may = hs.map((_, i) => allowed(i) || Array.from({ length: low(i) }, (_, k) => k)); let size = 1; for (const m of may) size *= m.length
    let best = null, least = Infinity; const same = old && old.length === L && old.every((k, i) => may[i].includes(k))
    if (same) { best = old.slice(); least = cost(best, hs, span, n, cap) - 60 }   // moving cards must be worth it
    if (size <= MOST) {
      const at = Array(L).fill(0), col = may.map(m => m[0])
      for (;;) { const c = cost(col, hs, span, n, cap); if (c < least - .5) { least = c; best = col.slice() } let i = L - 1; while (i >= 0 && ++at[i] === may[i].length) { at[i] = 0; col[i] = may[i][0]; i-- } if (i < 0) break; col[i] = may[i][at[i]] }
    } else {   // many cards: each on the shortest column, then single moves as long as they help
      const col = [], foot = Array(n).fill(0)
      for (let i = 0; i < L; i++) { let b = may[i][0], t = Infinity; for (const k of may[i]) { const f = Math.max(...foot.slice(k, k + span[i])); if (f < t - 1) { t = f; b = k } } col.push(b); for (let k = b; k < b + span[i]; k++) foot[k] = t + hs[i] + GAP }
      let c = cost(col, hs, span, n, cap)
      for (let go = true, r = 0; go && r < 6; r++) { go = false; for (let i = L - 1; i >= 0; i--) for (const k of may[i]) { const was = col[i]; if (k === was) continue; col[i] = k; const d = cost(col, hs, span, n, cap); if (d < c - .5) { c = d; go = true } else col[i] = was } }
      if (c < least) best = col
    }
    return best
  }

  function lay(g, why) { try { pack(g, why) } catch (x) { delete g.dataset.on; kept.delete(g); console.error('packing', x) } }   // a fault: the cards stand under each other
  function pack(g, why) {   // why: '' new data, 'size', or the card that was opened or closed
    cover()
    const w = g.clientWidth; if (!w) return
    const cs = cardsOf(g), s = kept.get(g) || {}, min = +g.dataset.min || 400
    const hand = why && why !== 'size' ? cs.findIndex(c => c.contains(why)) : -1
    let n = Math.max(1, Math.min(+g.dataset.max || 9, cs.length, Math.floor((w + GAP) / (min + GAP))))
    const last = hand >= 0 && cs[hand].hasAttribute('data-wide') && cs[hand].open, listOf = () => [...new Set([why.parentElement.closest(LONG), ...why.querySelectorAll(LONG)])].filter(x => x && cs[hand].contains(x))
    const own = q => cs.flatMap(c => [...c.querySelectorAll(q)]).filter(x => x.closest('.pack') === g && !x.closest('[data-over]')), rolled = own(LONG).filter(x => x.scrollTop).map(x => [x, x.scrollTop])
    const small = () => { for (const x of own('.xr')) x.hidden = true; for (const x of own('[data-long]')) { x.style.maxHeight = ''; delete x.dataset.long } for (const c of cs) c.style.removeProperty('--rh'); for (const x of own('[data-fit]')) fit(x, LEAST) }
    small(); for (const c of cs) c.style.gridRow = c.style.gridColumn = ''
    const again = s.keys && s.w === w && why !== 'size' && s.n && (hand >= 0 || Date.now() - s.born > 4000)   // the answers of the first seconds may still change the number of columns, a click never does
    const sign = [...g.querySelectorAll('details[open]')].map(d => d.dataset.k || d.id).join(), page = again && hand >= 0 && s.book.get(sign), back = page && page.keys === cs.map(name).join() && page.by[name(cs[hand])] === s.by[name(cs[hand])] ? page : null   // closed again: all as it was
    const grown = back ? new Map(back.grown) : new Map(why === 'size' ? [] : hand < 0 ? s.held : last ? [] : cs.slice(0, hand + 1).filter((c, i) => i === hand || s.by?.[name(c)] === s.by?.[name(cs[hand])]).map(c => [name(c), s.grown?.get(name(c))]))   // the card in hand and those above it keep the height they had
    cs.forEach((c, i) => { const h = grown.get(name(c)); if (!h) return; if (h.rh) c.style.setProperty('--rh', h.rh); [...c.querySelectorAll('[data-fit]')].forEach((x, j) => { if (h.fit[j]) fit(x, h.fit[j]) }); [...c.querySelectorAll('.xr')].slice(0, h.more).forEach(x => { x.hidden = false }); for (const [j, px] of h.long) { const x = c.querySelectorAll(LONG)[j]; if (x) { x.dataset.long = 1; x.style.maxHeight = px } } })
    const room = g.closest('details') ? 0 : innerHeight - g.getBoundingClientRect().top - scrollY - 26   // down to the end of the window
    if (n < 2) { delete g.dataset.on; kept.set(g, { w, n: 1 }); return }
    g.dataset.on = 1; for (const c of cs) c.dataset.placed = 1
    const spanOf = (c, n) => c.hasAttribute('data-full') || c.hasAttribute('data-wide') && c.open ? n : Math.min(n, c.dataset.span === 'most' ? Math.max(1, Math.ceil(n * .6)) : +c.dataset.span || 1)
    const rows = c => [...c.querySelectorAll(ROW)].filter(x => x.offsetHeight && !x.closest('.gh,.mh,.tv,details:not([open])')).length
    const cap = cs.map(c => grown.get(name(c)) ? 0 : rows(c) * (TALL - BASE - 3) + [...c.querySelectorAll(LONG)].reduce((a, x) => a + (!shut(x) && !x.closest('[data-over]') ? x.scrollHeight - x.clientHeight : 0), 0) + [...c.querySelectorAll('[data-fit]')].reduce((a, x) => a + most(x) - LEAST, 0))
    const measure = (n) => { g.style.setProperty('--n', n); const span = cs.map(c => spanOf(c, n)); cs.forEach((c, i) => { c.style.gridColumn = 'span ' + span[i] }); return { span, hs: cs.map(height) } }
    const keys = cs.map(name)
    let m, col
    if (again) {
      n = s.n; m = measure(n); const old = keys.map(k => s.by[k]), whole = old.every(k => k !== undefined)
      if (back && keys.every(k => k in back.by)) col = keys.map(k => back.by[k])
      else if (hand >= 0 && whole && why.dataset.over) col = old   // the table lies over the drawing: nothing got higher
      else if (hand >= 0 && whole) col = choose(m.hs, m.span, n, old, last || old[hand] + m.span[hand] > n ? -1 : hand, cap)
      else if (whole && Date.now() - s.born > 4000) col = old
      else if (Date.now() - s.born > 4000) { const foot = Array(n).fill(0); col = old.map((k, i) => { if (k === undefined || k + m.span[i] > n) { k = 0; for (let j = 0; j + m.span[i] <= n; j++) if (foot[j] < foot[k] - 1) k = j } const t = Math.max(...foot.slice(k, k + m.span[i])); for (let j = k; j < k + m.span[i]; j++) foot[j] = t + m.hs[i] + GAP; return k }) }
      else col = choose(m.hs, m.span, n, null, -1, cap)
    } else {   // the first time, or another width: also the number of columns is free
      let least = Infinity, hit
      for (let t = n; t >= Math.max(2, n - 4); t--) { const x = measure(t), c = choose(x.hs, x.span, t, null, -1, cap), { foot } = place(c, x.hs, x.span, t), all = Math.max(...foot), hole = foot.reduce((a, f) => a + all - f, 0) / t; const bad = hole * 3 + (all > room ? all - room : (room - all) * .7); if (bad < least - 30) { least = bad; hit = [t, c] } }
      n = hit[0]; col = hit[1]; m = measure(n)
    }
    // height that is left over: more rows, longer lists, higher rows; never an empty box. Parts are what stands between two cards of the whole width
    const full = i => m.span[i] === n, part = []; let q = 0; cs.forEach((_, i) => { if (full(i)) q++; part.push(full(i) ? -1 : q) })
    let { top, foot } = place(col, m.hs, m.span, n)
    const inCol = (k, p) => cs.map((_, i) => i).filter(i => part[i] === p && col[i] <= k && k < col[i] + m.span[i])
    const end = is => Math.max(0, ...is.map(i => top[i] + m.hs[i] + GAP)), again_ = i => { m.hs[i] = height(cs[i]); ({ top, foot } = place(col, m.hs, m.span, n)) }
    function stretch(p, to) {   // fills each column down to "to"; gives the foot of the shortest one
      const ends = []
      for (let k = 0; k < n; k++) {
        const is = inCol(k, p), mine = is.filter((i, x) => !grown.get(keys[i]) && m.span[i] === 1 && is.slice(x + 1).every(j => m.span[j] === 1)).reverse(), left = () => to - end(is)
        if (!is.length) continue
        for (const i of mine) for (const x of cs[i].querySelectorAll('.xr')) { if (left() < 20) break; x.hidden = false; const was = m.hs[i]; again_(i); if (left() < 0) { x.hidden = true; m.hs[i] = was; again_(i); break } }
        for (const i of hand >= 0 && !back && is.includes(hand) && !mine.includes(hand) ? [hand, ...mine] : mine) for (const x of i === hand && grown.get(keys[i]) ? listOf() : cs[i].querySelectorAll(LONG)) { /* the list just opened may get longer */ const more = x.scrollHeight - x.clientHeight; if (left() > 6 && more > 3 && !shut(x) && !x.closest('[data-over]')) { x.dataset.long = 1; x.style.maxHeight = x.offsetHeight + Math.min(more, left()) + 'px'; again_(i) } }
        const walls = mine.flatMap(i => [...cs[i].querySelectorAll('[data-fit]')].map(x => [i, x]))
        walls.sort((a, b) => most(a[1]) - most(b[1])).forEach(([i, x], j) => { const h = x.offsetHeight, more = Math.min(most(x) - h, Math.floor(left() / (walls.length - j))); if (more > 0) { fit(x, h + more); again_(i) } })
        const all = mine.reduce((a, i) => a + rows(cs[i]), 0)
        if (all && left() > 6) { const h = Math.min(TALL, BASE + left() / all); for (const i of mine) if (rows(cs[i])) { cs[i].style.setProperty('--rh', h.toFixed(2) + 'px'); again_(i) } }
        ends.push(end(is))
      }
      return Math.min(...ends)
    }
    for (let p = 0; p <= q; p++) {
      const is = cs.map((_, i) => i).filter(i => part[i] === p); if (!is.length) continue
      const was = end(is), below = p === q ? cs.reduce((a, _, i) => a + (full(i) && i > is.at(-1) ? m.hs[i] + GAP : 0), 0) : Infinity, to = Math.max(was, room + GAP - below)
      const got = stretch(p, to); if (got < to - 8 && to > was) { for (const i of is) { if (i === hand && !back) for (const x of listOf().filter(x => x.dataset.long)) { x.style.maxHeight = ''; delete x.dataset.long; again_(i) } if (grown.get(keys[i])) continue; for (const x of cs[i].querySelectorAll('.xr')) x.hidden = true; for (const x of cs[i].querySelectorAll('[data-long]')) { x.style.maxHeight = ''; delete x.dataset.long } for (const x of cs[i].querySelectorAll('[data-fit]')) fit(x, LEAST); cs[i].style.removeProperty('--rh'); again_(i) } stretch(p, Math.max(was, got)) }
    }
    for (const [x, y] of rolled) x.scrollTop = y
    cs.forEach((c, i) => { c.style.gridColumn = col[i] + 1 + ' / span ' + m.span[i]; c.style.gridRow = Math.round(top[i]) + 1 + ' / span ' + (m.hs[i] + GAP) })
    const by = {}, tops = new Map(); keys.forEach((k, i) => { by[k] = col[i]; tops.set(cs[i], top[i]) })
    const now_ = new Map(cs.map((c, i) => [keys[i], { fit: [...c.querySelectorAll('[data-fit]')].map(x => x.offsetHeight), rh: c.style.getPropertyValue('--rh'), more: c.querySelectorAll('.xr:not([hidden])').length, long: [...c.querySelectorAll(LONG)].flatMap((x, j) => x.dataset.long ? [[j, x.style.maxHeight]] : []) }]))
    const book = s.w === w && s.book || new Map(); if (book.size > 60) book.clear(); book.set(sign, { by, grown: now_, keys: keys.join() })
    kept.set(g, { w, n, keys, by, tops, book, grown: now_, held: new Map([...grown.keys()].map(k => [k, now_.get(k)])), hs: new Map(cs.map((c, i) => [c, m.hs[i]])), born: s.w === w && s.born || Date.now() })
    steady(); edges(g)
    for (const c of cs) eye.observe(c)
  }

  // ---- when: size of a card or of the page, open and close
  const due = new Map(); let hand = null, handAt = 0, on = 0, soon = 0
  function now_() { cancelAnimationFrame(on); on = 0; const l = [...due]; due.clear(); l.sort((a, b) => a[0].contains(b[0]) ? 1 : -1); for (const [g, y] of l) if (g.isConnected) lay(g, y) }
  function ask(g, why) { if (!due.get(g)) due.set(g, why || ''); if (!on) on = requestAnimationFrame(now_) }
  const eye = new ResizeObserver(es => {
    for (const { target: t } of es) {
      if (t.matches('.pack')) { const s = kept.get(t); if (t.clientWidth && (!s || s.w !== t.clientWidth)) ask(t, s ? 'size' : '') }
      const g = t.parentElement && t.parentElement.closest('.pack'), s = g && kept.get(g)
      if (g && t.isConnected && s?.hs && Math.abs((s.hs.get(t) ?? -1) - height(t)) > 1) ask(g, hand && g.contains(hand) && t.contains(hand) && Date.now() - handAt < 2500 ? hand : '')
    }
  })
  document.addEventListener('click', ev => { const s = ev.target.closest?.('summary'); if (!s) return; hand = s.parentElement; handAt = Date.now(); hold = { s, y: s.getBoundingClientRect().top }; root.style.minHeight = root.scrollHeight + 'px'; clearTimeout(rest); rest = setTimeout(trim, 1500) }, true)   // before the size changes

  // ---- the header that was clicked stays where it was; a page that got too short keeps its end until somebody scrolls
  const root = document.documentElement; let hold = null, rest = 0
  function steady() {
    if (!hold || !hold.s.isConnected || !hold.s.getClientRects().length) return
    const d = hold.s.getBoundingClientRect().top - hold.y; if (Math.abs(d) < 1) return
    const y = Math.max(0, scrollY + d); if (root.scrollHeight < y + innerHeight) root.style.minHeight = y + innerHeight + 'px'
    scrollTo({ top: y, behavior: 'instant' })
  }
  function trim() { if (!root.style.minHeight) return; const w = document.querySelector('.wrap'), real = w.getBoundingClientRect().bottom + scrollY, need = scrollY + innerHeight; root.style.minHeight = real >= need ? '' : Math.ceil(need) + 'px' }
  for (const k of ['wheel', 'touchmove', 'keydown', 'pointerdown']) addEventListener(k, ev => { if (k !== 'keydown' || !/^(Enter| )$/.test(ev.key)) hold = null }, { passive: true, capture: true })
  addEventListener('scroll', () => { if (!hold) trim() }, { passive: true })

  // ---- "Table" of a drawing: it covers the drawing, so the card keeps its height. A long list fades out where more follows
  function cover() {
    for (const t of document.querySelectorAll('.fig>.tv:not(.later)')) {
      const f = t.parentElement, a = f.querySelector(':scope>.fh')?.nextElementSibling, h = a && a !== t ? t.offsetTop - a.offsetTop : 0
      if (t.open && h >= 200) { t.dataset.over = 1; t.style.setProperty('--ot', a.offsetTop + 'px'); t.style.setProperty('--oh', h - 6 + 'px') } else if (t.dataset.over) { delete t.dataset.over; t.style.cssText = '' }
    }
  }
  function edge(x) { const d = x.scrollHeight - x.clientHeight - x.scrollTop > 4; if (x.hasAttribute('data-more') !== d) x.toggleAttribute('data-more', d) }
  function edges(r) { cover(); for (const x of r.querySelectorAll(LONG)) if (!shut(x)) edge(x) }
  document.addEventListener('scroll', ev => { if (ev.target.matches?.(LONG)) edge(ev.target) }, { passive: true, capture: true })

  document.addEventListener('toggle', ev => { if (ev.target.nodeName !== 'DETAILS') return; hand = ev.target; handAt = Date.now(); cover(); for (let g = hand.parentElement?.closest('.pack'); g; g = g.parentElement?.closest('.pack')) ask(g, hand); clearTimeout(soon); soon = setTimeout(now_) }, true)   // a click does not wait for the next picture of the screen
  new MutationObserver(ms => { const gs = new Set(); for (const { target: t } of ms) { for (const g of t.querySelectorAll?.('.pack') || []) if (!kept.has(g)) gs.add(g); const g = t.closest?.('.pack'); if (g && (t === g || through(t))) gs.add(g) } for (const g of gs) { eye.observe(g); ask(g) } wall() }).observe(document.body, { childList: true, subtree: true })
  for (const g of document.querySelectorAll('.pack')) { eye.observe(g); ask(g) }

  document.addEventListener('merged', () => { for (const g of [...document.querySelectorAll('.pack')].reverse()) { due.delete(g); lay(g, hand && g.contains(hand) && Date.now() - handAt < 2500 ? hand : '') } edges(document); steady() })   // new data: placed before it is painted

  // ---- the wall of tiles ends with a full row: tiles that are too many wait for "Show more"; when all are shown, a few columns less may do it
  function last_(w, ts, n, r) {   // a last row that is not full: its tiles share the whole width, as high as the others
    if (!r || r * 2 < n || w.matches('.pgs') || ts.some(t => t.dataset.area)) return
    w.style.display = 'flex'; w.style.flexWrap = 'wrap'; ts.forEach((t, i) => { const end = i >= ts.length - r; t.style.flex = `1 1 calc((100% - ${(n - 1) * 10}px) / ${n} - .2px)`; if (end) t.style.setProperty('--ar', (1.6 * n / r).toFixed(3)) })
  }
  function wall() {
    for (const w of document.querySelectorAll('#sec-work .wall')) {
      if (!w.clientWidth) continue; w.style.gridTemplateColumns = w.style.display = ''; for (const t of w.children) { t.style.flex = ''; t.style.removeProperty('--ar') }
      const ts = [...w.children], n = getComputedStyle(w).gridTemplateColumns.split(' ').length, area = t => Math.min(+t.dataset.area || 1, n * 2), all = ts.reduce((a, t) => a + area(t), 0)   // a large card takes more than one place
      const more = w.nextElementSibling?.querySelector('[data-set]'); let rest = more && all > n ? all % n : 0
      for (const t of [...ts].reverse()) { const off = rest > 0 && area(t) === 1; if (off) rest--; if (t.classList.contains('spare') !== off) t.classList.toggle('spare', off) }
      if (!more && all > n && all % n) { let best = n; const gap = k => (k - all % k) % k / k; for (let k = Math.floor(n * 1.2); k >= n * .6 && k > 1; k--) if (gap(k) < gap(best) - .05) best = k; w.style.gridTemplateColumns = `repeat(${best},minmax(0,1fr))`; last_(w, ts, best, all % best) }
      else if (!more && all < n && w.classList.contains('ths')) w.style.gridTemplateColumns = `repeat(${Math.max(all, Math.ceil(n * .4))},minmax(0,1fr))`   // few cards: larger ones
      else if (!more && all < n && all >= n * .6) w.style.gridTemplateColumns = `repeat(${all},minmax(0,1fr))`
    }
  }
  // ---- Work: the column at the left is as high as the right one; the tree never gets longer than that, the pictures under it take the rest
  function side() {
    const l = document.querySelector('.wl'), m = document.querySelector('.wm'); if (!l || !m || !m.clientWidth || innerWidth < 900) return
    const s = l.querySelector('.ws'), ts = l.querySelector('.ts'), x = s.querySelector('[data-fit]'), card = x?.closest('.fig'), high = Math.max(m.offsetHeight, 420)
    if (card) card.hidden = true
    ts.style.maxHeight = Math.max(260, Math.min(innerHeight - 78, high - s.offsetHeight - 22)) + 'px'
    if (!card) return
    card.hidden = false; fit(x, 60); const h = 60 + high - (s.getBoundingClientRect().bottom - l.getBoundingClientRect().top)
    if (h < 60) card.hidden = true; else fit(x, Math.min(h, most(x)))
  }
  const wide = new ResizeObserver(() => side()); function watch() { for (const x of document.querySelectorAll('.wm,.ts>*')) wide.observe(x) }
  document.addEventListener('merged', () => { side(); watch() })
  document.addEventListener('toggle', ev => { if (ev.target.closest?.('.tree')) side() }, true)
  addEventListener('resize', () => { side(); wall(); for (const g of document.querySelectorAll('.pack')) if (kept.has(g)) ask(g) })
  document.addEventListener('merged', wall)
})()
