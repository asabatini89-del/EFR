/* Scroll player for the pre-rendered car. Same interface as auto3d.js, no 3D model and no library in the page.
   Frames: tools/3d/sequenza.py, then tools/3d/impacchetta.py. */
const lerp = (a, b, t) => a + (b - a) * t, clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), smooth = t => t * t * (3 - 2 * t);
/* o = sideways offset on wide screens, d = camera distance, e = exploded view (see sequenza.py) */
const STOPS = [[0, 7.9, 0], [.23, 3.7, 0], [.24, 3.1, 0], [.24, 3.1, 0], [.235, 11.6, 1], [.22, 3.7, 0]], MARGIN = 1.16;
const TINT = { silver: null, white: ['screen', 'rgb(150,150,146)'], red: ['multiply', 'rgb(190,16,12)'], graphite: ['multiply', 'rgb(66,69,74)'] };

export async function create(el, { base, onReady }) {
  const RM = matchMedia('(prefers-reduced-motion: reduce)').matches, rtl = document.documentElement.dir === 'rtl';
  const q = await (await fetch(base + 'seq.json')).json(), N = q.n, LAST = N * (STOPS.length - 1), masks = new Set(q.masks), id = (c, i, l) => c + String(i).padStart(l, '0');
  const canvas = document.createElement('canvas'), ctx = canvas.getContext('2d'), pad = document.createElement('canvas'), pc = pad.getContext('2d'); el.append(canvas);
  let W = 1, H = 1, R = 1, dir = '';

  /* files stay compressed; only the frames around the current one are decoded */
  const blobs = new Map(), live = new Map(), busy = new Set(), url = k => k[0] === 'm' ? `${base}m/${k.slice(1)}.webp` : `${base}${dir}/${k}.webp`;
  const load = async k => { if (blobs.has(k)) return blobs.get(k); const p = fetch(url(k)).then(r => { if (!r.ok) throw 0; return r.blob(); }); blobs.set(k, p); try { return await p; } catch (e) { blobs.delete(k); throw e; } };
  const decode = async k => { if (live.has(k) || busy.has(k)) return; busy.add(k); try { live.set(k, await createImageBitmap(await load(k))); wake(); } catch {} busy.delete(k); };
  const get = k => { const b = live.get(k); if (b) { live.delete(k); live.set(k, b); } else decode(k); return b; };
  const trim = () => { for (const [k, b] of live) { if (live.size <= 30) break; b.close(); live.delete(k); } };
  const queue = async ks => { const it = ks[Symbol.iterator](); await Promise.all(Array.from({ length: 5 }, async () => { for (const k of it) await load(k).catch(() => {}); })); };

  const size = () => { const r = el.getBoundingClientRect(); W = Math.max(1, r.width); H = Math.max(1, r.height); R = Math.min(devicePixelRatio, 2); canvas.width = W * R; canvas.height = H * R; wake(); };
  let goal = 0, pos = 0, a = 0, v = 0, dragging = false, lx = 0, lt = 0, wear = 0, gw = 0, finish = 'silver', fromTint = null, mix = 1, intro = RM ? 1 : 0, go = false, t0 = 0, vis = true, run = false, last = 0, shown = null;
  const wake = () => { if (!run && vis) { run = true; last = performance.now(); requestAnimationFrame(frame); } };

  const paint = (k, x, y, w, h, al = 1) => {
    const b = get(k); if (!b) return false; ctx.globalAlpha = al; ctx.drawImage(b, x, y, w, h);
    for (const [t, am] of [[TINT[fromTint], 1 - mix], [TINT[finish], mix]]) if (t && am > .01 && masks.has(k)) {
      const m = get('m' + k); if (!m) continue;
      pad.width = m.width; pad.height = m.height; pc.drawImage(m, 0, 0); pc.globalCompositeOperation = 'source-in'; pc.fillStyle = t[1]; pc.fillRect(0, 0, pad.width, pad.height);
      ctx.globalCompositeOperation = t[0]; ctx.globalAlpha = al * am; ctx.drawImage(pad, x, y, w, h); ctx.globalCompositeOperation = 'source-over';
    }
    ctx.globalAlpha = 1; return true;
  };
  const frame = now => {
    const dt = Math.min(.05, (now - last) / 1000), ez = RM ? 1 : 1 - Math.exp(-dt * 7); last = now;
    pos = Math.abs(goal - pos) < .0008 ? goal : lerp(pos, goal, ez); wear = Math.abs(gw - wear) < .01 ? gw : lerp(wear, gw, RM ? 1 : 1 - Math.exp(-dt * 5)); mix = Math.min(1, mix + dt * (RM ? 99 : 3.2));
    if (intro < 1 && go) intro = clamp((now - t0) / 1500);
    if (!dragging) { v *= Math.pow(.04, dt); if (Math.abs(v) < .5) v = 0; a += v * dt; if (pos > .08) { a = ((a + 540) % 360) - 180; a = Math.abs(a) < 1 ? 0 : lerp(a, 0, ez); } }
    const i = Math.min(STOPS.length - 2, Math.floor(pos)), k = smooth(clamp(pos - i)), [o, d, e] = STOPS[i].map((x, j) => lerp(x, STOPS[i + 1][j], k));
    const asp = W / H, near = asp < 1.25, f = near ? clamp(1.42 / asp, 1, 1.9) * (d > 6 ? 1 - .24 * e : .86) : clamp(1.75 / asp, 1, 1.3);
    const h = H * MARGIN / f, w = h * 1.6, x = W / 2 + (near ? 0 : (rtl ? .42 * e - 1 : 1) * W * o) - w / 2, y = H / 2 + (near ? 0 : H * .17 * (1 - smooth(clamp(pos)))) - h / 2;
    const ti = ((Math.round(a / 360 * q.turn) % q.turn) + q.turn) % q.turn, c = Math.round(pos * N);
    let key = intro < 1 ? id('i', Math.min(q.arrive - 1, Math.floor(intro * q.arrive)), 2) : pos < .5 && ti ? id('t', ti, 2) : id('f', c, 3);
    if (!live.has(key)) { get(key); if (key[0] === 'f') for (let j = 1; j < N; j++) { const n = [c - j, c + j].map(z => id('f', z, 3)).find(z => live.has(z)); if (n) { key = n; break; } } if (!live.has(key)) key = shown; }
    if (key && live.has(key)) {
      shown = key; ctx.setTransform(R, 0, 0, R, 0, 0); ctx.clearRect(0, 0, W, H); ctx.imageSmoothingQuality = 'high'; paint(key, x, y, w, h);
      if (wear > 0 && key === id('f', LAST, 3)) paint('u', x, y, w, h, wear);
    }
    if (intro >= 1) { const up = goal >= pos ? 1 : -1; for (let j = -2; j < 7; j++) { const n = c + j * up; if (n >= 0 && n <= LAST) decode(id('f', n, 3)); } }
    trim(); api.onframe && api.onframe(smooth(clamp((pos - .12) / .55)));
    if (vis && (pos !== goal || intro < 1 || dragging || v || wear !== gw || mix < 1 || (pos > .08 && a))) requestAnimationFrame(frame); else run = false;
  };

  /* drag to turn: only sideways, so the page still scrolls with one finger */
  canvas.style.touchAction = 'pan-y'; let warm = false;
  const turnSet = () => { if (!warm) { warm = true; queue(Array.from({ length: q.turn - 1 }, (_, i) => id('t', i + 1, 2))); } };
  canvas.addEventListener('pointerenter', turnSet);
  canvas.addEventListener('pointerdown', e => { if (pos > .5) return; turnSet(); dragging = true; lx = e.clientX; lt = e.timeStamp; v = 0; canvas.setPointerCapture(e.pointerId); el.classList.add('grab'); wake(); });
  canvas.addEventListener('pointermove', e => { if (!dragging) return; const dx = (e.clientX - lx) * -.32, d = Math.max(8, e.timeStamp - lt) / 1000; a += dx; v = lerp(v, dx / d, .4); lx = e.clientX; lt = e.timeStamp; wake(); });
  const end = () => { dragging = false; el.classList.remove('grab'); wake(); }; ['pointerup', 'pointercancel', 'lostpointercapture'].forEach(n => canvas.addEventListener(n, end));

  const api = {
    go: p => { goal = clamp(p, 0, STOPS.length - 1); wake(); }, jump: p => { goal = pos = clamp(p, 0, STOPS.length - 1); if (p > .1) intro = 1; wake(); }, settle: () => { pos = goal; wake(); },
    finish: n => { fromTint = finish; finish = n; mix = 0; wake(); }, used: u => { gw = u ? 1 : 0; wake(); }, turn: d => { turnSet(); v += d; wake(); }, onframe: null,
  };
  size(); dir = String(q.sizes[W < 700 ? q.sizes.length - 1 : 0]); new ResizeObserver(size).observe(el);
  new IntersectionObserver(es => { vis = es[0].isIntersecting; if (vis) wake(); }).observe(el);
  const arr = Array.from({ length: q.arrive }, (_, i) => id('i', i, 2)); await decode(id('f', 0, 3));
  onReady && onReady(api); if (intro < 1) { await Promise.all(arr.map(decode)); } go = true; t0 = performance.now(); wake();
  /* first the stops, then the frames between them, finer and finer */
  const all = []; for (const s of [N, N / 2, N / 4, 1].map(x => Math.max(1, Math.round(x)))) for (let j = 0; j <= LAST; j += s) { const k = id('f', j, 3); if (!all.includes(k)) all.push(k); }
  queue([...all, 'u']); return api;
}
