// The page's handling: fetch the open sections, merge them in place, keep what the owner opened. No library, nothing from the network.
'use strict'
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)]
const store = (k, v) => { try { if (v === undefined) return JSON.parse(localStorage.getItem('cmc.' + k)); localStorage.setItem('cmc.' + k, JSON.stringify(v)) } catch { return null } }
const EVERY = { now: 2, flags: 5, machine: 10 }, REST = 30, NAMES = $$('[data-tab]', $('.jl')).map(a => a.dataset.tab)
const open = store('open') || {}, ask = store('ask') || {}, sorts = store('sorts') || {}, tags = {}, last = {}, busy = {}
function again_() { const n = +(sessionStorage.getItem('cmc.again') || 0); if (again_.pack && again_.live) sessionStorage.removeItem('cmc.again'); else if (n < 5) { sessionStorage.setItem('cmc.again', n + 1); setTimeout(() => location.reload(), 2500) } }
addEventListener('load', again_)   // a script that did not arrive: load the page once more, five times at most
let key = $('#k input').value, seen = Date.now(), fail = 0, typed = 0, list = [], at = -1

// ---- merging: only what differs is touched, so clips play on and open rows stay open
const idOf = n => n.nodeType === 1 ? n.dataset.k || n.id || n.dataset.f || '' : ''
function merge(a, b) {
  if (a.nodeType !== b.nodeType || a.nodeName !== b.nodeName) { a.replaceWith(b); return b }
  if (a.nodeType !== 1) { if (a.nodeValue !== b.nodeValue) a.nodeValue = b.nodeValue; return a }
  if (a.dataset.ago && a.dataset.ago === b.dataset.ago || a.dataset.until && a.dataset.until === b.dataset.until || a.dataset.since && a.dataset.since === b.dataset.since) return a
  for (const x of [...a.attributes]) if (!b.hasAttribute(x.name) && !(x.name === 'open' && a.nodeName === 'DETAILS') && !/^(data-try|data-ok|data-on|data-placed|data-over|data-more|tabindex)$/.test(x.name) && !(x.name === 'style' && (a.dataset.placed || a.dataset.on || a.dataset.over || a.dataset.long))) a.removeAttribute(x.name)
  for (const x of b.attributes) if (a.getAttribute(x.name) !== x.value && !(x.name === 'open' && a.nodeName === 'DETAILS') && !(x.name === 'class' && a.classList.contains('fo') && a.className.replace(/ ?\bfo\b/, '') === x.value)) a.setAttribute(x.name, x.value)
  if (a.dataset.lazy) return a
  if (/^(INPUT|SELECT|TEXTAREA)$/.test(a.nodeName) && a === document.activeElement) return a
  children(a, b); return a
}
function children(a, b) {
  const by = new Map(); for (const n of a.childNodes) if (idOf(n)) by.set(idOf(n), n)
  let cur = a.firstChild
  for (const n of [...b.childNodes]) {
    const i = idOf(n), old = i ? by.get(i) : cur && !idOf(cur) ? cur : null
    if (old && old.nodeName === n.nodeName) { if (old !== cur) a.insertBefore(old, cur); else cur = cur.nextSibling; by.delete(i); merge(old, n) } else a.insertBefore(n, cur)
  }
  while (cur) { const n = cur.nextSibling; cur.remove(); cur = n }
}

// ---- opened or closed stays as the owner left it
const pathOf = d => { const p = []; for (let n = d; n && n !== document.body; n = n.parentElement) if (n.nodeName === 'DETAILS') p.unshift(n.dataset.k || n.id); return p.join('>') }
function restore(root) { for (const d of $$('details', root)) { const v = open[pathOf(d)]; if (v !== undefined && d.open !== v) d.open = v } }
document.addEventListener('toggle', ev => {
  const d = ev.target; if (d.nodeName !== 'DETAILS') return
  const p = pathOf(d); if (open[p] !== d.open) { open[p] = d.open; store('open', open) }
  if (d.open) { lazy(d); if (d.classList.contains('sec')) load(d.dataset.part) }
}, true)

// ---- fetching
const query = p => { const q = new URLSearchParams(Object.entries({ ...(p === 'work' && innerWidth < 700 && { n: 24 }), ...ask[p] }).filter(x => x[1])); return '/part/' + p + (q.size ? '?' + q : '') }
const want = new WeakMap()
async function get(url, into, after) {
  want.set(into, url); if (busy[url]) return; busy[url] = 1
  try {
    const fresh = into.dataset.from !== url, r = await fetch(url, { cache: 'no-store', signal: AbortSignal.timeout(20000), headers: tags[url] && !fresh ? { 'If-None-Match': tags[url] } : {} })
    if (r.status !== 200 && r.status !== 304) throw Error(r.status)
    seen = Date.now(); if (fail) { fail = 0; back() }
    if (r.headers.get('X-Version') !== document.body.dataset.version && !$('#view').open && Date.now() - typed > 20000) return location.reload()
    if (want.get(into) !== url) return   // the owner went on to another place meanwhile
    if (r.status === 200) {
      const t = document.createElement('template'); t.innerHTML = await r.text(); tags[url] = r.headers.get('ETag'); into.dataset.from = url
      for (const w of $$('[data-sort]', t.content)) sort(w)
      children(into, t.content); restore(into); clocks(); filter(into); for (const d of $$('details[open]', into)) lazy(d); document.dispatchEvent(new Event('merged'))
    }
    if (after) after(into)
  } catch { fail++ } finally { delete busy[url] }
}
function load(p) {
  const s = $('#sec-' + p); last[p] = Date.now()
  return get(query(p), $('.bd', s), b => {
    const c = $(':scope > [data-cnt]', b), o = $('summary .cnt', s); if (c && o) o.textContent = c.dataset.cnt
    const f = $('[data-act]', b)
    if (f) { const w = +f.dataset.watch, on = (ask.flags || {}).history, x = $('#watch'); x.textContent = on ? 'less' : w + (w === 1 ? ' flag' : ' flags'); x.classList.toggle('zero', !w); x.setAttribute('aria-pressed', String(!!on)); document.title = (+f.dataset.act ? '(' + f.dataset.act + ') ' : '') + 'Claude Media Crew' }
    if (p === 'settings') setFilter()
    if (p === 'work') placed(b)
    rove(b); motion(b)
  })
}

// ---- tabs: the address and the browser remember which one
const now_ = () => document.body.dataset.tab, home = p => $('#sec-' + p).closest('.tab')?.id.slice(4)
function tab(t, keep) {
  if (!NAMES.includes(t)) t = 'now'
  if (t !== now_()) close_(); document.body.dataset.tab = t; store('tab', t)
  for (const a of $$('.jl a')) a.setAttribute('aria-current', a.dataset.tab === t ? 'page' : 'false')
  if (!keep) history.replaceState(null, '', t === 'work' ? addr((ask.work || {}).p) : '#' + t)
  for (const s of parts()) if (Date.now() - (last[s] || 0) > 1000) load(s)
}
// ---- work: the chosen place of the tree is the address, so reload and "back" work
const addr = n => '#work' + (n ? '/' + n.split('/').map(encodeURIComponent).join('/').replaceAll('%40', '@') : '')
const where = () => { const [t, ...r] = location.hash.slice(1).split('/'); return [t, r.map(x => { try { return decodeURIComponent(x) } catch { return x } }).join('/')] }
let shown_ = null
function route() {   // from the address to the page
  const [t, n] = where(); if (t !== 'work') return tab(t, true)
  const w = ask.work ??= {}, other = (w.p || '') !== n; if (other) { w.p = n; delete w.n; store('ask', ask) }
  const here = now_() === 'work'; if (!here) last.work = 0; tab('work', true); if (here && other) load('work'); drawer(false)
}
function node(n) { if (location.hash === addr(n)) { route(); load('work') } else location.hash = addr(n) }
function placed(b) {   // the answer is there: the server says which place it is
  const n = $('.wm', b)?.dataset.node, w = ask.work ??= {}, t = $('.tree', b); if (n === undefined || !t) return
  if (now_() === 'work' && n !== w.p) { w.p = n; store('ask', ask); history.replaceState(null, '', addr(n)) }
  const pick = $('[data-pick="work.p"]', b); if (pick) pick.value = n.split('/')[0]   // the rows change places with their counts
  const me = $('[aria-current=page]', t), ls = $$('a', t); for (const a of ls) a.tabIndex = a === me || !me && a === ls[0] ? 0 : -1
  if (shown_ === n) return
  const s = $('.ts', t); if (me) { for (let d = me.closest('details'); d && t.contains(d); d = d.parentElement.closest('details')) d.open = true; const r = me.getBoundingClientRect(), q = s.getBoundingClientRect(); if (r.top < q.top || r.bottom > q.bottom) s.scrollTop += r.top - q.top - q.height / 3 }
  if (shown_ !== null) { const y = b.getBoundingClientRect().top + scrollY - 60; if (scrollY > y) scrollTo(0, Math.max(0, y)) }
  shown_ = n
}
function drawer(on) { const b = $('[data-tree]'); document.body.classList.toggle('dr', on); if (b) b.setAttribute('aria-expanded', String(on)); if (on) ($('.tree [aria-current=page]') || $('.tree a'))?.focus() }
document.addEventListener('keydown', ev => {   // arrows walk through the tree: up and down, right opens, left closes
  if (ev.key === 'Escape' && document.body.classList.contains('dr')) { drawer(false); $('[data-tree]').focus(); return }
  const a = ev.target.closest?.('.tree a'); if (!a || !/^(Arrow(Up|Down|Left|Right)|Home|End)$/.test(ev.key)) return
  ev.preventDefault(); const ls = $$('.tree a').filter(x => x.checkVisibility()), i = ls.indexOf(a), d = a.parentElement.nodeName === 'SUMMARY' ? a.closest('details') : null
  if (ev.key === 'ArrowRight' && d && !d.open) { d.open = true; return } if (ev.key === 'ArrowLeft' && d?.open) { d.open = false; return }
  const to = ev.key === 'Home' ? ls[0] : ev.key === 'End' ? ls.at(-1) : ev.key === 'ArrowLeft' ? $(':scope>summary a', (d ? d.parentElement : a).closest('details') || document.createElement('i')) : ls[i + (ev.key === 'ArrowUp' ? -1 : 1)]
  if (to) { a.tabIndex = -1; to.tabIndex = 0; to.focus() }
})

const parts = () => $$('#sec-flags,#tab-' + now_() + ' .sec').filter(s => s.nodeName !== 'DETAILS' || s.open).map(s => s.dataset.part)
function lazy(d) { const b = $(':scope > [data-lazy]', d); if (b && d.open) { b.dataset.t = Date.now(); get('/part/' + b.dataset.lazy, b) } }
const calm = () => !document.hidden && !$('#view').open && !(Date.now() - typed < 20000 && /^(INPUT|TEXTAREA)$/.test(document.activeElement.nodeName)) && !$$('video:not(.auto),audio').some(v => !v.paused) && !(pan.dataset.pin && !pan.hidden)
const inView = s => { const r = s.getBoundingClientRect(); return r.bottom > -200 && r.top < innerHeight + 200 }
function tick() {
  clocks()
  const s = Math.round((Date.now() - seen) / 1000), l = $('#live')
  l.textContent = fail ? 'no answer, asking again' : s > 60 ? span(s) + ' old' : 'up to date'; l.className = 'chip ' + (fail ? 'bad' : 'ok')
  if (!calm()) return
  for (const p of parts()) if (Date.now() - (last[p] || 0) >= (fail ? 2 : EVERY[p] || REST) * 1000 - 100) load(p)
  for (const b of $$('[data-lazy][data-t]')) if (Date.now() - b.dataset.t > REST * 1000 && b.closest('details').open && b.offsetParent && inView(b)) lazy(b.closest('details'))
}

// ---- times that count on by themselves
const span = s => s < 90 ? Math.max(0, Math.round(s)) + ' s' : s < 5400 ? Math.round(s / 60) + ' min' : s < 172800 ? Math.round(s / 3600) + ' h' : Math.round(s / 86400) + ' days'
const exact = s => s < 60 ? Math.round(s) + ' s' : s < 3600 ? Math.floor(s / 60) + ' min ' + Math.floor(s % 60) + ' s' : Math.floor(s / 3600) + ' h ' + Math.floor(s % 3600 / 60) + ' min'
function clocks() {
  const now = Date.now() / 1000, say = (t, x) => { if (t.textContent !== x) t.textContent = x }
  for (const t of $$('time[data-ago]')) say(t, span(now - t.dataset.ago) + (t.dataset.after || ''))
  for (const t of $$('time[data-since]')) say(t, exact(Math.max(0, now - t.dataset.since)))
  for (const t of $$('time[data-in]')) say(t, t.dataset.in - now > 5 ? 'in ' + span(t.dataset.in - now) : 'next')
  for (const t of $$('time[data-until]')) say(t, t.dataset.until > now ? exact(t.dataset.until - now) : 'any moment')
}

// ---- tables
function sort(w) {
  const s = sorts[w.dataset.sort]; if (!s) return
  const [c, down] = s, b = $('tbody', w), v = r => { const d = r.cells[c], x = d.dataset.v ?? d.textContent; return x !== '' && !isNaN(x) ? +x : x.toLowerCase() }
  const rows = $$('tr', b).sort((x, y) => { const p = v(x), q = v(y); return (typeof p === typeof q ? p < q ? -1 : p > q ? 1 : 0 : typeof p === 'number' ? -1 : 1) * (down ? -1 : 1) })
  b.append(...rows); $$('th', w).forEach((t, i) => t.setAttribute('aria-sort', i === c ? down ? 'descending' : 'ascending' : 'none'))
}
function copy(btn) {
  const t = $('table', btn.closest('.under').previousElementSibling), text = $$('tr', t).filter(r => !r.classList.contains('fo')).map(r => [...r.cells].map(c => c.innerText.replace(/\s+/g, ' ').trim()).join('\t')).join('\n')
  navigator.clipboard.writeText(text).then(() => note('Table copied', true), () => note('The browser did not allow copying', false))
}

// ---- filter
function filter(root = document) {
  const w = $('#q').value.trim().toLowerCase()
  for (const x of $$('[data-fk]', root)) {
    if (!w) { x.classList.remove('fo'); continue }
    const inner = x.parentElement.closest('[data-fk]'), hit = (x.dataset.fk + ' ' + x.textContent).toLowerCase().includes(w)
    x.classList.toggle('fo', !hit && !(inner && !inner.classList.contains('fo') && inner.dataset.fk.toLowerCase().includes(w)))
  }
}
function setFilter() {
  const q = $('#setq'), only = $('#setch'); if (!q) return
  const w = (ask.find || '').toLowerCase(), ch = !!ask.changed; if (q !== document.activeElement) q.value = ask.find || ''; only.setAttribute('aria-pressed', String(ch))
  for (const c of $$('.sc')) {
    let n = 0; for (const f of $$('form', c)) { const no = w && !(f.dataset.fk + ' ' + c.dataset.k).toLowerCase().includes(w) || ch && !f.classList.contains('ch'); f.hidden = no; n += !no }
    c.hidden = !n; if ((w || ch) && n) c.open = true
  }
}

// ---- actions
let gone
function note(t, ok) { const n = $('#note'); n.textContent = t; n.className = ok ? '' : 'no'; n.hidden = false; clearTimeout(gone); gone = setTimeout(() => { n.hidden = true }, 8000) }
async function act(what, f = {}, again = true) {
  try {
    const r = await fetch('/' + what, { method: 'POST', headers: { Accept: 'application/json' }, body: new URLSearchParams({ ...f, key }) })
    if (r.status === 403 && again) {   // the page started itself again and has a new key
      const h = new DOMParser().parseFromString(await (await fetch('/')).text(), 'text/html'); key = $('#k input', h).value; return act(what, f, false)
    }
    const a = await r.json(); note(a.note, a.ok); return a.ok
  } catch { note('No answer from the kit, nothing was done', false); return false }
}

// ---- large view
async function show(f, tiles) {
  if (tiles) { list = tiles; at = list.indexOf(f) }
  const v = $('#view'), box = $('#vin'); if (!v.open) v.showModal()
  try { const r = await fetch('/part/item?f=' + encodeURIComponent(f)); box.innerHTML = r.ok ? await r.text() : '<p class=empty>This file is not there any more</p>' } catch { box.innerHTML = '<p class=empty>No answer from the kit</p>' }
  clocks(); $('#vpos').textContent = at < 0 ? '' : at + 1 + ' of ' + list.length; $('#prev').disabled = at < 1; $('#next').disabled = at < 0 || at >= list.length - 1
  const m = $('.vm video', box); if (m) m.play().catch(() => {}); v.scrollTop = 0
}
const go = d => { if (at >= 0 && list[at + d]) { at += d; show(list[at]) } }
$('#view').addEventListener('close', () => { $('#vin').replaceChildren() })
$('#view').addEventListener('click', ev => { if (ev.target.id === 'view') $('#view').close() })

document.addEventListener('click', ev => {
  const x = ev.target.closest('button,th,a,summary') || ev.target
  if (x.dataset.set !== undefined) {
    if (x.dataset.set.startsWith('work.p=')) { ev.preventDefault(); if ($('#view').open) $('#view').close(); node(x.dataset.set.slice(7)); scrollTo(0, 0); return }
    ev.preventDefault(); const i = x.dataset.set.indexOf('='), [p, k] = x.dataset.set.slice(0, i).split('.'), v = x.dataset.set.slice(i + 1), a = ask[p] ??= {}
    a[k] = k === 'history' && a[k] === v ? '' : v; if (p === 'work' && k !== 'n') delete a.n
    store('ask', ask); if (x.dataset.goto) { tab(x.dataset.goto); scrollTo(0, 0) } load(p)
  } else if (x.dataset.do) act(x.dataset.do).then(() => { load('now'); load('flags') })
  else if (x.dataset.tree !== undefined) drawer(!document.body.classList.contains('dr'))
  else if (x.dataset.f !== undefined) { const c = x.closest('.tries') && x.closest('.th'), l = c || x.closest('[data-list]'); if (x.closest('#view')) { at = list.indexOf(x.dataset.f); show(x.dataset.f) } else show(x.dataset.f, l ? [...new Set($$(c ? '[data-f]' : '[data-f]:not(.fo,.tt)', l).filter(t => c || !t.closest('.fo')).map(t => t.dataset.f))] : [x.dataset.f]) }
  else if (x.classList.contains('copy')) copy(x)
  else if (x.nodeName === 'TH') { const w = x.closest('[data-sort]'), c = x.cellIndex, s = sorts[w.dataset.sort]; sorts[w.dataset.sort] = [c, s && s[0] === c ? !s[1] : x.classList.contains('n')]; store('sorts', sorts); sort(w) }
  else if (x.dataset.tab) { ev.preventDefault(); tab(x.dataset.tab); scrollTo(0, 0) }
  else if (x.id === 'again') { for (const p of parts()) load(p); for (const d of $$('details[open]')) lazy(d) }
  else if (x.id === 'theme') { const r = document.documentElement, dark = r.dataset.theme ? r.dataset.theme === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches; r.dataset.theme = dark ? 'light' : 'dark'; document.cookie = 'theme=' + r.dataset.theme + ';path=/;max-age=31536000;samesite=strict' }
  else if (x.id === 'setch') { ask.changed = !ask.changed; store('ask', ask); setFilter() }
  else if (document.body.classList.contains('dr') && !x.closest('.tree')) drawer(false)
  if (x.id === 'prev') go(-1); else if (x.id === 'next') go(1); else if (x.id === 'vclose') $('#view').close()
})
document.addEventListener('change', ev => { const p = ev.target.dataset.pick; if (p === 'work.p') { ev.target.blur(); node(ev.target.value) } else if (p) { const [a, k] = p.split('.'); (ask[a] ??= {})[k] = ev.target.value; delete ask[a].n; store('ask', ask); ev.target.blur(); load(a) } })
document.addEventListener('input', ev => { typed = Date.now(); if (ev.target.id === 'q') filter(); if (ev.target.id === 'setq') { ask.find = ev.target.value; setFilter() } })
document.addEventListener('submit', async ev => {
  const f = ev.target; ev.preventDefault(); const d = Object.fromEntries(new FormData(f))
  if (f.classList.contains('say')) { if (await act('say', { ...d, file: f.dataset.file })) f.reset() } else if (f.classList.contains('set')) { if (await act('set', d)) { document.activeElement.blur(); load('settings') } }
})
document.addEventListener('focusin', ev => {   // the note belongs to the second that is seen
  if (ev.target.name !== 'text' || !ev.target.closest('.say')) return
  const m = $('.vm video, .vm audio'), s = $('[name=sec]', ev.target.form); if (m && !s.value) { m.pause(); s.value = m.currentTime.toFixed(1) }
})
document.addEventListener('keydown', ev => {
  const typing = /^(INPUT|TEXTAREA|SELECT)$/.test(ev.target.nodeName)
  if (ev.key === '/' && !typing && !ev.ctrlKey) { ev.preventDefault(); $('#q').focus() }
  if (!typing && !$('#view').open && !ev.ctrlKey && !ev.altKey && !ev.metaKey && NAMES[ev.key - 1]) { tab(NAMES[ev.key - 1]); scrollTo(0, 0) }
  if (ev.key === 'Escape' && ev.target.id === 'q') { ev.target.value = ''; filter(); ev.target.blur() }
  if ($('#view').open && !typing && (ev.key === 'ArrowLeft' || ev.key === 'ArrowRight')) { ev.preventDefault(); go(ev.key === 'ArrowLeft' ? -1 : 1) }
  if (ev.target.nodeName === 'TH' && (ev.key === 'Enter' || ev.key === ' ')) { ev.preventDefault(); ev.target.click() }
})

// ---- small pictures: an empty answer means "not made yet", one two points wide "cannot be shown"; the look of both is in dash.css
document.documentElement.classList.add('js')
document.addEventListener('load', ev => {
  const i = ev.target; if (i.nodeName !== 'IMG') return
  if (!i.src.includes('/thumb/') || i.naturalWidth > 2) { i.dataset.ok = 'yes'; return }
  const n = +i.dataset.try || 0; if (i.naturalWidth === 2 || n > 40) { i.dataset.ok = 'no'; return }
  delete i.dataset.ok
  setTimeout(() => { i.dataset.try = n + 1; const u = new URL(i.src); u.searchParams.set('t', n + 1); i.src = u.pathname + u.search }, 200 + 120 * n)
}, true)
document.addEventListener('error', ev => {   // no answer or no file: some more tries, later again when the kit answers
  const i = ev.target; if (i.nodeName !== 'IMG') return
  const n = +i.dataset.try || 0; if (n > 6 || !i.src.includes('/thumb/')) { i.dataset.ok = 'no'; return }
  delete i.dataset.ok; setTimeout(() => { i.dataset.try = n + 1; const u = new URL(i.src); u.searchParams.set('t', n + 1); i.src = u.pathname + u.search }, 400 + 300 * n)
}, true)
function back() { for (const i of $$('img[data-ok=no]')) { i.dataset.try = 0; const u = new URL(i.src); u.searchParams.set('t', Date.now()); i.src = u.pathname + u.search } }

// ---- a clip moves while the pointer is on it
let play, wait
function still() { clearTimeout(wait); if (play) { play.pause(); play.removeAttribute('src'); play.load(); play.remove(); play = null } }
document.addEventListener('pointerover', ev => {
  if (ev.pointerType !== 'mouse') return
  const t = ev.target.closest('.t-clip'), s = ev.target.closest('.side video'); if (s) s.play().catch(() => {})
  if (!t) return still(); if (play && t.contains(play)) return
  still(); wait = setTimeout(() => { play = Object.assign(document.createElement('video'), { muted: true, loop: true, src: '/file/' + t.dataset.f.split('/').map(encodeURIComponent).join('/') }); $('.pic', t).append(play); play.play().catch(() => {}) }, 180)
})
document.addEventListener('pointerout', ev => { const s = ev.target.closest && ev.target.closest('.side video'); if (s) s.pause() })

// ---- the last results move by themselves
const quiet = matchMedia('(prefers-reduced-motion: reduce)')
function motion(root) { if (!quiet.matches) for (const v of $$('video.auto', root)) { v.muted = true; if (v.paused) v.play().catch(() => {}) } }

// ---- hover: a short text, or the panel of figures that stays while the pointer is in it
const tip = $('#tip'), pan = $('#pop'), kept = {}
let owner, soon, later
const box = n => { const v = $('#view'), h = v.open ? v : document.body; if (n.parentElement !== h) h.append(n) }
function place(n, t, gap) {
  const r = t.getBoundingClientRect(), b = n.getBoundingClientRect(), W = document.documentElement.clientWidth
  let y = r.bottom + gap; if (y + b.height > innerHeight - 6) y = r.top - b.height - gap >= 6 ? r.top - b.height - gap : Math.max(6, innerHeight - b.height - 6)
  let x = r.left + r.width / 2 - b.width / 2; if (y < r.bottom && y + b.height > r.top) x = r.right + gap + b.width < W ? r.right + gap : r.left - gap - b.width   // no room above or below: beside it
  n.style.left = Math.max(8, Math.min(W - b.width - 8, x)) + 'px'; n.style.top = y + 'px'
}
function hint(t) {
  if (!t || !t.dataset.tip) { tip.hidden = true; return }
  box(tip); tip.textContent = t.dataset.tip; tip.hidden = false; place(tip, t, 8)
}
function close_() { clearTimeout(soon); clearTimeout(later); pan.hidden = true; delete pan.dataset.pin; if (owner) owner.removeAttribute('aria-describedby'); owner = null }
async function panel(t, pin) {
  clearTimeout(later); if (owner === t && !pan.hidden) { if (pin) pan.dataset.pin = 1; return }
  owner = t; const u = '/part/pop?' + t.dataset.pop, slow = setTimeout(() => { if (owner === t) hint(t) }, 300)
  let h = kept[u]; if (!h || Date.now() - h.at > 15000) { try { const r = await fetch(u, { cache: 'no-store' }); h = kept[u] = { at: Date.now(), text: r.ok ? await r.text() : '' } } catch { h = { text: '' } } }
  clearTimeout(slow); if (owner !== t || !t.isConnected) return
  if (!h.text) { owner = null; return hint(t) }
  tip.hidden = true; box(pan); pan.innerHTML = h.text; pan.hidden = false; pan.scrollTop = 0; pan.style.left = pan.style.top = '0'
  if (pin) pan.dataset.pin = 1; else delete pan.dataset.pin
  t.setAttribute('aria-describedby', 'pop'); clocks(); place(pan, t, 6)
}
document.addEventListener('pointerover', ev => {
  if (ev.pointerType !== 'mouse') return
  if (pan.contains(ev.target)) { clearTimeout(later); clearTimeout(soon); return hint(ev.target.closest('#pop [data-tip]')) }
  const p = ev.target.closest('[data-pop]'), t = ev.target.closest('[data-tip],[data-pop]')
  if (pan.dataset.pin) return hint(p ? null : t)
  if (p !== owner) { clearTimeout(soon); if (!pan.hidden || owner) { clearTimeout(later); later = setTimeout(close_, 260) } }
  if (p) { if (p === owner) clearTimeout(later); else soon = setTimeout(() => panel(p), p.matches('.tile,.tm') ? 550 : p.matches('.tt') ? 300 : pan.hidden ? 160 : 90); tip.hidden = true } else hint(t)
})
document.documentElement.addEventListener('pointerleave', () => { if (!pan.dataset.pin) later = setTimeout(close_, 260); hint() })
document.addEventListener('focusin', ev => { if (pan.contains(ev.target) || !ev.target.matches(':focus-visible')) return; const p = ev.target.closest('[data-pop]'); if (p && p === ev.target) panel(p); else { close_(); hint(ev.target.closest('[data-tip]')) } })
document.addEventListener('focusout', ev => { if (!pan.contains(ev.relatedTarget) && !pan.dataset.pin && !pan.matches(':hover')) close_(); hint() })
document.addEventListener('click', ev => {   // a tap or a click holds the panel until the next one elsewhere
  const p = ev.target.closest('[data-pop]')
  if (p && !p.matches('button')) { if (!p.closest('summary') || touch) { ev.preventDefault(); ev.stopPropagation(); panel(p, true) } } else if (!pan.contains(ev.target)) close_()
  const q = ev.target.closest('.q'); if (q) { ev.stopPropagation(); hint(q) }
}, true)
let touch = false
document.addEventListener('pointerdown', ev => { touch = ev.pointerType !== 'mouse'; if (touch && !ev.target.closest('.q')) hint() }, true)
document.addEventListener('scroll', ev => { if (pan.contains(ev.target)) return; hint(); if (ev.target === document && !pan.dataset.pin) close_() }, { passive: true, capture: true })
document.addEventListener('keydown', ev => {
  if (ev.key === 'Escape' && !pan.hidden) { ev.preventDefault(); return close_() }
  const t = ev.target; if (!t.dataset.pop || t.matches('button')) return
  if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); return panel(t, true) }
  const d = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[ev.key]; if (!d) return
  ev.preventDefault(); const g = t.closest(GROUP), me = t.getBoundingClientRect(), mid = r => [r.left + r.width / 2, r.top + r.height / 2], [x, y] = mid(me); let best, far = 1e9
  for (const c of $$('[data-pop]:not(button)', g)) { const [a, b] = mid(c.getBoundingClientRect()), along = (a - x) * d[0] + (b - y) * d[1], off = Math.abs(d[0] ? b - y : a - x); if (along > 2 && along + off * 4 < far) { far = along + off * 4; best = c } }
  if (best) { t.tabIndex = -1; best.tabIndex = 0; best.focus() }
})
// one stop of the Tab key for each drawing, arrow keys inside it
const GROUP = '.fig,.mms'
function rove(root) { for (const g of new Set($$('[data-pop]:not(button)', root).map(c => c.closest(GROUP)))) { if (!g) continue; const cs = $$('[data-pop]:not(button)', g); let one = cs.find(c => c.tabIndex === 0); for (const c of cs) if (c !== one && c.tabIndex !== -1 || !c.hasAttribute('tabindex')) c.tabIndex = -1; (one || cs[0]).tabIndex = 0 } }

// ---- lines: the figure under the pointer
document.addEventListener('pointermove', ev => {
  const l = ev.target.closest && ev.target.closest('.lp2'); for (const x of $$('.lx:not([hidden])')) if (!l || !l.contains(x)) x.hidden = true
  if (!l) return
  const c = l.closest('.lc'), xs = JSON.parse(c.dataset.line), r = l.getBoundingClientRect(), i = Math.max(0, Math.min(xs.length - 1, Math.round((ev.clientX - r.left) / r.width * (xs.length - 1)))), m = $('.lx', l)
  m.hidden = false; m.style.left = 100 * i / (xs.length - 1) + '%'
  box(tip); tip.textContent = new Date((+c.dataset.t0 + i * 600) * 1000).toTimeString().slice(0, 5) + '  ' + (xs[i] === null ? 'not written down' : xs[i] + ' ' + c.dataset.unit); tip.hidden = false; place(tip, m, 10)
})
document.addEventListener('pointerout', ev => { if (ev.target.closest && ev.target.closest('.lp2')) hint() })

restore(document)
addEventListener('hashchange', route)
document.addEventListener('visibilitychange', tick)
setInterval(tick, 1000)
if (where()[0] === 'work' && where()[1]) route(); else tab(NAMES.includes(where()[0]) ? where()[0] : store('tab') || 'now')
