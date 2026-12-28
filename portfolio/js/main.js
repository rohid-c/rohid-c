'use strict';
const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
const fine = matchMedia('(hover: hover) and (pointer: fine)').matches;
const sleep = ms => new Promise(r => setTimeout(r, reduced ? 0 : ms));
const SVG = 'http://www.w3.org/2000/svg';
function el(tag, attrs = {}, parent, text) {
  const n = tag.startsWith('svg:') ? document.createElementNS(SVG, tag.slice(4)) : document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
  if (text !== undefined) n.textContent = text;
  if (parent) parent.append(n);
  return n;
}

/* ---------- boot sequence (once per session) ---------- */
(async function boot() {
  $$('.split').forEach(line => {
    const chars = [...line.textContent];
    line.textContent = '';
    chars.forEach((c, i) => el('span', { style: `transition-delay:${i * 45}ms` }, line, c));
  });
  const screen = $('#boot');
  const done = () => { screen.classList.add('done'); document.body.classList.add('ready'); };
  let seen = false;
  try { seen = sessionStorage.getItem('booted'); sessionStorage.setItem('booted', '1'); } catch {}
  if (seen || reduced) return done();
  let skipped = false;
  const skip = () => { skipped = true; done(); };
  $('#bootskip').onclick = skip;
  addEventListener('keydown', skip, { once: true });
  const lines = ['[ ok ] mounting identity', '[ ok ] network interfaces up', '[ ok ] containers: warm', '[ ok ] pipeline: armed', '[ ok ] welcome, visitor'];
  for (let i = 0; i < lines.length && !skipped; i++) {
    $('#bootlog').textContent += lines[i] + '\n';
    $('.boot-bar i').style.width = `${(i + 1) * 20}%`;
    await sleep(240);
  }
  for (const c of 'ROHID STANIKZAI') {
    if (skipped) return;
    $('.boot-name').textContent += c;
    await sleep(45);
  }
  await sleep(350);
  done();
})();

/* ---------- rotating titles ---------- */
(async function type() {
  if (reduced) return;
  const out = $('#typed');
  const titles = ['DevOps Engineer', 'Cloud Infrastructure Enthusiast', 'Automation Engineer', 'Linux & Networking', 'Software Developer'];
  for (let i = 0; ; i = (i + 1) % titles.length) {
    const t = titles[i];
    for (let n = 0; n <= t.length; n++) { out.textContent = t.slice(0, n); await sleep(55); }
    await sleep(1700);
    for (let n = t.length; n >= 0; n--) { out.textContent = t.slice(0, n); await sleep(22); }
  }
})();

/* ---------- canvases: background dust + node globe ---------- */
function fit(canvas) {
  const d = Math.min(devicePixelRatio || 1, 2);
  const { width, height } = canvas.getBoundingClientRect();
  canvas.width = width * d; canvas.height = height * d;
  const ctx = canvas.getContext('2d');
  ctx.setTransform(d, 0, 0, d, 0, 0);
  return { ctx, w: width, h: height };
}
const pointer = { x: -999, y: -999 };
addEventListener('pointermove', e => { pointer.x = e.clientX; pointer.y = e.clientY; }, { passive: true });

(function visuals() {
  const bg = $('#space'), gl = $('#globe');
  let B, G, dust, visible = true;
  const N = 110, nodes = [], edges = [];
  for (let i = 0; i < N; i++) {                       // even points on a sphere
    const y = 1 - (i / (N - 1)) * 2, r = Math.sqrt(1 - y * y), a = i * 2.399963;
    nodes.push([Math.cos(a) * r, y, Math.sin(a) * r]);
  }
  nodes.forEach((a, i) => nodes.forEach((b, j) => {
    if (j > i && Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]) < .42) edges.push([i, j]);
  }));
  const packets = Array.from({ length: 14 }, (_, i) => ({ e: (i * 23) % edges.length, t: Math.random() }));
  let rotY = 0, rotX = -.35, drag = null;
  gl.addEventListener('pointerdown', e => { drag = [e.clientX, e.clientY]; gl.setPointerCapture(e.pointerId); });
  gl.addEventListener('pointerup', () => drag = null);
  gl.addEventListener('pointercancel', () => drag = null);
  gl.addEventListener('pointermove', e => {
    if (!drag) return;
    rotY += (e.clientX - drag[0]) * .008;
    rotX = Math.max(-1.2, Math.min(1.2, rotX + (e.clientY - drag[1]) * .006));
    drag = [e.clientX, e.clientY];
    if (reduced) drawGlobe();
  });

  function size() {
    B = fit(bg); G = fit(gl);
    dust = Array.from({ length: Math.min(90, B.w / 14) }, () => ({ x: Math.random() * B.w, y: Math.random() * B.h, v: .08 + Math.random() * .25, r: Math.random() * 1.4 + .3 }));
    if (reduced) { drawDust(); drawGlobe(); }
  }
  function drawDust() {
    const { ctx, w, h } = B;
    ctx.clearRect(0, 0, w, h);
    for (const p of dust) {
      p.y -= p.v; if (p.y < 0) p.y = h;
      const dx = p.x - pointer.x, dy = p.y - pointer.y, d = Math.hypot(dx, dy);
      if (d < 130) {
        p.x += dx / d * .7;
        ctx.strokeStyle = `rgba(0,229,255,${(1 - d / 130) * .35})`;
        ctx.beginPath(); ctx.moveTo(p.x, p.y); ctx.lineTo(pointer.x, pointer.y); ctx.stroke();
      }
      ctx.fillStyle = 'rgba(160,175,210,.45)';
      ctx.fillRect(p.x, p.y, p.r, p.r);
    }
  }
  function drawGlobe() {
    const { ctx, w, h } = G;
    ctx.clearRect(0, 0, w, h);
    const R = Math.min(w, h) * .4;
    const cy = Math.cos(rotY), sy = Math.sin(rotY), cx = Math.cos(rotX), sx = Math.sin(rotX);
    const pts = nodes.map(([x, y, z]) => {
      const X = x * cy + z * sy, Z0 = z * cy - x * sy, Y = y * cx - Z0 * sx, Z = y * sx + Z0 * cx;
      const s = 2.6 / (2.6 - Z);
      return [w / 2 + X * R * s, h / 2 + Y * R * s, (Z + 1) / 2];
    });
    ctx.lineWidth = 1;
    for (const [i, j] of edges) {
      const a = pts[i], b = pts[j], z = (a[2] + b[2]) / 2;
      ctx.strokeStyle = `rgba(139,92,246,${.06 + z * z * .5})`;
      ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.stroke();
    }
    pts.forEach(([x, y, z]) => {
      ctx.fillStyle = `rgba(232,235,242,${.15 + z * .75})`;
      ctx.beginPath(); ctx.arc(x, y, .8 + z * 2, 0, 7); ctx.fill();
    });
    ctx.fillStyle = '#00E5FF';
    for (const p of packets) {
      p.t += .012; if (p.t > 1) { p.t = 0; p.e = Math.random() * edges.length | 0; }
      const [i, j] = edges[p.e], a = pts[i], b = pts[j];
      ctx.globalAlpha = .3 + a[2] * .7;
      ctx.beginPath(); ctx.arc(a[0] + (b[0] - a[0]) * p.t, a[1] + (b[1] - a[1]) * p.t, 2.6, 0, 7); ctx.fill();
    }
    ctx.globalAlpha = 1;
    ctx.strokeStyle = 'rgba(0,229,255,.22)';
    ctx.beginPath(); ctx.ellipse(w / 2, h / 2, R * 1.35, R * .34, -.25, 0, 7); ctx.stroke();
  }
  new IntersectionObserver(([e]) => visible = e.isIntersecting).observe(gl);
  addEventListener('resize', size);
  size();
  if (!reduced) (function loop() {
    drawDust();
    if (visible) { if (!drag) rotY += .0025; drawGlobe(); }
    requestAnimationFrame(loop);
  })();
})();

/* ---------- command center ---------- */
(function command() {
  const svg = $('#topo');
  const N = {
    code:    [110, 120, 'CODE', 'editor', 'Write small changes and test them before sharing.', '$ python3 -m unittest'],
    git:     [370, 120, 'GIT', 'history', 'Every change is tracked, reviewable and reversible.', '$ git commit -m "fix: health check"'],
    ci:      [630, 120, 'CI/CD', 'pipeline', 'A workflow tests and packages each push automatically.', 'on: push  →  build · test · deploy'],
    docker:  [890, 120, 'DOCKER', 'container', 'The app and its dependencies travel together as one image.', '$ docker build -t app:1.0 .'],
    cloud:   [890, 390, 'CLOUD', 'runtime', 'Servers you describe and provision, where containers run.', '$ docker compose up -d'],
    network: [630, 390, 'NETWORK', 'routing', 'DNS, ports and firewalls decide who can reach the service.', '$ ss -tulpn'],
    linux:   [370, 390, 'LINUX', 'host', 'The operating system underneath: processes, permissions, logs.', '$ journalctl -u app -f'],
    monitor: [110, 390, 'MONITOR', 'feedback', 'Watch health, notice failure early, feed the fix back to code.', '$ curl -f localhost:8080/health'],
  };
  const order = Object.keys(N);
  const narrow = matchMedia('(max-width: 900px)').matches;
  if (narrow) {                                      // two columns, so nothing scrolls sideways
    order.forEach((k, i) => { N[k][0] = i < 4 ? 105 : 315; N[k][1] = 80 + (i < 4 ? i : 7 - i) * 170; });
    svg.setAttribute('viewBox', '0 0 420 670');
  }
  const defs = el('svg:defs', {}, svg);
  const grad = el('svg:linearGradient', { id: 'grad', gradientUnits: 'userSpaceOnUse', x1: 0, y1: 0, x2: 1000, y2: 0 }, defs);
  el('svg:stop', { offset: 0, 'stop-color': '#00E5FF' }, grad);
  el('svg:stop', { offset: 1, 'stop-color': '#8B5CF6' }, grad);
  const paths = order.map((k, i) => {
    const [x1, y1] = N[k], [x2, y2] = N[order[(i + 1) % order.length]];
    const d = `M${x1} ${y1}L${x2} ${y2}`;
    el('svg:path', { d, class: 'link' }, svg);
    return el('svg:path', { d, class: 'flow' }, svg);
  });
  const groups = {};
  const select = k => {
    Object.values(groups).forEach(g => g.classList.remove('sel'));
    groups[k].classList.add('sel');
    $('#nodeTitle').textContent = N[k][2];
    $('#nodeText').textContent = N[k][4];
    $('#nodeCmd').textContent = N[k][5];
  };
  for (const k of order) {
    const [x, y, title, sub] = N[k];
    const g = groups[k] = el('svg:g', { class: 'node', tabindex: 0, role: 'button', 'aria-label': title }, svg);
    el('svg:path', { class: 'shape', d: `M${x - 56} ${y - 64}H${x + 56}L${x + 90} ${y}L${x + 56} ${y + 64}H${x - 56}L${x - 90} ${y}Z` }, g);
    el('svg:text', { x, y: y + 2 }, g, title);
    el('svg:text', { x, y: y + 24, class: 'sub' }, g, sub);
    g.addEventListener('click', () => select(k));
    g.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); select(k); } });
  }
  const log = m => { const p = $('#log'); p.textContent += m + '\n'; p.scrollTop = p.scrollHeight; };
  const status = (t, c = '') => { const s = $('#status'); s.textContent = t; s.className = c; };
  let busy = false;
  const lock = v => { busy = v; $('#deploy').disabled = $('#chaos').disabled = v; };
  async function travel(path) {
    if (reduced) return;
    const dot = el('svg:circle', { r: 7, class: 'packet' }, svg), len = path.getTotalLength();
    await new Promise(res => {
      const t0 = performance.now();
      (function step(now) {
        const t = Math.max(0, Math.min(1, (now - t0) / 420)), p = path.getPointAtLength(len * t);
        dot.setAttribute('cx', p.x); dot.setAttribute('cy', p.y);
        t < 1 ? requestAnimationFrame(step) : res();
      })(t0);
    });
    dot.remove();
  }
  $('#deploy').onclick = async () => {
    if (busy) return;
    lock(true); status('deploying', 'run'); $('#log').textContent = '';
    Object.values(groups).forEach(g => g.classList.remove('done', 'fail', 'active'));
    for (let i = 0; i < order.length; i++) {
      const g = groups[order[i]];
      g.classList.add('active'); select(order[i]); log(`[sim] ${N[order[i]][5]}`);
      await sleep(380);
      g.classList.replace('active', 'done');
      if (i < order.length - 1) await travel(paths[i]);
    }
    log('[sim] release healthy ✔'); status('healthy', 'ok'); lock(false);
  };
  $('#chaos').onclick = async () => {
    if (busy) return;
    lock(true);
    const k = ['docker', 'network', 'linux', 'cloud'][Math.random() * 4 | 0];
    Object.values(groups).forEach(g => g.classList.remove('done', 'fail'));
    groups[k].classList.add('fail'); select(k);
    status(`incident: ${N[k][2]}`, 'bad'); log(`[sim] ALERT ${N[k][2]} stopped responding`);
    await sleep(1400); groups.monitor.classList.add('active'); log('[sim] monitor: detected by health check');
    await sleep(1400); log('[sim] action: restart, then verify');
    await sleep(1200);
    groups[k].classList.replace('fail', 'done'); groups.monitor.classList.remove('active');
    log(`[sim] ${N[k][2]} recovered ✔`); status('recovered', 'ok'); lock(false);
  };
})();

/* ---------- skill ecosystem ---------- */
(function ecosystem() {
  // [name, short label, group, learning, note]
  const S = [
    ['Python', 'Python', 'Programming', 0, 'Scripting and application code.'],
    ['Java', 'Java', 'Programming', 0, 'University work and JavaFX experiments.'],
    ['JavaScript', 'JS', 'Programming', 0, 'Browser apps, games and tools.'],
    ['C++', 'C++', 'Programming', 0, 'Coursework and console applications.'],
    ['PHP', 'PHP', 'Programming', 0, 'Server-side web applications.'],
    ['MySQL', 'MySQL', 'Databases', 0, 'Relational data for web applications.'],
    ['SQL Server', 'MSSQL', 'Databases', 0, 'Schema and query work.'],
    ['Git & GitHub', 'Git', 'DevOps', 0, 'Version control for my projects.'],
    ['Windows', 'Win', 'Operating Systems', 0, 'Development environment.'],
    ['Linux / Ubuntu', 'Linux', 'Operating Systems', 1, 'Shell, permissions, services and logs.'],
    ['Docker', 'Docker', 'DevOps', 1, 'Images, containers and reproducible environments.'],
    ['CI/CD · GitHub Actions', 'CI/CD', 'DevOps', 1, 'Automating build, test and publish. This site deploys through it.'],
    ['Networking', 'Net', 'Networking', 1, 'DNS, TCP/IP, ports and troubleshooting.'],
    ['Cloud infrastructure', 'Cloud', 'Cloud', 1, 'How services are provisioned and run.'],
    ['Automation & monitoring', 'Ops', 'DevOps', 1, 'Removing repeat work and noticing failures early.'],
  ];
  const svg = $('#orbit');
  const defs = el('svg:defs', {}, svg), g = el('svg:radialGradient', { id: 'core' }, defs);
  el('svg:stop', { offset: 0, 'stop-color': '#00E5FF', 'stop-opacity': .5 }, g);
  el('svg:stop', { offset: 1, 'stop-color': '#8B5CF6', 'stop-opacity': 0 }, g);
  el('svg:circle', { r: 150, class: 'core' }, svg);
  el('svg:circle', { r: 190, class: 'ring' }, svg);
  el('svg:circle', { r: 330, class: 'ring learn' }, svg);
  el('svg:text', { y: -10, style: 'font-size:34px' }, svg, 'ROHID');
  el('svg:text', { y: 24, style: 'fill:#8B93A7' }, svg, 'core');
  const spoke = el('svg:line', { class: 'spoke', x1: 0, y1: 0 }, svg);
  const items = [0, 1].flatMap(learn => S.filter(s => s[3] === learn).map((s, i, all) => {
    const a = (i / all.length) * Math.PI * 2 - Math.PI / 2 + learn * .35;
    const g = el('svg:g', { class: `skill${learn ? ' learn' : ''}`, tabindex: 0, role: 'button', 'aria-label': `${s[0]}, ${learn ? 'learning' : 'in use'}` }, svg);
    el('svg:circle', { r: learn ? 46 : 36 }, g);
    el('svg:text', {}, g, s[1]);
    const it = { s, a, learn, g, x: 0, y: 0 };
    const show = () => {
      items.forEach(o => o.g.classList.remove('sel'));
      g.classList.add('sel');
      $('#skillName').textContent = s[0];
      $('#skillText').textContent = `${learn ? 'Learning' : 'In use'} · ${s[2]}. ${s[4]}`;
      spoke.setAttribute('x2', it.x); spoke.setAttribute('y2', it.y); spoke.style.opacity = 1;
      held = it;
    };
    g.addEventListener('pointerenter', show); g.addEventListener('click', show); g.addEventListener('focus', show);
    g.addEventListener('pointerleave', () => held = null);
    g.addEventListener('blur', () => held = null);
    return it;
  }));
  let held = null, spin = 0, visible = false;
  function place() {
    for (const it of items) {
      const r = it.learn ? 330 : 190, a = it.a + spin * (it.learn ? -.6 : 1);
      it.x = Math.cos(a) * r; it.y = Math.sin(a) * r;
      it.g.setAttribute('transform', `translate(${it.x} ${it.y})`);
    }
  }
  place();
  new IntersectionObserver(([e]) => visible = e.isIntersecting).observe(svg);
  if (!reduced) (function loop() {
    if (visible && !held) { spin += .0016; spoke.style.opacity = 0; place(); }
    requestAnimationFrame(loop);
  })();
  const filters = $('.filters');
  ['All', ...new Set(S.map(s => s[2]))].forEach((name, i) => {
    const b = el('button', { type: 'button', 'aria-pressed': i === 0 }, filters, name);
    b.onclick = () => {
      $$('button', filters).forEach(x => x.setAttribute('aria-pressed', x === b));
      items.forEach(it => it.g.classList.toggle('off', i > 0 && it.s[2] !== name));
    };
  });
})();

/* ---------- project laboratory ---------- */
(function lab() {
  const gh = 'https://github.com/rohid-c/';
  const P = [
    ['profile', 'This identity system', 'public', 'The profile and site you are looking at: hand-written SVG, canvas, and a workflow that refreshes real GitHub data.', 'HTML · CSS · JavaScript · SVG · Python · GitHub Actions', gh + 'rohid-c', 'A scheduled job builds the statistics with the repository token, so no secret ever reaches the browser.'],
    ['java', 'java_projects', 'public', 'A home for Java coursework and experiments. It is at an early stage: projects are still being added.', 'Java · JavaFX · MySQL', gh + 'java_projects', 'Goals: better Java, GUI work with JavaFX, and database-backed applications.'],
    ['clinic', 'Radiology center system', 'progress', 'Management software for a radiology center, with Dari right-to-left support in mind.', 'Web application', null, 'In progress. Source is not public.'],
    ['query', 'QueryDeck', 'private', 'An SQL workbench that runs in the browser.', 'JavaScript · WebAssembly', null, 'Source is not public yet.'],
    ['peer', 'Peivand', 'private', 'Peer-to-peer messenger: browsers talk to each other directly.', 'JavaScript · WebRTC', null, 'Source is not public yet.'],
    ['weather', 'Rasadkhaneh', 'private', 'Weather dashboard paired with a Telegram bot.', 'Web · Telegram Bot', null, 'Source is not public yet.'],
    ['type', 'TypeMaster Pro', 'private', 'Typing practice with Dari and Pashto support.', 'JavaScript', null, 'Source is not public yet.'],
    ['piano', 'Grand Piano', 'private', 'A synthesizer played in the browser.', 'JavaScript · Web Audio API', null, 'Source is not public yet.'],
    ['nebula', 'Nebula Striker', 'private', 'A space shooter game.', 'JavaScript', null, 'Source is not public yet.'],
  ];
  const label = { public: '● public repository', progress: '◐ in progress', private: '○ source not published' };
  const root = $('#projects');
  for (const [art, name, state, desc, stack, url, more] of P) {
    const row = el('article', { class: 'project reveal' }, root);
    const pic = el('div', { class: 'art' }, row);
    el('img', { src: `assets/art/${art}.svg`, alt: '', loading: 'lazy', width: 800, height: 500 }, pic);
    const body = el('div', {}, row);
    el('span', { class: `badge${state === 'public' ? ' live' : ''}` }, body, label[state]);
    el('h3', {}, body, name);
    el('p', {}, body, desc);
    el('div', { class: 'stack' }, body, stack);
    const d = el('details', {}, body);
    el('summary', {}, d, 'Details');
    el('p', {}, d, more);
    if (url) el('a', { class: 'btn magnetic', href: url }, body, 'Open repository ↗');
    if (fine && !reduced) {
      pic.addEventListener('pointermove', e => {
        const r = pic.getBoundingClientRect(), x = (e.clientX - r.left) / r.width - .5, y = (e.clientY - r.top) / r.height - .5;
        pic.firstChild.style.transform = `scale(1.07) rotateY(${x * 8}deg) rotateX(${-y * 8}deg)`;
      });
      pic.addEventListener('pointerleave', () => pic.firstChild.style.transform = '');
    }
  }
})();

/* ---------- telemetry from generated JSON ---------- */
(async function telemetry() {
  let d;
  try {
    const res = await fetch('assets/data.json', { cache: 'no-cache' });
    if (!res.ok) throw new Error(res.status);
    d = await res.json();
  } catch {
    $('#updated').textContent = 'Data could not be loaded.';
    return;
  }
  if (!d.updated) { $('#updated').textContent = 'The first workflow run has not produced data yet.'; return; }
  $('#updated').textContent = `Last updated ${d.updated}.`;
  $('#mContrib').textContent = d.contributions;
  $('#mRepos').textContent = d.repos.length;
  $('#mStreak').textContent = d.streak;
  $('#mBest').textContent = d.best;
  const peak = Math.max(1, ...d.days);
  const heat = $('#heat');
  for (let i = 0; i < d.offset; i++) el('i', { style: 'visibility:hidden' }, heat);
  d.days.forEach(c => el('i', c ? { style: `background:rgba(0,229,255,${(.3 + .7 * c / peak).toFixed(2)})` } : {}, heat));
  const total = d.languages.reduce((a, l) => a + l[1], 0);
  $('#langs').textContent = '';
  if (!total) el('li', {}, $('#langs'), 'No code detected yet');
  d.languages.slice(0, 6).forEach(([name, size]) => {
    const li = el('li', {}, $('#langs'));
    el('span', {}, li, name); el('span', {}, li, `${(size / total * 100).toFixed(0)}%`);
    el('i', { style: `width:${size / total * 100}%` }, li);
  });
  $('#recent').textContent = '';
  d.repos.slice(0, 5).forEach(r => {
    const li = el('li', {}, $('#recent'));
    el('a', { href: `https://github.com/rohid-c/${encodeURIComponent(r.name)}` }, li, r.name);
    el('span', {}, li, r.pushed);
  });
})();

/* ---------- motion: reveals, nav, progress, parallax, cursor ---------- */
(function motion() {
  const io = new IntersectionObserver(es => es.forEach(e => {
    if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
  }), { threshold: 0, rootMargin: '0px 0px -8% 0px' });
  $$('.reveal').forEach(n => io.observe(n));

  const links = $$('#links a');
  const spy = new IntersectionObserver(es => es.forEach(e => {
    if (e.isIntersecting) links.forEach(a => a.classList.toggle('active', a.hash === `#${e.target.id}`));
  }), { rootMargin: '-45% 0px -50% 0px' });
  $$('main section').forEach(s => spy.observe(s));

  const menu = $('#menu'), nav = $('#links');
  const toggle = open => { nav.classList.toggle('open', open); menu.setAttribute('aria-expanded', open); };
  menu.onclick = () => toggle(!nav.classList.contains('open'));
  links.forEach(a => a.addEventListener('click', () => toggle(false)));
  addEventListener('keydown', e => { if (e.key === 'Escape') toggle(false); });

  const bar = $('#progress'), depth = $$('[data-depth]');
  addEventListener('scroll', () => {
    bar.style.transform = `scaleX(${scrollY / Math.max(1, document.body.scrollHeight - innerHeight)})`;
    if (!reduced && innerWidth > 900) depth.forEach(n => n.style.transform = `translateY(${scrollY * n.dataset.depth}px)`);
  }, { passive: true });

  if (!fine || reduced) return;
  const cur = $('#cursor');
  addEventListener('pointermove', e => {
    cur.style.opacity = 1;
    cur.style.transform = `translate(${e.clientX}px,${e.clientY}px)`;
    cur.classList.toggle('hot', !!e.target.closest('a,button,summary,.node,.skill'));
  });
  $$('.magnetic').forEach(n => {
    n.addEventListener('pointermove', e => {
      const r = n.getBoundingClientRect();
      n.style.transform = `translate(${(e.clientX - r.left - r.width / 2) * .18}px,${(e.clientY - r.top - r.height / 2) * .3}px)`;
    });
    n.addEventListener('pointerleave', () => n.style.transform = '');
  });
})();
