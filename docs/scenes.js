// One city, one road, one phone, one heart. Every scene is a pure function of u in [0, 1).
import * as THREE from 'three';
import { TextGeometry } from 'three/addons/geometries/TextGeometry.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

export const TAU = Math.PI * 2, V = (x, y, z = 0) => new THREE.Vector3(x, y, z);
const mix = THREE.MathUtils.lerp, clamp = x => Math.min(1, Math.max(0, x)), hash = (i, k = 0) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };
export const ease = (u, a, b) => { const x = clamp((u - a) / (b - a)); return x * x * x * (x * (6 * x - 15) + 10); };
const inout = (u, a, b) => ease(u, a, b) * (1 - ease(u, 0.94, 1));
const AMBER = new THREE.Color(1.0, 0.42, 0.09), WINE = new THREE.Color(0.60, 0.014, 0.030);
export const clock = s => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;

const P = (o, d) => new THREE.MeshPhysicalMaterial({ ...d, ...o });
const obsidian = o => P(o, { color: 0x070606, roughness: 0.13, metalness: 0.25, clearcoat: 1, clearcoatRoughness: 0.04 });
const brass = o => P(o, { color: 0xc98544, metalness: 1, roughness: 0.22, clearcoat: 0.6, clearcoatRoughness: 0.2 });
const glass = o => P(o, { color: 0xffffff, transmission: 1, roughness: 0.035, ior: 1.5, thickness: 0.9, dispersion: 6, attenuationColor: 0xffd9b0, attenuationDistance: 7 });
const glow = (c, k) => new THREE.MeshBasicMaterial({ color: c.clone().multiplyScalar(k) });
function mesh(g, m, at, shadow = true) { const x = new THREE.Mesh(g, m); if (at) x.position.copy(at); x.castShadow = x.receiveShadow = shadow; return x; }
const ring = (r, w, m = brass()) => mesh(new THREE.TorusGeometry(r, w, 20, 200), m);
const lie = (x, y = 0) => { x.rotation.x = Math.PI / 2; x.position.y = y; return x; };

// Black glass towers. Windows are painted in the shader and melt into an average when they become smaller than a pixel.
function facade(lit = 0.16, gain = 1) {
  const m = obsidian({ color: 0x030202, roughness: 0.2, metalness: 0, clearcoat: 0, specularIntensity: 0.55, envMapIntensity: 0.55 });
  m.onBeforeCompile = s => {
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 wp, wn; varying float id;').replace('#include <begin_vertex>', `#include <begin_vertex>
      #ifdef USE_INSTANCING
        vec4 w0 = modelMatrix * instanceMatrix * vec4(position, 1.0); vec3 c0 = (modelMatrix * instanceMatrix * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
      #else
        vec4 w0 = modelMatrix * vec4(position, 1.0); vec3 c0 = (modelMatrix * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
      #endif
      wp = w0.xyz - vec3(c0.x, 0.0, c0.z); wn = normal; id = fract(sin(dot(c0.xz, vec2(12.98, 78.23))) * 43758.54);`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 wp, wn; varying float id; float h2(vec2 q){ return fract(sin(dot(q, vec2(127.1, 311.7)) + id * 71.0) * 43758.5453); }`).replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
      if (abs(wn.y) < 0.5) {
        vec2 q = vec2(abs(wn.x) > 0.5 ? wp.z : wp.x, wp.y) * vec2(2.3, 2.0) + vec2(0.5 + id * 3.0, 0.0), c = floor(q), f = fract(q), fw = fwidth(q);
        float on = step(1.0 - ${lit.toFixed(2)} * (0.35 + 1.5 * id), h2(c + wn.xz * 7.0)), warm = h2(c + 9.0), floorOn = step(0.955, h2(vec2(c.y, 3.0)));
        vec2 e = min(fw * 0.7 + 0.03, 0.4); float box = smoothstep(0.16 - e.x, 0.16 + e.x, f.x) * (1.0 - smoothstep(0.84 - e.x, 0.84 + e.x, f.x)) * smoothstep(0.24 - e.y, 0.24 + e.y, f.y) * (1.0 - smoothstep(0.78 - e.y, 0.78 + e.y, f.y));
        float far = smoothstep(0.35, 1.1, max(fw.x, fw.y)); float win = mix(box * max(on, floorOn * 0.6), ${lit.toFixed(2)} * 0.28, far);
        totalEmissiveRadiance += win * mix(vec3(1.0, 0.36, 0.09), vec3(1.0, 0.68, 0.40), warm) * (0.25 + 1.5 * warm * warm) * ${gain.toFixed(2)};
      }`);
  };
  return m;
}
const block = new THREE.BoxGeometry(1, 1, 1).translate(0, 0.5, 0);
function towers(list, lit, gain) { const x = new THREE.InstancedMesh(block, facade(lit, gain), list.length), o = new THREE.Object3D(); list.forEach(([px, pz, w, h, d, y = 0], i) => { o.position.set(px, y, pz); o.scale.set(w, h, d); o.updateMatrix(); x.setMatrixAt(i, o.matrix); }); x.frustumCulled = false; return x; }

const PITCH = 6, HUB = V(0, 0, 70);
export function skyline(end) {
  const g = new THREE.Group(), list = [], tip = [];
  const add = (x, z, h, i) => { const low = h < 1.2 ? 0.7 : 0, w = 3.5 - low + hash(i, 1) * 0.9, d = 3.5 - low + hash(i, 2) * 0.9; list.push([x, z, w, h, d]); if (h > 7 && hash(i, 3) > 0.35) list.push([x, z, w * 0.66, h * 0.28, d * 0.66, h]); if (h > 13) tip.push(V(x, h * 1.28, z)); };
  let i = 0;
  for (let a = -17; a <= 17; a++) for (let b = -2; b <= 21; b++) { i++; const x = a * PITCH, z = b * PITCH + 4, r = Math.hypot(x - HUB.x, z - HUB.z); if (r < 5 || (Math.abs(x) < 8 && z < 28)) continue; const far = clamp((r - 26) / 40); add(x, z, 0.35 + hash(i, 4) * (0.6 + 1.2 * far) + far * (3 + 24 * hash(i, 5) ** 3), i); }
  for (let z = -8; z > end; z -= PITCH) for (const s of [-1, 1]) for (let k = 0; k < 6; k++) { i++; add(s * (12.5 + k * PITCH), z, 4 + k * 1.2 + 19 * hash(i, 5) ** 2, i); }
  g.add(towers(list, 0.17));
  const lamp = new THREE.InstancedMesh(new THREE.SphereGeometry(0.09, 12, 8), glow(new THREE.Color(1, 0.55, 0.25), 3), 90), o = new THREE.Object3D(); for (let k = 0; k < 90; k++) { o.position.set(k % 2 ? 8.4 : -8.4, 2.4, 22 - Math.floor(k / 2) * 6); o.scale.setScalar(o.position.z > end ? 1 : 0); o.updateMatrix(); lamp.setMatrixAt(k, o.matrix); } g.add(lamp);
  return g;
}

// A journey. Its length is its time, so every light travels at the same speed.
class Path extends THREE.Curve { constructor(p) { super(); this.p = p; this.l = [0]; for (let i = 1; i < p.length; i++) this.l.push(this.l[i - 1] + p[i].distanceTo(p[i - 1])); } getPoint(t, out = V()) { const s = t * this.l.at(-1); let i = 1; while (i < this.l.length - 1 && this.l[i] < s) i++; return out.lerpVectors(this.p[i - 1], this.p[i], clamp((s - this.l[i - 1]) / (this.l[i] - this.l[i - 1] || 1))); } getPointAt(t, o) { return this.getPoint(t, o); } getTangentAt(t, o) { return this.getTangent(t, o); } }
function beam(curve, color, { r = 0.09, seg = 400, dim = 0.16, tail = 7, len = 1 } = {}) {
  const m = new THREE.ShaderMaterial({ transparent: true, uniforms: { head: { value: 0 }, c: { value: color.clone() }, dim: { value: dim }, tail: { value: tail }, len: { value: len }, o: { value: 1 } },
    vertexShader: 'varying float x; varying vec3 n, e; void main(){ x = uv.x; vec4 p = modelViewMatrix * vec4(position, 1.0); n = normalMatrix * normal; e = -p.xyz; gl_Position = projectionMatrix * p; }',
    fragmentShader: `varying float x; varying vec3 n, e; uniform float head, dim, tail, len, o; uniform vec3 c;
      void main(){ float d = (head - x) * len; if (d < 0.0) discard; float f = exp(-d / tail), hot = exp(-d * 2.2), k = 0.55 + 0.45 * abs(dot(normalize(n), normalize(e)));
      gl_FragColor = vec4((c * (dim + 2.6 * f) + vec3(1.0, 0.8, 0.6) * hot * 3.4) * k, o); }` });
  return mesh(new THREE.TubeGeometry(curve, seg, r, 8), m, null, false);
}
const at = (q, t) => { let i = 0; while (i < q.length && q[i] <= t) i++; if (!i) return 0; if (i >= q.length) return 0.99; return (i + (t - q[i - 1]) / (q[i] - q[i - 1] || 1)) / 100; };

export function city({ evidence }) {
  const g = new THREE.Group(), K = 0.118, runs = [], picks = [6, 16, 26, 36, 46, 56, 66, 76, 86, 94];
  const walk = (length, seed, stray) => {
    const DIR = [[1, 0], [0, 1], [-1, 0], [0, -1]], pts = [V(HUB.x, 0, HUB.z)], node = [0, 0], out = seed % 4; let left = length, d = out, k = 0; const half = PITCH / 2;
    // Streets run between the blocks, half a pitch off the hub.
    const sx = seed % 2 ? 1 : -1, sz = seed % 3 ? 1 : -1; pts.push(V(HUB.x + sx * half, 0, HUB.z), V(HUB.x + sx * half, 0, HUB.z + sz * half)); left -= 2 * half; const base = pts[2].clone();
    while (left > 0.01) { k++; const free = left < stray; let nd = d; const h = hash(seed * 17 + k, 6);
      if (free ? h < 0.62 : h < 0.34) nd = (d + (hash(seed * 31 + k, 7) < 0.5 ? 1 : 3)) % 4; if (!free && nd === (out + 2) % 4) nd = out;
      let nx = node[0] + DIR[nd][0], nz = node[1] + DIR[nd][1]; if (Math.abs(base.x + nx * PITCH) > 46 || Math.abs(base.z + nz * PITCH - HUB.z) > 38) { nd = (nd + 1) % 4; nx = node[0] + DIR[nd][0]; nz = node[1] + DIR[nd][1]; }
      const step = Math.min(PITCH, left), p = pts.at(-1); pts.push(V(p.x + DIR[nd][0] * step, 0, p.z + DIR[nd][1] * step)); node[0] = nx; node[1] = nz; d = nd; left -= step; }
    return new Path(pts.reverse());
  };
  picks.forEach((q, j) => [['once', AMBER, 0], ['late', WINE, 1]].forEach(([k, c, w]) => {
    const s = evidence.quantiles[k][q - 1], len = s * K, line = beam(walk(len, j * 2 + w + 3, w ? (s - evidence.quantiles.once[q - 1]) * K : 0), c, { len, seg: Math.round(len * 7), r: w ? 0.24 : 0.2, dim: w ? 0.75 : 0.3, tail: 9 }); line.position.y = 0.16 + w * 0.05 + j * 0.004; g.add(line); runs.push([line, s, w]); }));
  const hub = new THREE.Group(); hub.position.copy(HUB); const core = mesh(new THREE.SphereGeometry(0.75, 48, 32), glow(AMBER, 1.1), V(0, 1.5), false), shell = mesh(new THREE.IcosahedronGeometry(1.75, 1), glass({ flatShading: true, thickness: 1.6 }), V(0, 1.9), false); hub.add(core, shell, lie(ring(2.5, 0.05), 0.06), lie(ring(3.2, 0.025), 0.05)); core.position.y = 1.9; g.add(hub);
  const time = u => 720 * clamp((u - 0.03) / 0.85), pct = (k, u) => `${Math.round(100 * at(evidence.quantiles[k], time(u)))}%`;
  return { group: g, update(u, chapter) {
    const t = time(u), fade = 1 - ease(u, 0.95, 1); runs.forEach(([l, s]) => { l.material.uniforms.head.value = t / s; l.material.uniforms.o.value = fade; });
    let near = 0; runs.forEach(([, s, w]) => { near += Math.exp(-(((t - s) / 14) ** 2)); }); core.material.color.copy(AMBER).multiplyScalar(0.9 + near * 2.4); shell.rotation.y = u * TAU / 6;
  }, clockTags: [{ text: u => clock(time(u)), cls: 'huge', at: V(HUB.x, 6, HUB.z - 20), show: () => 1 }, ...[['once', 'a', -12, 'named at once'], ['late', 'w', 12, 'called something else']].flatMap(([k, c, x, s]) => [{ text: u => pct(k, u), cls: 'huge ' + c, at: V(HUB.x + x, 5, HUB.z - 13), show: () => 1 }, { text: s, cls: c, at: V(HUB.x + x, 5, HUB.z - 8.6), show: () => 1 }])] };
}

// The words themselves. How far each one reaches back is the extra time it cost.
export function words({ evidence, font }) {
  const g = new THREE.Group(), W = evidence.words, tags = [], H = 1.32;
  W.forEach((w, i) => {
    const deep = (w.ratio[0] - 1) * 11, geo = new TextGeometry(w.word, { font, size: 1.36, depth: deep, curveSegments: 10, bevelEnabled: true, bevelThickness: 0.025, bevelSize: 0.018, bevelSegments: 3 });
    geo.computeBoundingBox(); const y = 0.35 + (W.length - 1 - i) * H, side = obsidian({ color: 0x5a0716, roughness: 0.16, metalness: 0.1, emissive: 0x3a0210, emissiveIntensity: 0.9 }), face = P({}, { color: 0xffb066, emissive: 0xff7a22, emissiveIntensity: 0.95, roughness: 0.3, clearcoat: 1 });
    const m = mesh(geo, [face, side], V(-3.4, y, -deep)); m.userData = { face, side, i }; g.add(m); tags.push({ text: `+${Math.round((w.ratio[0] - 1) * 100)}%`, cls: 'big a', at: V(-4.25, y + 0.45, 0.2), show: u => ease(u, 0.05 + i * 0.05, 0.15 + i * 0.05) });
  });
  const items = g.children.slice(); g.add(mesh(new RoundedBoxGeometry(9.4, 0.22, 8.4, 4, 0.08), obsidian(), V(-0.3, 0.11, -2.9)));
  return { group: g, tags, update(u) { const s = (u * W.length) % W.length; items.forEach(m => { const { face, side, i } = m.userData, d = Math.abs(((s - i - 0.5 + W.length * 1.5) % W.length) - W.length / 2), k = Math.exp(-((d / 0.42) ** 2)); face.emissiveIntensity = 0.6 + 1.25 * k; side.emissiveIntensity = 0.8 + 2.6 * k; }); } };
}

export function priority({ evidence }) {
  const g = new THREE.Group(), L = evidence.priority, X = i => (i - 3) * 1.42, S = 6.2, tags = [], bars = [];
  L.forEach((p, i) => { const h = Math.max(0.12, (p.ratio[0] - 1) * S), first = i === 0, c = first ? AMBER : WINE.clone().lerp(new THREE.Color(0.8, 0.06, 0.03), i / 9);
    const light = mesh(new RoundedBoxGeometry(0.42, 1, 0.42, 3, 0.05).translate(0, 0.5, 0), glow(c, first ? 1.3 : 1.2), V(X(i), 0.3), false), shell = mesh(new RoundedBoxGeometry(0.98, h + 0.5, 0.98, 5, 0.09).translate(0, (h + 0.5) / 2, 0), glass({ thickness: 0.7 }), V(X(i), 0.3)); g.add(light, shell); bars.push([light, h, i]);
    tags.push({ text: p.ratio[0].toFixed(2), cls: 'big ' + (first ? 'a' : 'w'), at: V(X(i), h + 1.35), show: u => inout(u, 0.2 + i * 0.04, 0.32 + i * 0.04) }, { text: `${p.level}`, cls: 'm', at: V(X(i), 0.1, 1.35), show: () => 1 }); });
  g.add(mesh(new RoundedBoxGeometry(10.8, 0.28, 2.1, 4, 0.08), obsidian(), V(0, 0.14))); const rail = mesh(new THREE.CylinderGeometry(0.02, 0.02, 10.6, 12).rotateZ(Math.PI / 2), brass(), V(0, 0.29, 1.03)); g.add(rail);
  return { group: g, tags, update(u) { bars.forEach(([l, h, i]) => { l.scale.y = Math.max(0.02, h * ease(u, 0.06 + i * 0.04, 0.32 + i * 0.04) * (1 - ease(u, 0.94, 1))); }); } };
}

// Three sealed rooms. The sleeve lifts and the pair of lights inside keeps true proportions, starting from zero.
export function sealed({ evidence }) {
  const g = new THREE.Group(), T = Object.values(evidence.tests), names = ['choking', 'unconscious', 'San Francisco'], X = i => (i - 1) * 3.35, H = 2.55, sleeves = [], tags = [], rods = [];
  T.forEach((t, i) => {
    g.add(mesh(new RoundedBoxGeometry(2.5, 0.3, 2.5, 4, 0.07), obsidian(), V(X(i), 0.15)), mesh(new RoundedBoxGeometry(2.1, 4.7, 2.1, 5, 0.1), glass({ thickness: 0.35, ior: 1.32 }), V(X(i), 2.68), false));
    for (const [dx, c, h] of [[-0.42, AMBER, H], [0.42, WINE, H * t.ratio[0]]]) { const r = mesh(new THREE.CapsuleGeometry(0.15, 1, 8, 24).translate(0, 0.65, 0).scale(1, 1 / 1.3, 1), glow(c, 1.35), V(X(i) + dx, 0.34), false); g.add(r); rods.push([r, h, i]); }
    const s = mesh(new THREE.BoxGeometry(2.3, 4.85, 2.3), obsidian({ color: 0x0b0808, roughness: 0.22 }), V(X(i), 2.75)), seal = ring(0.34, 0.035); seal.position.z = 1.17; s.add(seal, mesh(new THREE.CircleGeometry(0.3, 40), glow(WINE, 0.5), V(0, 0, 1.165), false)); g.add(s); sleeves.push(s);
    tags.push({ text: t.ratio[0].toFixed(2), cls: 'huge w', at: V(X(i), 5.75), show: u => inout(u, 0.36 + i * 0.11, 0.46 + i * 0.11) }, { text: names[i], cls: 'm', at: V(X(i), -0.02, 1.9), show: () => 1 });
  });
  return { group: g, tags, update(u) { sleeves.forEach((s, i) => { const k = inout(u, 0.12 + i * 0.11, 0.38 + i * 0.11); s.position.y = 2.75 + k * 13; s.scale.setScalar(1 - 0.25 * k); }); rods.forEach(([r, h, i]) => { r.scale.y = Math.max(0.02, h * inout(u, 0.2 + i * 0.11, 0.44 + i * 0.11)); }); } };
}

export function years({ evidence }) {
  const g = new THREE.Group(), Y = evidence.years, n = Y.length, R = 7.6, A = i => mix(-0.70, 0.70, i / (n - 1)), S = 13, pos = i => V(Math.sin(A(i)) * R, 0, 3.6 - Math.cos(A(i)) * R), list = Y.map(([, s], i) => { const p = pos(i); return [p.x, p.z, 0.36, s * S, 0.36]; });
  g.add(towers(list, 0.62, 2.1)); const pts = Y.map(([, s], i) => pos(i).setY(s * S + 0.22)), line = beam(new THREE.CatmullRomCurve3(pts), WINE, { r: 0.05, len: 14, dim: 0.9, tail: 3, seg: 300 }); g.add(line);
  const base = mesh(new THREE.TorusGeometry(R, 0.42, 4, 120, 1.54), obsidian(), V(0, 0.0, 3.6)); base.rotation.set(Math.PI / 2, 0, -Math.PI / 2 - 0.77); base.scale.z = 0.35; g.add(base);
  const p = v => (100 * v).toFixed(1) + '%', a = pts[0], b = pts[n - 1];
  return { group: g, tags: [{ text: p(Y[0][1]), cls: 'big w', at: a.clone().add(V(0, 0.75)), show: () => 1 }, { text: p(Y[n - 1][1]), cls: 'big w', at: b.clone().add(V(0, 0.75)), show: u => inout(u, 0.6, 0.72) }, { text: String(Y[0][0]), cls: 'm', at: pos(0).add(V(0, -0.1, 0.9)), show: () => 1 }, { text: String(Y[n - 1][0]), cls: 'm', at: pos(n - 1).add(V(0, -0.1, 0.9)), show: () => 1 }], update(u) { line.material.uniforms.head.value = 1.02 * ease(u, 0.04, 0.72); line.material.uniforms.o.value = 1 - ease(u, 0.95, 1); } };
}

// The receiver. The camera later passes through its earpiece.
export const EAR = V(-1.62, 5.35, 0);
export function phone() {
  const g = new THREE.Group(), black = obsidian({ roughness: 0.09, color: 0x0a0807 }), cup = () => { const pts = [[0.86, 0.62], [1.02, 0.6], [1.17, 0.5], [1.22, 0.3], [1.17, 0.08], [1.0, -0.16], [0.74, -0.42], [0.66, -0.7], [0.6, -0.7], [0.68, -0.4], [0.9, -0.12], [0.98, 0.1], [0.86, 0.36], [0.86, 0.62]].map(p => new THREE.Vector2(...p)); return new THREE.LatheGeometry(new THREE.SplineCurve(pts).getPoints(90), 120).rotateX(Math.PI / 2); };
  const LOW = V(-1.62, 1.55, 0), curve = new THREE.CatmullRomCurve3([V(-1.62, 5.75, -0.55), V(-1.6, 5.45, -1.05), V(-1.6, 4.4, -1.52), V(-1.6, 3.45, -1.62), V(-1.6, 2.5, -1.52), V(-1.6, 1.45, -1.05), V(-1.62, 1.15, -0.55)]);
  const body = mesh(new THREE.TubeGeometry(curve, 120, 0.5, 40), black); g.add(body, mesh(new THREE.SphereGeometry(0.5, 32, 24), black, curve.getPoint(0)), mesh(new THREE.SphereGeometry(0.5, 32, 24), black, curve.getPoint(1)));
  for (const c of [EAR, LOW]) { const k = mesh(cup(), black, c), r = ring(1.03, 0.035); r.position.copy(c).add(V(0, 0, 0.6)); g.add(k, r); }
  const mesh2 = mesh(new THREE.SphereGeometry(0.98, 64, 24, 0, TAU, 0, 0.95).rotateX(Math.PI / 2).scale(1, 1, 0.35), brass({ roughness: 0.35, color: 0x6b3f1d }), LOW.clone().add(V(0, 0, 0.18))); g.add(mesh2);
  for (let i = 0; i < 37; i++) { const r = Math.sqrt(i / 37) * 0.7, a = i * 2.39996; g.add(mesh(new THREE.SphereGeometry(0.045, 12, 8), glow(AMBER, 1.5), LOW.clone().add(V(Math.cos(a) * r, Math.sin(a) * r, 0.53 - r * r * 0.18)), false)); }
  const coil = Array.from({ length: 900 }, (_, i) => { const t = i / 899, a = t * TAU * 38, c = new THREE.CubicBezierCurve3(V(-1.62, 0.95, -0.9), V(-1.4, -0.9, -1.6), V(1.2, 0.5, -2.6), V(4.8, 0.32, -1.4)).getPoint(t); return c.add(V(Math.cos(a) * 0.05, 0.2 + Math.sin(a) * 0.2, Math.cos(a) * 0.2)); }), cord = beam(new THREE.CatmullRomCurve3(coil), AMBER, { r: 0.034, seg: 2600, len: 30, dim: 0.13, tail: 5 }); g.add(cord);
  const waves = Array.from({ length: 5 }, () => { const w = ring(1, 0.012, new THREE.MeshBasicMaterial({ color: AMBER.clone().multiplyScalar(1.6), transparent: true, depthWrite: false })); w.castShadow = false; g.add(w); return w; });
  return { group: g, tags: [], update(u) { cord.material.uniforms.head.value = 1.25 * u; waves.forEach((w, i) => { const t = (u * 2 + i / 5) % 1; w.position.copy(LOW).add(V(0, 0, 0.8 + t * 3.2)); w.scale.setScalar(0.8 + t * 1.5); w.material.opacity = Math.sin(t * Math.PI) ** 2 * 0.55; }); } };
}

export function heart({ model }) {
  const g = new THREE.Group(), h = model.clone(true), skin = [[/ventricle|chamber/i, glass({ color: 0xff8d86, thickness: 1.1, roughness: 0.1, attenuationColor: 0xc01024, attenuationDistance: 2.2, dispersion: 5, ior: 1.32, emissive: 0x2c0207, envMapIntensity: 1.3 })], [/atrium/i, obsidian({ color: 0x4a0613, roughness: 0.2, metalness: 0.05, emissive: 0x2a0209 })], [/valve/i, brass()], [/./, obsidian({ color: 0x6b0c1d, roughness: 0.24, metalness: 0, emissive: 0x24020a })]];
  h.traverse(o => { if (o.isMesh) { o.material = skin.find(([k]) => k.test(o.name + ' ' + (o.parent?.name || '')))[1]; o.castShadow = true; } });
  const box = new THREE.Box3().setFromObject(h), size = box.getSize(V()), mid = box.getCenter(V()), core = new THREE.Group(), s = 4.3 / size.y; h.position.sub(mid); core.add(h); core.scale.setScalar(s); core.position.y = 3.1; g.add(core);
  const moon = mesh(new THREE.CircleGeometry(3.3, 128), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, vertexShader: 'varying vec2 q; void main(){ q = uv * 2.0 - 1.0; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }', fragmentShader: 'varying vec2 q; void main(){ float r = length(q), e = smoothstep(1.0, 0.985, r); vec3 c = mix(vec3(0.95, 0.36, 0.10), vec3(0.42, 0.030, 0.022), smoothstep(-0.7, 0.9, q.y * 0.8 + r * 0.45)); gl_FragColor = vec4(c * (0.42 + 0.5 * r * r) * e, 1.0); if (e < 0.01) discard; }' }), V(0.2, 3.5, -3.4), false); moon.material.transparent = false; g.add(moon);
  const ember = new THREE.PointLight(0xff5a30, 14, 9); ember.position.set(0, 3, 0.2); const seed = mesh(new THREE.SphereGeometry(0.2, 32, 24), glow(AMBER, 2.5), V(0, 2.9), false); g.add(ember, seed, lie(ring(2.7, 0.03), 0.05), lie(ring(3.0, 0.012), 0.05), mesh(new THREE.CylinderGeometry(2.6, 2.7, 0.2, 120), obsidian(), V(0, 0.1)));
  return { group: g, tags: [], update(u) { core.rotation.y = -0.5 + Math.sin(u * TAU) * 0.5; const k = 0.55 + 0.45 * Math.cos(u * TAU); seed.scale.setScalar(0.5 + 0.7 * k); ember.intensity = 5 + 13 * k; } };
}

// Silence, drawn to scale. Each pane of glass is one minute without help.
export function silence({ evidence, state, font }) {
  const g = new THREE.Group(), W = 11.2, MAX = 480, X = s => (s / MAX - 0.5) * W, Yl = 1.75, [once] = evidence.median, target = () => state.pick < 0 ? once : evidence.words[state.pick].median; let shown = target();
  g.add(mesh(new RoundedBoxGeometry(W + 1.6, 0.26, 3.3, 4, 0.08), obsidian(), V(0.1, 0.13)));
  const panes = Array.from({ length: 9 }, (_, m) => {
    const p = mesh(new RoundedBoxGeometry(0.1, 3.1, 2.3, 4, 0.045), glass({ thickness: 0.35, ior: 1.38, dispersion: 8 }), V(X(m * 60), 1.85), false), edge = mesh(new THREE.BoxGeometry(0.03, 0.03, 2.2), glow(AMBER, 0.2), V(X(m * 60), 3.42), false);
    const num = new TextGeometry(String(m), { font, size: 0.52, depth: 0.06, curveSegments: 10 }); num.computeBoundingBox(); const label = mesh(num, glow(AMBER, 0.2), V(X(m * 60) - num.boundingBox.max.x / 2, 0.42, 1.24), false); g.add(p, edge, label); return [edge, label, m * 60]; });
  const line = beam(new THREE.LineCurve3(V(X(0) - 0.5, Yl), V(X(MAX), Yl)), WINE, { r: 0.075, seg: 200, len: W, dim: 1.0, tail: 2.2 }); g.add(line);
  const gem = (c, s) => { const k = new THREE.Group(); k.add(mesh(new THREE.OctahedronGeometry(s), glass({ flatShading: true, thickness: 0.9 }), null, false), mesh(new THREE.OctahedronGeometry(s * 0.36), glow(c, 2.2), null, false)); g.add(k); return k; }, A = gem(AMBER, 0.42), B = gem(WINE, 0.56), post = () => { const k = mesh(new THREE.CylinderGeometry(0.012, 0.012, 1, 8).translate(0, 0.5, 0), brass(), V(0, Yl), false); g.add(k); return k; }, pa = post(), pb = post();
  A.position.set(X(once), 4.05, 0); pa.position.x = X(once); pa.scale.y = 1.95; const arrive = u => ease(u, 0.5, 0.62), high = () => shown - once < 45 && state.pick >= 0 ? 5.6 : 4.05;
  return { group: g, tags: [{ text: () => clock(once), cls: 'big a', at: V(X(once), 4.05), dx: -1, show: () => 1 }, { text: () => clock(target()), cls: 'huge w', at: () => V(X(shown), high() + 1.35), show: u => state.pick < 0 ? 0 : arrive(u) }],
    update(u) { shown += (target() - shown) * (state.snap ? 1 : 0.12); const now = shown * clamp(u / 0.5), c = state.pick < 0 ? AMBER : WINE; line.material.uniforms.head.value = (0.5 + now / MAX * W) / (W + 0.5); line.material.uniforms.c.value.copy(c);
      panes.forEach(([e, l, s]) => { const k = clamp((now - s + 6) / 12); for (const x of [e, l]) x.material.color.copy(k > 0 ? c : AMBER).multiplyScalar(0.22 + 1.5 * k); });
      const k = arrive(u) * (state.pick < 0 ? 0 : 1); B.position.set(X(shown), high(), 0); B.scale.setScalar(Math.max(0.001, k)); pb.position.x = X(shown); pb.scale.y = Math.max(0.001, (high() - 0.45 - Yl) * k); B.rotation.y = u * TAU; A.rotation.y = -u * TAU; } };
}
