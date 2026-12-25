/* Torn Apes. Models, textures and baked light live in assets/ (built by the scripts in art/). */
const T = AFRAME.THREE, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), UP = V(0, 1, 0);

/* ---------- tweak these ---------- */
const TUNE = {
  roomBrightness: 2.4,
  jump: 1.15, maxJump: 6.5, gravity: 9.8, stickSpeed: 2.4,
  handRoll: 0.9,            // how far palms turn inward, in radians
  monsterWakes: 25,         // seconds before it starts hunting
  monsterRoam: 1.2, monsterChase: 2.7, monsterSees: 9
};
const BODY = [[0, .15], [-.30, .17], [-.57, .17]];      // spheres down from the eyes: [offset, radius]
const HAND_R = .05, START = V(-1.5, 1, 1.5), CEILING = 4.2;

/* ---------- solid world ---------- */
const boxes = [];                                       // {a: min, b: max}
function pushOut(p, r) {                                // moves p out of anything solid; true if it touched
  let hit = false;
  if (p.y < r) { p.y = r; hit = true; }
  if (p.y > CEILING - r) { p.y = CEILING - r; hit = true; }
  for (const { a, b } of boxes) {
    if (p.x < a.x - r || p.x > b.x + r || p.y < a.y - r || p.y > b.y + r || p.z < a.z - r || p.z > b.z + r) continue;
    const c = p.clone().clamp(a, b), d = p.clone().sub(c), l = d.length();
    if (l >= r) continue;
    hit = true;
    if (l > 1e-5) { p.copy(c).addScaledVector(d, r / l); continue; }
    const out = [[p.x - a.x, 'x', a.x - r], [b.x - p.x, 'x', b.x + r], [p.y - a.y, 'y', a.y - r], [b.y - p.y, 'y', b.y + r], [p.z - a.z, 'z', a.z - r], [b.z - p.z, 'z', b.z + r]]
      .filter(o => o[2] > 0 || o[1] !== 'y').sort((m, n) => m[0] - n[0])[0];
    p[out[1]] = out[2];
  }
  return hit;
}
function sweep(from, to, r) {                           // slide a small ball so it can't skip through walls
  const p = from.clone(), n = Math.max(1, Math.ceil(from.distanceTo(to) / (r * .7))), step = to.clone().sub(from).divideScalar(n);
  let hit = false;
  for (let i = 0; i < n; i++) { p.add(step); if (pushOut(p, r)) hit = true; }
  return { p, hit };
}
function clear(p, q, pad = 0, y = 1) {                  // straight line free of anything taller than y?
  for (const { a, b } of boxes) {
    if (a.y > y || b.y < y) continue;
    let t0 = 0, t1 = 1, ok = true;
    for (const k of ['x', 'z']) {
      const d = q[k] - p[k], lo = a[k] - pad, hi = b[k] + pad;
      if (Math.abs(d) < 1e-6) { if (p[k] < lo || p[k] > hi) { ok = false; break; } continue; }
      const m = (lo - p[k]) / d, n = (hi - p[k]) / d;
      t0 = Math.max(t0, Math.min(m, n)); t1 = Math.min(t1, Math.max(m, n));
    }
    if (ok && t0 <= t1) return false;
  }
  return true;
}

/* ---------- a posable ape (used for the player, the mirror and the monster) ---------- */
class Ape {
  constructor(gltf, scale = 1) {
    this.root = gltf.scene; this.scale = scale; this.root.scale.setScalar(scale); this.b = {}; this.rest = {}; this.mats = [];
    this.root.updateMatrixWorld(true);
    const inv = this.root.getWorldQuaternion(new T.Quaternion()).invert();
    this.root.traverse(o => {
      if (o.isBone) {
        this.b[o.name] = o;
        this.rest[o.name] = { q: o.quaternion.clone(), p: o.position.clone(), m: inv.clone().multiply(o.getWorldQuaternion(new T.Quaternion())), pm: inv.clone().multiply(o.parent.getWorldQuaternion(new T.Quaternion())) };
      }
      if (o.isMesh) { o.frustumCulled = false; this.mats.push(o.material); }
    });
    const at = n => this.b[n].getWorldPosition(V());
    this.L1 = at('upperL').distanceTo(at('foreL')); this.L2 = at('foreL').distanceTo(at('handL'));
  }
  order(n) { this.root.traverse(o => { if (o.isMesh) o.renderOrder = n; }); }
  env(tex, k) { for (const m of this.mats) if (m.envMap !== tex) { m.envMap = tex; m.envMapIntensity = k; m.needsUpdate = true; } }
  turn(name, axis, ang) {                               // rotate a joint, axis given in the ape's own space
    const r = this.rest[name], d = new T.Quaternion().setFromAxisAngle(axis, ang);
    this.b[name].quaternion.copy(r.pm).invert().multiply(d).multiply(r.pm).multiply(r.q);
  }
  setWorld(bone, q) { const p = bone.parent.getWorldQuaternion(new T.Quaternion()).invert(); bone.quaternion.copy(p.multiply(q)); }
  reach(S, target, handQ, pole) {                       // two-bone arm: shoulder -> elbow -> wrist
    const up = this.b['upper' + S], fo = this.b['fore' + S], ha = this.b['hand' + S], s = S === 'L' ? 1 : -1;
    const base = this.root.getWorldQuaternion(new T.Quaternion()), sh = up.getWorldPosition(V());
    const d = target.clone().sub(sh), full = this.L1 + this.L2, len = Math.max(d.length(), full * .25), k = Math.max(1, len / (full * .995));
    fo.position.copy(this.rest['fore' + S].p).multiplyScalar(k); ha.position.copy(this.rest['hand' + S].p).multiplyScalar(k);
    const a = this.L1 * k, b = this.L2 * k, dir = d.normalize(), c = T.MathUtils.clamp((a * a + len * len - b * b) / (2 * a * len), -1, 1);
    const side = pole.clone().addScaledVector(dir, -pole.dot(dir)).normalize();
    const el = sh.clone().addScaledVector(dir, a * c).addScaledVector(side, a * Math.sqrt(1 - c * c));
    const aim = (bone, name, from, to) => {
      const restDir = V(s, 0, 0).applyQuaternion(base), q = new T.Quaternion().setFromUnitVectors(restDir, to.clone().sub(from).normalize());
      this.setWorld(bone, q.multiply(base).multiply(this.rest[name].m)); bone.updateMatrixWorld(true);
    };
    aim(up, 'upper' + S, sh, el); aim(fo, 'fore' + S, el, sh.clone().addScaledVector(dir, len));
    this.setWorld(ha, handQ.clone().multiply(this.rest['hand' + S].m)); ha.updateMatrixWorld(true);
  }
  curl(S, point, grip, thumb) {
    const s = S === 'L' ? -1 : 1, Z = V(0, 0, 1), Y = V(0, 1, 0);
    [point, grip, grip].forEach((g, i) => { this.turn(`f${i}a${S}`, Z, s * (.12 + g * 1.1)); this.turn(`f${i}b${S}`, Z, s * (.15 + g * 1.3)); });
    this.turn('f3a' + S, Y, s * thumb * .6); this.turn('f3b' + S, Y, s * thumb * .5);
  }
}
const handQuat = (S, fingers, back) => {                // orientation from finger direction + back-of-hand direction
  const x = fingers.clone().multiplyScalar(S === 'L' ? 1 : -1).normalize(), z = x.clone().cross(back).normalize(), y = z.clone().cross(x);
  return new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(x, y, z));
};

/* ---------- sound, all synthesised ---------- */
class Sound {
  start(at) {
    if (this.c) { this.c.resume(); return; }
    const c = this.c = new (window.AudioContext || window.webkitAudioContext)(), n = this.noise = c.createBuffer(1, c.sampleRate * 2, c.sampleRate), d = n.getChannelData(0);
    for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    this.out = c.createGain(); this.out.gain.value = .8; this.out.connect(c.destination);
    for (const [f, g] of [[50, .05], [100.4, .03], [37, .07]]) { const o = c.createOscillator(), k = c.createGain(); o.frequency.value = f; k.gain.value = g; o.connect(k).connect(this.out); o.start(); }
    const w = c.createBufferSource(), lp = c.createBiquadFilter(), g = c.createGain(); w.buffer = n; w.loop = true; lp.type = 'lowpass'; lp.frequency.value = 180; g.gain.value = .12; w.connect(lp).connect(g).connect(this.out); w.start();
  }
  panner(p) { const q = this.c.createPanner(); q.panningModel = 'HRTF'; q.refDistance = 1.2; q.rolloffFactor = 1.3; q.positionX.value = p.x; q.positionY.value = p.y; q.positionZ.value = p.z; q.connect(this.out); return q; }
  thud(p, vol, freq = 300) {
    if (!this.c) return; const c = this.c, t = c.currentTime, s = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain();
    s.buffer = this.noise; f.type = 'lowpass'; f.frequency.value = freq; g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(.001, t + .16); s.connect(f).connect(g).connect(this.panner(p)); s.start(t, Math.random()); s.stop(t + .2);
  }
  growl(p, vol, len = 1.3, base = 48) {
    if (!this.c) return; const c = this.c, t = c.currentTime, g = c.createGain(), f = c.createBiquadFilter(), pan = this.panner(p); f.type = 'bandpass'; f.frequency.setValueAtTime(260, t); f.frequency.linearRampToValueAtTime(620, t + len * .4); f.frequency.linearRampToValueAtTime(200, t + len); f.Q.value = 1.4;
    g.gain.setValueAtTime(.001, t); g.gain.linearRampToValueAtTime(vol, t + .15); g.gain.exponentialRampToValueAtTime(.001, t + len);
    for (const m of [1, 1.03, 2.02]) { const o = c.createOscillator(), l = c.createOscillator(), lg = c.createGain(); o.type = 'sawtooth'; o.frequency.setValueAtTime(base * m * 1.3, t); o.frequency.linearRampToValueAtTime(base * m * .8, t + len); l.frequency.value = 23; lg.gain.value = 14; l.connect(lg).connect(o.frequency); o.connect(f); o.start(t); l.start(t); o.stop(t + len); l.stop(t + len); }
    f.connect(g).connect(pan);
  }
  listener(p, f) { if (!this.c) return; const l = this.c.listener; if (l.positionX) { l.positionX.value = p.x; l.positionY.value = p.y; l.positionZ.value = p.z; l.forwardX.value = f.x; l.forwardY.value = f.y; l.forwardZ.value = f.z; } else { l.setPosition(p.x, p.y, p.z); l.setOrientation(f.x, f.y, f.z, 0, 1, 0); } }
}

/* ---------- monster route map ---------- */
const NODE = [[0, 3], [0, -3.5], [0, -7.15], [0, -12.2], [4.2, -12.2], [7.6, -12.2], [7.6, .8], [5.5, 1.6], [2, 2.6], [10.9, -12.2], [10.9, 1]].map(a => V(a[0], 0, a[1]));
const EDGE = [[0, 1], [0, 8], [1, 2], [1, 8], [2, 3], [3, 4], [4, 5], [5, 6], [6, 7], [7, 8], [5, 9], [9, 10], [10, 6]];
function nearest(p) { let best = 0, bd = 1e9; NODE.forEach((n, i) => { const d = n.distanceTo(V(p.x, 0, p.z)) + (clear(p, n, .1) ? 0 : 50); if (d < bd) { bd = d; best = i; } }); return best; }
function route(a, b) {
  const dist = NODE.map(() => 1e9), prev = [], left = new Set(NODE.keys()); dist[a] = 0;
  while (left.size) {
    const u = [...left].sort((m, n) => dist[m] - dist[n])[0]; left.delete(u); if (u === b) break;
    for (const [m, n] of EDGE) { const v = m === u ? n : n === u ? m : -1; if (v < 0) continue; const d = dist[u] + NODE[u].distanceTo(NODE[v]); if (d < dist[v]) { dist[v] = d; prev[v] = u; } }
  }
  const out = [b]; while (out[0] !== a && prev[out[0]] !== undefined) out.unshift(prev[out[0]]); return out;
}

AFRAME.registerComponent('torn-apes', {
  init() {
    this.rig = document.getElementById('rig').object3D; this.cam = document.getElementById('cam').object3D;
    this.hands = ['left', 'right'].map((side, i) => ({ side, S: side === 'left' ? 'L' : 'R', el: document.getElementById(side), pos: V(), last: null, touch: false }));
    this.vel = V(); this.hist = []; this.sound = new Sound(); this.keys = {}; this.info = document.getElementById('info'); this.time = 0; this.best = 0; this.fade = 0;
    addEventListener('keydown', e => { this.keys[e.code] = true; this.sound.start(); }); addEventListener('keyup', e => { this.keys[e.code] = false; });
    addEventListener('blur', () => { this.keys = {}; });
    addEventListener('pointerdown', () => this.sound.start()); this.el.addEventListener('enter-vr', () => { this.sound.start(); this.settle = 20; });
    this.load().catch(e => { console.error(e); this.info.textContent = location.protocol === 'file:' ? 'Put these files on a website (GitHub Pages works) to play. Browsers block 3D models when you open the file directly.' : 'Could not load the game files: ' + e.message; });
  },
  async load() {
    const gl = new T.GLTFLoader(), tl = new T.TextureLoader(), A = 'assets/', scene = this.el.object3D;
    const [room, ape, twin, mon, light, cols] = await Promise.all([gl.loadAsync(A + 'warehouse.glb'), gl.loadAsync(A + 'ape.glb'), gl.loadAsync(A + 'ape.glb'), gl.loadAsync(A + 'monster.glb'), tl.loadAsync(A + 'warehouse_light.jpg'),
      fetch(A + 'colliders.json').then(r => { if (!r.ok) throw Error('colliders.json'); return r.json(); })]);
    for (const [x0, x1, y0, y1, z0, z1] of cols) boxes.push({ a: V(x0, z0, -y1), b: V(x1, z1, -y0) });   // Blender is z-up
    light.flipY = false; light.channel = 1; light.colorSpace = T.SRGBColorSpace; light.anisotropy = 4;
    const jobs = []; this.lit = [];
    room.scene.traverse(o => {
      if (!o.isMesh) return; const n = o.material.name;
      if (n.startsWith('glow')) { o.material = new T.MeshBasicMaterial({ color: n === 'glowred' ? 0xff3a28 : 0xf2faff }); return; }
      const m = o.material = new T.MeshStandardMaterial({ roughness: { floor: .55, metal: .5, dark: .55, blue: .5, yellow: .5, red: .5, green: .5 }[n] || .9, lightMap: light, lightMapIntensity: Math.PI * 2 * TUNE.roomBrightness }); m.normalScale.set(1, -1); this.lit.push(m);
      for (const [slot, suf] of [['map', ''], ['normalMap', '_n']]) jobs.push(tl.loadAsync(`${A}tex/${n}${suf}.jpg`).then(t => { t.wrapS = t.wrapT = T.RepeatWrapping; t.flipY = false; t.anisotropy = 8; if (!suf) t.colorSpace = T.SRGBColorSpace; m[slot] = t; m.needsUpdate = true; }));
    });
    await Promise.all(jobs);
    // Light probes: photograph each room so the characters are lit by the place they stand in.
    const pm = new T.PMREMGenerator(this.el.renderer), tmp = new T.Scene(); tmp.background = new T.Color(0x020304); tmp.add(room.scene);
    this.probes = [[0, 0], [0, -11.5], [4.2, -12.2], [7.7, -4], [10.9, 2], [10.9, -10]].map(([x, z]) => { room.scene.position.set(-x, -1.3, -z); room.scene.updateMatrixWorld(true); return { p: V(x, 0, z), t: pm.fromScene(tmp, .03, .05, 40).texture }; });
    room.scene.position.set(0, 0, 0); scene.add(room.scene);
    const lamp = this.lamp = new T.SpotLight(0xfff0d8, 5, 14, .5, .8, 1.3); this.cam.add(lamp, lamp.target); lamp.position.set(.12, .12, 0); lamp.target.position.set(0, -.1, -1);
    this.me = new Ape(ape); this.me.order(3); scene.add(this.me.root); this.me.b.head.scale.setScalar(.001);
    this.twin = new Ape(twin); this.twin.order(2); this.buildMirror(scene);
    this.monster = new Ape(mon, 1.75); this.monster.order(3); scene.add(this.monster.root);
    for (const m of this.monster.mats) if (m.name === 'pupil') { m.emissive.set(0xff1505); m.emissiveIntensity = 3; }
    this.board = this.makeBoard(); scene.add(this.board.mesh);
    const black = this.black = new T.Mesh(new T.SphereGeometry(.12, 12, 8), new T.MeshBasicMaterial({ color: 0, transparent: true, opacity: 0, side: T.BackSide, depthTest: false })); black.renderOrder = 99; this.cam.add(black);
    this.reset(); this.ready = true; this.info.textContent = 'VR: push off the floor with your hands to move (or left stick), right stick turns. Computer: W A S D, Space to hop, drag to look.';
  },
  buildMirror(scene) {                                  // on the west wall of the main room
    const x = -5.94, z = -2.35, w = 1.7, h = 2; this.mirrorX = x; this.mirrorZ = z;
    const g = this.mirrorGroup = new T.Group(); g.position.x = 2 * x; g.scale.x = -1; g.add(this.twin.root); scene.add(g);
    const pane = this.pane = new T.Mesh(new T.PlaneGeometry(w, h), new T.ShaderMaterial({ depthFunc: T.AlwaysDepth,
      vertexShader: 'varying vec2 u; void main(){u=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
      fragmentShader: 'varying vec2 u; void main(){ vec3 c=mix(vec3(.10,.125,.14),vec3(.025,.032,.04),abs(u.y-.42)*1.7); gl_FragColor=vec4(c,1.); gl_FragDepth=1.; }' }));
    pane.position.set(x, h / 2 + .06, z); pane.rotation.y = Math.PI / 2; pane.renderOrder = 1; scene.add(pane);
    const glass = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ color: 0x1b2226 })); glass.position.copy(pane.position); glass.position.x -= .01; glass.rotation.copy(pane.rotation); scene.add(glass);
    const fm = this.frameMat = new T.MeshStandardMaterial({ color: 0x8a6a3a, roughness: .45, metalness: .6 });
    for (const [a, b, c, d] of [[0, h + .1, .12, w + .24], [0, .03, .12, w + .24], [w / 2 + .06, h / 2 + .06, h + .1, .12], [-w / 2 - .06, h / 2 + .06, h + .1, .12]]) { const m = new T.Mesh(new T.BoxGeometry(.07, c, d), fm); m.position.set(x, b, z + a); m.renderOrder = 3; scene.add(m); }
  },
  makeBoard() {
    const c = document.createElement('canvas'); c.width = 1024; c.height = 512; const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace;
    const mesh = new T.Mesh(new T.PlaneGeometry(2.4, 1.2), new T.MeshBasicMaterial({ map: t, transparent: true })); mesh.position.set(-3.6, 2.15, -6.93 + .02); mesh.position.set(-5.97, 2.95, 1.6); mesh.rotation.y = Math.PI / 2;
    const draw = (big, small) => { const g = c.getContext('2d'); g.clearRect(0, 0, 1024, 512); g.textAlign = 'center'; g.fillStyle = '#8e1a12'; g.font = '900 150px Impact, "Arial Black", sans-serif'; g.fillText(big, 512, 230); g.fillStyle = '#22282b'; g.font = '700 58px "Courier New", monospace'; small.split('\n').forEach((s, i) => g.fillText(s, 512, 330 + i * 70)); t.needsUpdate = true; };
    return { mesh, draw };
  },
  reset() {
    this.rig.position.set(0, 0, 0); this.rig.updateMatrixWorld(true); const h = this.cam.getWorldPosition(V()); this.rig.position.set(START.x - h.x, START.y - h.y, START.z - h.z); this.vel.set(0, 0, 0); this.hist = [];
    this.hands.forEach(q => { q.last = null; q.touch = false; }); this.time = 0; this.caught = 0;
    this.mon = { p: V(10.9, 0, 1), yaw: 0, state: 'sleep', path: [], lost: 0, voice: 3, feet: [V(), V()], step: 0, stride: 0 }; this.plant(true);
    this.board.draw('TORN APES', this.best ? `BEST ${this.best}s\nIT WAKES UP SOON` : 'DO NOT LET IT\nCATCH YOU');
  },
  probe(p) { let b = this.probes[0]; for (const q of this.probes) if (q.p.distanceToSquared(V(p.x, 0, p.z)) < b.p.distanceToSquared(V(p.x, 0, p.z))) b = q; return b.t; },
  pads() {
    const s = this.el.renderer.xr.getSession && this.el.renderer.xr.getSession(), r = {};
    if (s) for (const i of s.inputSources) if (i.gamepad) r[i.handedness] = i.gamepad;
    return r;
  },
  buzz(h, k, ms) { const a = this.pads()[h.side]?.hapticActuators?.[0]; if (a && a.pulse) a.pulse(k, ms); },
  tick(t, ms) {
    if (!this.ready) return; const dt = Math.min(ms / 1000, .04); if (dt <= 0) return;
    this.pad = this.pads(); this.vr = !!this.el.renderer.xr.isPresenting;
    if (this.settle && this.vr && --this.settle === 0) this.reset();   // headset height is known now
    if (this.caught > 0) this.tickCaught(dt); else { this.time += dt; this.move(dt); }
    this.tickMonster(dt); this.poseMe(); this.fadeTo(dt);
  },
  /* Push off anything solid with your hands: while a hand grips a surface, your body moves instead of the hand. */
  move(dt) {
    const rig = this.rig, L = this.pad.left, R = this.pad.right, before = rig.position.clone();
    const stick = p => p ? [p.axes[2] ?? p.axes[0] ?? 0, p.axes[3] ?? p.axes[1] ?? 0] : [0, 0];
    const fwd = this.cam.getWorldDirection(V()).negate().setY(0).normalize(), right = fwd.clone().cross(UP);
    const [lx, ly] = stick(L), k = this.keys, wx = (k.KeyD ? 1 : 0) - (k.KeyA ? 1 : 0) + (Math.abs(lx) > .15 ? lx : 0), wz = (k.KeyW ? 1 : 0) - (k.KeyS ? 1 : 0) - (Math.abs(ly) > .15 ? ly : 0);
    const walk = V().addScaledVector(right, wx).addScaledVector(fwd, wz).clampLength(0, 1).multiplyScalar(TUNE.stickSpeed);
    const [rx] = stick(R);
    if (Math.abs(rx) > .7 && !this.snapped) { this.snapped = true; const h = this.cam.getWorldPosition(V()), a = -Math.sign(rx) * Math.PI / 4; rig.position.sub(h).applyAxisAngle(UP, a).add(h); rig.rotation.y += a; this.hands.forEach(q => { q.last = null; q.touch = false; }); this.hist = []; before.copy(rig.position); }
    if (Math.abs(rx) < .4) this.snapped = false;
    const held = this.hands.some(h => h.touch);
    if (!held) { this.vel.y -= TUNE.gravity * dt; rig.position.addScaledVector(this.vel, dt); }
    rig.position.addScaledVector(walk, dt); rig.updateMatrixWorld(true);
    let push = V(), n = 0;
    if (this.vr) for (const h of this.hands) {
      if (!this.pad[h.side]) { h.last = null; h.touch = false; continue; }
      const head = this.cam.getWorldPosition(V()), goal = h.el.object3D.getWorldPosition(V()); goal.sub(head).clampLength(0, 1.1).add(head);
      if (!h.last) { h.last = head.clone().add(V(0, -.25, 0)); h.last = sweep(h.last, goal, HAND_R).p; }
      const probe = goal.clone(); probe.y -= 2 * TUNE.gravity * dt * dt;
      const s = sweep(h.last, probe, HAND_R), was = h.touch; h.touch = s.hit;
      if (s.hit) { if (was) s.p.lerpVectors(h.last, s.p, .03); push.add(s.p).sub(goal); n++; if (!was) { const v = goal.distanceTo(h.last) / dt; this.sound.thud(s.p, Math.min(1, .15 + v * .15), 500); this.buzz(h, Math.min(1, .2 + v * .1), 30); } }
      h.goal = goal; h.stick = s.p;
    }
    if (n) rig.position.addScaledVector(push, 1 / n);
    // keep head and body out of walls and off the floor
    rig.updateMatrixWorld(true); const head = this.cam.getWorldPosition(V()); let ground = false;
    for (let i = 0; i < 3; i++) for (const [o, r] of BODY) { const p = head.clone(); p.y += o; const q = p.clone(); if (pushOut(q, r)) { const d = q.sub(p); if (d.y > 1e-4) ground = true; if (d.y < -1e-4 && this.vel.y > 0) this.vel.y = 0; head.add(d); rig.position.add(d); if (!n) { const m = d.clone().normalize(), into = this.vel.dot(m); if (into < 0) this.vel.addScaledVector(m, -into); } } }
    if (head.x < -7 || head.x > 14 || head.z > 8 || head.z < -16 || head.y < -1) return this.reset();
    rig.updateMatrixWorld(true);
    this.hist.push(rig.position.clone().sub(before).divideScalar(dt)); if (this.hist.length > 6) this.hist.shift();
    if (n) { this.vel.set(0, 0, 0); this.wasHeld = true; }
    else {
      if (this.wasHeld) { this.wasHeld = false; const v = this.hist.reduce((a, b) => a.add(b), V()).divideScalar(this.hist.length).sub(walk); if (v.length() > .5) this.vel.copy(v.multiplyScalar(TUNE.jump).clampLength(0, TUNE.maxJump)); }
      if (ground) { const f = Math.exp(-5 * dt); this.vel.x *= f; this.vel.z *= f; if (k.Space && !this.vr) this.vel.y = 4; }
    }
    for (const h of this.hands) if (h.goal) { const now = h.el.object3D.getWorldPosition(V()); h.last = h.touch ? h.stick.clone() : sweep(h.last || head, now.sub(head).clampLength(0, 1.1).add(head), HAND_R).p; h.pos.copy(h.last); h.goal = null; }
    this.moving = walk.length() > .1 ? (this.moving || 0) + dt * 7 : 0;
  },
  poseMe() {
    const head = this.cam.getWorldPosition(V()), dir = this.cam.getWorldDirection(V()).negate(), me = this.me;
    const flat = Math.hypot(dir.x, dir.z), yaw = Math.atan2(dir.x, dir.z), pitch = Math.atan2(dir.y, flat);
    let d = yaw - (this.bodyYaw ?? yaw); d = Math.atan2(Math.sin(d), Math.cos(d)); this.bodyYaw = (this.bodyYaw ?? yaw) + d * .25;
    me.root.position.copy(head); me.root.rotation.set(0, this.bodyYaw, 0); me.root.translateZ(-.09); me.root.updateMatrixWorld(true);
    me.turn('head', V(1, 0, 0), -pitch); const hq = me.b.head.quaternion.clone(); me.turn('head', V(0, 1, 0), d * .75); 
    const a = me.rest.head, look = new T.Quaternion().setFromEuler(new T.Euler(-pitch, d * .75, 0, 'YXZ')); me.b.head.quaternion.copy(a.pm).invert().multiply(look).multiply(a.pm).multiply(a.q);
    const F = V(0, 0, 1).applyQuaternion(me.root.quaternion), Lf = V(1, 0, 0).applyQuaternion(me.root.quaternion);
    this.hands.forEach((h, i) => {
      const s = i ? -1 : 1, p = this.pad[h.side], tracked = this.vr && p; let q, target;
      if (tracked) {
        const cq = h.el.object3D.getWorldQuaternion(new T.Quaternion()), f = V(0, 0, -1).applyQuaternion(cq), back = V(-s * Math.sin(TUNE.handRoll), Math.cos(TUNE.handRoll), 0).applyQuaternion(cq);
        q = handQuat(h.S, f, back); target = h.pos.clone().addScaledVector(f, -.05); me.curl(h.S, p.buttons[0]?.value || 0, p.buttons[1]?.value || 0, p.buttons.slice(3, 6).some(b => b.touched) ? 1 : 0);
      } else {                                          // computer: arms swing like an ape walking on its knuckles
        const sw = Math.sin((this.moving || 0) + i * Math.PI), on = this.moving ? 1 : 0; target = head.clone().addScaledVector(Lf, s * .27).addScaledVector(F, .33 + sw * .2 * on).add(V(0, -.40 + Math.max(0, Math.cos((this.moving || 0) + i * Math.PI)) * .12 * on, 0));
        q = handQuat(h.S, F.clone().addScaledVector(UP, -.35).addScaledVector(Lf, -s * .15).normalize(), UP.clone().addScaledVector(Lf, s * .3)); me.curl(h.S, .15, .2, 0); h.pos.copy(target);
      }
      me.reach(h.S, target, q, UP.clone().multiplyScalar(-1).addScaledVector(Lf, s * .7).addScaledVector(F, -.5));
    });
    me.env(this.probe(head), .8);
    // mirror
    const see = head.x > this.mirrorX + .1 && head.x < this.mirrorX + 5 && Math.abs(head.z - this.mirrorZ) < 4.5; this.pane.visible = this.twin.root.visible = see;
    if (see) { this.twin.root.position.copy(me.root.position); this.twin.root.quaternion.copy(me.root.quaternion); for (const n in me.b) { this.twin.b[n].position.copy(me.b[n].position); this.twin.b[n].quaternion.copy(me.b[n].quaternion); } this.twin.env(this.probe(head), .8); }
    this.sound.listener(head, dir);
  },
  plant(force) {                                        // the monster drags itself along on its hands
    const m = this.mon, f = V(Math.sin(m.yaw), 0, Math.cos(m.yaw)), l = V(f.z, 0, -f.x);
    m.goal = [1, -1].map(s => m.p.clone().addScaledVector(l, s * .62).addScaledVector(f, .62)); if (force) m.feet = m.goal.map(g => g.clone()); m.from = m.feet.map(g => g.clone());
  },
  tickMonster(dt) {
    const m = this.mon, me = this.cam.getWorldPosition(V()), flat = V(me.x, 0, me.z), dist = m.p.distanceTo(flat); let speed = 0, target = null;
    if (m.state === 'sleep') { if (this.time > TUNE.monsterWakes) { m.state = 'roam'; m.path = []; this.sound.growl(m.p, 3, 2.2, 40); this.board.draw("IT'S AWAKE", 'RUN'); } }
    else if (this.caught > 0) { target = flat; }
    else {
      const f = V(Math.sin(m.yaw), 0, Math.cos(m.yaw)), to = flat.clone().sub(m.p).normalize(), sees = dist < TUNE.monsterSees && clear(m.p, flat, 0, Math.max(.4, me.y)) && (f.dot(to) > -.1 || dist < 2.5);
      if (sees) { if (m.state !== 'chase') { m.state = 'chase'; this.sound.growl(m.p, 4, 1.6, 62); } m.lost = 0; m.seen = flat.clone(); } else if (m.state === 'chase' && (m.lost += dt) > 6) { m.state = 'roam'; m.path = []; }
      speed = m.state === 'chase' ? TUNE.monsterChase : TUNE.monsterRoam;
      if (m.state === 'chase' && clear(m.p, flat, .3, .5)) { target = flat; m.path = []; }
      else {
        m.think = (m.think || 0) - dt;
        if (!m.path.length || (m.state === 'chase' && m.think < 0)) { m.think = .7; const a = nearest(m.p), b = m.state === 'chase' ? nearest(flat) : Math.floor(Math.random() * NODE.length); m.path = route(a, b); if (m.path.length > 1 && clear(m.p, NODE[m.path[1]], .3, .5)) m.path.shift(); }
        target = NODE[m.path[0]];
        if (m.state === 'chase' && m.path.length === 1 && m.p.distanceTo(target) < .6) m.corner = 2.5;   // end of the route: squeeze in after them
        if ((m.corner = (m.corner || 0) - dt) > 0 && m.state === 'chase') target = flat; else if (m.p.distanceTo(target) < .35) m.path.shift();
      }
      if (dist < .95 && Math.abs(me.y) < 2.4 && clear(m.p, flat, 0, Math.max(.4, me.y))) this.getCaught();
    }
    if (target) {
      const to = target.clone().sub(m.p); if (to.lengthSq() > .001) { let d = Math.atan2(to.x, to.z) - m.yaw; d = Math.atan2(Math.sin(d), Math.cos(d)); m.yaw += T.MathUtils.clamp(d, -3.5 * dt, 3.5 * dt); if (speed) m.p.addScaledVector(to.normalize(), Math.min(speed * dt, target.distanceTo(m.p))); }
      const b = m.p.clone(); b.y = .6; pushOut(b, .42); m.p.set(b.x, 0, b.z);
    }
    if ((m.voice -= dt) < 0) { m.voice = 3 + Math.random() * 5; if (m.state !== 'sleep') this.sound.growl(m.p, m.state === 'chase' ? 3 : 1.4, 1.2, m.state === 'chase' ? 60 : 44); }
    // hand-over-hand walk
    const o = this.monster, T0 = performance.now() / 1000, rate = speed ? speed * 1.05 + .5 : 0;
    if (rate) { m.stride += dt * rate; if (m.stride >= 1) { m.stride = 0; this.sound.thud(m.feet[m.step], 1.6, 170); m.step ^= 1; this.plant(false); } const i = m.step, e = m.stride * m.stride * (3 - 2 * m.stride); this.plantGoal(m, i, speed); m.feet[i].lerpVectors(m.from[i], m.goal[i], e); m.feet[i].y = Math.sin(Math.PI * e) * .32; }
    const swing = rate ? Math.sin(m.stride * Math.PI) : 0, sleep = m.state === 'sleep', lunge = this.caught > 0 ? 1 : 0;
    o.root.position.set(m.p.x, (sleep ? 1.38 + Math.sin(T0 * 1.2) * .02 : 1.42 + swing * .1) + lunge * .05, m.p.z); o.root.rotation.set(sleep ? .25 : .2 + swing * .06, m.yaw, (m.step ? 1 : -1) * swing * .07, 'YXZ'); o.root.updateMatrixWorld(true);
    const want = Math.atan2(me.y - o.root.position.y, dist); o.turn('head', V(1, 0, 0), sleep ? .5 : T.MathUtils.clamp(-want, -.5, .7) - .1); o.turn('jaw', V(1, 0, 0), sleep ? 0 : lunge ? .3 + Math.sin(T0 * 30) * .25 : m.state === 'chase' ? .25 + Math.sin(T0 * 9) * .1 : .06);
    const F = V(Math.sin(m.yaw), 0, Math.cos(m.yaw)), Lf = V(F.z, 0, -F.x);
    ['L', 'R'].forEach((S, i) => { const s = i ? -1 : 1, g = lunge ? me.clone().addScaledVector(Lf, s * .28).add(V(0, -.1, 0)) : m.feet[i].clone().add(V(0, .16, 0)).addScaledVector(F, -.2); o.reach(S, g, handQuat(S, F.clone().addScaledVector(UP, lunge ? 0 : -.35).normalize(), UP), V(0, .2, 0).addScaledVector(Lf, s).addScaledVector(F, -.6)); o.curl(S, .12, .12, 0); });
    o.env(this.probe(m.p), .9);
    // lights stutter when it is close
    const near = m.state === 'chase' ? T.MathUtils.clamp(1 - dist / 8, 0, 1) : 0, fl = 1 - near * .55 * (Math.sin(T0 * 31) * Math.sin(T0 * 13.7) > .25 ? 1 : 0); for (const q of this.lit) q.lightMapIntensity = Math.PI * 2 * TUNE.roomBrightness * fl;
    this.frameMat.envMap = this.probes[0].t;
  },
  plantGoal(m, i, speed) { const f = V(Math.sin(m.yaw), 0, Math.cos(m.yaw)), l = V(f.z, 0, -f.x); m.goal[i].copy(m.p).addScaledVector(l, (i ? -1 : 1) * .62).addScaledVector(f, .62 + speed * .16); },
  getCaught() {
    this.caught = 1.6; const s = Math.round(this.time - TUNE.monsterWakes); this.last = Math.max(0, s); this.best = Math.max(this.best, this.last); this.sound.growl(this.cam.getWorldPosition(V()), 5, 1.5, 85); this.hands.forEach(h => this.buzz(h, 1, 600));
  },
  tickCaught(dt) { this.caught -= dt; if (this.caught <= 0) { this.reset(); this.board.draw('CAUGHT', `YOU LASTED ${this.last}s\nBEST ${this.best}s`); } },
  fadeTo() { const o = this.caught > 0 ? T.MathUtils.clamp((.7 - this.caught) * 2, 0, 1) : 0; this.fade += (o - this.fade) * (o > this.fade ? 1 : .08); this.black.material.opacity = this.fade; this.black.visible = this.fade > .01; }
});
