// Scene models for the infusionsim view. Everything here is display: shapes, materials and poses.
// No number that enters a result is computed in this file.
import * as THREE from 'three';
import { RoundedBoxGeometry } from './vendor/RoundedBoxGeometry.js';
import { RoomEnvironment } from './vendor/RoomEnvironment.js';
import { edgeTable, triTable } from './vendor/MarchingCubes.js';

const V3 = THREE.Vector3;
const P = (o) => new THREE.MeshPhysicalMaterial(o);
const S = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.6, metalness: 0, ...o });
const mk = (g, m, cast = true, recv = true) => { const x = new THREE.Mesh(g, m); x.castShadow = cast; x.receiveShadow = recv; return x; };
const at = (m, x, y, z) => { m.position.set(x, y, z); return m; };
const clamp01 = (x) => Math.max(0, Math.min(1, x));
const sstep = (a, b, x) => { const t = clamp01((x - a) / (b - a)); return t * t * (3 - 2 * t); };

function tex(w, h, draw, o = {}) {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  Object.assign(t, o);
  return t;
}

export const MAT = {
  chrome: S('#e3e6ea', { metalness: 1, roughness: 0.14 }),
  steel: S('#b4bbc3', { metalness: 0.85, roughness: 0.38 }),
  paint: S('#a9b1b9', { metalness: 0.25, roughness: 0.5 }),
  abs: S('#f1f2ef', { roughness: 0.42 }),
  abs2: S('#f1f2ef', { roughness: 0.42, side: THREE.DoubleSide }),
  dark: S('#272d34', { roughness: 0.48 }),
  rubber: S('#2b2e31', { roughness: 0.92 }),
  film: () => P({ color: 0xffffff, transparent: true, opacity: 0.2, roughness: 0.07, clearcoat: 1, clearcoatRoughness: 0.06, side: THREE.DoubleSide, depthWrite: false }),
  liquid: () => P({ color: 0xffffff, transmission: 1, thickness: 0.006, ior: 1.33, roughness: 0.03, side: THREE.DoubleSide }),
};

// ------------------------------------------------------------------ light, room
export function setupLook(renderer, scene) {
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 0.92;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  const pm = new THREE.PMREMGenerator(renderer);
  scene.environment = pm.fromScene(new RoomEnvironment(), 0.03).texture;
  scene.environmentIntensity = 0.5;
  scene.background = new THREE.Color('#cfd5da');
  const key = new THREE.DirectionalLight(0xfff1dc, 3.6);
  key.position.set(-1.7, 3.4, 2.6);
  key.target.position.set(0.45, 0.7, -0.1);
  key.castShadow = true;
  key.shadow.mapSize.set(4096, 4096);
  const sc = key.shadow.camera;
  sc.left = -2.0; sc.right = 2.0; sc.top = 2.0; sc.bottom = -2.0; sc.near = 0.5; sc.far = 9;
  key.shadow.bias = -0.00025;
  key.shadow.normalBias = 0.0025;
  key.shadow.radius = 5;
  scene.add(key, key.target);
  const fill = new THREE.DirectionalLight(0xdfe9ff, 0.5);
  fill.position.set(2.5, 1.8, 1.5);
  scene.add(fill);
}

export function buildRoom(scene, xBed) {
  const floorTex = tex(512, 512, (c, w, h) => {
    c.fillStyle = '#cfcdc6'; c.fillRect(0, 0, w, h);
    for (let i = 0; i < 5200; i++) {
      const g = 150 + Math.random() * 90;
      c.fillStyle = `rgba(${g},${g - 4},${g - 12},${0.10 + Math.random() * 0.25})`;
      c.beginPath(); c.arc(Math.random() * w, Math.random() * h, 0.6 + Math.random() * 1.8, 0, 7); c.fill();
    }
  }, { wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping });
  floorTex.repeat.set(10, 10);
  const floor = mk(new THREE.PlaneGeometry(9, 9), S('#ffffff', { map: floorTex, roughness: 0.42 }), false, true);
  floor.rotation.x = -Math.PI / 2;
  floor.position.set(0.4, 0, 0.6);
  const wallM = S('#e9ece8', { roughness: 0.95 });
  const back = mk(new THREE.PlaneGeometry(9, 3.2), wallM, false, true);
  back.position.set(0.4, 1.6, -1.08);
  const left = mk(new THREE.PlaneGeometry(9, 3.2), wallM, false, true);
  left.rotation.y = Math.PI / 2;
  left.position.set(-2.4, 1.6, 0.6);
  const skirt = mk(new THREE.BoxGeometry(9, 0.1, 0.014), S('#b9bec4', { roughness: 0.6 }), false, true);
  skirt.position.set(0.4, 0.05, -1.073);
  const rail = mk(new THREE.BoxGeometry(9, 0.12, 0.022), S('#c9b79a', { roughness: 0.55 }), true, true);
  rail.position.set(0.4, 0.92, -1.068);
  // service panel above the bed head: sockets and two outlets, generic
  const panel = new THREE.Group();
  panel.add(mk(new RoundedBoxGeometry(1.3, 0.17, 0.06, 3, 0.012), S('#d5d9dd', { metalness: 0.5, roughness: 0.35 })));
  for (let i = 0; i < 4; i++) {
    const s = mk(new RoundedBoxGeometry(0.075, 0.075, 0.012, 2, 0.006), MAT.abs);
    s.position.set(-0.5 + i * 0.1, 0, 0.033);
    panel.add(s);
  }
  ['#f2f2f2', '#e2c64a'].forEach((col, i) => {
    const o = mk(new THREE.CylinderGeometry(0.026, 0.026, 0.03, 24), S(col, { roughness: 0.4 }));
    o.rotation.x = Math.PI / 2;
    o.position.set(0.28 + i * 0.13, 0, 0.04);
    panel.add(o);
  });
  panel.position.set(xBed + 0.22, 1.42, -1.05);
  scene.add(floor, back, left, skirt, rail, panel);
}

// ------------------------------------------------------------------ pole
export function buildPole() {
  const group = new THREE.Group();
  const HOOK_DX = 0.118, HOOK_DY = -0.014;
  for (let i = 0; i < 5; i++) {
    const a = i * Math.PI * 2 / 5 + 0.3;
    const leg = new THREE.Group();
    const arm = mk(new RoundedBoxGeometry(0.27, 0.02, 0.036, 2, 0.008), MAT.paint);
    arm.position.set(0.15, 0.062, 0);
    arm.rotation.z = -0.07;
    const stem = at(mk(new THREE.CylinderGeometry(0.007, 0.007, 0.03, 10), MAT.steel), 0.275, 0.04, 0);
    const fork = at(mk(new RoundedBoxGeometry(0.03, 0.03, 0.032, 2, 0.006), MAT.dark), 0.268, 0.034, 0);
    const wheel = mk(new THREE.CylinderGeometry(0.025, 0.025, 0.02, 24), MAT.rubber);
    wheel.rotation.x = Math.PI / 2;
    wheel.position.set(0.262, 0.025, 0);
    leg.add(arm, stem, fork, wheel);
    leg.rotation.y = a;
    group.add(leg);
  }
  group.add(at(mk(new THREE.CylinderGeometry(0.04, 0.05, 0.05, 28), MAT.paint), 0, 0.085, 0));
  const LOW = 1.05;
  group.add(at(mk(new THREE.CylinderGeometry(0.0127, 0.0127, LOW - 0.08, 20), MAT.chrome), 0, 0.08 + (LOW - 0.08) / 2, 0));
  group.add(at(mk(new THREE.CylinderGeometry(0.019, 0.019, 0.045, 20), MAT.dark), 0, LOW, 0));
  const knob = mk(new THREE.CylinderGeometry(0.016, 0.016, 0.014, 7), MAT.dark);
  knob.rotation.z = Math.PI / 2;
  knob.position.set(-0.034, LOW, 0);
  const knobStem = mk(new THREE.CylinderGeometry(0.004, 0.004, 0.03, 8), MAT.steel);
  knobStem.rotation.z = Math.PI / 2;
  knobStem.position.set(-0.02, LOW, 0);
  group.add(knob, knobStem);
  const upper = mk(new THREE.CylinderGeometry(0.0085, 0.0085, 1, 18), MAT.chrome);
  const head = new THREE.Group();
  head.add(mk(new THREE.CylinderGeometry(0.014, 0.014, 0.03, 18), MAT.chrome));
  const curve = new THREE.CatmullRomCurve3([
    new V3(0.008, 0.002, 0), new V3(0.05, 0.007, 0), new V3(0.092, 0.001, 0), new V3(HOOK_DX, HOOK_DY, 0),
    new V3(0.129, -0.004, 0), new V3(0.133, 0.012, 0), new V3(0.129, 0.025, 0),
  ]);
  const hookGeo = new THREE.TubeGeometry(curve, 40, 0.0035, 10, false);
  for (let i = 0; i < 4; i++) {
    const h = mk(hookGeo, MAT.chrome);
    h.rotation.y = i * Math.PI / 2;
    head.add(h);
    const tip = mk(new THREE.SphereGeometry(0.0045, 10, 8), MAT.chrome);
    tip.position.set(0.129 * Math.cos(i * Math.PI / 2), 0.025, -0.129 * Math.sin(i * Math.PI / 2));
    head.add(tip);
  }
  group.add(upper, head);
  // y: world height of the centre of the hook wire at its lowest point
  const setHook = (y) => {
    const top = y - HOOK_DY;
    head.position.y = top;
    upper.scale.y = Math.max(top - LOW, 0.01);
    upper.position.y = LOW + Math.max(top - LOW, 0.01) / 2;
  };
  return { group, setHook, HOOK_DX };
}

// ------------------------------------------------------------------ hanging scale (when the run has a load cell)
export function buildScale() {
  const group = new THREE.Group();           // origin: where the bag hangs; the pole hook is at y = height
  const height = 0.105;
  const body = mk(new RoundedBoxGeometry(0.046, 0.066, 0.02, 3, 0.006), MAT.dark);
  body.position.y = 0.052;
  const cv = document.createElement('canvas');
  cv.width = 256; cv.height = 96;
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace;
  const lcd = mk(new THREE.PlaneGeometry(0.036, 0.0135), new THREE.MeshBasicMaterial({ map: t }), false, false);
  lcd.position.set(0, 0.063, 0.0102);
  const ringM = MAT.steel;
  const top = mk(new THREE.TorusGeometry(0.0075, 0.0018, 8, 20), ringM);
  top.position.y = height - 0.0075 + 0.0035;
  const hook = mk(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([
    new V3(0, 0.02, 0), new V3(0, 0.008, 0), new V3(0.006, 0.0, 0), new V3(0.0, -0.005, 0), new V3(-0.007, 0.0, 0), new V3(-0.006, 0.007, 0),
  ]), 24, 0.0016, 8, false), ringM);
  group.add(body, lcd, top, hook);
  let last = '';
  const setReading = (g) => {
    const s = g === null || g === undefined ? '' : g.toFixed(1) + ' g';
    if (s === last) return;
    last = s;
    const c = cv.getContext('2d');
    c.fillStyle = '#b9c8b0'; c.fillRect(0, 0, 256, 96);
    c.fillStyle = '#1d2a1c'; c.font = '600 58px "Consolas", monospace'; c.textAlign = 'right';
    c.fillText(s, 244, 68);
    t.needsUpdate = true;
  };
  setReading(0);
  return { group, height, setReading };
}

// ------------------------------------------------------------------ bag
export function buildBag(v0, nominal) {
  const s = Math.cbrt(Math.max(v0, 30) / 115);
  const W = 0.086 * s, H = 0.132 * s, D = 0.032 * s, XC = -0.2 * W, Y0 = 0.024, YC = Y0 + H / 2;
  const group = new THREE.Group();          // origin: outlet of the spike port
  const NR = 18, NA = 72;
  const outline = (phi) => {
    const c = Math.cos(phi), sn = Math.sin(phi);
    return [Math.sign(c) * Math.pow(Math.abs(c), 0.4) * W / 2, Math.sign(sn) * Math.pow(Math.abs(sn), 0.4) * H / 2];
  };
  let fill = 1, level = 1;
  // half thickness of the bag at (x, y) relative to the centre of the film
  const thick = (xr, yr) => {
    const rho = Math.pow(Math.pow(Math.abs(2 * xr / W), 5) + Math.pow(Math.abs(2 * yr / H), 5), 0.2);
    const v = yr / H + 0.5;
    const shrink = 0.22 + 0.78 * (1 - sstep(level - 0.06, level + 0.10, v));
    return D / 2 * Math.pow(Math.max(0, 1 - Math.pow(rho, 2.6)), 0.6) * (0.78 + 0.42 * (1 - v)) * shrink * (0.5 + 0.5 * fill);
  };
  function pillow(rhoMax, ts, off, liquid) {
    const n = (NR + 1) * NA;
    const pos = new Float32Array(n * 2 * 3), idx = [];
    for (let side = 0; side < 2; side++) for (let i = 0; i < NR; i++) for (let a = 0; a < NA; a++) {
      const o = side * n, p = o + i * NA + a, q = o + i * NA + (a + 1) % NA, r = p + NA, t = q + NA;
      if (side === 0) idx.push(p, r, t, p, t, q); else idx.push(p, t, r, p, q, t);
    }
    if (liquid) for (let a = 0; a < NA; a++) {
      const p = NR * NA + a, q = NR * NA + (a + 1) % NA;
      idx.push(p, p + n, q + n, p, q + n, q);
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    geo.setIndex(idx);
    const set = () => {
      const yTop = Y0 + Math.max(level, 0.02) * H;
      for (let side = 0; side < 2; side++) for (let i = 0; i <= NR; i++) for (let a = 0; a < NA; a++) {
        const rho = rhoMax * i / NR, [ox, oy] = outline(a / NA * Math.PI * 2);
        const xr = rho * ox, yr = rho * oy;
        let y = YC + yr;
        if (liquid && y > yTop) y = yTop;
        const k = (side * n + i * NA + a) * 3;
        pos[k] = XC + xr; pos[k + 1] = y; pos[k + 2] = (side ? -1 : 1) * (off + ts * thick(xr, yr));
      }
      geo.attributes.position.needsUpdate = true;
      geo.computeVertexNormals();
      geo.computeBoundingSphere();
    };
    return { geo, set };
  }
  const film = pillow(1.07, 1, 0.0003, false), liq = pillow(0.985, 0.93, 0, true);
  const filmMesh = mk(film.geo, MAT.film(), false, false);
  filmMesh.renderOrder = 3;
  const liqMat = MAT.liquid();
  liqMat.thickness = 0.02;
  const liqMesh = mk(liq.geo, liqMat, true, false);
  // print on the front of the film
  const NX = 20, NY = 30, pw = 0.80 * W, ph = 0.84 * H;
  const printGeo = new THREE.PlaneGeometry(pw, ph, NX, NY);
  const printTex = tex(512, 800, (c, w, h) => {
    c.clearRect(0, 0, w, h);
    c.fillStyle = '#17366f'; c.textAlign = 'center';
    c.font = '700 54px Arial'; c.fillText('NaCl 0.9 %', w / 2, 120);
    c.font = '30px Arial'; c.fillText('Sodium chloride 9 g/L', w / 2, 168);
    c.font = '700 64px Arial'; c.fillText(`${Math.round(nominal)} mL`, w / 2, 262);
    c.font = '24px Arial';
    ['Solution for infusion', 'For intravenous use', 'Sterile, single use'].forEach((s2, i) => c.fillText(s2, w / 2, 316 + i * 32));
    c.textAlign = 'left'; c.font = '22px Arial'; c.lineWidth = 3; c.strokeStyle = '#17366f';
    for (let i = 0; i <= 4; i++) {
      const y = 700 - i * 150;
      c.beginPath(); c.moveTo(w - 70, y); c.lineTo(w - 20, y); c.stroke();
      if (i > 0 && i < 4) c.fillText(String(Math.round(nominal * (1 - i / 4))), w - 120, y + 8);
    }
    // sticker for the additive
    c.fillStyle = 'rgba(255,255,255,0.96)'; c.fillRect(40, 440, 330, 200);
    c.strokeStyle = '#c62828'; c.lineWidth = 6; c.strokeRect(43, 443, 324, 194);
    c.fillStyle = '#c62828'; c.font = '700 30px Arial'; c.fillText('DRUG ADDED', 58, 484);
    c.fillStyle = '#333'; c.font = '22px Arial';
    ['Drug ____________', 'Dose ____________', 'Date, time _______'].forEach((s2, i) => c.fillText(s2, 58, 528 + i * 38));
  });
  const printMesh = mk(printGeo, new THREE.MeshStandardMaterial({ map: printTex, transparent: true, roughness: 0.5, depthWrite: false }), false, false);
  printMesh.renderOrder = 4;
  const printBase = printGeo.attributes.position.array.slice();
  const setPrint = () => {
    const p = printGeo.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const xr = printBase[i * 3] - 0.02 * W, yr = printBase[i * 3 + 1];
      p.setXYZ(i, XC + xr, YC + yr, thick(xr, yr) + 0.0007);
    }
    p.needsUpdate = true;
    printGeo.computeVertexNormals();
  };
  // hanger tab
  const yTab = Y0 + H * 1.055;
  const sh = new THREE.Shape();
  const tw = 0.27 * W, th = 0.024;
  sh.moveTo(-tw, 0); sh.lineTo(tw, 0); sh.lineTo(tw, th - 0.006); sh.quadraticCurveTo(tw, th, tw - 0.006, th);
  sh.lineTo(-tw + 0.006, th); sh.quadraticCurveTo(-tw, th, -tw, th - 0.006); sh.lineTo(-tw, 0);
  const hole = new THREE.Path();
  hole.absarc(0, 0.012, 0.0052, 0, Math.PI * 2, true);
  sh.holes.push(hole);
  const tabM = MAT.film();
  tabM.opacity = 0.5;
  const tab = mk(new THREE.ExtrudeGeometry(sh, { depth: 0.0009, bevelEnabled: false }), tabM, false, false);
  tab.position.set(XC, yTab - 0.004, -0.00045);
  // ports
  const portM = MAT.film();
  portM.opacity = 0.42;
  const spikePort = at(mk(new THREE.CylinderGeometry(0.0049, 0.0049, Y0 + 0.006, 20, 1, true), portM, false, false), 0, (Y0 + 0.006) / 2, 0);
  const collar = mk(new THREE.TorusGeometry(0.0052, 0.0009, 8, 24), MAT.abs);
  collar.rotation.x = Math.PI / 2;
  collar.position.y = 0.003;
  const injPort = at(mk(new THREE.CylinderGeometry(0.0042, 0.0042, Y0, 20, 1, true), portM, false, false), -0.4 * W, 0.006 + Y0 / 2, 0);
  const injCap = at(mk(new THREE.CylinderGeometry(0.0056, 0.0056, 0.009, 20), S('#3f6fb0', { roughness: 0.6 })), -0.4 * W, 0.0045, 0);
  const boatM = S('#f4f6f8', { transparent: true, opacity: 0.78, roughness: 0.3 });
  const boat = at(mk(new RoundedBoxGeometry(0.66 * W, 0.013, 0.012, 3, 0.005), boatM, false, false), XC, Y0 + 0.002, 0);
  group.add(liqMesh, filmMesh, printMesh, tab, spikePort, collar, injPort, injCap, boat);
  let lastFill = -1;
  const update = (f, col) => {
    liqMesh.visible = f > 0.004;
    liqMat.color.copy(col);
    if (Math.abs(f - lastFill) < 0.003) return;
    lastFill = f;
    fill = clamp01(f);
    level = Math.pow(fill, 0.78);
    film.set(); liq.set(); setPrint();
  };
  update(1, new THREE.Color(0xffffff));
  return { group, update, hangX: XC, hangY: yTab + 0.008 + 0.0052 - 0.0035, W, H, top: yTab + th };
}

// ------------------------------------------------------------------ spike, drip chamber, drop sensor clip
// needle: the set drips from a thin metal needle (60 drops/mL sets); its radius is DD.microdrip_needle_radius_m
export function buildChamber(GEO, DD, needle = false) {
  const group = new THREE.Group();          // origin: the drip tip; tilt rotates this group
  const R = GEO.chamber_radius_m, HC = GEO.chamber_len_m, SL = GEO.spike_len_m;
  const NIP = 0.016;                         // taper and outlet nipple below the chamber
  // spike body (white), grip plate, vent, spike
  const rn = DD.microdrip_needle_radius_m || 0.6e-3;
  const body = new THREE.LatheGeometry((needle ? [[rn + 0.0002, 0.0024], [0.0026, 0.0024], [0.0030, 0.0035]] : [[0.0016, 0.0], [0.0021, 0.0035]]).concat([
    [R + 0.0016, 0.0035], [R + 0.0016, 0.0075], [0.0062, 0.0085], [0.0062, 0.013],
    [0.0118, 0.0135], [0.0118, 0.0158], [0.0058, 0.0165], [0.0052, SL - 0.012], [0.0031, SL - 0.008], [0.0029, SL + 0.012], [0.0004, SL + 0.024],
  ]).map(([x, y]) => new THREE.Vector2(x, y)), 36);
  const bodyMesh = mk(body, MAT.abs2);
  if (needle) bodyMesh.add(at(mk(new THREE.CylinderGeometry(rn, rn, 0.0034, 16, 1, true), S('#cfd4d9', { metalness: 0.9, roughness: 0.25, side: THREE.DoubleSide })), 0, 0.0017, 0));
  const vent = mk(new THREE.CylinderGeometry(0.003, 0.003, 0.011, 14), MAT.abs);
  vent.rotation.z = Math.PI / 2;
  vent.position.set(-0.0095, 0.024, 0);
  const ventCap = mk(new THREE.CylinderGeometry(0.0036, 0.0036, 0.004, 14), S('#3f6fb0', { roughness: 0.5 }));
  ventCap.rotation.z = Math.PI / 2;
  ventCap.position.set(-0.0165, 0.024, 0);
  // chamber wall
  const shellM = MAT.film();
  shellM.opacity = 0.17;
  const shell = mk(new THREE.LatheGeometry([
    [R + 0.0007, 0.0036], [R + 0.0007, -HC + 0.002], [R * 0.92, -HC - 0.003], [0.0036, -HC - 0.010], [0.0027, -HC - 0.012], [0.0027, -HC - NIP],
  ].map(([x, y]) => new THREE.Vector2(x, y)), 48), shellM, false, false);
  shell.renderOrder = 3;
  const filterM = S('#ffffff', { transparent: true, opacity: 0.55, roughness: 0.9 });
  const filter = at(mk(new THREE.CylinderGeometry(R * 0.6, R * 0.5, 0.0012, 24), filterM, false, false), 0, -HC - 0.0035, 0);
  // liquid: pool in the cylinder and the taper below it
  const poolM = MAT.liquid();
  poolM.thickness = 0.012;
  const pool = mk(new THREE.CylinderGeometry(R * 0.97, R * 0.97, 1, 40, 1, true), poolM, false, false);   // open: the surface below is its top
  // pool surface as a height field over the radius (display only): crater rim, rebound column and ripples
  const SR = 30, SS = 40, RW = R * 0.97;
  const surfPos = new Float32Array((SR + 1) * (SS + 1) * 3), surfIdx = [];
  for (let i = 0; i < SR; i++) for (let j = 0; j < SS; j++) {
    const a = i * (SS + 1) + j, b = a + SS + 1;
    surfIdx.push(a, a + 1, b, a + 1, b + 1, b);
  }
  const surfGeo = new THREE.BufferGeometry();
  surfGeo.setAttribute('position', new THREE.BufferAttribute(surfPos, 3));
  surfGeo.setIndex(surfIdx);
  const surface = mk(surfGeo, poolM, false, false);
  surface.frustumCulled = false;
  let surfFlat = false;
  // hOf(r): height above the mean level, or null for a flat surface. The area mean is removed, so the mean
  // level stays where the model puts it. Returns the removed mean.
  const setSurface = (hOf) => {
    if (!hOf && surfFlat) return 0;
    const hs = [], es = [];
    let sum = 0, wsum = 0;
    for (let i = 0; i <= SR; i++) {
      const r = RW * i / SR, h = hOf ? hOf(r) : 0, e = 1 - (i / SR) ** 6;      // e: the surface stays attached to the wall
      hs.push(h); es.push(e); sum += h * e * r; wsum += e * r;
    }
    const mean = sum / wsum;
    for (let i = 0; i <= SR; i++) for (let j = 0; j <= SS; j++) {
      const r = RW * i / SR, th = 2 * Math.PI * j / SS, o = (i * (SS + 1) + j) * 3;
      surfPos[o] = r * Math.cos(th); surfPos[o + 1] = (hs[i] - mean) * es[i]; surfPos[o + 2] = r * Math.sin(th);
    }
    surfGeo.attributes.position.needsUpdate = true;
    surfGeo.computeVertexNormals();
    surfFlat = !hOf;
    return mean;
  };
  setSurface(null);
  // air side of the impact crater, seen through the liquid; an opaque bright bowl of unit depth and radius
  const crater = mk(new THREE.LatheGeometry(Array.from({ length: 13 }, (_, i) => new THREE.Vector2(i / 12, -(1 - (i / 12) ** 2))), 32),
    S('#e4edf3', { roughness: 0.14, metalness: 0.85, side: THREE.DoubleSide }), false, false);
  crater.visible = false;
  const taper = mk(new THREE.LatheGeometry([
    [0, -HC], [R * 0.97, -HC], [R * 0.89, -HC - 0.003], [0.0031, -HC - 0.0098], [0.0022, -HC - 0.012], [0.0022, -HC - NIP], [0, -HC - NIP],
  ].map(([x, y]) => new THREE.Vector2(x, y)), 40), poolM, false, false);
  const ripple = new THREE.Mesh(new THREE.RingGeometry(0.72, 1, 40), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0, side: THREE.DoubleSide, depthWrite: false }));
  ripple.rotation.x = -Math.PI / 2;
  // drops
  const dropGeo = new THREE.SphereGeometry(1, 40, 28);
  const dropMat = P({ color: 0xffffff, transmission: 1, thickness: 0.004, ior: 1.33, roughness: 0.0 });
  const pendant = new THREE.Mesh(dropGeo, dropMat);
  const falling = [0, 1, 2].map(() => new THREE.Mesh(dropGeo, dropMat));
  const sats = [0, 1, 2].map(() => new THREE.Mesh(dropGeo, dropMat));          // satellite drops
  sats.forEach((m) => { m.visible = false; });
  // liquid that hangs on the tip (cap, hanging drop, neck, thread): a body of revolution whose radius over
  // the depth below the tip is set every frame (display only)
  const TP = 64, TS = 28;
  const tipPos = new Float32Array(TP * (TS + 1) * 3), tipIdx = [];
  for (let i = 0; i < TP - 1; i++) for (let j = 0; j < TS; j++) {
    const a = i * (TS + 1) + j, b = a + TS + 1;
    tipIdx.push(a, a + 1, b, a + 1, b + 1, b);
  }
  const tipGeo = new THREE.BufferGeometry();
  tipGeo.setAttribute('position', new THREE.BufferAttribute(tipPos, 3));
  tipGeo.setIndex(tipIdx);
  const tipLiquid = new THREE.Mesh(tipGeo, dropMat);
  tipLiquid.frustumCulled = false;
  tipLiquid.visible = false;
  // rOf(s): radius at depth s below the tip, bottom: lowest point of the liquid. Rings are denser near the bottom.
  const setTip = (rOf, bottom) => {
    for (let i = 0; i < TP; i++) {
      const s = bottom * Math.sin(0.5 * Math.PI * i / (TP - 1)), r = i === TP - 1 ? 0 : Math.max(rOf(s), 0);
      for (let j = 0; j <= TS; j++) {
        const th = 2 * Math.PI * j / TS, o = (i * (TS + 1) + j) * 3;
        tipPos[o] = r * Math.cos(th); tipPos[o + 1] = -s; tipPos[o + 2] = r * Math.sin(th);
      }
    }
    tipGeo.attributes.position.needsUpdate = true;
    tipGeo.computeVertexNormals();
  };
  // drop sensor: a clip behind the chamber with an emitter arm and a detector arm, open to the front
  const clip = new THREE.Group();
  const yMid = -(DD.ir_plane_depth_m[0] + DD.ir_plane_depth_m[1]) / 2;
  const back = mk(new RoundedBoxGeometry(R * 2 + 0.022, 0.03, 0.012, 3, 0.004), MAT.dark);
  back.position.set(0, yMid, -(R + 0.0085));
  const armG = new RoundedBoxGeometry(0.008, 0.03, R * 2 + 0.012, 3, 0.003);
  const armL = at(mk(armG, MAT.dark), -(R + 0.0062), yMid, -0.002);
  const armR = at(mk(armG, MAT.dark), R + 0.0062, yMid, -0.002);
  const led = new THREE.Mesh(new THREE.SphereGeometry(0.0013, 10, 8), new THREE.MeshBasicMaterial({ color: 0x35d06a }));
  led.position.set(-(R + 0.0062), yMid + 0.011, R + 0.0042);
  const cable = mk(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([
    new V3(0.008, yMid - 0.015, -(R + 0.009)), new V3(0.012, yMid - 0.04, -(R + 0.012)), new V3(0.006, yMid - 0.075, -(R + 0.006)),
  ]), 16, 0.0012, 6, false), MAT.rubber);
  clip.add(back, armL, armR, led, cable);
  const planes = DD.ir_plane_depth_m.map((d) => {
    const sheet = new THREE.Mesh(new THREE.BoxGeometry(R * 2.0, DD.ir_plane_thickness_m, R * 1.1),
      new THREE.MeshBasicMaterial({ color: 0xff2b2b, transparent: true, opacity: 0.12, depthWrite: false }));
    sheet.position.y = -d;
    const det = new THREE.Mesh(new THREE.BoxGeometry(0.0006, 0.0022, 0.004), S('#11161b', { emissive: 0x00ff66, emissiveIntensity: 0 }));
    det.position.set(R + 0.0019, -d, 0);
    const em = new THREE.Mesh(new THREE.BoxGeometry(0.0006, 0.0022, 0.004), S('#3a1114', { emissive: 0xff2b2b, emissiveIntensity: 0.9 }));
    em.position.set(-(R + 0.0019), -d, 0);
    clip.add(sheet, det, em);
    return { sheet, det, depth: d };
  });
  group.add(bodyMesh, vent, ventCap, filter, pool, taper, surface, crater, ripple, pendant, tipLiquid, ...falling, ...sats, clip, shell);
  return { group, pool, taper, ripple, pendant, falling, dropMat, poolM, planes, clip, outletY: -HC - NIP,
    surface, setSurface, crater, tipLiquid, setTip, sats };
}

// ------------------------------------------------------------------ roller clamp and pinch valve (origin on the tube, +y up the tube)
export function buildRegulator(kind) {
  const group = new THREE.Group();
  const lamp = new THREE.Mesh(new THREE.SphereGeometry(0.0016, 10, 8), new THREE.MeshBasicMaterial({ color: 0x2e7d32 }));
  if (kind === 'roller') {
    const L = 0.054;
    const sideShape = new THREE.Shape();
    sideShape.moveTo(-0.0075, -L / 2); sideShape.lineTo(0.0125, -L / 2); sideShape.lineTo(0.0145, -L / 2 + 0.006);
    sideShape.lineTo(0.0125, L / 2 - 0.004); sideShape.lineTo(0.004, L / 2); sideShape.lineTo(-0.0075, L / 2); sideShape.lineTo(-0.0075, -L / 2);
    const sideG = new THREE.ExtrudeGeometry(sideShape, { depth: 0.0016, bevelEnabled: false });
    [-0.0088, 0.0072].forEach((x) => {
      const m = mk(sideG, MAT.abs);
      m.rotation.y = -Math.PI / 2;            // shape x to +z, extrusion to -x
      m.position.set(x + 0.0016, 0, 0);
      group.add(m);
    });
    const ramp = mk(new THREE.BoxGeometry(0.016, L, 0.002), MAT.abs);
    ramp.position.set(0, 0, -0.0045);
    ramp.rotation.x = 0.045;
    const wheel = mk(new THREE.CylinderGeometry(0.0078, 0.0078, 0.0105, 26, 1), S('#3f7fd0', { roughness: 0.5, flatShading: true }));
    wheel.rotation.z = Math.PI / 2;
    wheel.position.set(0, -0.006, 0.0068);
    const axle = mk(new THREE.CylinderGeometry(0.0016, 0.0016, 0.019, 10), MAT.abs);
    axle.rotation.z = Math.PI / 2;
    axle.position.copy(wheel.position);
    lamp.visible = false;
    group.add(ramp, wheel, axle);
  } else {
    const body = mk(new RoundedBoxGeometry(0.036, 0.05, 0.026, 3, 0.005), MAT.dark);
    body.position.set(0, 0, -0.012);
    const jaw = mk(new RoundedBoxGeometry(0.018, 0.012, 0.012, 2, 0.002), S('#3b444e', { roughness: 0.4 }));
    jaw.position.set(0, 0, 0.004);
    const motor = mk(new THREE.CylinderGeometry(0.008, 0.008, 0.03, 20), MAT.steel);
    motor.rotation.z = Math.PI / 2;
    motor.position.set(0.03, 0, -0.014);
    lamp.position.set(-0.012, 0.018, 0.0015);
    group.add(body, jaw, motor);
  }
  group.add(lamp);
  return { group, lamp, labelOffset: new V3(0.02, 0, 0) };
}

// ------------------------------------------------------------------ volumetric pump on the pole (origin on the tube, in the door channel)
export function buildPump() {
  const group = new THREE.Group();
  const shellM = S('#e7ebee', { roughness: 0.38 });
  const body = mk(new RoundedBoxGeometry(0.16, 0.21, 0.11, 4, 0.014), shellM);
  body.position.set(-0.045, 0, -0.062);
  const channel = mk(new THREE.BoxGeometry(0.02, 0.212, 0.004), MAT.dark, false, true);
  channel.position.set(0, 0, -0.0068);
  const doorM = P({ color: '#8fa1b0', transparent: true, opacity: 0.42, roughness: 0.1, clearcoat: 1, depthWrite: false });
  const door = mk(new RoundedBoxGeometry(0.052, 0.2, 0.012, 3, 0.005), doorM, false, false);
  door.position.set(0, 0, 0.0035);
  door.renderOrder = 3;
  const latch = at(mk(new RoundedBoxGeometry(0.012, 0.05, 0.016, 2, 0.004), S('#5d6b78', { roughness: 0.4 })), 0.033, -0.02, 0.0);
  const cv = document.createElement('canvas');
  cv.width = 384; cv.height = 256;
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace;
  const bezel = at(mk(new RoundedBoxGeometry(0.084, 0.064, 0.004, 2, 0.003), MAT.dark, false, true), -0.078, 0.052, -0.0065);
  const screen = new THREE.Mesh(new THREE.PlaneGeometry(0.075, 0.05), new THREE.MeshBasicMaterial({ map: t }));
  screen.position.set(-0.078, 0.052, -0.0043);
  group.add(body, channel, door, latch, bezel, screen);
  const keyM = S('#cfd6dc', { roughness: 0.5 });
  for (let r = 0; r < 3; r++) for (let c = 0; c < 4; c++) {
    const col = r === 2 && c === 3 ? S('#3d9a57', { roughness: 0.5 }) : (r === 2 && c === 0 ? S('#c9483f', { roughness: 0.5 }) : keyM);
    group.add(at(mk(new RoundedBoxGeometry(0.015, 0.012, 0.004, 2, 0.002), col, false, true), -0.108 + c * 0.02, -0.005 - r * 0.018, -0.006));
  }
  const lamp = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.005, 0.003), new THREE.MeshBasicMaterial({ color: 0x2e7d32 }));
  lamp.position.set(-0.078, 0.094, -0.006);
  const handle = mk(new THREE.TorusGeometry(0.03, 0.006, 8, 20, Math.PI), shellM);
  handle.position.set(-0.045, 0.104, -0.062);
  // pole clamp
  const clampB = at(mk(new RoundedBoxGeometry(0.03, 0.07, 0.05, 2, 0.006), S('#5d6b78', { roughness: 0.45 })), -0.135, 0, -0.03);
  const screw = mk(new THREE.CylinderGeometry(0.012, 0.012, 0.014, 7), MAT.dark);
  screw.rotation.x = Math.PI / 2;
  screw.position.set(-0.135, 0, 0.022);
  group.add(lamp, handle, clampB, screw);
  let last = '';
  const setScreen = (state, rate, vol) => {
    const key = `${state}|${rate}|${vol === null ? '' : vol.toFixed(1)}`;
    if (key === last) return;
    last = key;
    const c = cv.getContext('2d');
    c.fillStyle = '#0c1a26'; c.fillRect(0, 0, 384, 256);
    c.fillStyle = state === 'stopped' ? '#ff6b5e' : (state === 'kvo' ? '#ffc04d' : '#7fe3a0');
    c.font = '600 30px "Segoe UI", Arial'; c.textAlign = 'left';
    c.fillText(state === 'stopped' ? 'STOPPED' : (state === 'kvo' ? 'KEEP VEIN OPEN' : 'RUNNING'), 20, 44);
    c.fillStyle = '#eaf3fa'; c.font = '700 84px "Segoe UI", Arial';
    c.fillText(String(rate), 20, 140);
    c.font = '30px "Segoe UI", Arial'; c.fillText('mL/h', 250, 140);
    c.fillStyle = '#9fb4c4'; c.font = '28px "Segoe UI", Arial';
    c.fillText(vol === null ? '' : `Volume ${vol.toFixed(1)} mL`, 20, 210);
    t.needsUpdate = true;
  };
  setScreen('run', 0, null);
  return { group, lamp, setScreen, labelOffset: new V3(0.04, 0.06, 0) };
}

// ------------------------------------------------------------------ low-cost roller pump (origin on the tube line, at the height of the rotor)
// Display only. The model describes this pump by a rate error, wear and the absence of pressure sensors
// (overlay_pump_lowcost.yaml); it has no rotor, no rollers and no housing. What is drawn is one plausible
// build: a stepper motor behind a rotor with three rollers that press the tube of the gravity set into a
// U-shaped track. The tube runs half a turn round the rotor. Every dimension here is a choice for the drawing.
export function buildLowcostPump(GEO) {
  const group = new THREE.Group();
  const od = GEO.tube_od_m, RT = 0.024, RB = 0.014, DX = 0.040;        // track radius, bend radius, rotor centre at x = -DX
  const ZF = -0.006;                                                    // front face of the housing
  const shellM = S('#dde1e4', { roughness: 0.72 });
  const body = at(mk(new RoundedBoxGeometry(0.106, 0.158, 0.05, 4, 0.008), shellM), -0.0455, -0.027, ZF - 0.025);
  // U-shaped track that the rollers press the tube against
  const ri = RT + od / 2 + 0.0003, ro = ri + 0.006, x1 = 0.014;
  const track = new THREE.Shape();
  track.moveTo(x1, ro);
  track.absarc(0, 0, ro, Math.PI / 2, 1.5 * Math.PI, false);
  track.lineTo(x1, -ro); track.lineTo(x1, -ri);
  track.absarc(0, 0, ri, 1.5 * Math.PI, Math.PI / 2, true);
  track.lineTo(x1, ri); track.lineTo(x1, ro);
  const trackMesh = at(mk(new THREE.ExtrudeGeometry(track, { depth: 0.0105, bevelEnabled: false, curveSegments: 40 }), S('#c9ced3', { roughness: 0.6 })), -DX, 0, ZF);
  // rotor: hub, three arms, three rollers
  const rotor = new THREE.Group();
  rotor.position.set(-DX, 0, ZF);
  const rr = 0.0055, rc = RT + 0.0004 - rr;                             // roller radius, radius of the roller centres
  const hub = mk(new THREE.CylinderGeometry(0.0085, 0.0085, 0.0072, 28), MAT.dark);
  hub.rotation.x = Math.PI / 2; hub.position.z = 0.0046;
  const cap = mk(new THREE.CylinderGeometry(0.003, 0.003, 0.0014, 6), MAT.steel);
  cap.rotation.x = Math.PI / 2; cap.position.z = 0.0088;
  rotor.add(hub, cap);
  for (let i = 0; i < 3; i++) {
    const a = i * 2 * Math.PI / 3;
    const armM = mk(new RoundedBoxGeometry(rc, 0.0058, 0.0026, 2, 0.001), MAT.dark);
    armM.position.set(0.5 * rc * Math.cos(a), 0.5 * rc * Math.sin(a), 0.0075);
    armM.rotation.z = a;
    const roller = mk(new THREE.CylinderGeometry(rr, rr, 0.0078, 24), S('#eef0f1', { roughness: 0.35 }));
    roller.rotation.x = Math.PI / 2;
    roller.position.set(rc * Math.cos(a), rc * Math.sin(a), 0.0042);
    const pin = mk(new THREE.CylinderGeometry(0.0013, 0.0013, 0.0096, 10), MAT.steel);
    pin.rotation.x = Math.PI / 2;
    pin.position.set(rc * Math.cos(a), rc * Math.sin(a), 0.0048);
    rotor.add(armM, roller, pin);
  }
  // clear cover over the head, held by four screws
  const coverM = P({ color: '#9fb0bf', transparent: true, opacity: 0.3, roughness: 0.08, clearcoat: 1, depthWrite: false });
  const cover = at(mk(new RoundedBoxGeometry(0.074, 0.078, 0.0024, 3, 0.001), coverM, false, false), -DX - 0.004, 0, ZF + 0.0122);
  cover.renderOrder = 3;
  group.add(body, trackMesh, rotor, cover);
  [[-0.036, 0.035], [0.028, 0.035], [-0.036, -0.035], [0.028, -0.035]].forEach(([x, y]) => {
    const post = mk(new THREE.CylinderGeometry(0.0022, 0.0022, 0.0125, 10), MAT.steel);
    post.rotation.x = Math.PI / 2;
    post.position.set(-DX - 0.004 + x, y, ZF + 0.0062);
    const headS = mk(new THREE.CylinderGeometry(0.0034, 0.0034, 0.0016, 6), MAT.steel);
    headS.rotation.x = Math.PI / 2;
    headS.position.set(-DX - 0.004 + x, y, ZF + 0.0142);
    group.add(post, headS);
  });
  // stepper motor behind the rotor
  const motor = at(mk(new RoundedBoxGeometry(0.042, 0.042, 0.034, 2, 0.003), MAT.dark), -DX, 0, ZF - 0.05 - 0.017);
  const motorEnd = at(mk(new RoundedBoxGeometry(0.042, 0.042, 0.006, 2, 0.002), MAT.steel), -DX, 0, ZF - 0.05 - 0.037);
  group.add(motor, motorEnd);
  // small display, knob, lamp
  const cv = document.createElement('canvas');
  cv.width = 320; cv.height = 176;
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace;
  const bezel = at(mk(new RoundedBoxGeometry(0.056, 0.034, 0.003, 2, 0.002), MAT.dark, false, true), -0.058, -0.070, ZF + 0.0008);
  const screen = new THREE.Mesh(new THREE.PlaneGeometry(0.05, 0.0275), new THREE.MeshBasicMaterial({ map: t }));
  screen.position.set(-0.058, -0.070, ZF + 0.0025);
  const knob = mk(new THREE.CylinderGeometry(0.0085, 0.0095, 0.011, 28), S('#3b444e', { roughness: 0.45 }));
  knob.rotation.x = Math.PI / 2;
  knob.position.set(-0.014, -0.070, ZF + 0.0055);
  const mark = at(mk(new THREE.BoxGeometry(0.0012, 0.006, 0.0006), S('#e9edf0', { roughness: 0.5 }), false, false), -0.014, -0.0665, ZF + 0.0112);
  const lamp = new THREE.Mesh(new THREE.CylinderGeometry(0.0022, 0.0022, 0.0016, 12), new THREE.MeshBasicMaterial({ color: 0x2e7d32 }));
  lamp.rotation.x = Math.PI / 2;
  lamp.position.set(-0.014, -0.090, ZF + 0.0008);
  // pole clamp
  const clampB = at(mk(new RoundedBoxGeometry(0.062, 0.06, 0.054, 2, 0.006), S('#5d6b78', { roughness: 0.45 })), -0.126, -0.02, -0.014);
  const screw = mk(new THREE.CylinderGeometry(0.011, 0.011, 0.014, 7), MAT.dark);
  screw.rotation.x = Math.PI / 2;
  screw.position.set(-0.135, -0.02, 0.02);
  group.add(bezel, screen, knob, mark, lamp, clampB, screw);
  let last = '';
  const setScreen = (state, rate, vol) => {
    const key = `${state}|${rate}|${vol === null ? '' : vol.toFixed(1)}`;
    if (key === last) return;
    last = key;
    const c = cv.getContext('2d');
    c.fillStyle = '#05080b'; c.fillRect(0, 0, 320, 176);
    c.fillStyle = state === 'stopped' ? '#ff8a7a' : '#bfe9ff';
    c.font = '600 26px "Consolas", "Courier New", monospace'; c.textAlign = 'left';
    c.fillText(state === 'stopped' ? 'STOP' : (state === 'kvo' ? 'KVO' : 'RUN'), 14, 34);
    c.fillStyle = '#eaf6ff'; c.font = '700 70px "Consolas", "Courier New", monospace';
    c.fillText(String(rate), 14, 108);
    c.font = '26px "Consolas", "Courier New", monospace'; c.fillText('mL/h', 226, 108);
    c.fillStyle = '#8fb3c7';
    c.fillText(vol === null ? '' : `${vol.toFixed(1)} mL`, 14, 156);
    t.needsUpdate = true;
  };
  setScreen('run', 0, null);
  // centre line of the tube through the head, in scene coordinates for a rotor at height yp: down the tube
  // line, into the track, half a turn round the rotor, out and down again
  const reach = RT + RB, halfLen = Math.PI * RB / 2 + (DX - RB) + Math.PI * RT / 2;
  const tubePath = (yp) => {
    const pts = [];
    for (let i = 0; i <= 4; i++) { const a = -i * Math.PI / 8; pts.push(new V3(-RB + RB * Math.cos(a), yp + reach + RB * Math.sin(a), 0)); }
    pts.push(new V3(-(RB + DX) / 2, yp + RT, 0));
    for (let i = 0; i <= 12; i++) { const a = Math.PI / 2 + i * Math.PI / 12; pts.push(new V3(-DX + RT * Math.cos(a), yp + RT * Math.sin(a), 0)); }
    pts.push(new V3(-(RB + DX) / 2, yp - RT, 0));
    for (let i = 0; i <= 4; i++) { const a = Math.PI / 2 - i * Math.PI / 8; pts.push(new V3(-RB + RB * Math.cos(a), yp - reach + RB * Math.sin(a), 0)); }
    return pts;
  };
  // liquid moved by one turn of the drawn rotor: lumen area times the length of the track circle (display only)
  const volPerTurn = Math.PI * (GEO.tube_id_m / 2) ** 2 * 2 * Math.PI * RT;
  const setRotor = (angle) => { rotor.rotation.z = angle; };
  return { group, lamp, setScreen, setRotor, tubePath, reach, halfLen, volPerTurn, labelOffset: new V3(0.012, 0.062, 0) };
}

// ------------------------------------------------------------------ hanging tube: catenary of a given length between two points
export function catenaryPoints(A, B, L, n, yMin) {
  const dx = B.x - A.x, dz = B.z - A.z, d = Math.max(Math.hypot(dx, dz), 1e-4), h = B.y - A.y;
  L = Math.max(L, Math.hypot(d, h) * 1.02);
  const r = Math.sqrt(L * L - h * h) / d;
  let lo = 1e-4, hi = 40;
  for (let i = 0; i < 60; i++) { const u = (lo + hi) / 2; if (Math.sinh(u) / u < r) lo = u; else hi = u; }
  const a = d / (2 * (lo + hi) / 2);
  const x0 = d / 2 - a * Math.atanh(h / L), c = -a * Math.cosh(x0 / a), s0 = Math.sinh(x0 / a);
  const out = [];
  for (let i = 0; i <= n; i++) {
    const x = x0 + a * Math.asinh(L * i / n / a - s0);
    const y = a * Math.cosh((x - x0) / a) + c;
    out.push(new V3(A.x + dx * x / d, Math.max(A.y + y, yMin), A.z + dz * x / d));
  }
  return out;
}

// ------------------------------------------------------------------ implicit surfaces (arm, hand, head) and their meshes
const smin = (a, b, k) => { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * k * 0.25; };
function cone(px, py, pz, a, b, ra, rb, fy = 1) {
  const bax = b[0] - a[0], bay = (b[1] - a[1]) / fy, baz = b[2] - a[2];
  const pax = px - a[0], pay = (py - a[1]) / fy, paz = pz - a[2];
  let t = (pax * bax + pay * bay + paz * baz) / (bax * bax + bay * bay + baz * baz);
  t = t < 0 ? 0 : (t > 1 ? 1 : t);
  const dx = pax - bax * t, dy = pay - bay * t, dz = paz - baz * t;
  return (Math.sqrt(dx * dx + dy * dy + dz * dz) - (ra + (rb - ra) * t)) * Math.min(1, fy);
}
function ell(px, py, pz, c, r) {
  const x = (px - c[0]) / r[0], y = (py - c[1]) / r[1], z = (pz - c[2]) / r[2];
  const k0 = Math.sqrt(x * x + y * y + z * z);
  const k1 = Math.sqrt(x * x / (r[0] * r[0]) + y * y / (r[1] * r[1]) + z * z / (r[2] * r[2]));
  return k1 > 1e-9 ? k0 * (k0 - 1) / k1 : -Math.min(r[0], r[1], r[2]);
}
function hash3(i, j, k) { let n = (i * 374761393 + j * 668265263 + k * 1274126177) | 0; n = (n ^ (n >>> 13)) * 1274126177 | 0; return ((n ^ (n >>> 16)) >>> 0) / 4294967295; }
function noise3(x, y, z) {
  const i = Math.floor(x), j = Math.floor(y), k = Math.floor(z), u = x - i, v = y - j, w = z - k;
  const f = (t) => t * t * (3 - 2 * t), a = f(u), b = f(v), c = f(w);
  const L = (p, q, t) => p + (q - p) * t;
  return L(L(L(hash3(i, j, k), hash3(i + 1, j, k), a), L(hash3(i, j + 1, k), hash3(i + 1, j + 1, k), a), b),
    L(L(hash3(i, j, k + 1), hash3(i + 1, j, k + 1), a), L(hash3(i, j + 1, k + 1), hash3(i + 1, j + 1, k + 1), a), b), c);
}
function gradient(f, x, y, z, e) {
  const gx = f(x + e, y, z) - f(x - e, y, z), gy = f(x, y + e, z) - f(x, y - e, z), gz = f(x, y, z + e) - f(x, y, z - e);
  const l = Math.hypot(gx, gy, gz) || 1;
  return [gx / l, gy / l, gz / l];
}
// marching cubes over a box; f > 0 outside. colour(x, y, z, n, out) fills out[0..2] with linear rgb
function polygonise(f, lo, hi, h, colour) {
  const nx = Math.round((hi[0] - lo[0]) / h) + 1, ny = Math.round((hi[1] - lo[1]) / h) + 1, nz = Math.round((hi[2] - lo[2]) / h) + 1;
  const fld = new Float32Array(nx * ny * nz);
  let q = 0;
  for (let k = 0; k < nz; k++) { const z = lo[2] + k * h; for (let j = 0; j < ny; j++) { const y = lo[1] + j * h; for (let i = 0; i < nx; i++) fld[q++] = f(lo[0] + i * h, y, z); } }
  const pos = [], idx = [], map = new Map(), el = new Int32Array(12), yd = nx, zd = nx * ny;
  const vtx = (qq, axis, i, j, k, a, b) => {
    const key = qq * 3 + axis;
    let id = map.get(key);
    if (id === undefined) {
      const t = a / (a - b);
      id = pos.length / 3;
      pos.push(lo[0] + (i + (axis === 0 ? t : 0)) * h, lo[1] + (j + (axis === 1 ? t : 0)) * h, lo[2] + (k + (axis === 2 ? t : 0)) * h);
      map.set(key, id);
    }
    return id;
  };
  for (let k = 0; k < nz - 1; k++) for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) {
    q = i + nx * (j + ny * k);
    const f0 = fld[q], f1 = fld[q + 1], f2 = fld[q + yd], f3 = fld[q + 1 + yd], f4 = fld[q + zd], f5 = fld[q + 1 + zd], f6 = fld[q + yd + zd], f7 = fld[q + 1 + yd + zd];
    let ci = 0;
    if (f0 < 0) ci |= 1; if (f1 < 0) ci |= 2; if (f2 < 0) ci |= 8; if (f3 < 0) ci |= 4;
    if (f4 < 0) ci |= 16; if (f5 < 0) ci |= 32; if (f6 < 0) ci |= 128; if (f7 < 0) ci |= 64;
    const bits = edgeTable[ci];
    if (!bits) continue;
    if (bits & 1) el[0] = vtx(q, 0, i, j, k, f0, f1);
    if (bits & 2) el[1] = vtx(q + 1, 1, i + 1, j, k, f1, f3);
    if (bits & 4) el[2] = vtx(q + yd, 0, i, j + 1, k, f2, f3);
    if (bits & 8) el[3] = vtx(q, 1, i, j, k, f0, f2);
    if (bits & 16) el[4] = vtx(q + zd, 0, i, j, k + 1, f4, f5);
    if (bits & 32) el[5] = vtx(q + 1 + zd, 1, i + 1, j, k + 1, f5, f7);
    if (bits & 64) el[6] = vtx(q + yd + zd, 0, i, j + 1, k + 1, f6, f7);
    if (bits & 128) el[7] = vtx(q + zd, 1, i, j, k + 1, f4, f6);
    if (bits & 256) el[8] = vtx(q, 2, i, j, k, f0, f4);
    if (bits & 512) el[9] = vtx(q + 1, 2, i + 1, j, k, f1, f5);
    if (bits & 1024) el[10] = vtx(q + 1 + yd, 2, i + 1, j + 1, k, f3, f7);
    if (bits & 2048) el[11] = vtx(q + yd, 2, i, j + 1, k, f2, f6);
    for (let t = ci * 16; triTable[t] !== -1; t += 3) idx.push(el[triTable[t]], el[triTable[t + 1]], el[triTable[t + 2]]);
  }
  const n = pos.length / 3, nor = new Float32Array(n * 3), col = colour ? new Float32Array(n * 3) : null, out = [0, 0, 0];
  for (let i = 0; i < n; i++) {
    const g = gradient(f, pos[i * 3], pos[i * 3 + 1], pos[i * 3 + 2], h * 0.6);
    nor[i * 3] = g[0]; nor[i * 3 + 1] = g[1]; nor[i * 3 + 2] = g[2];
    if (col) { colour(pos[i * 3], pos[i * 3 + 1], pos[i * 3 + 2], g, out); col[i * 3] = out[0]; col[i * 3 + 1] = out[1]; col[i * 3 + 2] = out[2]; }
  }
  for (let t = 0; t < idx.length; t += 3) {           // outward winding
    const a = idx[t] * 3, b = idx[t + 1] * 3, c = idx[t + 2] * 3;
    const ux = pos[b] - pos[a], uy = pos[b + 1] - pos[a + 1], uz = pos[b + 2] - pos[a + 2];
    const vx = pos[c] - pos[a], vy = pos[c + 1] - pos[a + 1], vz = pos[c + 2] - pos[a + 2];
    const d = (uy * vz - uz * vy) * (nor[a] + nor[b] + nor[c]) + (uz * vx - ux * vz) * (nor[a + 1] + nor[b + 1] + nor[c + 1]) + (ux * vy - uy * vx) * (nor[a + 2] + nor[b + 2] + nor[c + 2]);
    if (d < 0) { const s = idx[t + 1]; idx[t + 1] = idx[t + 2]; idx[t + 2] = s; }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
  if (col) geo.setAttribute('color', new THREE.BufferAttribute(col, 3));
  geo.setIndex(idx);
  return geo;
}
// move a point along dir (unit) until it lies on f = 0
function march(f, p, dir, maxDist = 0.12) {
  let t = 0;
  for (let i = 0; i < 80; i++) {
    const d = f(p[0] + dir[0] * t, p[1] + dir[1] * t, p[2] + dir[2] * t);
    if (d < 2e-5) return [p[0] + dir[0] * t, p[1] + dir[1] * t, p[2] + dir[2] * t];
    t += d * 0.85;
    if (t > maxDist) return null;
  }
  return [p[0] + dir[0] * t, p[1] + dir[1] * t, p[2] + dir[2] * t];
}
// a sheet lying on the surface f: pts[j][i] = start point above the surface, moved along dir, lifted by off
function sheet(f, grid, dir, off) {
  const nv = grid.length, nu = grid[0].length, pos = [], uv = [], idx = [];
  for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) {
    let p = march(f, grid[j][i], dir) || grid[j][i];
    const g = gradient(f, p[0], p[1], p[2], 4e-4);
    pos.push(p[0] + g[0] * off, p[1] + g[1] * off, p[2] + g[2] * off);
    uv.push(i / (nu - 1), j / (nv - 1));
  }
  for (let j = 0; j < nv - 1; j++) for (let i = 0; i < nu - 1; i++) {
    const a = j * nu + i;
    idx.push(a, a + nu, a + 1, a + 1, a + nu, a + nu + 1);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geo.setIndex(idx);
  geo.computeVertexNormals();
  return geo;
}

// ------------------------------------------------------------------ patient, bed
// Coordinates of the patient group: origin at the cannula site on the back of the right hand with the arm at
// rest; x across the bed (the pole side is -x), y up, z from head (-z) to feet (+z).
const YB = -0.020;                    // top of the blanket under the arm
const YM = -0.036;                    // top of the mattress
const ELB = [0.020, 0.0035, -0.215], WR = [0.001, -0.0062, -0.045], MID = [0.012, 0.003, -0.150], SHO = [0.078, 0.03, -0.41];
const FINGERS = [   // base of the metacarpal, knuckle, spread (deg), lengths, radii, flexion (deg, cumulative)
  [[0.0125, -0.0098, -0.034], [0.0225, -0.0070, 0.0300], 8, [0.022, 0.0135, 0.011], [0.0063, 0.0057, 0.0051, 0.0044], [4, 12, 23]],
  [[0.0042, -0.0094, -0.035], [0.0072, -0.0060, 0.0345], 1.5, [0.025, 0.0155, 0.012], [0.0065, 0.0059, 0.0052, 0.0045], [3, 10, 21]],
  [[-0.0042, -0.0098, -0.035], [-0.0078, -0.0068, 0.0312], -5.5, [0.023, 0.0145, 0.012], [0.0061, 0.0055, 0.0049, 0.0043], [4, 11, 22]],
  [[-0.0122, -0.0104, -0.034], [-0.0218, -0.0086, 0.0240], -14, [0.017, 0.0105, 0.010], [0.0053, 0.0048, 0.0043, 0.0038], [5, 13, 23]],
].map(([base, mcp, yaw, len, rad, pitch]) => {
  const j = [mcp];
  let p = mcp;
  for (let i = 0; i < 3; i++) {
    const a = pitch[i] * Math.PI / 180, y = yaw * Math.PI / 180;
    p = [p[0] + Math.sin(y) * Math.cos(a) * len[i], p[1] - Math.sin(a) * len[i], p[2] + Math.cos(y) * Math.cos(a) * len[i]];
    j.push(p);
  }
  return { base, j, rad };
});
const THUMB = { j: [[0.0195, -0.0122, -0.031], [0.0352, -0.0128, -0.008], [0.0440, -0.0136, 0.011], [0.0478, -0.0146, 0.0265]], rad: [0.0096, 0.0073, 0.0062, 0.0052] };

function fingersD(x, y, z) {
  let d = 1e9;
  for (let n = 0; n < 4; n++) {
    const F = FINGERS[n], j = F.j, r = F.rad;
    let df = cone(x, y, z, j[0], j[1], r[0], r[1]);
    df = smin(df, cone(x, y, z, j[1], j[2], r[1], r[2]), 0.002);
    df = smin(df, cone(x, y, z, j[2], j[3], r[2], r[3]), 0.002);
    df = smin(df, ell(x, y, z, j[1], [r[1] + 0.00025, r[1] + 0.0001, r[1] + 0.0002]), 0.003);
    if (df < d) d = df;
  }
  const j = THUMB.j, r = THUMB.rad;
  let dt = cone(x, y, z, j[0], j[1], r[0], r[1]);
  dt = smin(dt, cone(x, y, z, j[1], j[2], r[1], r[2]), 0.003);
  dt = smin(dt, cone(x, y, z, j[2], j[3], r[2], r[3]), 0.002);
  return Math.min(d, dt);
}
function palmD(x, y, z) {
  let d = ell(x, y, z, [0.0005, -0.0092, -0.002], [0.0275, 0.0089, 0.036]);
  for (let n = 0; n < 4; n++) d = smin(d, cone(x, y, z, FINGERS[n].base, FINGERS[n].j[0], 0.0078, 0.0068, 0.9), 0.006);
  d = smin(d, ell(x, y, z, [0.0185, -0.0122, -0.019], [0.0125, 0.0082, 0.019]), 0.006);
  d = smin(d, ell(x, y, z, [-0.0175, -0.0116, -0.02], [0.0098, 0.0083, 0.02]), 0.006);
  return d;
}
function forearmD(x, y, z) {
  return smin(cone(x, y, z, WR, MID, 0.0195, 0.0268, 0.70), cone(x, y, z, MID, ELB, 0.0268, 0.0268, 0.88), 0.014);
}
function armD(x, y, z) {
  let d = smin(palmD(x, y, z), fingersD(x, y, z), 0.0042);
  d = smin(d, cone(x, y, z, WR, [0.0005, -0.0088, -0.022], 0.0195, 0.0215, 0.66), 0.009);
  return smin(d, forearmD(x, y, z), 0.008);
}
const VEINS = [
  [[-0.005, 0.031], [-0.001, 0.012], [0.0, -0.004], [0.003, -0.028], [0.006, -0.047]],
  [[0.012, 0.024], [0.008, 0.004], [0.004, -0.022]],
  [[-0.016, 0.016], [-0.012, -0.008], [-0.006, -0.036], [-0.004, -0.06]],
];
function distPoly(x, z, pl) {
  let best = 1e9;
  for (let i = 0; i < pl.length - 1; i++) {
    const ax = pl[i][0], az = pl[i][1], bx = pl[i + 1][0] - ax, bz = pl[i + 1][1] - az;
    const t = clamp01(((x - ax) * bx + (z - az) * bz) / (bx * bx + bz * bz));
    best = Math.min(best, Math.hypot(x - ax - bx * t, z - az - bz * t));
  }
  return best;
}
const SKIN = new THREE.Color('#d49c7a'), SKIN_RED = new THREE.Color('#c97a66'), SKIN_PALE = new THREE.Color('#e6bca2'), VEIN = new THREE.Color('#8c9cab');
const REDPTS = [];
FINGERS.forEach((F) => { REDPTS.push([...F.j[0], 0.55, 0.0065], [...F.j[1], 0.5, 0.0055], [...F.j[2], 0.4, 0.0045], [...F.j[3], 0.5, 0.005]); });
REDPTS.push([...THUMB.j[1], 0.45, 0.007], [...THUMB.j[2], 0.45, 0.006], [...THUMB.j[3], 0.5, 0.005], [...ELB, 0.4, 0.02]);
function skinColour(x, y, z, n, out) {
  let r = SKIN.r, g = SKIN.g, b = SKIN.b, red = 0;
  for (const p of REDPTS) {
    const d2 = (x - p[0]) ** 2 + (y - p[1]) ** 2 + (z - p[2]) ** 2;
    red = Math.max(red, p[3] * Math.exp(-d2 / (p[4] * p[4])));
  }
  if (n[1] < 0) { const w = 0.5 * clamp01(-n[1]); r += (SKIN_PALE.r - r) * w; g += (SKIN_PALE.g - g) * w; b += (SKIN_PALE.b - b) * w; }
  r += (SKIN_RED.r - r) * red; g += (SKIN_RED.g - g) * red; b += (SKIN_RED.b - b) * red;
  if (n[1] > 0.4 && z > -0.07 && z < 0.035) {
    let w = 0;
    for (const v of VEINS) w = Math.max(w, Math.exp(-((distPoly(x, z, v) / 0.0015) ** 2)));
    w *= 0.34 * sstep(0.4, 0.8, n[1]);
    r += (VEIN.r - r) * w; g += (VEIN.g - g) * w; b += (VEIN.b - b) * w;
  }
  const m = 1 + 0.07 * (noise3(x * 150, y * 150, z * 150) - 0.5) + 0.05 * (noise3(x * 45, y * 45, z * 45) - 0.5);
  out[0] = r * m; out[1] = g * m; out[2] = b * m;
}
const skinMat = () => P({ vertexColors: true, roughness: 0.56, sheen: 0.5, sheenRoughness: 0.5, sheenColor: new THREE.Color('#ffb59a'), clearcoat: 0.04, clearcoatRoughness: 0.6 });

function ringBand(f, z0, z1, a0, a1, na, off, centre) {
  const grid = [];
  for (let j = 0; j < 3; j++) {
    const z = z0 + (z1 - z0) * j / 2, c = centre(z), row = [];
    for (let i = 0; i <= na; i++) {
      const a = a0 + (a1 - a0) * i / na, dir = [-Math.cos(a), -Math.sin(a), 0];
      const p = march(f, [c[0] + Math.cos(a) * 0.06, c[1] + Math.sin(a) * 0.06, z], dir) || [c[0], c[1], z];
      const g = gradient(f, p[0], p[1], p[2], 4e-4);
      row.push([p[0] + g[0] * off, p[1] + g[1] * off, p[2] + g[2] * off]);
    }
    grid.push(row);
  }
  const pos = [], uv = [], idx = [], nu = na + 1;
  grid.forEach((row, j) => row.forEach((p, i) => { pos.push(...p); uv.push(i / na, j / 2); }));
  for (let j = 0; j < 2; j++) for (let i = 0; i < na; i++) { const a = j * nu + i; idx.push(a, a + 1, a + nu, a + 1, a + nu + 1, a + nu); }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geo.setIndex(idx);
  geo.computeVertexNormals();
  return geo;
}

function buildArm(GEO) {
  const shoulder = new THREE.Group(), elbow = new THREE.Group();
  shoulder.position.set(...SHO);
  elbow.position.set(ELB[0] - SHO[0], ELB[1] - SHO[1], ELB[2] - SHO[2]);
  shoulder.add(elbow);
  const skin = skinMat();
  const fore = new THREE.Group();            // rest coordinates of the patient group, moved to the elbow
  fore.position.set(-ELB[0], -ELB[1], -ELB[2]);
  elbow.add(fore);
  const ZCUT = -0.050;
  fore.add(mk(polygonise(armD, [-0.046, -0.030, ZCUT], [0.062, 0.018, 0.106], 0.001, skinColour), skin));
  fore.add(mk(polygonise(armD, [-0.034, -0.036, -0.252], [0.058, 0.042, ZCUT + 0.0008], 0.002, skinColour), skin));
  // upper arm
  const upD = (x, y, z) => cone(x, y, z, SHO, ELB, 0.033, 0.0268, 0.9);
  const up = mk(polygonise(upD, [-0.02, -0.04, -0.455], [0.125, 0.075, -0.18], 0.003, skinColour), skin);
  up.position.set(-SHO[0], -SHO[1], -SHO[2]);
  shoulder.add(up);
  // nails
  const nailM = P({ color: '#e3b3a2', roughness: 0.3, clearcoat: 0.7, clearcoatRoughness: 0.2, side: THREE.DoubleSide });
  const nail = (a, b, r, upHint) => {
    const ax = new V3(b[0] - a[0], b[1] - a[1], b[2] - a[2]), len = ax.length();
    ax.normalize();
    const upv = new V3(...upHint).addScaledVector(ax, -new V3(...upHint).dot(ax)).normalize();
    const side = new V3().crossVectors(ax, upv);
    const c = new V3(...a).addScaledVector(ax, len * 0.60);
    const grid = [];
    const NRr = 5, NAa = 18;
    for (let i = 0; i <= NRr; i++) {
      const row = [];
      for (let k = 0; k <= NAa; k++) {
        const ph = k / NAa * Math.PI * 2, rho = i / NRr;
        const p = c.clone().addScaledVector(ax, Math.cos(ph) * rho * len * 0.30).addScaledVector(side, Math.sin(ph) * rho * r * 0.62).addScaledVector(upv, 0.01);
        row.push([p.x, p.y, p.z]);
      }
      grid.push(row);
    }
    fore.add(mk(sheet(armD, grid, [-upv.x, -upv.y, -upv.z], 0.0003), nailM, false, true));
  };
  FINGERS.forEach((F) => nail(F.j[2], F.j[3], F.rad[3], [0, 1, 0]));
  nail(THUMB.j[2], THUMB.j[3], THUMB.rad[3], [0.5, 0.86, 0]);
  // cannula (24G, yellow hub), connector of the set
  const E0 = new V3(0, 0.0004, -0.003), dir = new V3(0, 0.16, 0.987).normalize();
  const along = (m, s0, s1) => { m.position.copy(E0).addScaledVector(dir, (s0 + s1) / 2); m.quaternion.setFromUnitVectors(new V3(0, 1, 0), dir); return m; };
  const yellow = P({ color: '#f0c419', roughness: 0.25, transparent: true, opacity: 0.92, clearcoat: 0.6 });
  const clear = P({ color: '#ffffff', roughness: 0.1, transparent: true, opacity: 0.45, clearcoat: 1, depthWrite: false });
  const cath = along(mk(new THREE.CylinderGeometry(0.00035, 0.00035, 0.012, 8), S('#dfe9f2', { roughness: 0.3 }), false, false), -0.005, 0.007);
  const hubNose = along(mk(new THREE.CylinderGeometry(0.0029, 0.0013, 0.008, 16), yellow), 0.005, 0.013);
  const hub = along(mk(new THREE.CylinderGeometry(0.0031, 0.0029, 0.012, 16), yellow), 0.013, 0.025);
  const luer = along(mk(new THREE.CylinderGeometry(0.0038, 0.0038, 0.011, 12), S('#f4f6f8', { roughness: 0.3, flatShading: true })), 0.024, 0.035);
  const luerTail = along(mk(new THREE.CylinderGeometry(0.0026, 0.0034, 0.006, 12), clear, false, false), 0.035, 0.041);
  fore.add(cath, hubNose, hub, luer, luerTail);
  [-1, 1].forEach((sgn) => {
    const w = mk(new RoundedBoxGeometry(0.0085, 0.0011, 0.0075, 2, 0.0005), yellow);
    w.position.copy(E0).addScaledVector(dir, 0.013).add(new V3(sgn * 0.0068, -0.0012, 0));
    w.rotation.z = -sgn * 0.22;
    fore.add(w);
  });
  const tubeStart = E0.clone().addScaledVector(dir, 0.040);
  // route of the tube on the arm, from the forearm to the connector (rest coordinates)
  const rT = GEO.tube_od_m / 2;
  const onSkin = (x, z, lift = 0) => { const p = march(armD, [x, 0.06, z], [0, -1, 0]); return new V3(x, (p ? p[1] : YB) + rT + lift, z); };
  const route = [
    onSkin(-0.034, -0.150), new V3(-0.019, 0.0, -0.137), onSkin(-0.010, -0.121), onSkin(-0.008, -0.098), onSkin(-0.010, -0.070),
    onSkin(-0.015, -0.042, 0.001), onSkin(-0.023, -0.014, 0.001), new V3(-0.030, 0.004, 0.012), new V3(-0.033, 0.008, 0.034),
    new V3(-0.031, 0.011, 0.054), new V3(-0.024, 0.0125, 0.068), new V3(-0.014, 0.013, 0.073), new V3(-0.005, 0.012, 0.066),
    new V3(0.0, 0.0098, 0.052), tubeStart.clone(),
  ];
  route[0].y = Math.max(route[0].y - 0.004, YB + rT);
  // tape over the tube, wristband, film dressing
  const tubeD = (x, y, z) => {
    let d = 1e9;
    for (let i = 1; i < 6; i++) d = Math.min(d, cone(x, y, z, route[i].toArray(), route[i + 1].toArray(), rT, rT));
    return d;
  };
  const tentD = (x, y, z) => smin(armD(x, y, z), tubeD(x, y, z), 0.004);
  const axisAt = (z) => { const t = clamp01((z - WR[2]) / (MID[2] - WR[2])); return [WR[0] + (MID[0] - WR[0]) * t, WR[1] + (MID[1] - WR[1]) * t]; };
  const tapeM = S('#f3eee4', { roughness: 0.92, side: THREE.DoubleSide });
  [[-0.079, -0.062], [-0.129, -0.112]].forEach(([z0, z1]) => fore.add(mk(ringBand(tentD, z0, z1, 0.12, Math.PI - 0.12, 40, 0.0005, axisAt), tapeM, false, true)));
  const bandTex = tex(512, 48, (c, w, h) => {
    c.fillStyle = '#f7f8f9'; c.fillRect(0, 0, w, h);
    c.fillStyle = '#ffffff'; c.strokeStyle = '#b9c1c9'; c.fillRect(180, 6, 150, 36); c.strokeRect(180, 6, 150, 36);
    c.fillStyle = '#20262c';
    for (let i = 0; i < 26; i++) c.fillRect(188 + i * 3.2, 11, 1 + (hash3(i, 3, 7) > 0.5 ? 1.2 : 0), 14);
    c.fillRect(188, 30, 60, 2); c.fillRect(188, 35, 40, 2);
  });
  fore.add(mk(ringBand(armD, -0.0585, -0.0445, Math.PI * 0.5 - Math.PI, Math.PI * 0.5 + Math.PI, 56, 0.0007, axisAt), S('#ffffff', { map: bandTex, roughness: 0.5, side: THREE.DoubleSide }), false, true));
  const hubD = (x, y, z) => cone(x, y, z, E0.toArray(), E0.clone().addScaledVector(dir, 0.024).toArray(), 0.0022, 0.0034);
  const dressD = (x, y, z) => smin(armD(x, y, z), hubD(x, y, z), 0.006);
  const grid = [];
  for (let j = 0; j <= 20; j++) { const row = []; for (let i = 0; i <= 20; i++) row.push([-0.021 + 0.042 * i / 20, 0.05, -0.026 + 0.041 * j / 20]); grid.push(row); }
  const filmTex = tex(256, 256, (c, w, h) => {
    c.clearRect(0, 0, w, h);
    c.fillStyle = 'rgba(255,255,255,0.16)';
    c.beginPath(); c.roundRect(4, 4, w - 8, h - 8, 26); c.fill();
    c.strokeStyle = 'rgba(255,255,255,0.75)'; c.lineWidth = 3; c.stroke();
    c.fillStyle = 'rgba(255,255,255,0.93)'; c.fillRect(34, 10, w - 68, 44);
    c.fillStyle = '#5b6876'; c.fillRect(48, 24, 90, 3); c.fillRect(48, 36, 60, 3);
  });
  const dress = mk(sheet(dressD, grid, [0, -1, 0], 0.00035), P({ map: filmTex, transparent: true, roughness: 0.1, clearcoat: 1, clearcoatRoughness: 0.08, depthWrite: false, side: THREE.DoubleSide }), false, false);
  dress.renderOrder = 2;
  fore.add(dress);
  // swelling shown while the model sends the flow into the tissue
  const swell = mk(new THREE.SphereGeometry(1, 24, 16), P({ color: '#d98a78', roughness: 0.5, sheen: 0.4, sheenColor: new THREE.Color('#ff9a8a') }), false, false);
  swell.scale.set(0.017, 0.007, 0.022);
  swell.position.set(0.003, -0.004, -0.022);
  swell.visible = false;
  fore.add(swell);
  // sleeve of the gown
  const sl = new V3(ELB[0] - SHO[0], ELB[1] - SHO[1], ELB[2] - SHO[2]), sLen = sl.length() * 0.52;
  sl.normalize();
  const sleeve = mk(new THREE.CylinderGeometry(0.0375, 0.0385, sLen, 28, 1, true), gownMat(), true, true);
  sleeve.quaternion.setFromUnitVectors(new V3(0, 1, 0), sl);
  sleeve.position.copy(sl).multiplyScalar(sLen / 2 - 0.005);
  shoulder.add(sleeve);
  return { shoulder, elbow, fore, route, swell };
}

// ------------------------------------------------------------------ head of the patient from a file
// Reads the binary glTF file written by tools/build_patient_head.py (a head made from the CC0 data of the MakeHuman
// project). This is no general glTF reader: one mesh, each part with positions, normals, texture coordinates,
// 32 bit indices and one colour texture. Returns null when the file is missing, and the view then draws the head
// that is built in code. Display only.
export async function loadHeadModel(url) {
  try {
    const r = await fetch(url);
    if (!r.ok) return null;
    const buf = await r.arrayBuffer(), dv = new DataView(buf);
    if (dv.getUint32(0, true) !== 0x46546C67) return null;
    const jl = dv.getUint32(12, true), b0 = 20 + jl + 8;
    const doc = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 20, jl)));
    const span = (i) => { const v = doc.bufferViews[i]; return [b0 + (v.byteOffset || 0), v.byteLength]; };
    const arr = (i, T, n) => { const a = doc.accessors[i], o = span(a.bufferView)[0]; return new T(buf.slice(o, o + a.count * n * T.BYTES_PER_ELEMENT)); };
    const group = new THREE.Group();
    for (const p of doc.meshes[0].primitives) {
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.BufferAttribute(arr(p.attributes.POSITION, Float32Array, 3), 3));
      g.setAttribute('normal', new THREE.BufferAttribute(arr(p.attributes.NORMAL, Float32Array, 3), 3));
      g.setAttribute('uv', new THREE.BufferAttribute(arr(p.attributes.TEXCOORD_0, Float32Array, 2), 2));
      g.setIndex(new THREE.BufferAttribute(arr(p.indices, Uint32Array, 1), 1));
      const m = doc.materials[p.material], img = doc.images[doc.textures[m.pbrMetallicRoughness.baseColorTexture.index].source];
      const [o, l] = span(img.bufferView);
      const t = new THREE.Texture(await createImageBitmap(new Blob([new Uint8Array(buf, o, l)], { type: img.mimeType })));
      t.flipY = false;
      t.colorSpace = THREE.SRGBColorSpace;
      t.anisotropy = 8;
      t.needsUpdate = true;
      let mat;
      if (m.name === 'skin') mat = P({ map: t, roughness: 0.56, sheen: 0.5, sheenRoughness: 0.5, sheenColor: new THREE.Color('#ffb59a'), clearcoat: 0.04, clearcoatRoughness: 0.6 });
      else if (m.name === 'hair') mat = S('#ffffff', { map: t, roughness: 0.62, side: THREE.DoubleSide, alphaTest: 0.55 });
      else mat = S('#ffffff', { map: t, roughness: 0.8, side: THREE.DoubleSide, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 });
      const mesh = mk(g, mat, m.name === 'skin' || m.name === 'hair', m.name === 'skin' || m.name === 'hair');
      mesh.name = m.name;
      if (m.name !== 'skin' && m.name !== 'hair') mesh.renderOrder = 2;
      group.add(mesh);
      if (m.name === 'hair') {
        // second pass for the thin strands at the edge of the hair: blended, without writing depth
        const soft = mk(g, S('#ffffff', { map: t, roughness: 0.62, side: THREE.DoubleSide, transparent: true, depthWrite: false, alphaTest: 0.03 }), false, false);
        soft.renderOrder = 1;
        group.add(soft);
      }
    }
    return { group, info: doc.asset.extras || {} };
  } catch (e) {
    return null;
  }
}

const GOWN = new THREE.Color('#dfe8e2'), GOWN2 = new THREE.Color('#9dbfb4');
const HEAD_AT = [0, -0.022, 0.045];
function gownMat() { return S('#dfe8e2', { roughness: 0.95, side: THREE.DoubleSide }); }

// ear in head coordinates for |x|: a thin disc that stands off the head at the back, with a hollow inside the rim
function earD(ax, y, z) {
  const ca = Math.cos(0.42), sa = Math.sin(0.42);
  const px = ax - 0.0635, py = y + 0.012, w = z - 0.014;
  const u = px * ca + py * sa;
  const v = (-px * sa + py * ca) / (1 - 0.14 * Math.max(-1, Math.min(1, w / 0.023)));   // wider at the top than at the lobe
  const d = ell(u, v, w, [0, 0, 0], [0.0038, 0.0145, 0.023]);
  return -smin(-d, ell(u, v, w, [0.0048, -0.0050, -0.002], [0.0040, 0.0078, 0.015]), 0.004);
}

// Head of a sleeping child of about seven years. Head coordinates: face towards +y, chin towards +z, crown towards -z.
// Display only. The fine detail (brows, lashes, lips) is painted on thin sheets that lie on the skin.
function buildHead() {
  const g = new THREE.Group();
  const skullD = (x, y, z) => smin(smin(ell(x, y, z, [0, -0.006, -0.022], [0.070, 0.088, 0.082]), ell(x, y, z, [0, 0.024, 0.034], [0.047, 0.052, 0.050]), 0.03), ell(x, y, z, [0, 0.036, -0.036], [0.050, 0.049, 0.048]), 0.02);
  const neckD = (x, y, z) => cone(x, y, z, [0, -0.020, 0.050], [0, -0.044, 0.135], 0.027, 0.031);
  const UP = [0, 0.0725, 0.0475], UPR = [0.0125, 0.0045, 0.0034], LO = [0, 0.0720, 0.0537], LOR = [0.0105, 0.0048, 0.0036];
  const headD = (x, y, z) => {
    const ax = Math.abs(x);
    let d = smin(skullD(x, y, z), neckD(x, y, z), 0.014);
    if (d > 0.022) return d - 0.016;                                                      // far outside: a safe lower bound
    if (d < -0.01) return d;
    d = smin(d, ell(x, y, z, [0, 0.050, 0.072], [0.016, 0.014, 0.012]), 0.016);           // chin
    d = smin(d, ell(ax, y, z, [0.027, 0.050, 0.034], [0.022, 0.020, 0.022]), 0.016);      // cheeks
    d = -smin(-d, ell(ax, y, z, [0.029, 0.081, 0.007], [0.015, 0.012, 0.010]), 0.010);    // eye hollows
    d = smin(d, ell(ax, y, z, [0.029, 0.0615, 0.0075], [0.0125, 0.0095, 0.0085]), 0.004); // closed lids over the eyeballs
    d = smin(d, cone(x, y, z, [0, 0.0715, 0.004], [0, 0.082, 0.026], 0.0055, 0.0072), 0.008);  // bridge of the nose
    d = smin(d, ell(x, y, z, [0, 0.0845, 0.0295], [0.0085, 0.0075, 0.0075]), 0.005);      // tip
    d = smin(d, ell(ax, y, z, [0.0085, 0.0795, 0.0315], [0.0055, 0.005, 0.005]), 0.004);  // wings
    d = smin(d, ell(x, y, z, UP, UPR), 0.003);                                            // lips
    d = smin(d, ell(x, y, z, LO, LOR), 0.003);
    return smin(d, earD(ax, y, z), 0.008);
  };
  const CHEEK = new THREE.Color('#dc8f80'), LIP = new THREE.Color('#c9837b'), LID = new THREE.Color('#c98f7c'), DARK = new THREE.Color('#7a4a3c');
  const c3 = [0, 0, 0];
  const tint = (col, w) => { c3[0] += (col.r - c3[0]) * w; c3[1] += (col.g - c3[1]) * w; c3[2] += (col.b - c3[2]) * w; };
  const colour = (x, y, z, n, out) => {
    const ax = Math.abs(x);
    c3[0] = SKIN.r; c3[1] = SKIN.g; c3[2] = SKIN.b;
    if (y > 0.02) {
      tint(CHEEK, 0.50 * Math.exp(-(((ax - 0.031) / 0.017) ** 2 + ((z - 0.033) / 0.016) ** 2)));   // cheeks
      tint(CHEEK, 0.30 * Math.exp(-((x / 0.008) ** 2 + ((z - 0.030) / 0.008) ** 2)));               // tip of the nose
      tint(CHEEK, 0.16 * Math.exp(-((x / 0.014) ** 2 + ((z - 0.074) / 0.010) ** 2)));               // chin
      tint(LID, 0.30 * Math.exp(-(((ax - 0.029) / 0.012) ** 2 + ((z - 0.007) / 0.007) ** 2)));      // lids
      tint(LIP, 0.5 * sstep(0.002, -0.001, Math.min(ell(x, y, z, UP, UPR), ell(x, y, z, LO, LOR))));
      if (n[2] > 0.3) tint(DARK, 0.6 * sstep(0.3, 0.8, n[2]) * Math.exp(-(((ax - 0.0048) / 0.003) ** 2 + ((z - 0.0375) / 0.003) ** 2)));   // nostrils
    } else {
      tint(CHEEK, 0.32 * sstep(0.059, 0.066, ax) * sstep(0.034, 0.02, Math.abs(z - 0.014)));        // ears
      const px = ax - 0.0635, py = y + 0.012;                                                         // the hollow of the ear is darker
      tint(DARK, 0.32 * sstep(0.002, -0.001, ell(px * 0.9131 + py * 0.4078, -px * 0.4078 + py * 0.9131, z - 0.014, [0.0048, -0.0050, -0.002], [0.0040, 0.0078, 0.015])));
    }
    const m = 1 + 0.07 * (noise3(x * 150, y * 150, z * 150) - 0.5) + 0.05 * (noise3(x * 45, y * 45, z * 45) - 0.5);
    out[0] = c3[0] * m; out[1] = c3[1] * m; out[2] = c3[2] * m;
  };
  g.add(mk(polygonise(headD, [-0.084, -0.098, -0.110], [0.084, 0.100, 0.170], 0.002, colour), skinMat()));

  // hair: a layer on the skull that is thick on top and thin at its edge; strands run from the crown and sweep to one side
  const KA = [0, 0.75, 1.12, 1.36, 1.52, 1.95, 2.25, 3.15], KZ = [-0.036, -0.034, -0.016, 0.004, -0.008, -0.004, 0.046, 0.056];
  const hairEdge = (a) => {          // z of the hairline at the angle a around the head (0 is the middle of the forehead)
    const aa = Math.abs(a);
    let i = 0;
    while (i < KA.length - 2 && aa > KA[i + 1]) i++;
    const base = KZ[i] + (KZ[i + 1] - KZ[i]) * sstep(KA[i], KA[i + 1], aa);
    return base + 0.008 * Math.sin(a * 1.5 + 0.5) * sstep(1.2, 0.5, aa) + 0.010 * (noise3(a * 7 + 20, 0.5, 0.5) - 0.5) + 0.008 * (noise3(a * 24 + 7, 1.5, 0.5) - 0.5);
  };
  const hairD = (x, y, z) => {
    const sk = skullD(x, y, z);
    if (sk > 0.022) return sk - 0.018;                            // far outside the layer
    if (sk < -0.012) return sk;                                   // deep inside the head
    const a = Math.atan2(x, y), depth = hairEdge(a) - z, q = a * 15 + z * 55;
    const th = 0.0022 + 0.0085 * sstep(0, 0.03, depth) + 0.003 * sstep(-0.03, -0.09, z);
    const d = sk - th - 0.0026 * (noise3(q, 0.37, z * 16) - 0.5) - 0.0009 * (noise3(q * 1.7 + 9, 4.1, z * 24) - 0.5) - 0.003 * (noise3(x * 22, y * 22, z * 22) - 0.5);
    return Math.max(d, -depth);
  };
  const H1 = new THREE.Color('#2a1c15'), H2 = new THREE.Color('#5e4331');
  const hairCol = (x, y, z, n, out) => {
    const q = Math.atan2(x, y) * 15 + z * 55;
    const t = clamp01(0.15 + 0.9 * (noise3(q * 1.7 + 9, 4.1, z * 24) - 0.35) + 0.5 * (noise3(q, 0.37, z * 16) - 0.5));
    out[0] = H1.r + (H2.r - H1.r) * t; out[1] = H1.g + (H2.g - H1.g) * t; out[2] = H1.b + (H2.b - H1.b) * t;
  };
  g.add(mk(polygonise(hairD, [-0.088, -0.106, -0.120], [0.088, 0.100, 0.075], 0.0018, hairCol), P({ vertexColors: true, roughness: 0.7, sheen: 0.4, sheenColor: new THREE.Color('#a07a5c'), sheenRoughness: 0.4 })));

  // painted detail: a sheet just above the skin with a transparent picture; the picture is drawn in metres (x, z)
  const decal = (x0, x1, z0, z1, draw) => {
    const K = 12000, nu = Math.round((x1 - x0) / 0.0015) + 1, nv = Math.round((z1 - z0) / 0.0015) + 1;
    const map = tex(Math.round((x1 - x0) * K), Math.round((z1 - z0) * K), (c) => { c.setTransform(K, 0, 0, -K, -x0 * K, z1 * K); c.lineCap = 'round'; c.lineJoin = 'round'; draw(c); });
    const grid = Array.from({ length: nv }, (_, j) => Array.from({ length: nu }, (_, i) => [x0 + (x1 - x0) * i / (nu - 1), 0.14, z0 + (z1 - z0) * j / (nv - 1)]));
    const m = mk(sheet(headD, grid, [0, -1, 0], 0.0005), new THREE.MeshStandardMaterial({ map, transparent: true, depthWrite: false, roughness: 0.75, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), false, true);
    m.renderOrder = 2;
    g.add(m);
  };
  let seed = 1;
  const rnd = () => hash3(seed++, 17, 5);
  const soft = (c, px, f) => { c.filter = `blur(${px}px)`; f(); c.filter = 'none'; };
  decal(-0.050, 0.050, -0.026, 0.020, (c) => {
    [-1, 1].forEach((s) => {
      // brow: a soft base and many fine hairs, thicker towards the nose
      const bx = (t) => s * (0.0130 + 0.0240 * t), bz = (t) => -0.0080 - 0.0022 * Math.sin(Math.PI * Math.pow(t, 0.9)) + 0.0026 * t * t, hw = (t) => 0.0019 * (1 - 0.6 * t);
      soft(c, 5, () => {
        c.beginPath();
        for (let i = 0; i <= 20; i++) c.lineTo(bx(i / 20), bz(i / 20) - hw(i / 20));
        for (let i = 20; i >= 0; i--) c.lineTo(bx(i / 20), bz(i / 20) + hw(i / 20));
        c.closePath();
        c.fillStyle = 'rgba(88,62,46,0.38)';
        c.fill();
      });
      for (let k = 0; k < 170; k++) {
        const t = Math.pow(rnd(), 1.25), o = (rnd() - 0.5) * 2 * hw(t), ph = 1.0 * Math.pow(1 - t, 1.5) - 0.35 * t + 0.3 * (rnd() - 0.5), L = 0.0020 + 0.0020 * rnd();
        c.beginPath();
        c.moveTo(bx(t), bz(t) + o);
        c.lineTo(bx(t) + s * Math.cos(ph) * L, bz(t) + o - Math.sin(ph) * L);
        c.lineWidth = 0.00014 + 0.0001 * rnd();
        c.strokeStyle = `rgba(66,45,33,${(0.3 + 0.3 * rnd()).toFixed(2)})`;
        c.stroke();
      }
      // closed eye: the line where the lids meet, lashes, a faint fold of the upper lid
      const E0 = [s * 0.0185, 0.0088], EC = [s * 0.029, 0.0150], E1 = [s * 0.0400, 0.0082];
      const eye = (t) => [(1 - t) ** 2 * E0[0] + 2 * t * (1 - t) * EC[0] + t * t * E1[0], (1 - t) ** 2 * E0[1] + 2 * t * (1 - t) * EC[1] + t * t * E1[1]];
      const lidLine = (w, style) => { c.beginPath(); c.moveTo(...E0); c.quadraticCurveTo(...EC, ...E1); c.lineWidth = w; c.strokeStyle = style; c.stroke(); };
      soft(c, 3, () => lidLine(0.0013, 'rgba(110,70,58,0.30)'));
      lidLine(0.00040, 'rgba(58,38,30,0.80)');
      for (let k = 0; k < 30; k++) {
        const t = (k + rnd()) / 30, p = eye(t), th = (t - 0.3) * 1.2 + 0.25 * (rnd() - 0.5), L = 0.0013 + 0.0017 * Math.sin(Math.PI * Math.min(1, t * 1.15)) * (0.75 + 0.5 * rnd());
        c.beginPath();
        c.moveTo(p[0], p[1]);
        c.quadraticCurveTo(p[0] + s * Math.sin(th) * L * 0.4, p[1] + Math.cos(th) * L * 0.6, p[0] + s * Math.sin(th + 0.35) * L, p[1] + Math.cos(th + 0.35) * L);
        c.lineWidth = 0.00013;
        c.strokeStyle = 'rgba(50,33,26,0.62)';
        c.stroke();
      }
      soft(c, 2, () => { c.beginPath(); c.moveTo(s * 0.0195, 0.0042); c.quadraticCurveTo(s * 0.029, -0.0018, s * 0.0395, 0.0036); c.lineWidth = 0.0006; c.strokeStyle = 'rgba(140,88,74,0.30)'; c.stroke(); });
    });
  });
  decal(-0.021, 0.021, 0.041, 0.063, (c) => {
    const zm = 0.0506;
    const seam = (dir) => { c.quadraticCurveTo(dir * -0.008, zm + 0.0010, 0, zm + 0.0004); c.quadraticCurveTo(dir * 0.008, zm + 0.0010, dir * 0.0138, zm + 0.0004); };
    soft(c, 2.5, () => {
      c.beginPath();                               // upper lip with its bow
      c.moveTo(-0.0138, zm + 0.0004);
      c.quadraticCurveTo(-0.010, zm - 0.0030, -0.0042, zm - 0.0043);
      c.quadraticCurveTo(-0.0018, zm - 0.0046, 0, zm - 0.0034);
      c.quadraticCurveTo(0.0018, zm - 0.0046, 0.0042, zm - 0.0043);
      c.quadraticCurveTo(0.010, zm - 0.0030, 0.0138, zm + 0.0004);
      seam(-1);
      c.closePath();
      c.fillStyle = 'rgba(190,112,108,0.62)';
      c.fill();
      c.beginPath();                               // lower lip
      c.moveTo(-0.0138, zm + 0.0004);
      seam(1);
      c.bezierCurveTo(0.010, zm + 0.0070, -0.010, zm + 0.0070, -0.0138, zm + 0.0004);
      c.closePath();
      c.fillStyle = 'rgba(204,126,120,0.58)';
      c.fill();
    });
    soft(c, 4, () => { c.beginPath(); c.ellipse(0, zm + 0.0030, 0.0045, 0.0012, 0, 0, 2 * Math.PI); c.fillStyle = 'rgba(236,180,170,0.12)'; c.fill(); });
    soft(c, 1, () => { c.beginPath(); c.moveTo(-0.0138, zm + 0.0004); seam(1); c.lineWidth = 0.00042; c.strokeStyle = 'rgba(122,62,60,0.78)'; c.stroke(); });
    soft(c, 3, () => { [-1, 1].forEach((s) => { c.beginPath(); c.arc(s * 0.0140, zm + 0.0005, 0.0007, 0, 2 * Math.PI); c.fillStyle = 'rgba(120,70,62,0.22)'; c.fill(); }); });
  });
  return g;
}

// headModel: the result of loadHeadModel, or null for the head that is built in code
export function buildPatient(GEO, headModel = null) {
  const group = new THREE.Group();          // moves with the bed
  const base = new THREE.Group();           // stands on the floor
  const XMID = 0.21;                         // body midline
  const MX0 = -0.13, MX1 = 0.57, MZ0 = -0.78, MZ1 = 0.82;
  const white = S('#f6f6f3', { roughness: 0.95 });
  // mattress, sheet, pillow
  const mat = mk(new RoundedBoxGeometry(MX1 - MX0, 0.13, MZ1 - MZ0, 5, 0.035), white);
  mat.position.set((MX0 + MX1) / 2, YM - 0.065, (MZ0 + MZ1) / 2);
  const pg = new THREE.SphereGeometry(1, 48, 32), pp = pg.attributes.position;
  for (let i = 0; i < pp.count; i++) {
    const x = pp.getX(i), y = pp.getY(i), z = pp.getZ(i);
    const sx = Math.sign(x) * Math.pow(Math.abs(x), 0.55), sz = Math.sign(z) * Math.pow(Math.abs(z), 0.55);
    const edge = Math.pow(Math.max(Math.abs(sx), Math.abs(sz)), 3);
    let yy = y * 0.052 * (1 - 0.55 * edge);
    const px = sx * 0.25, pz = sz * 0.165;
    if (y > 0) yy -= 0.046 * Math.exp(-((px / 0.1) ** 2 + ((pz - 0.060) / 0.1) ** 2));
    pp.setXYZ(i, px, yy, pz);
  }
  pg.computeVertexNormals();
  const pillow = mk(pg, white);
  pillow.position.set(XMID, YM + 0.05, -0.6);
  // frame
  const frameM = S('#e3e6e9', { roughness: 0.45 }), woodM = S('#d8c3a0', { roughness: 0.6 });
  const deck = at(mk(new RoundedBoxGeometry(MX1 - MX0 + 0.04, 0.035, MZ1 - MZ0 + 0.05, 2, 0.008), S('#c5cbd1', { roughness: 0.5 })), (MX0 + MX1) / 2, YM - 0.1475, (MZ0 + MZ1) / 2);
  const board = (z, h) => {
    const b = new THREE.Group();
    b.add(mk(new RoundedBoxGeometry(MX1 - MX0 + 0.08, h, 0.035, 3, 0.014), frameM));
    b.add(at(mk(new RoundedBoxGeometry(MX1 - MX0 - 0.06, h - 0.12, 0.004, 2, 0.002), woodM, false, true), 0, 0, z < 0 ? 0.0185 : -0.0185));
    b.position.set((MX0 + MX1) / 2, YM - 0.22 + h / 2, z);
    return b;
  };
  const railM = MAT.chrome;
  const rails = new THREE.Group();
  const railAt = (x, y0, y1) => {
    [y0, y1].forEach((y) => { const r = mk(new THREE.CylinderGeometry(0.011, 0.011, 0.92, 14), railM); r.rotation.x = Math.PI / 2; r.position.set(x, y, -0.1); rails.add(r); });
    for (let i = 0; i < 4; i++) rails.add(at(mk(new THREE.CylinderGeometry(0.008, 0.008, Math.abs(y1 - y0), 10), railM), x, (y0 + y1) / 2, -0.52 + i * 0.28));
  };
  railAt(MX1 + 0.035, YM + 0.10, YM + 0.25);
  group.add(mat, pillow, deck, board(MZ0 - 0.045, 0.62), board(MZ1 + 0.045, 0.42), rails);
  // blanket: a height field over the mattress that hangs down at the sides and the foot end
  const bodyH = (x, z) => {
    const ridge = (xc, w, h) => { const u = Math.abs(x - xc) / w; return u < 1 ? h * Math.pow(Math.cos(u * Math.PI / 2), 0.7) : 0; };
    const zt = sstep(-0.42, -0.30, z) * (1 - sstep(-0.12, 0.08, z));
    const torso = ridge(XMID, 0.148 - 0.012 * sstep(-0.3, 0, z), 0.145 - 0.03 * sstep(-0.3, 0, z)) * zt;
    const zl = sstep(-0.14, 0.02, z) * (1 - sstep(0.52, 0.6, z));
    const hl = 0.098 - 0.036 * sstep(0, 0.45, z);
    const legs = Math.max(ridge(XMID - 0.068, 0.095, hl), ridge(XMID + 0.068, 0.095, hl)) * zl;
    const feet = 0.07 * (Math.exp(-(((x - XMID + 0.072) / 0.045) ** 2 + ((z - 0.535) / 0.05) ** 2)) + Math.exp(-(((x - XMID - 0.072) / 0.045) ** 2 + ((z - 0.535) / 0.05) ** 2)));
    const armL = ridge(XMID + 0.172, 0.07, 0.066) * sstep(-0.42, -0.3, z) * (1 - sstep(-0.02, 0.08, z));
    return Math.max(torso, legs + feet, armL);
  };
  const BZ0 = -0.305, NXb = 110, NZb = 150, SD = 0.17;
  const bend = (o) => { const R = 0.04, q = R * Math.PI / 2; return o <= 0 ? [0, 0] : (o < q ? [R * Math.sin(o / R), R * (1 - Math.cos(o / R))] : [R, R + o - q]); };
  const blanketPt = (s, t, lift) => {
    const ex0 = MX0 + 0.036, ex1 = MX1 - 0.036, ez1 = MZ1 - 0.036;
    const xin = Math.max(ex0, Math.min(ex1, s)), zin = Math.min(ez1, t);
    const over = Math.max(ex0 - s, s - ex1, 0);
    const [ox, dx] = bend(over), [oz, dz] = bend(t - ez1);
    const wr = 0.0028 * Math.sin(37 * xin + 11 * zin) * Math.sin(23 * zin - 5 * xin) + 0.0016 * Math.sin(83 * xin + 61 * zin) + 0.0035 * (noise3(xin * 14, 3.1, zin * 14) - 0.5);
    const sx = s < ex0 ? -1 : 1;
    const fold = 0.004 + 0.006 * (1 + Math.sin(t * 29)) * clamp01(over / 0.1) + 0.006 * (1 + Math.sin(s * 31)) * clamp01((t - ez1) / 0.1);
    return [xin + sx * (ox + (over > 0 ? fold : 0)), YM + 0.012 + bodyH(xin, zin) + wr - Math.max(dx, dz) + lift, zin + oz + (t > ez1 ? fold : 0)];
  };
  const cloth = (z0, z1, nz, lift, colourFn, sd = SD) => {
    const pos = [], col = [], idx = [], nu = NXb + 1;
    for (let j = 0; j <= nz; j++) for (let i = 0; i <= NXb; i++) {
      const s = MX0 - sd + (MX1 - MX0 + 2 * sd) * i / NXb, t = z0 + (z1 - z0) * j / nz;
      const p = blanketPt(s, t, lift);
      pos.push(...p);
      const c = colourFn(p[0], p[2]);
      col.push(c.r, c.g, c.b);
    }
    for (let j = 0; j < nz; j++) for (let i = 0; i < NXb; i++) { const a = j * nu + i; idx.push(a, a + nu, a + 1, a + 1, a + nu, a + nu + 1); }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
    geo.setIndex(idx);
    geo.computeVertexNormals();
    return mk(geo, S('#ffffff', { vertexColors: true, roughness: 0.97, side: THREE.DoubleSide }));
  };
  const B1 = new THREE.Color('#86b3c6'), B2 = new THREE.Color('#7aa9bd'), W1 = new THREE.Color('#f4f4f0');
  const tmp = new THREE.Color();
  group.add(cloth(BZ0, MZ1 + SD, NZb, 0, (x, z) => tmp.copy(B1).lerp(B2, 0.5 + 0.5 * Math.sin(x * 260) * Math.sin(z * 260)).clone()));
  group.add(cloth(BZ0 - 0.012, BZ0 + 0.085, 14, 0.0035, () => W1, -0.05));
  // upper body in a gown, head
  // the head is turned a little towards the arm with the cannula and bent forward by the pillow
  let head;
  if (headModel) {
    // the file has its origin at the top of the neck; HEAD_AT puts that point where the head built in code has it
    head = new THREE.Group();
    headModel.group.position.set(HEAD_AT[0], HEAD_AT[1], HEAD_AT[2]);
    head.add(headModel.group);
  } else head = buildHead();
  head.position.set(XMID, YM + 0.128, -0.538);
  head.rotation.set(0.10, 0, 0.26);
  head.updateMatrix();
  group.add(head);
  // chest, a yoke from the neck to the shoulders, shoulder caps that the sleeves leave, the other upper arm
  const torsoD = (x, y, z) => {
    const ax = Math.abs(x - XMID);
    let d = ell(ax, y, z, [0, YM + 0.07, -0.30], [0.118, 0.072, 0.17]);
    d = smin(d, cone(ax, y, z, [0, YM + 0.066, -0.412], [0.118, YM + 0.062, -0.394], 0.042, 0.038, 0.9), 0.045);
    d = smin(d, ell(ax, y, z, [0.132, YM + 0.064, -0.402], [0.043, 0.040, 0.044]), 0.03);
    return smin(d, cone(x, y, z, [XMID + 0.132, YM + 0.062, -0.400], [XMID + 0.165, YM + 0.022, -0.27], 0.0385, 0.030), 0.012);
  };
  // the gown has a round neckline; the skin of the neck and the upper chest shows in it
  const neckCut = (x, z) => (Math.hypot((x - XMID) / 0.047, (z + 0.452) / 0.040) - 1) * 0.040;
  const gownD = (x, y, z) => Math.max(torsoD(x, y, z) - 0.0024 * (noise3(x * 34, y * 34, z * 20) - 0.5), -neckCut(x, z));
  const gcol = (x, y, z, n, out) => {
    const dots = sstep(0.82, 0.95, Math.sin(x * 210) * Math.sin(z * 210 + y * 60));
    out[0] = GOWN.r + (GOWN2.r - GOWN.r) * dots; out[1] = GOWN.g + (GOWN2.g - GOWN.g) * dots; out[2] = GOWN.b + (GOWN2.b - GOWN.b) * dots;
  };
  group.add(mk(polygonise(gownD, [XMID - 0.20, YM + 0.002, -0.47], [XMID + 0.20, YM + 0.16, -0.21], 0.0035, gcol), S('#ffffff', { vertexColors: true, roughness: 0.95 })));
  const nk0 = new V3(0, -0.0228, 0.060).applyMatrix4(head.matrix), nk1 = new V3(0, -0.0482, 0.150).applyMatrix4(head.matrix);
  // with a head from a file the neck comes with it; the neck built here is left out
  const chestD = (x, y, z) => Math.max(headModel ? torsoD(x, y, z) + 0.003 : smin(torsoD(x, y, z) + 0.003, cone(x, y, z, [nk0.x, nk0.y, nk0.z], [nk1.x, nk1.y, nk1.z], 0.0279, 0.0321), 0.022), neckCut(x, z) - 0.010);
  group.add(mk(polygonise(chestD, [XMID - 0.062, YM + 0.01, -0.505], [XMID + 0.062, YM + 0.14, -0.398], 0.0025, skinColour), skinMat()));
  const rim = [];
  for (let i = 0; i <= 60; i++) {
    const t = -0.35 + (Math.PI + 0.7) * i / 60;
    const p = march(torsoD, [XMID + 0.047 * Math.cos(t), YM + 0.2, -0.452 + 0.040 * Math.sin(t)], [0, -1, 0], 0.2);
    if (p) rim.push(new V3(p[0], p[1] + 0.0008, p[2]));
  }
  if (rim.length > 3) group.add(mk(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(rim), 90, 0.0026, 8, false), S('#9dbfb4', { roughness: 0.9 })));
  const arm = buildArm(GEO);
  group.add(arm.shoulder);
  // bed base on the floor: chassis, castors, two lifting columns
  const chassis = at(mk(new RoundedBoxGeometry(0.56, 0.05, 1.3, 2, 0.012), S('#8b949d', { roughness: 0.5, metalness: 0.3 })), (MX0 + MX1) / 2, 0.15, (MZ0 + MZ1) / 2);
  base.add(chassis);
  [[MX0 + 0.06, MZ0 + 0.12], [MX1 - 0.06, MZ0 + 0.12], [MX0 + 0.06, MZ1 - 0.12], [MX1 - 0.06, MZ1 - 0.12]].forEach(([x, z]) => {
    const w = mk(new THREE.CylinderGeometry(0.05, 0.05, 0.03, 24), MAT.rubber);
    w.rotation.z = Math.PI / 2;
    w.position.set(x, 0.05, z);
    base.add(w, at(mk(new RoundedBoxGeometry(0.05, 0.07, 0.07, 2, 0.01), S('#6f7882', { roughness: 0.5 })), x, 0.1, z));
  });
  const cols = [-0.42, 0.46].map((z) => {
    base.add(at(mk(new RoundedBoxGeometry(0.11, 0.28, 0.11, 2, 0.012), S('#aab2ba', { roughness: 0.45, metalness: 0.3 })), (MX0 + MX1) / 2, 0.31, z));
    const inner = mk(new THREE.BoxGeometry(0.08, 1, 0.08), MAT.steel);
    inner.position.set((MX0 + MX1) / 2, 0.4, z);
    base.add(inner);
    return inner;
  });
  // pose
  const sitePt = new V3();
  let lastLift = -1;
  const pose = (ts, ta) => { arm.shoulder.rotation.x = -ts; arm.elbow.rotation.x = -(ta - ts); };
  const siteY = () => { group.updateMatrixWorld(true); sitePt.set(-ELB[0], -ELB[1], -ELB[2]); return arm.elbow.localToWorld(sitePt).y - group.position.y; };
  const param = (u) => { const ta = Math.min(u * 2, 1) * 1.36, ts = Math.max(u * 2 - 1, 0) * 1.15; pose(ts, ta); };
  // lift (m): how far the cannula site is above its place on the blanket
  const setLift = (lift) => {
    if (Math.abs(lift - lastLift) < 2e-4) return;
    lastLift = lift;
    if (lift <= 1e-4) { pose(0, 0); return; }
    let lo = 0, hi = 1;
    for (let i = 0; i < 22; i++) { const m = (lo + hi) / 2; param(m); if (siteY() < lift) lo = m; else hi = m; }
    param((lo + hi) / 2);
  };
  const MAX_LIFT = 0.37;
  const setHeight = (y, x) => {
    group.position.set(x, y, 0);
    base.position.set(x, 0, 0);
    const top = y + YM - 0.165;
    cols.forEach((c) => { c.scale.y = Math.max(top - 0.2, 0.02); c.position.y = 0.2 + Math.max(top - 0.2, 0.02) / 2; });
  };
  // points of the tube from the edge of the mattress to the connector, in world coordinates, and their length
  const edgeLocal = new V3(MX0 - 0.012, YM - 0.006, -0.176);
  const bedPts = [new V3(MX0 + 0.012, YM + 0.014, -0.174), new V3(-0.085, YB + GEO.tube_od_m / 2 + 0.001, -0.168), new V3(-0.055, YB + GEO.tube_od_m / 2 + 0.001, -0.160)];
  const tubePoints = () => {
    group.updateMatrixWorld(true);
    const lift = Math.max(lastLift, 0);
    const edge = group.localToWorld(edgeLocal.clone().add(new V3(0, 0.25 * lift, 0)));
    const pts = bedPts.map((p, i) => group.localToWorld(p.clone().add(new V3(0, lift * (0.3 + 0.12 * i), 0))));
    arm.route.forEach((p) => pts.push(arm.fore.localToWorld(p.clone())));
    let len = edge.distanceTo(pts[0]);
    for (let i = 1; i < pts.length; i++) len += pts[i].distanceTo(pts[i - 1]);
    return { edge, pts, len };
  };
  const site = () => { group.updateMatrixWorld(true); return arm.fore.localToWorld(new V3(0, 0.012, 0)); };
  // world matrix of the forearm, for a camera that stays with the hand
  const foreMatrix = () => { group.updateMatrixWorld(true); return arm.fore.matrixWorld; };
  return { group, base, setLift, setHeight, tubePoints, site, foreMatrix, swell: arm.swell, MAX_LIFT };
}
