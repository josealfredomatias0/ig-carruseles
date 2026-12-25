// Motor de sketches: convierte DATA (spec + tiempos de voz) en una composicion HyperFrames
const S = DATA.scenes, END = DATA.end;
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const esc = t => String(t ?? '').replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
const REST = {evil: 'smirk', nice: 'smile', shock: 'O', sad: 'sad', proud: 'smile', angry: 'sad', serio: 'M'};
const ICON = {
  llave: '<circle cx="34" cy="60" r="24" fill="none" stroke="#f0a420" stroke-width="15"/><path d="M58 60H112M92 60V82M108 60V78" stroke="#f0a420" stroke-width="14" stroke-linecap="round"/>',
  candado: '<path d="M36 56V40a24 24 0 0 1 48 0V56" fill="none" stroke="#6f7280" stroke-width="12"/><rect x="24" y="54" width="72" height="54" rx="12" fill="#f0a420"/><circle cx="60" cy="80" r="9" fill="#20242e"/>',
  escudo: '<path d="M60 10L104 26V60Q104 94 60 112Q16 94 16 60V26Z" fill="#1d9e75"/><path d="M40 60L55 76L84 44" fill="none" stroke="#fff" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/>',
  alerta: '<path d="M60 12L114 106H6Z" fill="#fac775" stroke="#e08a00" stroke-width="7" stroke-linejoin="round"/><path d="M60 46V74" stroke="#412402" stroke-width="12" stroke-linecap="round"/><circle cx="60" cy="90" r="7" fill="#412402"/>',
  dinero: '<rect x="6" y="28" width="108" height="66" rx="10" fill="#4fa368"/><circle cx="60" cy="61" r="21" fill="#d9f7e6"/><text x="60" y="73" text-anchor="middle" font-size="34" font-weight="800" fill="#0b4a3a">$</text>',
  ojo: '<path d="M4 60Q60 0 116 60Q60 120 4 60Z" fill="#fff" stroke="#20242e" stroke-width="7"/><circle cx="60" cy="60" r="24" fill="#378add"/><circle cx="60" cy="60" r="11" fill="#20242e"/>',
  reloj: '<circle cx="60" cy="60" r="50" fill="#fff" stroke="#20242e" stroke-width="9"/><path d="M60 32V60L80 74" fill="none" stroke="#f07a24" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>',
  chip: '<rect x="26" y="26" width="68" height="68" rx="12" fill="#534ab7"/><rect x="44" y="44" width="32" height="32" rx="6" fill="#cecbf6"/><path d="M42 8V24M60 8V24M78 8V24M42 96V112M60 96V112M78 96V112M8 42H24M8 60H24M8 78H24M96 42H112M96 60H112M96 78H112" stroke="#534ab7" stroke-width="8" stroke-linecap="round"/>',
  bateria: '<rect x="8" y="34" width="92" height="52" rx="12" fill="none" stroke="#20242e" stroke-width="9"/><rect x="104" y="48" width="10" height="24" rx="4" fill="#20242e"/><rect x="20" y="46" width="40" height="28" rx="5" fill="#1d9e75"/>',
  wifi: '<path d="M14 48Q60 8 106 48M32 68Q60 44 88 68" fill="none" stroke="#378add" stroke-width="13" stroke-linecap="round"/><circle cx="60" cy="92" r="11" fill="#378add"/>',
  mundo: '<circle cx="60" cy="60" r="50" fill="#85b7eb" stroke="#0c447c" stroke-width="7"/><ellipse cx="60" cy="60" rx="22" ry="50" fill="none" stroke="#0c447c" stroke-width="6"/><path d="M10 60H110M20 34H100M20 86H100" stroke="#0c447c" stroke-width="6"/>',
  balanza: '<path d="M60 14V104M34 106H86M18 32H102" stroke="#20242e" stroke-width="9" stroke-linecap="round"/><path d="M2 68L18 32L34 68A16 14 0 0 1 2 68ZM86 68L102 32L118 68A16 14 0 0 1 86 68Z" fill="#f0a420"/>'};
const icon = (n, z = 130) => `<svg width="${z}" height="${z}" viewBox="0 0 120 120" style="flex:none">${ICON[n] || ICON.alerta}</svg>`;
const boxes = (n, z = 96) => `<span class="box" style="width:${z}px;height:${z * 1.28}px"><span class="dot"></span></span>`.repeat(n);
const fmt = (n, sep) => sep === false ? String(Math.round(n)) : Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ',');
const CARD = {
  burbuja: c => `<div class="bub ${c.lado == 'der' ? 'r' : 'l'}">${c.nombre ? `<small>${esc(c.nombre)}</small>` : ''}${esc(c.texto)}</div>`,
  aviso: c => `<div class="card w"><h4>${esc(c.titulo || 'Aviso')}</h4><div style="display:flex;align-items:center;gap:30px">${c.icono ? icon(c.icono, 110) : ''}<div><div class="t1">${esc(c.texto)}</div>${c.nota ? `<div class="t2" style="color:#c93a39">${esc(c.nota)}</div>` : ''}</div></div></div>`,
  cifra: c => `<div class="card w" style="text-align:center">${c.titulo ? `<h4>${esc(c.titulo)}</h4>` : ''}<div class="num">${esc(c.prefijo || '')}<span class="n">${c.texto ? esc(c.texto) : fmt(c.hasta, c.miles)}</span>${esc(c.sufijo || '')}</div><div class="t2">${esc(c.nota || '')}</div></div>`,
  lista: c => `<div class="card w">${c.titulo ? `<h4>${esc(c.titulo)}</h4>` : ''}${c.items.map((t, i) => `<div class="li">${c.numerada ? `<b>${i + 1}</b>` : ''}<span>${esc(t)}</span><i class="${c.marca == 'x' ? 'x' : ''}"><svg viewBox="0 0 60 60"><path d="${c.marca == 'x' ? 'M18 18L42 42M42 18L18 42' : 'M15 31L26 42L46 19'}" fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/></svg></i></div>`).join('')}</div>`,
  interruptor: c => `<div class="card w"><h4>${esc(c.titulo || 'Ajuste')}</h4><div style="display:flex;justify-content:space-between;align-items:center" class="t1"><span>${esc(c.texto)}</span><div class="tg"><div class="kn"></div></div></div></div>`,
  pin: c => `<div class="card w"><h4>${esc(c.titulo || 'PIN')}</h4>${c.texto ? `<div class="t1" style="margin-bottom:14px">${esc(c.texto)}</div>` : ''}<div>${boxes(6)}</div>${c.error ? `<div class="no t2" style="color:#c93a39">${esc(c.error)}</div>` : ''}</div>`,
  gigante: c => `<div class="dgs">${c.piezas.map(p => `<span class="dg" style="font-size:${Math.min(230, 1300 / Math.max(1, c.piezas.join('').length))}px">${esc(p)}</span>`).join('')}</div>`,
  sello: c => `<div class="stamp" style="color:${c.color || '#e02f35'};border-color:${c.color || '#e02f35'};font-size:${Math.min(120, 1050 / Math.max(4, c.texto.length))}px">${esc(c.texto)}</div>`,
  lados: c => `<div class="vs">${[c.a, c.b].map((x, k) => `<div class="card" style="border-top:18px solid ${k ? '#e0475b' : '#1d9e75'}"><h4>${esc(x.titulo)}</h4><div class="t2" style="color:#20242e">${esc(x.texto)}</div></div>`).join('')}</div>`,
  enviar: c => `<div class="card w"><h4>Enviar a</h4><div style="display:flex;align-items:center;gap:26px" class="t1"><span class="av">${esc((c.a || 'T')[0].toUpperCase())}</span><span style="flex:1">${esc(c.a)}</span><span class="btn"><span class="b0">Enviar</span><span class="b9">Enviado</span></span></div><div class="t2">@josealfredomatias1</div></div>`};
const page = p => {
  if (p.final) return `<div class="pg" style="text-align:center"><h3 style="margin-top:60px">${esc(p.titulo)}</h3>${p.texto ? `<div class="sub">${esc(p.texto)}</div>` : ''}${p.pin ? `<div style="white-space:nowrap">${boxes(6, 72)}</div>` : ''}<div class="ok"><svg viewBox="0 0 230 230"><path class="okp" d="M66 118L102 154L168 82" fill="none" stroke="#fff" stroke-width="24" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="160" stroke-dashoffset="160"/></svg></div></div>`;
  const col = ['#1d9e75', '#378add', '#f0a420', '#d4537e', '#534ab7'];
  return `<div class="pg"><h3>${esc(p.titulo)}</h3>${p.filas.map((n, j) => `<div class="row" style="font-size:${n.length > 20 ? 33 : 37}px"><em></em><i style="background:${col[j % 5]}"></i><span>${esc(n)}</span>${p.toca === j ? '<div class="tap"></div>' : ''}</div>`).join('')}</div>`};
const ch = (id, n, css) => (PERS[n] || PERS.primo)(id, css), bg = n => (FONDO[n] || FONDO.azul)();
$('#stage').innerHTML = S.map((s, i) => {
  const tag = s.tag ? `<div class="tag"><b>${esc(s.tag)}</b></div>` : '', cards = `<div class="stack ${s.layout == 'limpio' ? 'mid' : ''}" style="${s.alto ? 'top:680px' : ''}">${(s.cards || []).map((c, k) => `<div class="cw" id="c${i}_${k}">${(CARD[c.tipo] || CARD.aviso)(c)}</div>`).join('')}</div>`;
  const tit = s.titulo ? s.titulo.map((t, k) => `<div class="big hk" style="top:${(s.layout == 'duo' ? 800 : 270) + k * 145}px;font-size:${Math.min(k ? 132 : 122, 1400 / Math.max(6, t.length))}px;color:${k ? '#fac775' : '#fff'}">${esc(t)}</div>`).join('') : '';
  if (s.layout == 'duo') return `<div class="shot" id="s${i}"><div class="fx" style="clip-path:polygon(0 0,100% 0,100% 42%,0 58%)"><div class="cam ca">${bg(s.bg)}${ch('p' + i, s.char, 'left:60px;top:190px;width:820px')}</div></div><div class="fx" style="clip-path:polygon(0 58%,100% 42%,100% 100%,0 100%)"><div class="cam cb" style="top:560px">${bg(s.bg2)}${ch('q' + i, s.char2, 'left:300px;top:330px;width:800px')}</div></div><svg class="fx" viewBox="0 0 1080 1920" style="width:1080px;height:1920px"><path d="M-20 1117L1100 803" stroke="#f07a24" stroke-width="22"/></svg>${tit}</div>`;
  if (s.layout == 'celular') return `<div class="shot" id="s${i}">${bg(s.bg || 'verde')}${tag}<div class="ph"><div class="scr">${s.paginas.map(page).join('')}</div></div></div>`;
  if (s.layout == 'limpio') return `<div class="shot" id="s${i}">${bg(s.bg || 'azul')}${tag}${cards}</div>`;
  return `<div class="shot" id="s${i}"><div class="cam" ${s.alto ? 'style="filter:saturate(.25) brightness(.55)"' : ''}>${bg(s.bg)}${ch('p' + i, s.char, 'left:-25px;top:520px;width:1130px')}</div>${s.alto ? '<div class="fx" style="background:#b3171f;mix-blend-mode:multiply;opacity:.45"></div>' : ''}${s.titulo ? '' : tag}${s.alto ? `<svg class="ch stop" viewBox="-210 -210 420 420" style="left:370px;top:318px;width:340px"><path d="M-83 -200H83L200 -83V83L83 200H-83L-200 83V-83Z" fill="#fff"/><path d="M-76 -184H76L184 -76V76L76 184H-76L-184 76V-76Z" fill="#e02f35"/><text y="32" text-anchor="middle" font-family="Pop" font-weight="800" font-size="${Math.min(88, 540 / s.alto.length)}" fill="#fff">${esc(s.alto)}</text></svg>` : ''}${cards}${tit}</div>`}).join('');
$$('[data-o]').forEach(e => gsap.set(e, {svgOrigin: e.dataset.o}));
gsap.set('.m', {opacity: 0});
const tl = gsap.timeline({paused: true}), cut = S.map((s, i) => i ? s.t0 - .08 : 0);
function face(id, m, mood, t) {
  tl.set(`#${id} .m`, {opacity: 0}, t); tl.set(`#${id} .m-${m}`, {opacity: 1}, t);
  const p = {evil: [16, -16, 6, 1], nice: [-4, 4, -6, 1], shock: [-10, 10, -30, 1.25], sad: [-20, 20, -4, .85], proud: [-6, 6, -14, .8], angry: [22, -22, 12, .85], serio: [2, -2, 0, .92]}[mood];
  if (p && t < .01) { tl.set(`#${id} .bl`, {rotation: p[0], y: p[2]}, 0); tl.set(`#${id} .br`, {rotation: p[1], y: p[2]}, 0); tl.set(`#${id} .eye`, {scaleY: p[3], scaleX: mood == 'shock' ? 1.15 : 1}, 0) }
  else if (p) { tl.to(`#${id} .bl`, {rotation: p[0], y: p[2], duration: .15}, t); tl.to(`#${id} .br`, {rotation: p[1], y: p[2], duration: .15}, t); tl.to(`#${id} .eye`, {scaleY: p[3], scaleX: mood == 'shock' ? 1.15 : 1, duration: .12}, t) }}
function speak(id, words, rest) {
  words.forEach(([w, a, b], k) => {
    const v = [...w.toLowerCase().normalize('NFD').replace(/[^a-z]/g, '').replace(/qu|gu(?=[ei])/g, 'k').matchAll(/[aeiou]+/g)].map(x => x[0]), n = Math.max(1, v.length), d = (b - a) / n;
    for (let j = 0; j < n; j++) { const c = (v[j] || 'e').slice(-1); face(id, c == 'a' ? 'A' : (c == 'o' || c == 'u') ? 'O' : 'E', 0, a + j * d); if (d > .13) face(id, 'M', 0, a + (j + .78) * d) }
    face(id, rest, 0, b); tl.to(`#${id} .head`, {rotation: (k % 2 ? 1 : -1) * 2.6, y: k % 2 ? -6 : 5, duration: .22, ease: 'sine.inOut'}, a)})}
function idle(id, a, b, amp, eye) {
  const n = Math.max(1, Math.ceil((b - a) / .9)), o = {ease: 'sine.inOut', yoyo: true};
  tl.fromTo(`#${id} .body`, {y: 0}, {y: -9 * amp, duration: (b - a) / n / 2, repeat: n * 2 - 1, ...o}, a);
  tl.fromTo(`#${id} .arm`, {rotation: -2}, {rotation: 3, duration: (b - a) / n, repeat: n - 1, ...o}, a);
  if ($(`#${id} .str`)) tl.fromTo(`#${id} .str`, {rotation: -2}, {rotation: 2, duration: (b - a) / n, repeat: n - 1, ...o}, a);
  if (eye) for (let t = a + 1.1; t < b - .3; t += 2.3) tl.to(`#${id} .eye`, {scaleY: .08, duration: .06, yoyo: true, repeat: 1}, t)}
let dir = -1;
S.forEach((s, i) => {
  const a = cut[i], b = i + 1 < S.length ? cut[i + 1] : END, me = '#s' + i, pr = '#s' + (i - 1);
  tl.set(me, {visibility: 'visible'}, a);
  if (i) {
    if (s.alto) { tl.set(pr, {visibility: 'hidden'}, a); tl.fromTo(me, {x: -26}, {x: 26, duration: .05, repeat: 7, yoyo: true, ease: 'none'}, a); tl.set(me, {x: 0}, a + .42) }
    else if (['celular', 'limpio'].includes(s.layout) || (s.char == S[i - 1].char && s.layout == S[i - 1].layout)) { tl.fromTo(me, {scale: 1.18, opacity: 0}, {scale: 1, opacity: 1, duration: .22, ease: 'power2.out'}, a); tl.set(pr, {visibility: 'hidden'}, a + .23) }
    else { dir = -dir; tl.fromTo(me, {x: dir * 1080, filter: 'blur(18px)'}, {x: 0, filter: 'blur(0px)', duration: .26, ease: 'power3.out'}, a); tl.fromTo(pr, {x: 0}, {x: -dir * 1080, duration: .26, ease: 'power3.out', immediateRender: false}, a); tl.set(pr, {visibility: 'hidden'}, a + .27) }}
  if (s.layout == 'duo') { tl.fromTo(me + ' .ca', {x: -40, scale: 1.14}, {x: 30, scale: 1.14, duration: b - a, ease: 'none'}, a); tl.fromTo(me + ' .cb', {x: 40, scale: 1.14}, {x: -30, scale: 1.14, duration: b - a, ease: 'none'}, a) }
  else if ($(me + ' .cam')) tl.fromTo(me + ' .cam', {scale: 1, transformOrigin: '50% 48%'}, {scale: 1.09, duration: Math.max(.5, b - a), ease: 'none'}, a);
  [['p' + i, s.char, s.mood || 'nice'], ['q' + i, s.char2, s.mood2 || 'nice']].forEach(([id, n, md]) => {
    if (!$('#' + id)) return; const r = REST[md] || 'smile'; face(id, r, md, a); idle(id, a, b, s.alto ? .01 : md == 'shock' ? 1.6 : 1, !s.alto && md != 'shock');
    if (s.who == n) speak(id, s.words, r);
    if (md == 'sad' && $(`#${id} .tear`)) tl.fromTo(`#${id} .tear`, {opacity: 0, y: 0}, {opacity: 1, y: 90, duration: .9, ease: 'power1.in'}, a + .6);
    if (md == 'shock' && $(`#${id} .sweat`)) tl.fromTo(`#${id} .sweat`, {opacity: 0, y: -10}, {opacity: 1, y: 60, duration: .9, ease: 'none'}, a + .5)});
  if (s.alto) tl.fromTo(me + ' .stop', {scale: 3, opacity: 0, rotation: 25}, {scale: 1, opacity: 1, rotation: -5, duration: .22, ease: 'power4.in'}, a);
  $$(me + ' .hk').forEach(e => tl.fromTo(e, {scale: .97}, {scale: 1.02, duration: b - a, ease: 'none'}, a));
  (s.cards || []).forEach((c, k) => {
    const id = `#c${i}_${k}`, t = c.t, q = id + ' '; if (c.tipo != 'gigante' && c.tipo != 'sello') tl.fromTo(id, {scale: .4, opacity: 0, y: -90, rotation: k % 2 ? 6 : -6}, {scale: 1, opacity: 1, y: 0, rotation: 0, duration: .34, ease: 'back.out(1.7)'}, t);
    if (c.tipo == 'cifra' && c.hasta != null && !c.texto) { const o = {v: c.desde || 0}, e = $(q + '.n'); tl.to(o, {v: c.hasta, duration: .9, ease: 'power2.out', onUpdate: () => { e.textContent = fmt(o.v, c.miles) }}, t + .1) }
    if (c.tipo == 'lista') $$(q + '.li').forEach((e, j) => { const x = c.ts[j]; tl.fromTo(e, {opacity: 0, x: -60}, {opacity: 1, x: 0, duration: .22}, x); tl.fromTo(e.querySelector('i'), {scale: 0}, {scale: 1, duration: .25, ease: 'back.out(3)'}, x + .2) });
    if (c.tipo == 'interruptor') { tl.to(q + '.kn', {x: 78, duration: .2, ease: 'back.out(2)'}, c.t2); tl.to(q + '.tg', {backgroundColor: '#1d9e75', duration: .2}, c.t2) }
    if (c.tipo == 'pin') { if (c.error) { tl.set(q + '.dot', {scale: 0}, 0); tl.set(q + '.no', {opacity: 0}, 0); tl.set(q + '.no', {opacity: 1}, c.t2); tl.set(q + '.box', {borderColor: '#e02f35', backgroundColor: '#fde4e2'}, c.t2); tl.fromTo(id, {x: -16}, {x: 16, duration: .045, repeat: 9, yoyo: true, ease: 'none', immediateRender: false}, c.t2); tl.set(id, {x: 0}, c.t2 + .47) } else tl.fromTo(q + '.dot', {scale: 0}, {scale: 1, duration: .18, stagger: .07, ease: 'back.out(3)'}, c.t2) }
    if (c.tipo == 'gigante') $$(q + '.dg').forEach((e, j) => tl.fromTo(e, {scale: 0, y: 380, rotation: -30}, {scale: 1, y: 0, rotation: [-6, 3, 7][j % 3], duration: .36, ease: 'back.out(2)'}, c.ts[j]));
    if (c.tipo == 'sello') tl.fromTo(q + '.stamp', {scale: 3, opacity: 0, rotation: 14}, {scale: 1, opacity: 1, rotation: -5, duration: .22, ease: 'power4.in'}, t);
    if (c.tipo == 'enviar') { tl.set(q + '.b9', {opacity: 0}, 0); tl.to(q + '.btn', {scale: .86, duration: .09, yoyo: true, repeat: 1}, c.t2); tl.set(q + '.b0', {opacity: 0}, c.t2 + .1); tl.set(q + '.b9', {opacity: 1}, c.t2 + .1) }});
  if (s.layout == 'celular') {
    const pg = $$(me + ' .pg'); tl.fromTo(me + ' .ph', {y: 900, rotation: 8}, {y: 0, rotation: 0, duration: .5, ease: 'back.out(1.2)'}, a); pg.slice(1).forEach(e => tl.set(e, {x: 640}, 0));
    s.paginas.forEach((p, k) => {
      if (k) { tl.to(pg[k - 1], {x: -200, duration: .24, ease: 'power2.out'}, p.t); tl.to(pg[k], {x: 0, duration: .24, ease: 'power2.out'}, p.t) }
      const tp = pg[k].querySelector('.tap'); if (tp) { const n = s.paginas[k + 1], x = n ? n.t - .42 : p.t + .7; tl.fromTo(tp, {scale: 1.8, opacity: 0}, {scale: 1, opacity: 1, duration: .16}, x); tl.to(tp, {scale: .7, opacity: 0, duration: .18}, x + .22); tl.to(tp.parentNode.querySelector('em'), {opacity: .22, duration: .1}, x + .1) }
      if (p.final) { if (p.pin) tl.fromTo(pg[k].querySelectorAll('.dot'), {scale: 0}, {scale: 1, duration: .12, stagger: .05, ease: 'back.out(3)'}, p.t + .15); tl.fromTo(pg[k].querySelector('.ok'), {scale: 0}, {scale: 1, duration: .3, ease: 'back.out(2)'}, p.t + .45); tl.to(pg[k].querySelector('.okp'), {attr: {'stroke-dashoffset': 0}, duration: .25}, p.t + .6) }})}});
// subtitulos palabra por palabra
const COL = {narrador: '#fac775', estafador: '#ffab6e', tia: '#8cf0c4', robot: '#8fe3ff', primo: '#ffd27a', chica: '#7ff0df', tecnico: '#9cc8ff', jefe: '#d5c9ff', periodista: '#ffb0ba', abuelo: '#cdeb9a', chico: '#c7b8ff'}, G = [], warn = [];
S.forEach((s, i) => { if (s.titulo) return; let seg = []; const flush = () => { if (!seg.length) return; const len = seg.map(x => x[0]).join(' ').length, n = Math.ceil(len / 16); let c = [], acc = 0, done = 0; seg.forEach(w => { c.push(w); acc += w[0].length + 1; if (acc >= len * (done + 1) / n - 1.5 && done < n - 1) { G.push([i, c]); c = []; done++ } }); if (c.length) G.push([i, c]); seg = [] }; s.words.forEach(w => { seg.push(w); if (/[.!?:…]["”»]?$/.test(w[0])) flush() }); flush() });
G.forEach(([i, c], k) => {
  const e = document.createElement('div'); e.className = 'cap'; e.id = 'k' + k; c.forEach(w => { const s = document.createElement('span'); s.textContent = w[0].replace(/["“”«»]/g, '').replace(/[.,;:…]+$/, ''); e.appendChild(s) }); $('#caps').appendChild(e);
  const w = [...e.children].reduce((x, s) => x + s.offsetWidth + 38, 0); if (w > 960) e.style.fontSize = Math.floor(92 * 960 / w) + 'px';
  const a = c[0][1] - .03, nx = G[k + 1], b = Math.min(nx ? nx[1][0][1] - .03 : END, i + 1 < S.length && (!nx || nx[0] != i) ? cut[i + 1] + .02 : 1e9);
  tl.set(e, {visibility: 'visible'}, a); tl.fromTo(e, {scale: .8, y: 20}, {scale: 1, y: 0, duration: .14, ease: 'back.out(2)'}, a); if (nx) tl.set(e, {visibility: 'hidden'}, b);
  [...e.children].forEach((s, j) => { tl.to(s, {color: COL[S[i].who] || '#fac775', scale: 1.07, duration: .06}, c[j][1]); if (j < c.length - 1) tl.to(s, {color: '#ffffff', scale: 1, duration: .06}, c[j + 1][1]) })});
S.forEach((s, i) => { const e = $(`#s${i} .stack`); if (e && (s.cards || []).length) { const h = [...e.children].reduce((x, c) => x + c.offsetHeight + 26, -26), m = s.alto ? 225 : s.layout == 'limpio' ? 1060 : 430; if (h > m) warn.push(`escena ${i + 1}: las tarjetas miden ${h}px (max ${m}); quita texto o una tarjeta`) } $$(`#s${i} .card,#s${i} .bub`).forEach(x => { if (x.scrollWidth > x.clientWidth + 2) warn.push(`escena ${i + 1}: texto mas ancho que la tarjeta`) }); $$(`#s${i} .hk`).forEach(x => { if (x.scrollWidth > 1082) warn.push(`escena ${i + 1}: titulo demasiado ancho`) }) });
document.body.dataset.avisos = JSON.stringify(warn);
tl.set({}, {}, END);
window.__timelines = window.__timelines || {}; window.__timelines.root = tl;
