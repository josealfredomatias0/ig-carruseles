// Motor juguete: escenas 3D estilo juguete hechas con figuras (three.js).
// La página expone window.preparar(spec) y window.renderAt(t) (t en segundos).
import * as THREE from 'three';
import { FontLoader } from 'three/addons/loaders/FontLoader.js';
import { TextGeometry } from 'three/addons/geometries/TextGeometry.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

const W = 1080, H = 1920;
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
document.body.appendChild(renderer.domElement);

let FONT = null;
const ease = t => t * t * (3 - 2 * t);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const mat = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.55, metalness: 0.0, ...o });
const glow = (c, i = 1.6) => new THREE.MeshStandardMaterial({ color: c, emissive: c, emissiveIntensity: i, roughness: 0.4 });
function mesh(g, m, sh = true) { const o = new THREE.Mesh(g, m); o.castShadow = sh; o.receiveShadow = true; return o; }
function sph(r, c, o) { return mesh(new THREE.SphereGeometry(r, 40, 28), typeof c === 'object' ? c : mat(c, o)); }
function rbox(w, h, d, r, c) { return mesh(new RoundedBoxGeometry(w, h, d, 4, r), typeof c === 'object' ? c : mat(c)); }
function caps(r, l, c) { return mesh(new THREE.CapsuleGeometry(r, l, 8, 20), typeof c === 'object' ? c : mat(c)); }
function cyl(rt, rb, h, c, seg = 32) { return mesh(new THREE.CylinderGeometry(rt, rb, h, seg), typeof c === 'object' ? c : mat(c)); }

function gradTex(top, bottom) {
  const c = document.createElement('canvas'); c.width = 4; c.height = 256; const g = c.getContext('2d');
  const gr = g.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, top); gr.addColorStop(1, bottom);
  g.fillStyle = gr; g.fillRect(0, 0, 4, 256); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
function radialTex(inner, outer) {
  const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d');
  const gr = g.createRadialGradient(128, 128, 0, 128, 128, 128); gr.addColorStop(0, inner); gr.addColorStop(0.45, inner); gr.addColorStop(1, outer);
  g.fillStyle = gr; g.fillRect(0, 0, 256, 256); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

// ---------- props ----------
function kid(o = {}) {
  const g = new THREE.Group(); const skin = mat('#8a5a3c'), shirt = mat(o.shirt || '#ff7a1a'), shorts = mat('#2fae5b');
  const body = caps(0.42, 0.55, shirt); body.position.y = 1.35; g.add(body);
  const head = sph(0.55, skin); head.position.y = 2.45; g.add(head);
  for (let i = 0; i < 14; i++) { const a = i / 14 * Math.PI * 2; const h = sph(0.17, '#1b1410'); h.position.set(Math.cos(a) * 0.38, 2.88 + Math.sin(i * 1.7) * 0.05, Math.sin(a) * 0.38 - 0.05); g.add(h); }
  const top = sph(0.3, '#1b1410'); top.position.set(0, 2.98, -0.05); g.add(top);
  const eyes = new THREE.Group(); eyes.position.set(0, 2.5, 0.47); g.add(eyes);
  for (const s of [-1, 1]) {
    const w = sph(0.15, '#ffffff'); w.scale.set(1, 1.15, 0.6); w.position.x = s * 0.19; eyes.add(w);
    const p = sph(0.075, '#111111'); p.position.set(s * 0.19, 0.0, 0.08); p.name = 'pupila'; eyes.add(p);
  }
  if (o.lentes) { for (const sx of [-1, 1]) { const l = mesh(new THREE.CylinderGeometry(0.17, 0.17, 0.05, 28), mat('#15151c', { roughness: 0.15, metalness: 0.3 })); l.rotation.x = Math.PI / 2; l.position.set(sx * 0.2, 2.52, 0.58); g.add(l); } const br = rbox(0.16, 0.04, 0.04, 0.01, '#15151c'); br.position.set(0, 2.55, 0.6); g.add(br); }
  const mouth = mesh(new THREE.TorusGeometry(0.09, 0.035, 10, 24, o.boca === 'sonrisa' ? Math.PI : Math.PI * 2), mat('#3b1a12'));
  mouth.position.set(0, 2.2, 0.53); if (o.boca === 'sonrisa') mouth.rotation.z = Math.PI; if (o.boca === 'o') mouth.scale.set(1, 1.4, 1); g.add(mouth);
  for (const s of [-1, 1]) {
    const leg = cyl(0.17, 0.17, 0.55, shorts); leg.position.set(s * 0.2, 0.55, 0); g.add(leg);
    const shin = cyl(0.12, 0.12, 0.35, skin); shin.position.set(s * 0.2, 0.22, 0); g.add(shin);
    const shoe = rbox(0.28, 0.16, 0.42, 0.07, '#f4f4f4'); shoe.position.set(s * 0.2, 0.06, 0.08); g.add(shoe);
  }
  const bag = rbox(0.7, 0.75, 0.32, 0.12, '#2f6fe0'); bag.position.set(0, 1.45, -0.45); g.add(bag);
  const arms = [];
  for (const s of [-1, 1]) {
    const pivot = new THREE.Group(); pivot.position.set(s * 0.5, 1.75, 0); g.add(pivot);
    const arm = caps(0.12, 0.5, shirt); arm.position.y = -0.35; pivot.add(arm);
    const hand = sph(0.14, skin); hand.position.y = -0.72; pivot.add(hand);
    pivot.rotation.z = s * 0.25; arms.push(pivot);
  }
  g.userData = { arms, head, eyes };
  return g;
}
function pose(k, p, t) {
  const [L, R] = k.userData.arms; const w = Math.sin(t * 6) * 0.12;
  if (p === 'arriba') { L.rotation.z = -2.6 + w; R.rotation.z = 2.6 - w; }
  else if (p === 'celular') { L.rotation.set(-1.1, 0, -0.35); R.rotation.set(-1.1, 0, 0.35); }
  else if (p === 'senala') { L.rotation.z = -0.25; R.rotation.z = 2.3 + w * 0.5; }
  else if (p === 'cabeza') { L.rotation.z = -0.25; R.rotation.set(0, 0, 2.7 + w * 0.6); }
  else if (p === 'mejillas') { L.rotation.set(-0.3, 0, -2.2); R.rotation.set(-0.3, 0, 2.2); }
  else { L.rotation.z = -0.25 + w * 0.3; R.rotation.z = 0.25 - w * 0.3; }
  k.position.y = (k.userData.baseY || 0) + Math.abs(Math.sin(t * 3)) * 0.04;
}
function phone() {
  const g = new THREE.Group(); g.add(rbox(0.75, 1.35, 0.1, 0.1, '#1d1f2b'));
  const sc = rbox(0.65, 1.2, 0.02, 0.05, glow('#e8f6ff', 0.9)); sc.position.z = 0.06; g.add(sc);
  const cols = ['#4ad66d', '#ffffff', '#4ad66d', '#ffffff'];
  cols.forEach((c, i) => { const b = rbox(0.42, 0.16, 0.02, 0.06, glow(c, 0.6)); b.position.set(i % 2 ? -0.08 : 0.08, 0.38 - i * 0.24, 0.08); g.add(b); });
  return g;
}
function house(c, roof) {
  const g = new THREE.Group(); const b = rbox(1.6, 1.5, 1.4, 0.12, c); b.position.y = 0.75; g.add(b);
  const r = mesh(new THREE.ConeGeometry(1.35, 0.9, 4), mat(roof)); r.position.y = 1.95; r.rotation.y = Math.PI / 4; g.add(r);
  const wins = [];
  for (const x of [-0.42, 0.42]) { const w = rbox(0.38, 0.42, 0.06, 0.05, mat('#bfe3ff')); w.position.set(x, 0.95, 0.71); g.add(w); wins.push(w); }
  const d = rbox(0.4, 0.62, 0.06, 0.06, '#7a4a2a'); d.position.set(0, 0.32, 0.71); g.add(d);
  g.userData.wins = wins; return g;
}
function tree(c = '#3fbf5a') { const g = new THREE.Group(); const t = cyl(0.12, 0.16, 0.9, '#8a5a34'); t.position.y = 0.45; g.add(t); const s = sph(0.7, c); s.position.y = 1.35; g.add(s); return g; }
function palm() {
  const g = new THREE.Group();
  for (let i = 0; i < 6; i++) { const s = cyl(0.13, 0.15, 0.5, '#9b6a3c'); s.position.set(i * 0.05, 0.25 + i * 0.45, 0); s.rotation.z = -0.08; g.add(s); }
  for (let i = 0; i < 6; i++) { const lf = mesh(new THREE.ConeGeometry(0.28, 1.6, 6), mat('#2fb350')); lf.position.set(0.3, 2.9, 0); lf.rotation.set(0, i * Math.PI / 3, 1.9); lf.position.x = 0.3 + Math.cos(i * Math.PI / 3) * 0.55; lf.position.z = Math.sin(i * Math.PI / 3) * 0.55; g.add(lf); }
  return g;
}
function cloud() { const g = new THREE.Group(); [[0, 0, 0.55], [0.6, -0.1, 0.42], [-0.6, -0.1, 0.42], [0.25, 0.3, 0.42]].forEach(([x, y, r]) => { const s = sph(r, '#ffffff', { roughness: 0.9 }); s.position.set(x, y, 0); s.castShadow = false; g.add(s); }); return g; }
function lamp() { const g = new THREE.Group(); const p = cyl(0.06, 0.08, 2.4, '#3a3f55'); p.position.y = 1.2; g.add(p); const b = sph(0.2, glow('#ffd36b', 2.5)); b.position.y = 2.5; g.add(b); g.userData.bulb = b; return g; }
function stars(n, spread, y0, z = -20) { const g = new THREE.Group(); for (let i = 0; i < n; i++) { const s = sph(0.06 + Math.random() * 0.08, glow('#fff6c8', 2)); s.castShadow = false; s.position.set((Math.random() - 0.5) * spread, y0 + Math.random() * 10, z + Math.random() * 3); g.add(s); } return g; }
function sun(r = 1.6) { const s = sph(r, glow('#ffc93c', 1.4)); s.castShadow = false; return s; }
function moonBall(r = 1.62) { const m = sph(r, mat('#25243a', { roughness: 0.9 })); m.castShadow = false; return m; }
function corona(r) { const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: radialTex('rgba(255,244,200,1)', 'rgba(255,200,80,0)'), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); sp.scale.set(r * 4.2, r * 4.2, 1); return sp; }
function globe(r = 2.2) {
  const g = new THREE.Group(); g.add(sph(r, '#2f8ff0', { roughness: 0.45 }));
  const rnd = (i) => { const x = Math.sin(i * 12.9898) * 43758.5453; return x - Math.floor(x); };
  for (let i = 0; i < 16; i++) { const th = rnd(i) * Math.PI * 2, ph = (rnd(i + 50) - 0.5) * 2.2; const b = sph(r * (0.18 + rnd(i + 9) * 0.16), '#46c26a'); b.scale.set(1, 0.6, 1); const v = new THREE.Vector3(Math.cos(ph) * Math.cos(th), Math.sin(ph), Math.cos(ph) * Math.sin(th)).multiplyScalar(r * 0.93); b.position.copy(v); b.lookAt(v.clone().multiplyScalar(2)); b.scale.set(1, 1, 0.35); g.add(b); }
  for (let i = 0; i < 5; i++) { const c = sph(r * 0.12, '#ffffff', { roughness: 0.9 }); const th = rnd(i + 90) * 6.28, ph = (rnd(i + 70) - 0.5) * 1.6; c.position.set(Math.cos(ph) * Math.cos(th), Math.sin(ph), Math.cos(ph) * Math.sin(th)).multiplyScalar(r * 1.04); c.scale.set(1.6, 0.5, 1); g.add(c); }
  return g;
}
function band(r) { return mesh(new THREE.SphereGeometry(r * 1.03, 64, 24, 0, Math.PI * 2, Math.PI / 2 - 0.13, 0.26), new THREE.MeshStandardMaterial({ color: '#10102a', transparent: true, opacity: 0.82, roughness: 1, side: THREE.DoubleSide }), false); }
function hourglass() {
  const g = new THREE.Group(); const glass = new THREE.MeshStandardMaterial({ color: '#cfefff', transparent: true, opacity: 0.35, roughness: 0.1 });
  const top = mesh(new THREE.ConeGeometry(0.9, 1.3, 32, 1, true), glass, false); top.rotation.x = Math.PI; top.position.y = 0.75; g.add(top);
  const bot = mesh(new THREE.ConeGeometry(0.9, 1.3, 32, 1, true), glass, false); bot.position.y = -0.75; g.add(bot);
  const s1 = mesh(new THREE.ConeGeometry(0.55, 0.6, 32), mat('#f6c65b')); s1.rotation.x = Math.PI; s1.position.y = 0.45; g.add(s1); g.userData.s1 = s1;
  const s2 = mesh(new THREE.ConeGeometry(0.75, 0.55, 32), mat('#f6c65b')); s2.position.y = -1.12; g.add(s2); g.userData.s2 = s2;
  for (const y of [1.5, -1.5]) { const p = cyl(1.1, 1.1, 0.18, '#a0622d'); p.position.y = y; g.add(p); }
  for (let i = 0; i < 3; i++) { const a = i / 3 * Math.PI * 2; const b = cyl(0.07, 0.07, 3, '#a0622d'); b.position.set(Math.cos(a) * 0.95, 0, Math.sin(a) * 0.95); g.add(b); }
  return g;
}
function page() { const p = mesh(new THREE.BoxGeometry(0.7, 0.9, 0.02), mat('#fffaf0')); const top = mesh(new THREE.BoxGeometry(0.7, 0.18, 0.03), mat('#e8343a')); top.position.set(0, 0.38, 0.01); p.add(top); return p; }
function qmark(c) { if (!FONT) return new THREE.Group(); const g = new TextGeometry('?', { font: FONT, size: 1.1, depth: 0.35, bevelEnabled: true, bevelThickness: 0.06, bevelSize: 0.04, bevelSegments: 4 }); g.center(); return mesh(g, mat(c, { roughness: 0.3 })); }
function pyramid(s, c = '#e9b566') { const p = mesh(new THREE.ConeGeometry(s, s * 1.1, 4), mat(c)); p.rotation.y = Math.PI / 4; p.position.y = s * 0.55; return p; }
function dune(w, h, c) { const d = sph(1, c, { roughness: 0.9 }); d.scale.set(w, h, w * 0.6); return d; }
function ground(c, r = 30) { const g = mesh(new THREE.CylinderGeometry(r, r, 0.5, 64), mat(c, { roughness: 0.9 })); g.position.y = -0.25; return g; }

function baseScene(skyTop, skyBottom, opts = {}) {
  const s = new THREE.Scene(); s.background = gradTex(skyTop, skyBottom);
  const hemi = new THREE.HemisphereLight(opts.hemiSky || '#ffffff', opts.hemiGround || '#b9a27a', opts.hemi ?? 1.15); s.add(hemi);
  const dl = new THREE.DirectionalLight('#fff2dd', opts.sunI ?? 2.0); dl.position.set(5, 12, 8); dl.castShadow = true;
  dl.shadow.mapSize.set(1024, 1024); Object.assign(dl.shadow.camera, { left: -12, right: 12, top: 12, bottom: -12 }); dl.shadow.bias = -0.0005; s.add(dl);
  const cam = new THREE.PerspectiveCamera(38, W / H, 0.1, 200);
  return { s, cam, dl, hemi };
}
// cámara: mira al punto y se acerca/aleja suave
function dolly(cam, t, p, from, to, look) { const k = ease(clamp(p)); cam.position.lerpVectors(from, to, k); cam.lookAt(look); }

// ---------- escenas ----------
const B = {};
B.ciudad = (o) => {
  const noche = !!o.noche; const { s, cam, dl, hemi } = baseScene(noche ? '#0e1a4a' : '#3aa0ff', noche ? '#3b3f9a' : '#bfe8ff', noche ? { hemi: 0.8, sunI: 0.8, hemiSky: '#8f9bff' } : {});
  s.add(ground(noche ? '#2e5a3a' : '#7fd36b'));
  const road = rbox(30, 0.05, 3, 0.02, noche ? '#3a3d55' : '#c9c2b3'); road.position.set(0, 0.03, 1.5); s.add(road);
  const cols = [['#ffb3c7', '#e8505b'], ['#ffe08a', '#f08a24'], ['#a6e3ff', '#3f7fe0'], ['#c8f2b0', '#e8505b'], ['#e0c6ff', '#7a4fd6']];
  const houses = [];
  [[-5.2, -3.4], [-2.6, -4.2], [0.2, -4.6], [3, -4.2], [5.6, -3.4], [-7, -1.5], [7, -1.5]].forEach(([x, z], i) => { const h = house(...cols[i % 5]); h.position.set(x, 0, z); h.rotation.y = -x * 0.05; s.add(h); houses.push(h); });
  [[-3.8, -1.2], [4.1, -1.4], [-6, 0.8], [6.2, 0.6]].forEach(([x, z]) => { const t = tree(); t.position.set(x, 0, z); s.add(t); });
  const lamps = []; if (noche) [[-2.4, 0.2], [2.6, 0.2]].forEach(([x, z]) => { const l = lamp(); l.position.set(x, 0, z); s.add(l); lamps.push(l); const pl = new THREE.PointLight('#ffcf6b', 6, 7); pl.position.set(x, 2.5, z); s.add(pl); });
  if (noche) { s.add(stars(70, 30, 9)); houses.forEach(h => h.userData.wins.forEach(w => { w.material = glow('#ffd36b', 1.6); })); }
  const clouds = []; if (!noche) [[-3, 12.5, -8], [3.5, 14, -9], [0, 16.5, -10]].forEach(([x, y, z]) => { const c = cloud(); c.position.set(x, y, z); c.scale.setScalar(1.6); s.add(c); clouds.push(c); });
  let sn = null, mn = null; if (o.mordida) { sn = sun(1.3); sn.position.set(3.2, 9.6, -12); s.add(sn); mn = moonBall(1.3); s.add(mn); }
  const k = kid(); k.position.set(0, 0, 2.2); s.add(k); k.userData.baseY = 0;
  let ph = null; if (o.celular) { ph = phone(); ph.position.set(0, 1.75, 2.95); ph.rotation.x = -0.35; s.add(ph); }
  return { s, cam, update(t, p) {
    dolly(cam, t, p, new THREE.Vector3(0, 5.0, 19), new THREE.Vector3(0, 4.7, 16.5), new THREE.Vector3(0, 5.6, 0));
    pose(k, o.pose || (o.celular ? 'celular' : 'normal'), t);
    k.userData.head.rotation.x = noche ? -0.35 : (o.celular ? 0.3 : 0); k.userData.eyes.rotation.x = 0;
    clouds.forEach((c, i) => c.position.x += Math.sin(t + i) * 0.002);
    if (mn) mn.position.set(3.2 + 2.3 - 0.9 * ease(clamp(p * 1.3)), 9.6 + 0.9, -11.9);
    if (ph) ph.rotation.z = Math.sin(t * 2) * 0.04;
  } };
};
B.desierto = (o) => {
  const { s, cam } = baseScene('#4d8dff', '#ffd59a', { hemiGround: '#e0a75a' });
  s.add(ground('#f0c27b'));
  [[-6, -6, 5, 1.6, '#eab06a'], [5, -7, 6, 2, '#e9a75d'], [0, -11, 9, 2.4, '#f3c583']].forEach(([x, z, w, h, c]) => { const d = dune(w, h, c); d.position.set(x, 0, z); s.add(d); });
  [[-2.8, -4.5, 1.6], [0.2, -6, 2.3], [3.2, -4.8, 1.3]].forEach(([x, z, sz]) => { const p = pyramid(sz); p.position.x = x; p.position.z = z; s.add(p); });
  [[-4.8, -1], [5, -1.5]].forEach(([x, z]) => { const p = palm(); p.position.set(x, 0, z); s.add(p); });
  const sn = sun(1.8); sn.position.set(0, 9.0, -14); s.add(sn); const mn = moonBall(1.82); s.add(mn);
  const k = kid({ lentes: true, boca: 'o' }); k.position.set(0.4, 0, 2.4); s.add(k);
  return { s, cam, update(t, p) {
    dolly(cam, t, p, new THREE.Vector3(0.6, 5.0, 19), new THREE.Vector3(0, 5.2, 16.5), new THREE.Vector3(0, 6.2, 0));
    mn.position.set(3.6 - 3.6 * ease(clamp(p * 1.1)) + 1.2, 9.0, -13.8); pose(k, 'senala', t); k.userData.head.rotation.x = -0.3;
  } };
};
B.eclipse = (o) => {
  const { s, cam } = baseScene('#120c3a', '#5a2f8f', { hemi: 0.45, sunI: 0.5, hemiSky: '#9a8cff' });
  const hill = sph(6, '#3e8f55', { roughness: 0.9 }); hill.scale.set(1.4, 0.45, 1); hill.position.set(0, -2, 0); s.add(hill);
  s.add(stars(90, 34, 8));
  const cr = corona(2.2); cr.position.set(0, 9.4, -14); s.add(cr);
  const disk = moonBall(2.2); disk.position.set(0, 9.4, -13.6); disk.material = new THREE.MeshBasicMaterial({ color: '#07060f' }); s.add(disk);
  const k = kid({ lentes: true, boca: 'o' }); k.position.set(0, 0.55, 2.3); k.userData.baseY = 0.55; s.add(k);
  const rim = new THREE.PointLight('#ffe9a8', 8, 30); rim.position.set(0, 10, -6); s.add(rim);
  return { s, cam, update(t, p) {
    dolly(cam, t, p, new THREE.Vector3(0, 5.8, 18), new THREE.Vector3(0, 5.6, 21.5), new THREE.Vector3(0, 6.4, 0));
    const pulse = 1 + Math.sin(t * 2.2) * 0.04; cr.scale.set(9.2 * pulse, 9.2 * pulse, 1); pose(k, 'arriba', t); k.userData.head.rotation.x = -0.35;
  } };
};
B.reloj = (o) => {
  const { s, cam } = baseScene(o.cielo || '#ff9a3c', o.suelo || '#ffcf7a', { hemiGround: '#ff9a3c' });
  const floor = ground('#ffb45c'); s.add(floor);
  const hg = hourglass(); hg.position.set(0, 1.65, 0.4); hg.scale.setScalar(1.15); s.add(hg);
  const k = kid({ boca: 'o' }); k.position.set(0, 3.55, 0.6); k.scale.setScalar(0.62); k.userData.baseY = 3.55; s.add(k);
  const pages = []; for (let i = 0; i < 16; i++) { const pg = page(); s.add(pg); pages.push({ pg, a: i / 16 * Math.PI * 2, r: 3 + (i % 4) * 0.7, y: 1 + (i % 5) * 1.1, sp: 0.6 + (i % 3) * 0.25 }); }
  return { s, cam, update(t, p) {
    dolly(cam, t, p, new THREE.Vector3(0, 4.6, 16.5), new THREE.Vector3(0, 4.8, 14.5), new THREE.Vector3(0, 4.8, 0));
    pose(k, 'normal', t); pages.forEach(q => { const a = q.a + t * q.sp; q.pg.position.set(Math.cos(a) * q.r, q.y + Math.sin(t * 1.5 + q.a) * 0.4 + t * 0.15, Math.sin(a) * q.r * 0.6 - 0.5); q.pg.rotation.set(t * q.sp, a, t * 0.7); });
    const k2 = clamp(p); hg.userData.s1.scale.setScalar(1 - 0.5 * k2); hg.userData.s2.scale.setScalar(0.7 + 0.5 * k2);
  } };
};
B.planeta = (o) => {
  const franja = !!o.franja;
  const { s, cam } = baseScene(franja ? '#19c2b0' : '#7b3fe4', franja ? '#8ff0da' : '#c49bff', { hemiGround: franja ? '#2aa08f' : '#7b3fe4' });
  const gl = globe(2.3); gl.position.set(franja ? 0.6 : 0, franja ? 5.2 : 3.6, 0); s.add(gl);
  let bd = null; if (franja) { bd = band(2.32); bd.position.copy(gl.position); bd.rotation.set(0.35, 0, -0.5); s.add(bd); }
  const k = kid({ boca: franja ? 'sonrisa' : 'o' });
  if (franja) { k.position.set(-2.2, 0, 2); const stick = cyl(0.04, 0.04, 2.6, '#8a5a34'); stick.position.set(-1.1, 3.1, 1.9); stick.rotation.z = -0.9; s.add(stick); const fl = ground('#1aa593'); s.add(fl); }
  else { k.position.set(0, 5.85, 0.3); k.scale.setScalar(0.55); k.userData.baseY = 5.85; }
  s.add(k);
  const qs = []; if (!franja) [[-2.8, 6.5, '#ffd23f'], [2.9, 7.2, '#3fe0c5']].forEach(([x, y, c]) => { const q = qmark(c); q.position.set(x, y, 0.5); s.add(q); qs.push(q); });
  if (!franja) s.add(stars(40, 30, 2));
  return { s, cam, update(t, p) {
    if (franja) dolly(cam, t, p, new THREE.Vector3(0, 5.2, 20), new THREE.Vector3(-0.3, 5.0, 17.5), new THREE.Vector3(0, 5.2, 0));
    else dolly(cam, t, p, new THREE.Vector3(0, 5.0, 17), new THREE.Vector3(0, 5.2, 15), new THREE.Vector3(0, 5.6, 0));
    gl.rotation.y = t * 0.35; pose(k, franja ? 'senala' : 'cabeza', t);
    if (franja) { k.userData.arms[1].rotation.z = 2.2; }
    qs.forEach((q, i) => { q.position.y += Math.sin(t * 2 + i) * 0.004; q.rotation.y = Math.sin(t * 1.5 + i) * 0.5; });
  } };
};
B.playa = (o) => {
  const { s, cam } = baseScene('#2f9bff', '#c7f0ff');
  const sea = mesh(new THREE.CylinderGeometry(40, 40, 0.3, 64), mat('#27c4d8', { roughness: 0.25 })); sea.position.set(0, -0.2, -18); s.add(sea);
  const sand = mesh(new THREE.CylinderGeometry(14, 14, 0.5, 64), mat('#ffe3a3', { roughness: 0.95 })); sand.scale.set(1.3, 1, 0.7); sand.position.set(0, -0.15, 0); s.add(sand);
  [[-4.6, -2], [4.4, -2.6], [-6.5, -4]].forEach(([x, z]) => { const p = palm(); p.position.set(x, 0, z); s.add(p); });
  const um = new THREE.Group(); const pole = cyl(0.05, 0.05, 2.6, '#f4f4f4'); pole.position.y = 1.3; um.add(pole);
  const top = mesh(new THREE.ConeGeometry(1.6, 0.6, 12), mat('#ff5a5f')); top.position.y = 2.7; um.add(top); um.position.set(2.2, 0, 0.6); s.add(um);
  [[-3, 12.5, -10], [3.5, 14, -11]].forEach(([x, y, z]) => { const c = cloud(); c.position.set(x, y, z); c.scale.setScalar(1.6); s.add(c); });
  const chair = rbox(1.5, 0.15, 0.9, 0.05, '#2f6fe0'); chair.position.set(0, 0.45, 2.1); chair.rotation.x = -0.15; s.add(chair);
  const k = kid({ boca: 'sonrisa' }); k.position.set(0, 0.2, 2.2); s.add(k); k.userData.baseY = 0.2;
  const ph = phone(); ph.position.set(0.75, 2.55, 2.75); ph.rotation.set(-0.1, -0.35, 0.1); ph.scale.setScalar(0.8); s.add(ph);
  return { s, cam, update(t, p) {
    dolly(cam, t, p, new THREE.Vector3(0, 5.0, 19), new THREE.Vector3(0.3, 4.6, 16.5), new THREE.Vector3(0, 5.6, 0));
    pose(k, 'normal', t); k.userData.arms[1].rotation.set(-0.6, 0, 1.2); ph.position.y = 2.55 + Math.sin(t * 2) * 0.05;
  } };
};

let ESC = [];
window.preparar = async (spec) => {
  FONT = await new FontLoader().loadAsync('./node_modules/three/examples/fonts/helvetiker_bold.typeface.json');
  ESC = spec.escenas.map(e => ({ ...e, obj: B[e.tipo](e.opc || {}) }));
  return ESC.length;
};
window.renderAt = (t) => {
  let i = ESC.findIndex(e => t >= e.t0 && t < e.t1); if (i < 0) i = ESC.length - 1;
  const e = ESC[i]; const p = (t - e.t0) / Math.max(0.01, e.t1 - e.t0);
  e.obj.update(t - e.t0, p); renderer.render(e.obj.s, e.obj.cam); return i;
};
window.listo = true;
