// The stage: the running job as it forms, and the last hour to play back like a TV recorder. Needs dash.js. Pictures come from /frame/<n>, facts from /live.
'use strict'
if (typeof again_ === 'function') again_.live = 1
;(() => {
  const st = $('#stage'); if (!st) return
  const HOUR = 3600, RATES = [.5, 1, 2, 4, 8, 16, 32], calmly = matchMedia('(prefers-reduced-motion: reduce)'), sec = () => Date.now() / 1000
  const scr = $('.scr', st), box_ = $('.pics', st), film = $('.film', st), tb = $('.tbar', st), peek = $('.peek', st), file = f => '/thumb/' + f.split('/').map(encodeURIComponent).join('/')
  let T = { run: null, jobs: [], frames: [] }, got = '', tag = '', live = true, play = true, at = 0, rate = 1, skip = store('skip') ?? true, dwell = 0, shown = '', filmed = '', asked = 0, marks = [], drawn = 0, rest = 0
  const by = {}

  // ---- what was on the screen at a moment
  const jobAt = t => T.jobs.findLast(j => j.start <= t)
  const framesOf = j => by[j.id] || []
  const frameAt = (j, t) => framesOf(j).findLast(f => f[1] <= t)
  function see(t) {   // {job, frame, src, say, state}
    const j = jobAt(t); if (!j) return null
    const f = frameAt(j, t), over = j.end !== null && t >= j.end
    if (over && j.out) return { j, f, src: file(j.out) + '?w=960', say: 'finished', how: 'done' }
    if (over && !j.ok) return { j, f, src: f ? '/frame/' + f[0] : '', say: 'failed', how: 'bad' }
    if (f) return { j, f, src: '/frame/' + f[0], say: j.kind === 'clip' ? 'first frame' : '', how: over ? 'done' : 'form' }
    const b = j.src || over ? null : T.jobs.findLast(k => k.start < j.start && k.out), l = j.src || over || b ? null : T.frames.findLast(f => f[1] < j.start)   // nothing of its own yet: what was there before
    return { j, src: j.src ? file(j.src) + '?w=960' : b ? file(b.out) + '?w=960' : l ? '/frame/' + l[0] : '', what: over ? '' : j.src ? 'starts from this' : b ? 'made before: ' + b.shot : l ? 'seen before' : '', say: over ? 'finished' : j.kind === 'clip' || j.kind === 'picture' ? 'loading the model' : 'working', how: over ? 'done' : 'load' }
  }

  // ---- the picture: the new one fades in over the old one
  const pics = new Map()
  function img(src) {
    let i = pics.get(src); if (i) { pics.delete(src); pics.set(src, i); return i }
    i = new Image(); i.alt = ''; i.onload = () => { i.dataset.ok = 'yes' }; i.src = src; pics.set(src, i); if (pics.size > 260) pics.delete(pics.keys().next().value); return i
  }
  function put(src) {
    const top = box_.lastElementChild
    if (top && top.dataset.src === src) { if (top.dataset.ok === 'yes') for (const x of [...box_.children].slice(0, -1)) if (Date.now() - top.dataset.t > 900) x.remove(); return }
    if (!src) { box_.replaceChildren(); return }
    const i = src.startsWith('/frame/') ? img(src) : Object.assign(new Image(), { alt: '', src })
    if (i.complete && i.naturalWidth > 2) i.dataset.ok = 'yes'; i.dataset.src = src; i.dataset.t = Date.now(); i.classList.remove('in'); box_.append(i); void i.offsetWidth; i.classList.add('in')
    while (box_.children.length > 3) box_.firstElementChild.remove()
  }

  // ---- drawing
  const say = (n, x) => { if (n.textContent !== x) n.textContent = x }
  const hms = t => new Date(t * 1000).toTimeString().slice(0, 8)
  function ring(part, late) { const c = $('.ring circle:last-of-type', st); c.style.strokeDashoffset = 100 - 100 * Math.min(1, Math.max(0, part)); $('.ring', st).classList.toggle('late', !!late) }
  function draw() {
    const t = live ? sec() : at, x = see(t), j = x && x.j, run = T.run, on = live && run && j && j.id === run.id, resting = live && !run
    st.classList.toggle('rest', resting); st.classList.toggle('back', !live); st.dataset.how = resting ? 'rest' : x ? x.how : 'rest'
    say($('.lvm', st), resting ? 'at rest' : live ? 'live' : span(sec() - at) + ' behind')
    say($('.clk', st), hms(t)); $('.golive', st).disabled = live
    const p = $('.pl', st), moving = play || live; p.setAttribute('aria-label', moving ? 'Pause' : 'Play'); p.classList.toggle('is', moving)
    if (resting) {   // the last results, one after the other
      const l = $$('#tab-now .last [data-f]'), n = l.length; if (n && (!rest || Date.now() - rest > 9000 && !calmly.matches)) { st.dataset.i = (+(st.dataset.i ?? -1) + 1) % n; rest = Date.now() }
      const f = n ? l[(+st.dataset.i || 0) % n].dataset.f : ''; put(f ? file(f) + '?w=960' : ''); say($('.ti', st), f ? f.split('/').pop().replace(/\.\w+$/, '') : 'Nothing made yet'); say($('.wh', st), f ? f.split('/')[1] : ''); $('.ttl', st).removeAttribute('data-pop'); $('.dot', st).className = 'dot'
      say($('.cap', st), ''); say($('.npw', st), f ? '' : 'Nothing made yet'); say($('.big2', st), ''); say($('.un', st), ''); steps(null, t)
    } else {
      rest = 0; put(x ? x.src : '')
      if (j) {
        $('.dot', st).className = 'dot k-' + j.kind; say($('.ti', st), (j.project ? j.project + ' ' : '') + j.shot); say($('.wh', st), j.words)
        const h = $('.ttl', st), w = /^x/.test(j.id) ? '' : 'w=job&i=' + j.id; if (w) h.dataset.pop = w; else h.removeAttribute('data-pop')
        const n = on && run.step && (!x.f || run.step[0] >= x.f[3]) ? run.step : x.f ? [x.f[3], x.f[4]] : null
        const now_ = n && x.how !== 'done' && x.how !== 'bad', words = [now_ ? 'step ' + n[0] + ' of ' + n[1] : '', now_ && n[0] >= n[1] ? 'making the file' : now_ && x.how === 'load' ? '' : x.say].filter(Boolean).join(' · ')
        say($('.cap', st), x.what ?? words); say($('.npw', st), words)
        const gone = t - j.start, whole = on ? run.usual : j.end && j.end - j.start, left = whole - gone
        ring(whole ? gone / whole : 0, on && whole && left < 0)
        const v = on ? whole ? Math.abs(left) : gone : Math.min(gone, whole || gone), a = v < 90 ? [Math.round(v), 's'] : v < 5400 ? [Math.round(v / 60), 'min'] : [(v / 3600).toFixed(1), 'h']
        say($('.big2', st), String(a[0])); say($('.un', st), a[1] + (on ? whole ? left < 0 ? ' over' : ' left' : ' so far' : ' in'))
        $('.ring', st).dataset.tip = exact(Math.max(0, gone)) + ' so far' + (on ? whole ? '\nUsual: ' + exact(whole) + ', the middle of ' + run.n + ' done jobs (' + run.like + ')' : '\nNothing like it is in the record' : whole ? ' of ' + exact(whole) : '')
        steps(j, t, n)
      }
    }
    head(t)
  }
  function steps(j, t, n) {   // each step with the time it took: the greener, the longer
    const fs = j ? framesOf(j) : [], done = j && j.end !== null, all = n ? n[1] : fs.length ? fs.at(-1)[4] : 0, id = j ? [j.id, fs.length, done, all, j.out].join() : ''
    if (id !== filmed) {
      filmed = id; const took = fs.map((f, i) => f[1] - (i ? fs[i - 1][1] : j.start)), top = Math.max(...took.slice(1), 1), low = Math.min(...took.slice(1), top), cells = []
      const cell = (when, src, name, long, a, cls) => { const b = document.createElement('button'); b.type = 'button'; b.className = 'fs ' + (cls || ''); b.dataset.at = when; b.setAttribute('aria-label', name + ', ' + long); if (src) b.append(Object.assign(new Image(), { alt: '', src })); const s = document.createElement('span'); s.style.setProperty('--a', a + '%'); if (a > 55) s.className = 'hi'; s.append(Object.assign(document.createElement('b'), { textContent: name }), long ? ' · ' + long : ''); b.append(s); cells.push(b) }
      if (j && j.src) cell(j.start, file(j.src), 'start', '', 0)
      const w = v => v < 10 ? v.toFixed(1) + ' s' : v < 90 ? Math.round(v) + ' s' : (v / 60).toFixed(1) + ' min'
      fs.forEach((f, i) => { cell(f[1], '/frame/' + f[0], String(f[3]), w(took[i]), i ? 20 + 80 * (took[i] - low) / Math.max(top - low, top * .5) : 0); if (!i) cells.at(-1).dataset.tip = 'Loading the model and the first step' })
      if (!done && j) for (let i = fs.length ? fs.at(-1)[3] : 0; i < Math.min(all, 40); i++) { const g = document.createElement('i'); g.className = 'fs gh'; cells.push(g) }
      if (done) { const l = fs.length ? j.end - fs.at(-1)[1] : j.end - j.start; cell(j.end, j.out ? file(j.out) : '', j.ok ? 'done' : 'failed', w(l), 0, j.ok ? 'ok' : 'no'); cells.at(-1).dataset.tip = fs.length ? 'From the last step to the finished file: real pixels, sound, saving' : 'The whole job' }
      film.replaceChildren(...cells)
    }
    let me = null; for (const b of $$('button', film)) if (+b.dataset.at <= t + .05) me = b
    for (const b of $$('button.on', film)) if (b !== me) b.classList.remove('on'); if (me && !me.classList.contains('on')) { me.classList.add('on'); film.scrollLeft = me.offsetLeft - film.clientWidth / 2 }
  }

  // ---- the hour
  const x_ = t => 100 * (1 - (sec() - t) / HOUR)
  function hour() {
    const out = [], add = (c, l, w, tip) => { const i = document.createElement('i'); i.className = c; i.style.left = Math.max(0, l) + '%'; if (w !== null) i.style.width = w + '%'; if (tip) i.title = ''; out.push(i); return i }
    for (const j of T.jobs) { const l = x_(j.start), r = j.end === null ? 100 : x_(j.end); if (r > 0) { const i = add('b k-' + j.kind + (j.ok ? '' : ' no') + (j.end === null ? ' run' : ''), l, Math.max(.25, r - Math.max(0, l) - .08)); if (!j.ok) i.textContent = '✕' } }
    for (const f of T.frames) if (x_(f[1]) > 0) add('t', x_(f[1]), null)
    for (let m = Math.ceil((sec() - HOUR) / 600) * 600; m < sec(); m += 600) if (x_(m) > 2 && x_(m) < 97) add('h', x_(m), null).textContent = hms(m).slice(0, 5)
    $('.tj', tb).replaceChildren(...out); drawn = Date.now()
  }
  function head(t) { const v = Math.max(0, Math.min(100, x_(t))); $('.ph', tb).style.left = v + '%'; const m = Math.round((sec() - t) / 60); if (tb.getAttribute('aria-valuenow') !== String(60 - m)) { tb.setAttribute('aria-valuenow', 60 - m); tb.setAttribute('aria-valuetext', live ? 'live' : m + ' minutes ago') } }

  // ---- playing
  function go(t, still) { if (t >= sec() - .5) return golive(); live = false; at = Math.max(sec() - HOUR, t); dwell = 0; if (still !== undefined) play = !still; draw(); tick_() }
  function golive() { live = true; play = true; draw() }
  function toggle() { if (live) go(sec() - .6, true); else { play = !play; dwell = 0; draw(); tick_() } }
  let last = 0, going = false
  function tick_() { if (!going) { going = true; last = performance.now(); requestAnimationFrame(step) } }
  function step(now) {
    const dt = Math.min(.25, (now - last) / 1000); last = now
    if (live || !play || document.hidden) { going = false; return }
    const was = at; at += dt * rate; dwell += dt
    const next = marks.find(m => m > was + .001), hold = Math.max(.07, 1.2 / rate)
    if (next === undefined) { if (skip || at >= sec()) { if (dwell > hold) { golive(); going = false; return } } }
    else if (at >= next) { dwell = 0; if (skip) at = next } else if (skip && dwell >= hold) { at = next; dwell = 0 }   // a still stretch: on to the next change
    draw(); requestAnimationFrame(step)
  }

  // ---- asking, only while the stage can be seen
  const seen_ = () => !document.hidden && document.body.dataset.tab === 'now' && !$('#view').open
  async function load_() {
    if (!seen_() || asked) return; asked = 1
    try {
      const r = await fetch('/live', { cache: 'no-store', signal: AbortSignal.timeout(20000), headers: tag ? { 'If-None-Match': tag } : {} })
      if (r.status === 200) {
        T = await r.json(); tag = r.headers.get('ETag'); for (const k in by) delete by[k]
        for (const f of T.frames) (by[f[2]] ??= []).push(f)
        marks = [...T.frames.map(f => f[1]), ...T.jobs.flatMap(j => [j.start, j.end])].filter(Boolean).sort((a, b) => a - b); hour()
        const f = T.frames.at(-1); if (f) img('/frame/' + f[0])
      }
      if (r.ok || r.status === 304) { seen = Date.now(); if (fail) { fail = 0; back() } }
    } catch { fail++ } finally { asked = 0 }
  }
  setInterval(() => { if (!seen_()) return; load_(); if (Date.now() - drawn > 8000) hour(); if (live || !play) draw() }, 1000)
  document.addEventListener('visibilitychange', () => { if (seen_()) { load_(); if (!live && play) tick_() } })
  new MutationObserver(() => { if (seen_()) { load_(); if (!live && play) tick_() } }).observe(document.body, { attributes: true, attributeFilter: ['data-tab'] })

  // ---- hands
  const speed = d => { rate = RATES[Math.max(0, Math.min(RATES.length - 1, RATES.indexOf(rate) + d))]; for (const b of $$('[data-rate]', st)) b.setAttribute('aria-pressed', String(+b.dataset.rate === rate)) }
  const jump = d => go((live ? sec() : at) + d)
  const mark = () => $('.sk', st).setAttribute('aria-pressed', String(skip))
  st.addEventListener('click', ev => {
    const b = ev.target.closest('button'); if (!b) { if (ev.target.closest('.scr')) toggle(); return }
    if (b.dataset.at) go(+b.dataset.at + .06, true)
    else if (b.dataset.rate) { rate = +b.dataset.rate; speed(0); if (live) go(jobAt(sec())?.start ?? sec() - HOUR, false); else if (!play) toggle() }
    else if (b.dataset.jump) jump(+b.dataset.jump)
    else if (b.classList.contains('pl')) toggle(); else if (b.classList.contains('golive')) golive()
    else if (b.classList.contains('sk')) { skip = !skip; store('skip', skip); mark() }
  })
  const when = ev => { const r = tb.getBoundingClientRect(); return sec() - HOUR * (1 - Math.max(0, Math.min(1, (ev.clientX - r.left) / r.width))) }
  let drag = false
  tb.addEventListener('pointerdown', ev => { drag = true; tb.setPointerCapture(ev.pointerId); go(when(ev)) })
  tb.addEventListener('pointerup', () => { drag = false })
  tb.addEventListener('pointermove', ev => {
    const t = when(ev); if (drag) go(t); const x = see(t), r = tb.getBoundingClientRect(); peek.hidden = false
    $('img', peek).hidden = !(x && x.src); if (x && x.src && $('img', peek).getAttribute('src') !== x.src.replace('?w=960', '')) $('img', peek).src = x.src.replace('?w=960', '')
    say($('span', peek), hms(t).slice(0, 5) + (x ? '  ' + (x.j.project + ' ' + x.j.shot).trim() : '  nothing ran')); peek.style.left = Math.max(80, Math.min(r.width - 80, ev.clientX - r.left)) + 'px'
  })
  tb.addEventListener('pointerleave', () => { peek.hidden = true })
  document.addEventListener('keydown', ev => {
    const t = ev.target; if (!seen_() || ev.ctrlKey || ev.altKey || ev.metaKey || /^(INPUT|TEXTAREA|SELECT)$/.test(t.nodeName) || t.dataset.pop && t.closest('.fig')) return
    if (ev.key === ' ' && !t.closest('button,summary,a')) { ev.preventDefault(); toggle() }
    else if (ev.key === 'ArrowLeft' || ev.key === 'ArrowRight') { ev.preventDefault(); jump(ev.key === 'ArrowLeft' ? -10 : 10) }
    else if (ev.key === 'l' || ev.key === 'L') golive()
  })
  speed(0); mark(); load_().then(draw)
})()
