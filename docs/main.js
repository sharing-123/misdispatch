import * as THREE from 'three';
import { Reflector } from 'three/addons/objects/Reflector.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { TexturePass } from 'three/addons/postprocessing/TexturePass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { TTFLoader } from 'three/addons/loaders/TTFLoader.js';
import { Font } from 'three/addons/loaders/FontLoader.js';
import * as build from './scenes.js';

const E = await fetch('evidence.json').then(r => r.json()), { ease, V, clock, EAR } = build, $ = s => document.querySelector(s), n = x => x.toLocaleString('en');
const pc = x => (100 * x).toFixed(1) + '%', r2 = x => x.toFixed(2), state = { pick: 4, snap: false }, small = () => innerWidth <= 820;
const T = E.tests, cap = s => s[0].toUpperCase() + s.slice(1);
const CHAPTERS = [
  { id: 'city', seconds: 8, html: `<h1>Called something <em class="w">else</em></h1><p>${n(E.arrests)} cardiac arrests reached New York’s ambulance dispatchers between 2005 and 2026. One in three came in under another name.</p>` },
  { id: 'journeys', seconds: 12, html: `<h2>Every line is a <em>journey</em>. Its length is time.</h2><p>All the lights move at one speed, so a longer road means a longer wait. Half the arrests named at once had help in ${clock(E.median[0])}. For the others it was ${clock(E.median[1])}.</p><p class="fine">Durations are percentiles of the real records. The streets are invented.</p>` },
  { id: 'words', seconds: 8, html: `<h2>What they were called <em>instead</em></h2><p>Each word reaches back as far as the time it cost, compared with an arrest named at once in the same ZIP code, year and part of the day.</p>` },
  { id: 'priority', seconds: 8, html: `<h2>It was the <em>priority</em>, not the word</h2><p>Every first code carries a level from 1, the most urgent, downwards. Arrests misnamed at level 1 lost almost nothing. At level 6 the wait was ${r2(E.priority[5].ratio[0])} times as long.</p>` },
  { id: 'sealed', seconds: 9, html: `<h2>Three rooms we had not <em>opened</em></h2><p>We wrote down three predictions, registered them, and only then downloaded the records. Choking, unconscious patients and a second city all showed the delay.</p><p class="fine">Amber is the call named or ranked correctly at once, wine the call that was not. Heights start at zero.</p>` },
  { id: 'years', seconds: 8, html: `<h2>Twenty-one years, the same <em>skyline</em></h2><p>Each tower is the share of arrests first called something else. It has not come down. Within a neighbourhood it rose by ${E.trend[0].toFixed(1)} percentage points a decade.</p>` },
  { id: 'phone', seconds: 8, html: `<h2>Somewhere a <em>stranger</em> is on the line</h2><p>The caller says what they see. Often that is a person who will not wake up. The dispatcher has seconds to hear an arrest in it, and sometimes the heart has not stopped yet.</p>` },
  { id: 'heart', seconds: 8, html: `<h2>What the records <em class="w">cannot</em> say</h2><p>They hold no survival. In San Antonio, missed arrests did not end worse. We measured a delay, not lives lost, and the two should never be confused.</p><p class="fine">San Antonio: <a href="https://doi.org/10.1017/S1049023X19005077">Mapp and colleagues, 2020</a>. Heart: <a href="https://humanatlas.io/3d-reference-library">HuBMAP Human Reference Atlas</a>, CC BY 4.0, recoloured.</p>` },
  { id: 'silence', seconds: 8, html: `<h2>Choose the first <em>word</em></h2><div class="pick"><button data-k="-1">arrest</button>${E.words.map((w, i) => `<button data-k="${i}">${w.word}</button>`).join('')}</div><p class="sum"></p><p class="fine">Medians for arrests in New York City, 2005 to 2026. <a href="https://github.com/sharing-123/misdispatch">Data, code and package</a>. <a href="https://osf.io/udrzg">Registration</a>.</p>` },
];
function tally() { const s = $('.sum'); if (!s) return; const w = E.words[state.pick]; s.innerHTML = w ? `Called <span class="w">${w.word}</span>, half of these patients were still waiting after <span class="w">${clock(w.median)}</span>. Named at once, it was <span class="a">${clock(E.median[0])}</span>.` : `Named at once, half of the patients had an ambulance crew beside them within <span class="a">${clock(E.median[0])}</span>.`; document.querySelectorAll('.pick button').forEach(b => b.classList.toggle('on', +b.dataset.k === state.pick)); }
const capture = location.search.includes('capture'); if (capture) document.body.classList.add('capture');
$('#panel').className = 'left'; $('#panel').innerHTML = CHAPTERS[0].html; // Something to read while the city is being built.

let renderer;
try { renderer = new THREE.WebGLRenderer({ canvas: $('#gl'), antialias: false, preserveDrawingBuffer: capture, powerPreference: 'high-performance' }); } catch { document.body.className = 'plain'; $('#panel').innerHTML = CHAPTERS.map(c => `<section>${c.html}</section>`).join(''); tally(); $('#panel').addEventListener('click', e => { if (e.target.dataset.k) { state.pick = +e.target.dataset.k; tally(); } }); throw new Error('WebGL is unavailable, so the page shows its text only'); }
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.12;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(33, 1, 0.1, 420);
scene.fog = new THREE.FogExp2(0x0b0706, 0.0085);
const sky = new THREE.Mesh(new THREE.SphereGeometry(300, 48, 32), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false,
  vertexShader: 'varying vec3 p; void main(){ p = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
  fragmentShader: `varying vec3 p; float r(vec2 q){ return fract(sin(dot(q, vec2(12.9898, 78.233))) * 43758.5453); }
    void main(){ float h = max(p.y, 0.0); vec3 c = vec3(0.0024, 0.0017, 0.0019) + vec3(0.050, 0.017, 0.007) * exp(-h * 9.0) + vec3(0.024, 0.003, 0.008) * exp(-h * 3.2); gl_FragColor = vec4(c + (r(gl_FragCoord.xy) - 0.5) * 0.003, 1.0); }` })); scene.add(sky);
// The room that everything mirrors: dark, with a few warm panels.
const studio = new THREE.Scene(); studio.background = new THREE.Color(0x050303);
for (const [x, y, z, w, h, c, k] of [[0, 9, 0, 8, 8, 0xffd2a0, 5], [-10, 3, 4, 3, 9, 0xff9a4a, 7], [10, 4, -3, 3, 10, 0xc01838, 5], [4, 2, 10, 7, 1, 0xffe4c4, 5], [-5, 5, -10, 8, 1.2, 0xffb070, 5]]) { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), side: THREE.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); studio.add(m); }
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(studio, 0.02).texture; scene.environmentIntensity = 0.75;

const rig = new THREE.Group(), key = new THREE.SpotLight(0xffd9b0, 900, 60, 0.6, 0.85), rim = new THREE.SpotLight(0xff3a4a, 420, 50, 0.8, 1), fill = new THREE.PointLight(0xffb27a, 30, 34);
key.position.set(7, 14, 9); rim.position.set(-9, 6, -8); fill.position.set(-6, 4, 9); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.radius = 10; key.shadow.bias = -0.0004; key.shadow.normalBias = 0.03; key.shadow.camera.near = 4; key.shadow.camera.far = 40;
rig.add(key, rim, fill, key.target, rim.target); scene.add(rig);

// Wet black road. Puddles bend the mirror, and a second sheet carries the soft shadows.
const mirror = new Reflector(new THREE.PlaneGeometry(460, 620), { textureWidth: 1280, textureHeight: 800, clipBias: 0.002, multisample: 4 });
mirror.material.fragmentShader = `uniform sampler2D tDiffuse; varying vec4 vUv; varying vec2 at;
  float h(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); } float ns(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
  void main(){ vec2 q = vUv.xy / vUv.w; float wet = smoothstep(0.32, 0.68, ns(at * 0.33) * 0.65 + ns(at * 1.4) * 0.35); vec2 bend = (vec2(ns(at * 3.0), ns(at * 3.0 + 40.0)) - 0.5) * 0.006 * (1.4 - wet); vec3 c = vec3(0.0); float w = 0.0, s = mix(0.0062, 0.0020, wet);
  for (int i = -4; i <= 4; i++) for (int j = -1; j <= 1; j++) { float k = exp(-float(i * i) * 0.12); c += min(texture2D(tDiffuse, q + bend + vec2(float(j) * 0.0011, float(i) * s)).rgb, 6.0) * k; w += k; }
  vec2 d = abs(at); float lane = smoothstep(0.10, 0.06, abs(d.x - 7.2)) * step(at.y, -20.0) * 0.012; vec3 g = vec3(0.0042, 0.0030, 0.0027);
  float far = 1.0 - exp(-pow(vUv.w * 0.0085, 2.0)); gl_FragColor = vec4(mix(c / w * mix(0.20, 0.50, wet) + g + lane * vec3(1.0, 0.6, 0.3), vec3(0.0033, 0.0021, 0.0018) * 3.0, far), 1.0); }`;
mirror.material.vertexShader = 'uniform mat4 textureMatrix; varying vec4 vUv; varying vec2 at; void main(){ vUv = textureMatrix * vec4(position, 1.0); vec4 w = modelMatrix * vec4(position, 1.0); at = w.xz; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }';
mirror.rotation.x = -Math.PI / 2; mirror.position.set(0, -0.01, -90); scene.add(mirror);
const reflect = mirror.onBeforeRender; // The picture is shifted beside the text, and a mirror image has to shift the other way.
mirror.onBeforeRender = (r, s, c) => { c.projectionMatrix.elements[8] *= -1; reflect(r, s, c); c.projectionMatrix.elements[8] *= -1; };
const shade = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), new THREE.ShadowMaterial({ opacity: 0.7 })); shade.rotation.x = -Math.PI / 2; shade.receiveShadow = true; shade.renderOrder = 1; scene.add(shade);

const shot = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: 4, depthTexture: new THREE.DepthTexture(4, 4, THREE.FloatType) });
const lens = new ShaderPass({ uniforms: { tDiffuse: { value: null }, tDepth: { value: shot.depthTexture }, near: { value: 0.1 }, far: { value: 420 }, focus: { value: 10 }, open: { value: 0.02 }, px: { value: new THREE.Vector2() }, most: { value: 14 } },
  vertexShader: 'varying vec2 v; void main(){ v = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }',
  fragmentShader: `varying vec2 v; uniform sampler2D tDiffuse, tDepth; uniform float near, far, focus, open, most; uniform vec2 px;
    float dist(vec2 u){ float z = texture2D(tDepth, u).x * 2.0 - 1.0; return 2.0 * near * far / (far + near - z * (far - near)); } float coc(float d){ return clamp(abs(d - focus) / d * open / px.y, 0.0, most); }
    void main(){ float cd = dist(v), cc = coc(cd), n = 1.0; vec3 sum = min(texture2D(tDiffuse, v).rgb, 14.0); 
      for (int i = 1; i < 72; i++) { float r = sqrt(float(i) / 72.0) * most, a = float(i) * 2.39996; vec2 u = v + vec2(cos(a), sin(a)) * r * px; float d = dist(u), s = coc(d); if (d > cd) s = min(s, cc * 2.0); float m = smoothstep(r - 0.8, r + 0.8, s); sum += mix(sum / n, min(texture2D(tDiffuse, u).rgb, 14.0), m); n += 1.0; }
      vec2 e = v - 0.5; gl_FragColor = vec4(sum / n * (1.0 - 0.75 * dot(e, e)), 1.0); }` });
const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType }));
const bloom = new UnrealBloomPass(new THREE.Vector2(1, 1), 0.42, 0.7, 0.85); composer.addPass(new TexturePass(shot.texture)); composer.addPass(lens); composer.addPass(bloom); composer.addPass(new OutputPass());
let detail = 1;
function size() { const r = capture ? devicePixelRatio : Math.min(devicePixelRatio, small() ? 2 : 1.5) * detail, w = innerWidth, h = innerHeight; renderer.setPixelRatio(r); composer.setPixelRatio(r); renderer.setSize(w, h, false); composer.setSize(w, h); shot.setSize(Math.round(w * r), Math.round(h * r)); lens.uniforms.px.value.set(1 / (w * r), 1 / (h * r)); lens.uniforms.most.value = Math.max(8, h * r / 64); }
addEventListener('resize', size); size();

const [gltf, ttf] = await Promise.all([new GLTFLoader().loadAsync('heart.glb'), new TTFLoader().loadAsync('InstrumentSerif-Regular.ttf'), ...['400 40px "Instrument Serif"', 'italic 400 40px "Instrument Serif"', '500 20px "Instrument Sans"'].map(f => document.fonts.load(f))]);
const kit = { evidence: E, model: gltf.scene, font: new Font(ttf), state }, Z = [0, 0, -34, -76, -118, -160, -202, -236, -292];
scene.add(build.skyline(-186));
const town = build.city(kit); scene.add(town.group);
const stands = CHAPTERS.map((c, i) => { if (i < 2) return { group: new THREE.Group(), tags: i ? town.clockTags : [], update() {} }; const s = build[c.id](kit); s.group.position.z = Z[i]; scene.add(s.group); return s; });
const box = $('#tags'); stands.forEach(s => { s.nodes = s.tags.map(t => { const d = document.createElement('div'); d.className = 't ' + (t.cls || ''); if (typeof t.text === 'string') d.textContent = t.text; return box.appendChild(d); }); });

// Where the camera rests for each chapter: eye, goal, sideways shift, lens opening. `m` holds the phone version.
const POSE = [
  { eye: V(-10, 40, 150), goal: V(4, 2, 62), side: 0.17, open: 0.012, m: { eye: V(0, 74, 158), goal: V(0, 0, 66) } },
  { eye: V(0, 57, 116), goal: V(0, 0, 67), side: -0.2, open: 0.007, m: { eye: V(0, 100, 128), goal: V(0, 0, 70) } },
  { eye: V(-7.8, 5.6, 14.6), goal: V(0.3, 3.4, -1.2), side: 0.21, open: 0.012, m: { eye: V(-7.4, 8.5, 36), goal: V(0.1, 3.2, -1) } },
  { eye: V(3.2, 4.3, 17.6), goal: V(0, 2.75, 0), side: -0.19, open: 0.016, m: { eye: V(2, 6, 36), goal: V(0, 2.6, 0) } },
  { eye: V(-3.4, 4.2, 17.4), goal: V(0, 2.95, 0), side: 0.2, open: 0.016, m: { eye: V(-2, 6, 34), goal: V(0, 2.9, 0) } },
  { eye: V(0.6, 5.6, 17.4), goal: V(0, 2.2, -2), side: -0.19, open: 0.02, m: { eye: V(0, 7, 30), goal: V(0, 2.2, -2) } },
  { eye: V(5.2, 3.9, 12.8), goal: V(-0.7, 3.2, 0), side: 0.2, open: 0.022, m: { eye: V(4, 4, 20), goal: V(-1.0, 3.2, 0) } },
  { eye: V(-1.6, 3.6, 12.2), goal: V(0, 3.0, 0), side: -0.2, open: 0.022, m: { eye: V(-1, 3.8, 20), goal: V(0, 3, 0) } },
  { eye: V(-5.4, 5.0, 17.6), goal: V(0.2, 2.75, 0), side: 0.21, open: 0.016, m: { eye: V(-4.5, 8.4, 44), goal: V(0, 2.9, 0) } },
];
const rest = i => { const p = POSE[i], m = small() ? { ...p, ...p.m } : p, o = V(0, 0, Z[i]), wide = small() ? 1 : Math.max(1, 1.9 / (innerWidth / innerHeight)); return { eye: m.eye.clone().sub(m.goal).multiplyScalar(wide).add(m.goal).add(o), goal: m.goal.clone().add(o), side: p.side, open: p.open }; };
const eye = V(), goal = V(), v = V(), pointer = { x: 0, y: 0 }, bez = (a, b, c, d, t, o) => o.set(0, 0, 0).addScaledVector(a, (1 - t) ** 3).addScaledVector(b, 3 * t * (1 - t) ** 2).addScaledVector(c, 3 * t * t * (1 - t)).addScaledVector(d, t ** 3);
// Between two rests the camera flies. It cranes over the stands, but goes through the earpiece and through the heart.
function fly(a, b, i, f) {
  if (i === 6 || i === 7) { const via = i === 6 ? EAR.clone().add(V(0, 0, Z[6])) : V(0, 3.1, Z[7]); if (f < 0.5) { const t = f * 2; bez(a.eye, a.eye.clone().lerp(via, 0.5), via.clone().add(V(0, 0, 6)), via, t, eye); goal.lerpVectors(a.goal, via.clone().add(V(0, 0, -4)), ease(t, 0, 0.75)); } else { const t = f * 2 - 1; bez(via, via.clone().add(V(0, 0, -5)), b.eye.clone().add(V(0, 0, 4)), b.eye, t, eye); goal.lerpVectors(via.clone().add(V(0, 0, -4)), b.goal, ease(t, 0, 0.8)); if (goal.z > eye.z - 2) goal.z = eye.z - 2; } return; }
  eye.lerpVectors(a.eye, b.eye, f); goal.lerpVectors(a.goal, b.goal, f); if (i > 1) { const k = Math.sin(f * Math.PI) ** 2; eye.y += k * 6.5; goal.y += k * 2.5; }
}
function draw(s, us, label = 1, side) {
  const last = CHAPTERS.length - 1, i = Math.min(last, Math.floor(s)), k = Math.min(last, i + 1), f = s - i, a = rest(i), b = rest(k), w = innerWidth, h = innerHeight; fly(a, b, i, f);
  const j0 = Math.round(s), u = us[j0], calm = 1 - ease(Math.min(f, 1 - f), 0, 0.3), reach = eye.distanceTo(goal);
  eye.x += (Math.sin(u * 6.2832) * 0.022 + pointer.x * 0.05) * reach * calm; eye.y += pointer.y * 0.025 * reach * calm;
  const shift = small() ? 0 : side ?? THREE.MathUtils.lerp(a.side, b.side, f);
  camera.aspect = w / h; camera.position.copy(eye); camera.lookAt(goal); camera.setViewOffset(w, h, -shift * w, small() ? h * 0.2 : 0, w, h); camera.updateProjectionMatrix(); camera.updateMatrixWorld();
  const air = s < 1 ? 1 : s < 2 ? 1 - f : 0; rig.position.set(0, 0, Math.min(6, goal.z)); shade.position.set(0, 0.012, Math.min(6, goal.z)); shade.visible = air < 0.5; key.castShadow = air < 0.5; key.intensity = 900 * (1 - air); sky.position.copy(eye); scene.fog.density = THREE.MathUtils.lerp(0.0085, 0.0052, air); rim.intensity = 420 * (1 - air);
  lens.uniforms.focus.value = reach; lens.uniforms.open.value = THREE.MathUtils.lerp(a.open, b.open, f); bloom.strength = 0.42;
  town.group.visible = s < 2; if (town.group.visible) town.update(us[s < 0.5 ? 0 : 1]);
  stands.forEach((stand, j) => {
    stand.group.visible = Math.abs(j - s) < 1.35; if (stand.group.visible) stand.update(us[j]); stand.group.updateWorldMatrix(true, false);
    const near = label * (1 - ease(Math.abs(j - s), 0.02, 0.14));
    stand.tags.forEach((t, m) => { const d = stand.nodes[m], o = near * t.show(us[j]); d.style.opacity = o; if (o < 0.01) return; if (typeof t.text === 'function') d.textContent = t.text(us[j]); v.copy(typeof t.at === 'function' ? t.at() : t.at).applyMatrix4(stand.group.matrixWorld).project(camera); const half = d.offsetWidth / 2, x = Math.min(w - half - 12, Math.max(half + 12, (v.x + 1) / 2 * w + (t.dx || 0) * (half + 30))); d.style.transform = `translate(${x.toFixed(1)}px, ${Math.min(h - 26, Math.max(small() ? 62 : 34, (1 - v.y) / 2 * h)).toFixed(1)}px) translate(-50%, -50%)`; });
  });
  renderer.setRenderTarget(shot); renderer.render(scene, camera); renderer.setRenderTarget(null); composer.render();
}
const panel = $('#panel'), way = $('#way i'); let shown = '';
function write(html, cls, opacity = 1) { if (html !== shown) { panel.innerHTML = html; shown = html; tally(); } panel.className = cls; panel.style.opacity = opacity; panel.style.visibility = opacity < 0.02 ? 'hidden' : ''; }
function travel(s, us) { const i = Math.round(s); draw(s, us); write(CHAPTERS[i].html, POSE[i].side > 0 ? 'left' : 'right', 1 - ease(Math.abs(s - i), 0.03, 0.2)); way.style.width = 100 * s / (CHAPTERS.length - 1) + '%'; }
const pace = (t, hold = 0.34) => { const x = t * (CHAPTERS.length - 1), i = Math.floor(x); return i + ease(x - i, hold, 1); };

window.shot = {
  chapters: CHAPTERS.map(({ id, seconds }) => ({ id, seconds })),
  clip(id, u) { state.snap = true; travel(CHAPTERS.findIndex(c => c.id === id), CHAPTERS.map(() => u)); },
  journey(t) { state.snap = true; const L = CHAPTERS.length - 1, x = Math.min(1, t * 1.05) * L, s = x > L - 1 ? L - 1 + ease(x - L + 1, 0.3, 0.9) : pace(x / L); travel(s, CHAPTERS.map((_, i) => Math.min(0.9, Math.max(0, 0.62 + (x - i) * 0.4)))); },
  banner(u) { document.body.classList.add('banner'); draw(0, CHAPTERS.map(() => u), 0, 0.235); write('<h1>Called something <em class="w">else</em></h1><p>One cardiac arrest in three reached New York’s dispatchers<br>under another name, and help took a third longer</p>', ''); },
  choose(u) { // The visitor's hand, for the recording: three words, one after the other.
    const order = [0, 3, 4], x = u * 3, i = Math.min(2, Math.floor(x)), f = x - i; let c = $('#hand'); state.snap = true; state.pick = order[i]; travel(8, CHAPTERS.map(() => Math.min(0.9, f * 1.05))); tally();
    if (!c) { c = document.body.appendChild(document.createElement('div')); c.id = 'hand'; c.innerHTML = '<svg width="26" height="32" viewBox="0 0 26 32"><path d="M2 2v24l6-6 4 10 5-2-4-9h9z" fill="#f4ebdf" stroke="#080605" stroke-width="2" stroke-linejoin="round"/></svg>'; c.style.cssText = 'position:fixed;left:0;top:0;z-index:9'; }
    const spot = k => { const b = document.querySelector(`.pick [data-k="${k}"]`).getBoundingClientRect(); return [b.left + b.width * 0.6, b.top + b.height * 0.55]; }, a = spot(order[i]), b = spot(order[(i + 1) % 3]), g = ease(f, 0.72, 0.97); c.style.transform = `translate(${a[0] + (b[0] - a[0]) * g}px, ${a[1] + (b[1] - a[1]) * g}px)`; },
  pick(k) { state.pick = k; tally(); }, at(s, u = 0.7) { state.snap = true; travel(s, CHAPTERS.map(() => u)); },
};
let picked = -1e9;
panel.addEventListener('click', e => { if (e.target.dataset.k) { state.pick = +e.target.dataset.k; picked = performance.now(); tally(); } });
if (!capture) {
  $('#scroll').style.height = CHAPTERS.length * 190 + 'vh';
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches, want = { x: 0, y: 0 }, place = () => pace(scrollY / Math.max(1, document.documentElement.scrollHeight - innerHeight));
  if (!still) addEventListener('pointermove', e => { want.x = e.clientX / innerWidth * 2 - 1; want.y = 1 - e.clientY / innerHeight * 2; });
  let where = place(), before = 0, slow = 0;
  const tick = now => {
    slow = now - before > 34 && now - before < 400 ? slow + 1 : Math.max(0, slow - 1); before = now; if (slow > 30 && detail > 0.55) { detail *= 0.8; slow = 0; size(); } // Slower machines get fewer pixels, not fewer frames.
    where += (place() - where) * (still ? 1 : 0.075); pointer.x += (want.x - pointer.x) * 0.04; pointer.y += (want.y - pointer.y) * 0.04;
    travel(still ? Math.round(where) : where, CHAPTERS.map((c, i) => still ? 0.75 : i === 8 ? Math.min(0.9, (now - picked) / 1000 / c.seconds % (picked < 0 ? 1 : 1e9)) : now / 1000 / c.seconds % 1)); requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
}
window.ready = true;
