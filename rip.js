/* Be the Monster: pick a grub up, pull parts off it, throw it. Plus the things that come off, and what losing ears and eyes does to you. */
const PART = { armL: [.24, .045], armR: [.24, .045], head: [0, .15], earL: [0, .035], earR: [0, .035], eyeL: [0, .036], eyeR: [0, .036], legL: [.29, .08], legR: [.29, .08], halfL: [.27, .1], halfR: [.27, .1], trunk: [.16, .13] };      // half length and thickness
const PARTNAME = { armL: 'ARM', armR: 'ARM', legL: 'LEG', legR: 'LEG', earL: 'EAR', earR: 'EAR', eyeL: 'EYE', eyeR: 'EYE', head: 'HEAD', half: 'RIP IN HALF' };

/* cut the big map into blocks, so the headset only draws the ones you can look at */
function slice(group, size = 9, cut = [4.35]) {
  const jobs = []; group.traverse(m => { if (m.isMesh && m.geometry.index && m.geometry.index.count > 24000) jobs.push(m); });
  for (const m of jobs) {
    const g = m.geometry, I = g.index.array, P = g.attributes.position, cells = {}; for (let i = 0; i < I.length; i += 3) { const k = Math.floor(P.getX(I[i]) / size) + ',' + Math.floor(P.getZ(I[i]) / size) + ',' + cut.filter(h => Math.max(P.getY(I[i]), P.getY(I[i + 1]), P.getY(I[i + 2])) > h).length; (cells[k] ||= []).push(I[i], I[i + 1], I[i + 2]); }
    for (const k in cells) { const q = new T.BufferGeometry(); for (const n in g.attributes) q.setAttribute(n, g.attributes[n]); q.setIndex(cells[k]); const b = new T.Box3(), v = V(); for (const i of cells[k]) b.expandByPoint(v.fromBufferAttribute(P, i)); q.boundingBox = b; q.boundingSphere = b.getBoundingSphere(new T.Sphere()); const o = new T.Mesh(q, m.material); o.position.copy(m.position); o.quaternion.copy(m.quaternion); o.scale.copy(m.scale); m.parent.add(o); } m.removeFromParent();
  }
}

/* every colour of plain foam drawn as one thing: the colour goes on the corners, so the headset has far fewer pieces to draw */
const PLAIN = { teal: 0x2f6f66, yellow2: 0xe0ac3a, foamp: 0x7a4a9c, blue2: 0x3b6f9e, red2: 0xb5402f, foamg: 0x4f9a45, butter: 0xe6cf9a, gump: 0xff7fb8, navy: 0x3f5f80, cream: 0xe3d6b4 };
function melt(group, mat) {
  const L = []; group.updateMatrixWorld(true); group.traverse(m => { if (m.isMesh && PLAIN[m.material.userData.name] !== undefined) L.push(m); }); if (!L.length) return; const nv = L.reduce((n, m) => n + m.geometry.attributes.position.count, 0), ni = L.reduce((n, m) => n + m.geometry.index.count, 0), P = new Float32Array(nv * 3), N = new Float32Array(nv * 3), A = new Float32Array(nv * 2), B = new Float32Array(nv * 2), C = new Float32Array(nv * 3), I = new Uint32Array(ni), v = V(); let o = 0, k = 0;
  for (const m of L) { const g = m.geometry.attributes, c = new T.Color(PLAIN[m.material.userData.name]), nm = new T.Matrix3().getNormalMatrix(m.matrixWorld); for (let i = 0; i < g.position.count; i++) { v.fromBufferAttribute(g.position, i).applyMatrix4(m.matrixWorld).toArray(P, (o + i) * 3); v.fromBufferAttribute(g.normal, i).applyMatrix3(nm).normalize().toArray(N, (o + i) * 3); A[(o + i) * 2] = g.uv.getX(i); A[(o + i) * 2 + 1] = g.uv.getY(i); B[(o + i) * 2] = g.uv1.getX(i); B[(o + i) * 2 + 1] = g.uv1.getY(i); c.toArray(C, (o + i) * 3); } for (const i of m.geometry.index.array) I[k++] = i + o; o += g.position.count; m.removeFromParent(); }
  const q = new T.BufferGeometry(); q.setAttribute('position', new T.BufferAttribute(P, 3)); q.setAttribute('normal', new T.BufferAttribute(N, 3)); q.setAttribute('uv', new T.BufferAttribute(A, 2)); q.setAttribute('uv1', new T.BufferAttribute(B, 2)); q.setAttribute('color', new T.BufferAttribute(C, 3)); q.setIndex(new T.BufferAttribute(I, 1)); mat.vertexColors = true; group.add(new T.Mesh(q, mat));
}

/* ---------- modeled pieces with weight: they fly, bounce, roll and flop over ---------- */
class Loose {
  constructor(g) { this.g = g; this.all = []; const t = this.t = g.tpl.torn; g.tpl.ape.traverse(o => { if (o.isMesh && o.material.name === 'ape') this.skin = o.material; }); t.updateMatrixWorld(true); }
  make(name, ape) {
    if (name.startsWith('leg')) return this.g.legs.piece();
    const g = this.g, kind = g.bodies_?.[ape?.kind] ? ape.kind : '', K = g.bodies_?.[kind]; if (K) return this.styled(name, ape, K, kind); const o = this.t.getObjectByName(name).clone(true), env = g.probe(g.head); o.position.set(0, 0, 0); o.traverse(m => { if (!m.isMesh) return; const n = m.material.name; m.material = n.startsWith('ape.') || n === 'ape001' ? this.skin.clone() : n === 'ape' ? g.gore.meat.clone() : m.material.clone(); if (n.startsWith('flesh')) { m.material.map = g.tex.flesh_c || null; m.material.color.setHex(g.tex.flesh_c ? 0xffffff : 0x8a1512); m.material.roughness = .22; } if (n.startsWith('ape') && ape) ape.dye(m.material); m.material.side = T.DoubleSide; m.material.envMap = env; m.material.envMapIntensity = .8; m.renderOrder = 3; m.frustumCulled = false; }); return o;
  }
  /* the same piece of a cartoon or a sock monkey */
  styled(name, ape, K, kind) { const g = this.g, o = K.torn.getObjectByName(name).clone(true), env = g.probe(g.head); o.position.set(0, 0, 0); o.traverse(m => { if (!m.isMesh) return; const n = m.material.name; m.material = !g.gore.kit[kind] && n === 'ape' ? g.gore.meat.clone() : n.startsWith('ape') ? K.fur.clone() : n === 'kit' ? g.gore.kit[kind].m.clone() : m.material.clone(); if (n.startsWith('flesh')) { const raw = !g.gore.kit[kind]; m.material.map = raw ? g.tex.flesh_c || null : null; m.material.color.setHex(raw ? g.tex.flesh_c ? 0xffffff : 0x8a1512 : kind === 'sock' ? 0xf3e8d0 : kind === 'bolt' ? 0x2a2623 : kind === 'bones' ? 0xd9cba4 : kind === 'gloop' ? 0x9cf03c : 0xff2f3c); m.material.roughness = raw ? .22 : kind === 'sock' ? 1 : .5; } if (n.startsWith('ape')) ape.dye(m.material); m.material.vertexColors = false; if (n !== 'kit') m.material.side = T.DoubleSide; m.material.envMap = env; m.material.envMapIntensity = .8; m.renderOrder = 3; m.frustumCulled = false; }); return o; }
  /* name of the piece, whose it was, where, which way it is turned, how fast. hand: 0 or 1 while somebody holds it */
  add(name, ape, p, q, v, hand = null, extra = []) {
    const [L, r] = PART[name], o = new T.Group(), axis = name.startsWith('arm') ? V(1, 0, 0) : UP.clone(); o.add(this.make(name, ape)); for (const e of extra) o.add(e); if (name === 'halfL') o.children[0].children; this.g.scene.add(o); const d = axis.clone().applyQuaternion(q);
    const b = { name, o, q: q.clone(), axis, L, r, hand, t: 45, rel: hand === null ? null : this.g.handPose[hand].q.clone().invert().multiply(q), ends: (L ? [1, -1] : [0]).map(s => ({ s, p: p.clone().addScaledVector(d, s * L), v: v.clone().add(V(Math.random() - .5, Math.random() * .5, Math.random() - .5)) })), w: V(Math.random() - .5, Math.random() - .5, Math.random() - .5).multiplyScalar(9), wet: 4 };
    if (this.all.length > 15) this.drop(this.all[0]); this.all.push(b); if (name === 'head' && this.g.gorex) b.tail = new Spine(this.g, ape, b); this.put(b); return b;
  }
  drop(b) { b.tail?.drop(); b.o.removeFromParent(); b.o.traverse(m => { if (m.isMesh) m.material.dispose(); }); this.all = this.all.filter(q => q !== b); }
  clear() { [...this.all].forEach(b => this.drop(b)); this.area = null; }
  put(b) { b.o.position.copy(b.L ? between(b.ends[0].p, b.ends[1].p, .5) : b.ends[0].p); b.o.quaternion.copy(b.q); b.o.scale.setScalar(Math.min(1, b.t)); }
  tick(dt) {
    const g = this.g; if (!this.all.length) return; if (this.area && this.area !== g.areaName) return this.clear(); this.area = g.areaName; dt = Math.min(dt, .034);
    for (const b of [...this.all]) {
      b.tail?.tick(dt);
      if (b.hand !== null) { const h = g.handPose[b.hand]; if (b.rel) b.q.copy(h.q).multiply(b.rel); const to = h.p.clone().add(b.name === 'head' ? V(b.hand ? -.07 : .07, -.10, 0).applyQuaternion(h.q).multiplyScalar(Math.min(1.5, g.k)) : V()), v = b.last ? to.clone().sub(b.last).divideScalar(dt).clampLength(0, 9) : V(); b.last = to.clone(); b.speed = (b.speed || V()).lerp(v, .4); const k = b.L ? b.axis.clone().applyQuaternion(b.q) : V(); b.ends.forEach(e => { e.p.copy(to).addScaledVector(k, e.s * b.L); e.v.copy(b.speed); }); this.put(b); continue; }
      if ((b.t -= dt) <= 0) { this.drop(b); continue; } if (b.asleep) { if (b.t < 1) this.put(b); else for (const h of g.handPose) if (b.ends.some(e => e.p.distanceTo(h.p) < b.r + .12)) { b.asleep = false; b.ends.forEach(e => e.v.add(e.p.clone().sub(h.p).setY(.3).setLength(1.6))); } continue; }
      let still = true; for (const e of b.ends) { e.v.y -= FALL * dt; const n = g.gore.move(e, dt, b.r); if (n) { const vn = e.v.dot(n); if (vn < 0) { e.v.addScaledVector(n, -vn * (vn < -1 ? 1.3 : 1)); e.v.multiplyScalar(vn < -1 ? .72 : Math.exp(-4 * dt)); if (vn < -1.3 && b.wet-- > 0) { g.gore.splat(e.p.clone().addScaledVector(n, -b.r), n, 1 + Math.random() * .8); g.sound.thud(e.p, Math.min(2.5, -vn * .5), b.L ? 260 : 420, .14); } } if (!b.L) b.w.lerp(V().crossVectors(n, e.v).divideScalar(b.r), .4); } if (e.v.length() > .12) still = false; }
      if (b.L) { const [x, y] = b.ends, d = x.p.clone().sub(y.p), l = d.length() || 1e-3; d.divideScalar(l); const f = (2 * b.L - l) / 2; x.p.addScaledVector(d, f); y.p.addScaledVector(d, -f); const rel = x.v.clone().sub(y.v).dot(d) / 2; x.v.addScaledVector(d, -rel); y.v.addScaledVector(d, rel); b.q.premultiply(Q().setFromUnitVectors(b.axis.clone().applyQuaternion(b.q), d)); } else { const l = b.w.length(); if (l > .01) b.q.premultiply(Q().setFromAxisAngle(b.w.clone().divideScalar(l), l * dt)); }
      b.rest = still ? (b.rest || 0) + dt : 0; if (b.rest > .5) b.asleep = true; this.put(b);
    }
  }
}

/* where the ears and eyes are on this body. s: 1 left, -1 right */
const earOf = (a, s, k = 1) => { const e = a?.K?.at.ear; return e ? V(s * e[0], e[1], e[2]) : k ? V(s * .17, .02, -.03) : V(s * .146, .012, -.022); }, eyeOf = (a, s, k = 1) => { const e = a?.K?.at.eye; return e ? V(s * e[0], e[1], e[2]) : k ? V(s * .058, .022, .13) : V(s * .06, .022, .118); };
/* takes something off a body, or puts everything back */
function sever(g, ape, part) {
  if (!ape || (ape.lost ||= new Set()).has(part)) return; ape.lost.add(part); const G = g.gore, L = part.endsWith('L'), s = L ? 1 : -1, on = q => (ape.sores ||= []).push(q);
  if (part.startsWith('ear')) { ape.cut.value[L ? 'x' : 'y'] = 1; on(G.stick(ape, 'head', 'wound0', earOf(ape, s, 0), Q().setFromUnitVectors(UP, V(s, 0, 0)), .8)); }
  else if (part.startsWith('eye')) { ape.cut.value[L ? 'z' : 'w'] = 1; const w = G.stick(ape, 'head', ape.kind === 'toon' ? 'xeye' : 'wound1', eyeOf(ape, s, 0), Q().setFromUnitVectors(UP, V(s * .35, 0, 1).normalize()), .9); if (ape.kind !== 'toon') w.strands = [G.string(w.piece, V(0, .01, 0), 4, .6)]; on(w); }
  else if (part.startsWith('arm')) { ape.b['upper' + part[3]].scale.setScalar(.001); on(G.stump(ape, 'upper' + part[3])); }
}
function mend(ape) { if (!ape) return; ape.hurt.value = 0; ape.jawed = 0; ape.snap?.clear(); if (ape.gash) { for (const k in ape.gash) ape.gash[k].removeFromParent(); ape.gash = null; } ape.sores?.forEach(q => q.drop()); ape.sores = []; if (!ape.lost?.size) return; ape.cut.value.set(0, 0, 0, 0); for (const p of ape.lost) if (p.startsWith('arm')) ape.b['upper' + p[3]].scale.setScalar(1); ape.lost.clear(); }

/* ---------- what you can no longer see or hear ---------- */
class Senses {
  constructor(g) {
    this.g = g; this.m = new T.ShaderMaterial({ transparent: true, depthTest: false, depthWrite: false, uniforms: { l: { value: 0 }, r: { value: 0 } },
      vertexShader: 'varying vec2 p; void main(){ p = position.xy; gl_Position = projectionMatrix * vec4(position.xy * 60., -10., 1.); gl_Position.z = 0.; }',      // very far away, so both eyes agree on where the dark begins
      fragmentShader: 'uniform float l, r; varying vec2 p; void main(){ float x = p.x * 6. + sin(p.y * 40.) * .01 + sin(p.y * 97.) * .006; float a = max(l * smoothstep(.07, -.05, x), r * smoothstep(-.07, .05, x)); float e = max(l * smoothstep(.0, .09, -x) , r * smoothstep(.0, .09, x)); gl_FragColor = vec4(mix(vec3(.22, .0, .0), vec3(0.), max(e, l * r)), max(a, l * r)); }' });
    const o = this.o = new T.Mesh(new T.PlaneGeometry(2, 2), this.m); o.frustumCulled = false; o.renderOrder = 97; o.visible = false; g.cam.add(o); this.lost = new Set();
  }
  lose(p) { this.lost.add(p); this.g.sound.deaf(['earL', 'earR'].filter(e => this.lost.has(e)).length); this.see(); }
  see() { const u = this.m.uniforms; u.l.value = this.lost.has('eyeL') ? 1 : 0; u.r.value = this.lost.has('eyeR') ? 1 : 0; this.o.visible = !!(u.l.value || u.r.value); }
  heal() { if (!this.lost.size) return; this.lost.clear(); this.g.sound.deaf(0); this.see(); }
}

/* where Be the Monster can happen. wake: the locked room the monster starts in; without one it waits in the dark */
const BMAPS = [
  { area: 'play', name: 'PLAY PLACE', wake: V(0, 1.4, 33.6), note: V(0, 1.68, 31.56), ok: n => [0, 2.5, 5].includes(n.y), tight: (n, w) => Math.abs(n.x) < 22 && Math.abs(n.z) < 13 || Math.abs(n.y - w.p.y) > .1 || n.y > .1 },
  { area: 'warehouse', name: 'OLD LAB', wake: V(0, 1.4, 14), note: V(0, 1.68, 11.56), ok: n => n.y < .1 || n.y > 4, tight: (n, w, i) => i < NAV.warehouse.doors || Math.abs(n.y - w.p.y) > .1 || n.y > .1 },
  { area: 'backrooms', name: 'BACKROOMS', ok: () => true, tight: () => true }];
/* the other buildings have no nets, foam or slides */
const HARD = { all: new Map(), slides: [], web() {}, hit() {}, burst() {}, reset() {}, touch() {}, aim() {}, mouth() {}, bouncy() {}, tick() {} };
/* what the referee says and every screen shows, the monster's own too */
const EVERYONE = new Set(['maul', 'slash', 'sock', 'snap', 'lose', 'knock', 'smash', 'log', 'pick', 'hurl']);
class BeMonster {                                       // one monster, twenty runners; empty spots are filled by computer grubs
  constructor(g) { this.g = g; }
  start() {
    const g = this.g, c = TUNE.beMonster; this.bots = []; this.s = { phase: 'none' }; this.out = false; this.sent = 0; this.fly = new Map(); this.dead = new Set(); this.sq = [{}, {}]; this.power = 100; this.where_(g.hubMap >= 0 ? g.hubMap : 0); g.enter(this.map, this.spot(), Math.random() * 6);
    const n = this.note = panel(.68, .9, 512); n.draw('x', (x, w, h) => { x.fillStyle = '#b9ab88'; x.fillRect(0, 0, w, h); for (let i = 0; i < 60; i++) { x.fillStyle = `rgba(70,45,20,${.03 + (i % 5) * .012})`; x.beginPath(); x.arc((i * 137) % w, (i * 211) % h, 20 + (i * 53) % 90, 0, 7); x.fill(); } x.fillStyle = '#6a0806'; x.font = '900 150px "Comic Sans MS","Marker Felt",cursive'; ['KILL', 'THEM', 'ALL'].forEach((t, i) => { x.save(); x.translate(w / 2 + [-8, 10, -4][i], h * (.22 + i * .27)); x.rotate([-.07, .05, -.04][i]); x.fillText(t, 0, 0, w - 60); x.fillText(t, 3, 3, w - 60); x.restore(); }); for (let i = 0; i < 26; i++) { const X = 60 + (i * 97) % (w - 120), Y = h * (.26 + (i % 3) * .27), l = 14 + (i * 31) % 70; x.fillRect(X, Y, 3 + i % 4, l); x.beginPath(); x.arc(X + 2, Y + l, 3 + i % 4, 0, 7); x.fill(); } }); n.mesh.renderOrder = 1; n.mesh.material.color.setHex(0xb0a090); g.scene.add(n.mesh); this.pinNote();
    this.me = g.net.room ? g.net.id : 'me'; if (g.net.room) g.net.say({ t: 'arena', g: this.tag, on: true, map: this.at, kind: g.store.pick || '', rule: this.rule }); else { this.solo = this.rules(d => this.heard(d), { wait: 3, seconds: c.seconds, head: c.head, runners: c.runners, punches: c.punches, tired: c.tired, rest: c.rest }); this.solo.join('me', this.at, g.store.pick, this.rule); }
  }
  rules(tell, o) { return new Arena(tell, o); }
  get runs() { return this.hunter; }          // this screen moves the computer grubs
  get keeps() { const k = this.brute?.kind; return k === 'taxi' || k === 'butler' || k === 'drown'; }          // they do not tear anybody apart
  get saws() { return this.brute?.kind === 'butcher'; }
  hud_(t) { this.g.hud(t); }
  poseBot(a, dt, o) { a.w.pose(dt, o); }
  where_(i) { const M = this.M = BMAPS[this.at = i], g = this.g; this.map = M.area; this.nav = NAV[M.area]; this.soft_ = i ? HARD : g.areas.play.soft ||= new SoftPlay(g); this.vox?.reset(); this.vox = g.areas[M.area].rubble ||= new Rubble(g, g.areas[M.area]); if (this.note) this.pinNote(); }
  pinNote() { const m = this.note.mesh; m.visible = !!this.M.note; if (this.M.note) m.position.copy(this.M.note); }
  spot() { const N = this.nav, n = N.n[Math.floor(Math.random() * N.n.length)], p = V(n.x, n.y + .8, n.z); const A = this.g.areas[this.map]; World.boxes = A.boxes; World.ceiling = A.ceiling; return p; }
  get monster() { return this.s.phase === 'play' || this.s.phase === 'end' ? this.s.monster : ''; }
  get hunter() { return this.monster === this.me; }
  get waking() { return this.s.phase === 'play' && this.clock > this.s.seconds; }
  hides(id) { return id === this.monster || this.dead.has(id) || this.s.out?.includes(id); }
  apeOf(id) { return id === this.me ? this.g.bodies.ape : /^b\d/.test(id) ? this.bots[+id.slice(1)]?.w.ape : this.g.net.others.get(id)?.ape; }
  name(id) { return id === this.me ? 'YOU' : this.g.net.others.get(id)?.name || 'A GRUB'; }
  where(id) { if (id === this.me) return this.g.head; const a = this.apeOf(id); return a?.root.position; }

  /* the referee says something */
  heard(d) {
    const g = this.g, old = this.s;
    if (d.t === 'bots') { for (let i = 0; i + 5 < d.b.length; i += 6) { const a = this.bots[d.b[i]]; if (a) { a.net = V(d.b[i + 1], d.b[i + 3], d.b[i + 2]); a.panic = d.b[i + 5]; if (!a.seen) { a.seen = true; a.w.put(a.net.x, a.net.z, d.b[i + 4], a.net.y); } } } return; }
    if (d.t === 'grab') { if (d.do === 'no') { if (this.grip && this.grip.id === d.id) this.grip = null; return; } if (!this.tag && GUESTDO.has(d.do)) this.guest(d.do, d.id, d.what, d.v, d.n); else if (EVERYONE.has(d.do)) this.felt(d.do, d.id, d.what, d.v, d.n); else if (!this.hunter || d.do === 'punch') this.does(d.do, d.id, d.do === 'cut' ? d.e : d.what, d.v); return; }
    if (d.map !== undefined && d.map !== this.at) { this.clear(); this.where_(d.map); if (d.phase === 'wait') g.enter(this.map, this.spot(), Math.random() * 6); }
    this.s = d; this.clock = d.time; this.ends = performance.now() + d.time * 1000; const round = d.phase === 'play' && old.phase !== 'play';
    if (round) { this.clear(); this.power = 100; this.woke = false; this.out = d.out.includes(this.me); if (BRUTES[d.kind] && g.tpl[d.kind]) this.brute = new Brute(this, d.kind, this.hunter); if (this.hunter) { this.stand_(this.M.wake?.clone() || this.spot(), 0); g.say(this.M.wake ? 'SOMEBODY LEFT YOU A NOTE' : 'WAIT. LET THEM HIDE', 4); g.sound.growl(g.head, 2, 2, 42); g.sound.voice(this.brute ? this.brute.kind + '_alone' : 'monster_hungry', null, 1.6); } else { g.enter(this.map, this.spot(), Math.random() * 6); g.say(this.out ? 'ROUND IN PROGRESS. YOU ARE WATCHING' : 'HIDE! ONE OF YOU IS THE MONSTER', 4); } this.fill(d.bots); }
    if (!this.tag) this.ruleSync?.(d, round); if (this.monster) {
      for (const id of d.broken || []) { const b = this.soft_.all.get(id); if (b && !b.broken) this.soft_.burst(b, V()); if (b) this.soft_.fresh = true; }
      for (const [id, e] of d.nets || []) { const w = this.soft_.web(id), fresh = w && e.filter(i => !w.e[i]?.off); if (fresh?.length && !this.hunter) w.cut(fresh); }
      this.ghost(d.out.includes(this.me) && !this.hunter); if (d.hit) this.die(d.hit, d.how); d.gone.forEach(i => { const a = this.bots[i]; if (a && !a.gone) this.die('b' + i, 'late'); }); if (d.hit && d.hit !== this.me && !/^b\d/.test(d.hit)) g.say((this.hunter ? 'YOU GOT ' : 'IT GOT ') + this.name(d.hit), 1.6);
    }
    if (!this.tag) this.guestSync(d); if (d.phase === 'end' && old.phase === 'play') { this.grip = null; if (this.fly.has(this.me)) this.ground(this.me); const win = d.result === 'monster', mine = this.hunter ? win : d.result !== 'monster'; g.freeze = !!this.brute?.own; g.sound.chime(mine); let t = d.result === 'left' ? 'THE MONSTER LEFT' : win ? 'THE MONSTER GOT EVERYONE' : "TIME'S UP. THE RUNNERS WIN"; if (win && this.hunter) t += `  BEST ${g.best('monster20', d.took, true)}s`; g.say(t, 5); }
    if (d.phase === 'wait' && old.phase !== 'wait') { this.clear(); this.out = false; if (old.phase !== 'none') g.enter(this.map, this.spot(), Math.random() * 6); this.ghost(false); }
  }
  /* the hunter's own body: the big monster climbs, the butcher walks */
  stand_(p, yaw) { this.g.enter(this.map, p, yaw, !this.brute); this.brute?.wear(p); }
  ghost(on) { this.out = on; if (this.brute?.own) return; this.g.ghost = on; if (this.g.me === this.g.bodies.ape) this.g.me.root.visible = this.g.twin.root.visible = !on; }
  fill(n) {
    const g = this.g, nav = this.nav, hats = ['', ...Object.keys(HATS)], order = nav.n.map((_, i) => i).sort(() => Math.random() - .5);
    for (let i = 0; i < n; i++) { const a = new Ape(g.tpl.lite); a.order(3); a.cull(); a.color(i % 7 ? [(i * 5 + 2) % 10, (i * 3 + 4) % 10, (i * 7 + 1) % 10] : null); const h = hats[(i * 5) % hats.length]; if (h) a.wear(g.slot(h), g.hats[h]); g.scene.add(a.root); const w = new Walker(a, i % 4 ? null : g.sound), at = order[i], p = nav.n[at]; w.put(p.x, p.z, Math.random() * 6, p.y); w.pose(.03, {}); a.root.visible = this.runs; this.bots.push({ w, at, rest: Math.random() * 3, panic: 0, off: V(Math.random() * .7 - .35, 0, Math.random() * .7 - .35), i }); }
  }
  clear() { this.guestsGone(); this.bots.forEach(a => { a.w.ape.root.removeFromParent(); a.w.ape.mats.forEach(m => m.dispose()); }); this.bots = []; this.grip = this.pull = null; this.fly.clear(); this.dead.clear(); this.heal(); this.g.loose_.clear(); this.soft_.reset(); this.ripping = this.ride_ = null; this.cuts_ = []; this.tidy(); this.sawn_?.clear(); this.tv?.stop(); this.tv = null; if (this.brute) { const g = this.g, own = this.brute.own; this.brute.drop(); this.brute = null; if (own) { g.freeze = false; g.k = 1; g.rig.scale.setScalar(1); g.rig.updateMatrixWorld(true); this.ghost(false); } } }
  heal() { const g = this.g; g.senses.heal(); if (g.lostArm) g.lostArm = false; for (const a of [g.bodies.ape, g.twins.ape, ...[...g.net.others.values()].map(o => o.ape)]) mend(a); }

  /* ---------- hands ---------- */
  hand(S) { const i = S === 'L' ? 0 : 1; return this.hunter ? this.g.handPose[i].p : this.g.net.others.get(this.monster)?.hp?.[i].p; }
  get face() { return this.hunter ? this.g.head : this.g.net.others.get(this.monster)?.p; }
  /* where the head of the grub in the monster's hand is, and which way it looks */
  hang() { const h = this.grip && this.hand(this.grip.side), f = this.face; if (!h || !f) return null; const R = this.rags?.get(this.grip.id); if (R?.gp) return { p: R.H.p.clone(), d: R.f.clone() }; const d = flat(h).sub(flat(f)); if (d.lengthSq() < .01) d.set(0, 0, 1); d.normalize(); const p = h.clone().addScaledVector(d, .14).add(V(0, this.brute ? .3 : .16, 0)); return { p: World.sweep(f, p, .14).p, d: d.negate() }; }
  /* the points on a held grub that can be pulled */
  points(id) { const a = this.apeOf(id); if (!a) return []; const w = (b, x, y, z) => a.b[b].localToWorld(V(x, y, z).applyMatrix4(a.rest[b].inv)), o = [['earL', w('head', ...earOf(a, 1).toArray())], ['earR', w('head', ...earOf(a, -1).toArray())], ['eyeL', w('head', ...eyeOf(a, 1).toArray())], ['eyeR', w('head', ...eyeOf(a, -1).toArray())], ['head', w('head', 0, .06, 0)], ['armL', between(wpos(a.b.foreL), wpos(a.b.handL), .5)], ['armR', between(wpos(a.b.foreR), wpos(a.b.handR), .5)], ['half', w('spine', 0, -.62, .06)]]; return o.filter(([n]) => !a.lost?.has(n)); }
  act(what, id, part, v) { if (this.solo) this.solo.grab('me', what, id, part, v); else this.g.net.say({ t: 'grab', g: this.tag, do: what, id, what: part, v }); }
  /* the monster does something: show it now, and tell the referee */
  mine(what, id, part, v) { this.does(what, id, part, v); this.act(what, id, part, v); }

  /* something happened to somebody. Runs on every screen */
  does(what, id, part, v) {
    if (what === 'punch' || what === 'cut') { const S = this.soft_, b = S.all.get(id); if (!b) return; if (what === 'punch') S.hit(id, part, v); else { S.web(id)?.cut(part); this.g.sound.thud(b.p, 1.6, 900 + Math.random() * 900, .14, 'bandpass'); } if (this.hunter && what === 'punch') this.g.buzzAll(1, b.broken ? 300 : 110); for (const a of this.bots) if (!a.gone && a.w.p.distanceTo(b.p) < 7) a.panic = Math.max(a.panic, 2.4); return; }
    const g = this.g, me = id === this.me, a = this.bots[/^b\d/.test(id) ? +id.slice(1) : -1];
    if (what === 'hold') { this.grip = { id, side: part, t: 0, v: v?.length === 11 ? v : null }; this.fly.delete(id); this.seat(id); const p = this.where(id); if (p) { g.sound.thud(p, 2.5, 240, .2); g.sound.tone(p, 900, .6, .5, 'triangle', 0, 1500); } if (me) { g.freeze = true; g.buzzAll(1, 300); g.say('IT PICKED YOU UP!', 2.5); g.sound.growl(g.head, 3, 1.2, 60); } if (a) a.to = undefined; }
    if (what === 'saw') sawn(this, id, part, v); if (what === 'rip') this.tear(id, part);
    if (what === 'throw' && v) { this.grip = null; const o = { p: V(v[0], v[1], v[2]), v: V(v[3], v[4], v[5]), t: 0, spin: Math.random() * 2 - 1 }; this.fly.set(id, o); g.sound.thud(o.p, 2, 900, .3, 'bandpass'); if (me) g.say('AAAAAH!', 1.2); }
    if (what === 'drop') { const h = this.hang(); this.grip = this.pull = null; if (h) this.fly.set(id, { p: h.p, v: V(), t: 0, down: .45 }); else this.ground(id); }
    if (what === 'land') this.ground(id, this.fly.get(id)?.p);
  }
  /* back on its feet */
  ground(id, at) {
    const g = this.g, f = this.face; this.fly.delete(id); let p = (at || this.where(id))?.clone(); if (!p) return; if (f && at) p = World.sweep(f, p, .22).p; else World.pushOut(p, .22); if (id === this.me) { g.freeze = false; const h = wpos(g.cam); g.rig.position.add(p).sub(h); g.rig.updateMatrixWorld(true); g.loose(); g.vel.set(0, 0, 0); this.stun = 1.6; if (!this.out) g.say('RUN!', 1.5); return; }
    const a = /^b\d/.test(id) && this.bots[+id.slice(1)]; if (a) { a.w.put(p.x, p.z, a.w.yaw, World.floor(p, .1)); a.net = null; a.panic = 4; a.daze = 1.6; a.at = this.nav.nearest(a.w.p); a.to = undefined; a.safe = .35; }
  }
  tear(id, part) {
    const g = this.g, a = this.apeOf(id), me = id === this.me; if (!a) return; const at = (this.points(id).find(q => q[0] === part)?.[1] || this.where(id))?.clone(); if (!at) return; const c = a.root.position.clone(), out = at.clone().sub(c).setY(.1).normalize(), q = a.root.getWorldQuaternion(Q()), big = part.startsWith('arm'), mine = this.hunter && this.pull?.part === part && g.vr;
    const src = big ? wpos(a.b['upper' + part[3]]) : at; g.burst(src, GORE, big ? 90 : 40, big ? 2.4 : 1.6, out); g.sound.splat(src); if (big) g.sound.crack(src); if (part !== 'half' && part !== 'head') { g.sound.tone(at, 1000, .7, .7, 'triangle', .05, 1700); if (big) { const s = part[3] === 'L' ? 1 : -1; q.multiply(Q().setFromAxisAngle(V(0, 0, 1), -s * .5)); }
      const b = g.loose_.add(part, a, at, q, out.clone().multiplyScalar(1.6).add(V(0, 1.4, 0)), mine ? 1 - ['L', 'R'].indexOf(this.grip?.side) : null); if (mine) this.bit = b; sever(g, a, part); }
    if (me) { sever(g, g.twins.ape, part); g.buzzAll(1, 500); g.flash(0xb00000, .7); if (part.startsWith('e')) g.senses.lose(part); if (big) g.lostArm = g.lostArm ? 'both' : part === 'armL' ? 'left' : 'right'; const n = g.senses.lost, two = k => n.has(k + 'L') && n.has(k + 'R'); g.say(big ? 'IT TOOK YOUR ARM!' : part.startsWith('ear') ? two('ear') ? 'YOU ARE DEAF' : 'IT TOOK YOUR EAR!' : two('eye') ? 'YOU ARE BLIND. LISTEN FOR IT' : 'IT TOOK YOUR EYE!', 3); }
  }
  /* how: head, half, arms, wall. Everyone sees the same mess */
  die(id, how) {
    const g = this.g, a = this.apeOf(id), b = /^b\d/.test(id) && this.bots[+id.slice(1)]; if (this.dead.has(id)) return; this.dead.add(id); const f = this.fly.get(id), h = this.grip?.id === id, hold = h && this.hunter && g.vr ? (this.grip.v?.[0] < 2 ? this.grip.side : other(this.grip.side)) : ''; if (h) this.grip = this.pull = null; this.fly.delete(id); if (b) b.gone = true;
    if (a && how === 'stuffed' && this.shelve_(id, a)) { /* it stays there */ } else if (a && how === 'dinner' && this.dined(id, a)) { /* served */ } else if (a && how === 'drown' && this.drowned_(id, a)) { /* under the floor */ }
    else if (a) {
      const p = (f?.p || this.where(id) || g.head).clone(), q = a.root.getWorldQuaternion(Q()), L = g.loose_, side = V(1, 0, 0).applyQuaternion(q), n = f?.n, lost = a.lost || new Set(), mid = p.clone().add(V(0, -.26, 0)), fling = (d, k = 1) => (n ? n.clone().multiplyScalar(1.6) : V()).add(d.clone().multiplyScalar(k)).add(V(Math.random() - .5, 1.6 + Math.random(), Math.random() - .5));
      const arms = (S, o) => { if (lost.has('arm' + S)) { const s = g.gore.part('stump', null, g.probe(p), a.kind); s.position.copy(V(S === 'L' ? .221 : -.221, -.235, -.04)).sub(o); if (S === 'R') s.rotation.y = Math.PI; return [s]; } const m = L.make('hang' + S, a); m.position.copy(o).negate(); return [m]; };
      const vr = this.hunter && g.vr && this.bit === undefined && h; g.sound.splat(p); g.sound.crack(p);
      if (how === 'smash') { g.burst(p, GORE, 180, 3.6, UP); for (let i = 0; i < 9; i++) g.gore.chunk(p, fling(V(Math.random() - .5, 0, Math.random() - .5), 3), i < 3 ? 4 + i % 2 : undefined, a.tintOn.value ? a.tint.value : null); for (let i = 0; i < 5; i++) g.gore.splat(World.sweep(p, p.clone().add(V(Math.random() - .5, Math.random() - .6, Math.random() - .5).multiplyScalar(2)), .03).p, UP, 1 + Math.random()); g.sound.thud(p, 4, 110, .5); L.add('trunk', a, p.clone().add(V(0, -.4, 0)), q, V(0, .3, 0), null, [...arms('L', V(0, -.4, 0)), ...arms('R', V(0, -.4, 0)), this.stub(a)]); }
      else if (how === 'wall') { g.burst(p, GORE, 200, 4.2, n || UP); g.gore.splat(p.clone().addScaledVector(n || UP, -.2), n || UP, 3.4); for (let i = 0; i < 7; i++) g.gore.splat(World.sweep(p, p.clone().add(V(Math.random() - .5, Math.random() - .7, Math.random() - .5).multiplyScalar(2.4)), .03).p, n || UP, 1 + Math.random()); g.sound.thud(p, 4, 110, .5); for (const k of ['armL', 'armR', 'head', 'eyeL', 'eyeR']) if (!lost.has(k)) L.add(k, a, p.clone().add(V(Math.random() * .3 - .15, Math.random() * .3, Math.random() * .3 - .15)), new T.Quaternion().random(), fling(V(Math.random() - .5, 0, Math.random() - .5), 4)); for (let i = 0; i < 6; i++) g.gore.chunk(p, fling(V(Math.random() - .5, 0, Math.random() - .5), 4), undefined, a.tintOn.value ? a.tint.value : null); }
      else if (how === 'head') { g.burst(p.clone().add(V(0, -.14, 0)), GORE, 140, 2.8); const i = hold && vr ? (hold === 'L' ? 0 : 1) : null, b = L.add('head', a, p.clone().add(V(0, .05, 0)), q, fling(side, .6), i); if (i !== null) this.bit = b; if (a.hurt.value) this.bruise(b.o, a); L.add('trunk', a, p.clone().add(V(0, -.4, 0)), q, V(0, .3, 0), null, [...arms('L', V(0, -.4, 0)), ...arms('R', V(0, -.4, 0)), this.stub(a)]); }
      else if (how !== 'late') { g.burst(mid, GORE, 200, 3.2); for (const s of [1, -1]) { const S = s > 0 ? 'L' : 'R', o = V(s * .08, -.26, 0); L.add('half' + S, a, p.clone().add(o.clone().applyQuaternion(q)), q, fling(side, s * 1.8), null, arms(S, o)); } }
      else g.burst(mid, GORE, 60, 2);
      if (how !== 'late') g.gore.pool(p.clone(), 1.1); a.root.visible = false;
    }
    if (id === this.me) { g.flash(0xb00000, 1); g.sound.growl(g.head, 4, 1.4, 70); g.buzzAll(1, 500); this.ground(id, f?.p); this.heal(); this.ghost(true); g.say({ head: 'IT TOOK YOUR HEAD', half: 'IT RIPPED YOU IN HALF', arms: 'YOU BLED OUT', wall: 'SPLAT', smash: 'IT SMASHED YOUR HEAD IN', stuffed: 'NOW YOU ARE PART OF HIS COLLECTION', dinner: 'YOU WERE DINNER', drown: 'IT PULLED YOU UNDER' }[how] + '. WATCH THE TV', 4); if ((!this.solo || !this.hunter && this.runs) && g.parts.spytv) this.tv ||= new SpyTV(g); }
  }

  /* ---------- where held and thrown grubs are ---------- */
  flail(p, d, id) { const t = performance.now() / 1000, lf = V(d.z, 0, -d.x), a = this.pull && this.grip?.id === id && this.pull.part; return S => { const s = S === 'L' ? 1 : -1, k = a === 'arm' + S ? this.hand(other(this.grip.side)) : p.clone().addScaledVector(lf, s * (.34 + .06 * Math.sin(t * 13 + s))).addScaledVector(d, .16 + .1 * Math.sin(t * 9 + s * 2)).add(V(0, -.12 + .16 * Math.sin(t * 11 + s * 3), 0)); return { p: k, q: handQuat(S, V(0, .4, 0).add(d).normalize(), UP) }; }; }
  spotFor(id) { const z = this.stuffed_?.get(id); if (z) return z; if (this.grip?.id === id) return this.hang(); const f = this.fly.get(id); if (!f) return null; const d = f.v.clone().setY(0); return { p: f.p, d: d.lengthSq() > .01 ? d.normalize() : V(0, 0, 1) }; }
  pin(id, h, L, R) { const o = this.spotFor(id); if (!o) return; h.p.copy(o.p); h.q.setFromUnitVectors(V(0, 0, -1), o.d); const f = this.flail(o.p, o.d, id), l = f('L'), r = f('R'); L.p.copy(l.p); L.q.copy(l.q); R.p.copy(r.p); R.q.copy(r.q); }
  /* you, being carried: moved gently, never turned */
  glide(dt) { if (this.brute?.own) return this.brute.walk(dt); const g = this.g, R = this.ride_; if (R) { R.d = Math.min(R.s.len, R.d + R.v * dt); const o = this.soft_.along(R.s, R.d); R.v = Math.min(R.s.tube ? 5.5 : 6.5, R.v + (1 - o.f.y * 7) * dt); const h = wpos(g.cam); o.p.y += R.s.tube ? .74 : .62 * g.k; g.rig.position.addScaledVector(o.p.sub(h), 1 - Math.exp(-(6 + R.d * 5) * dt)); g.rig.updateMatrixWorld(true); return; } const o = this.spotFor(this.me); if (!o || this.hunter) return; const h = wpos(g.cam); g.rig.position.addScaledVector(o.p.clone().sub(h), this.fly.has(this.me) ? 1 : 1 - Math.exp(-9 * dt)); g.rig.updateMatrixWorld(true); }
  soar(dt) {
    const g = this.g; for (const [id, f] of [...this.fly]) {
      f.t += dt; f.v.y -= FALL * dt; if (f.pass > 0) { f.pass -= dt; f.p.addScaledVector(f.v, dt); f.p.y = Math.max(.25, f.p.y); continue; }          // on their way through a wall
      if (f.hit) { const n = g.gore.move(f, dt, .2); if (n) f.v.addScaledVector(n, -Math.min(0, f.v.dot(n))); f.v.x *= Math.exp(-5 * dt); f.v.z *= Math.exp(-5 * dt); const l = f.t - f.hit; if (l > (f.down || .9) && this.runs && !f.up) { f.up = true; this.mine('land', id); } else if (l > 3.5) this.ground(id, f.p); continue; }
      const was = f.v.clone(), n = g.gore.move(f, dt, .2), hard = n ? -was.dot(n) : 0; if (n && Math.abs(n.y) < .5 && hard > 3.2 && this.crashed(id, f, was, n, hard)) continue;
      if (n && hard > TUNE.beMonster.wall && !this.spares) { f.n = n; f.hit = f.t; f.v.set(0, 0, 0); if (this.runs) { this.die(id, 'wall'); this.act('wall', id); g.buzzAll(1, 200); } continue; }
      if (n) { f.v.addScaledVector(n, hard).multiplyScalar(.7); if (hard > 2) { g.gore.splat(f.p.clone().addScaledVector(n, -.18), n, .8 + Math.random()); g.sound.thud(f.p, 3, 130, .2); } } if ((n && n.y > .5) || f.t > 3) f.hit = f.t;
    }
  }
  /* the holding hand does not push you around */
  soft(p) { return this.hunter && ((this.sq.some(q => q.v?.length() > 2) && this.soft_.touch(p, .12, 'f')) || ['L', 'R'].some(S => this.ripping?.[S] && this.hand(S).distanceTo(p) < .4) || (this.grip && this.hand(this.grip.side).distanceTo(p) < .3) || (this.pull && this.hand(other(this.grip.side)).distanceTo(p) < .3)); }
  sewnHand(S) { if (!this.hunter || this.g.vr || !this.grip) return null; if (S !== this.grip.side) return this.brute?.hand() || null; const g = this.g, f = g.ahead_(), l = UP.clone().cross(flat(f).normalize()), J = this.ram_, hit = J ? Math.sin(Math.min(1, J.t / .3) * Math.PI) : 0; return { p: g.head.clone().addScaledVector(f, .95 + hit * .9 - (J && J.t < .06 ? .3 : 0)).addScaledVector(l, S === 'L' ? .1 : -.1).add(V(0, -.32, 0)), q: handQuat(S, UP, f.clone().negate()) }; }
  near(id) { const o = this.g.net.others.get(id); return o?.area === this.g.place_() && this.s.in.includes(id) && !this.s.out.includes(id) && !this.dead.has(id) && o.p; }
  prey() { const o = []; for (const a of this.bots) if (!a.gone && !(a.safe > 0) && this.loose1('b' + a.i)) o.push(['b' + a.i, a.w.ape.root.position]); for (const id of this.g.net.others.keys()) { const p = this.near(id); if (p && this.loose1(id) && id !== this.monster) o.push([id, p]); } return o; }
  hands_(dt) {                                          // squeeze near a grub to pick it up; squeeze a part with the other hand and pull
    const g = this.g, C = TUNE.beMonster, P = this.soft_; if (this.bit && !squeezed(g.pad[g.hands[this.bit.hand]?.side])) { this.bit.hand = null; this.bit = undefined; }
    this.fists(dt); g.hands.forEach((h, i) => {
      const S = i ? 'R' : 'L', q = this.sq[i], p = g.handPose[i].p, on = squeezed(g.pad[h.side]); q.v = (q.v || V()).lerp(q.p ? p.clone().sub(q.p).divideScalar(Math.max(dt, .005)).clampLength(0, 16) : V(), .35); q.p = p.clone(); if (!q.top || q.v.length() > q.top.length() || (q.age += dt) > .16) { q.top = q.v.clone(); q.age = 0; } q.on = on ? (q.on || 0) + dt : 0; const fresh = q.on > 0 && q.on < .9 && !q.used; if (!on) q.used = false;
      if (this.grip?.side !== S && !on && q.top.length() > 2.6 && !((q.rest = (q.rest || 0) - dt) > 0)) { const b = P.touch(p, .2, 'f'); if (b) { q.rest = .32; this.punch(b, p, q.top); g.buzz(h, 1, 90); q.top = V(); } }
      if (this.ripping?.[S]) { if (!on || p.distanceTo(g.head) > 2.6) this.slack(S); else { this.ripping[S].w.pull(S, p); return; } }
      if (this.junkIn(i)) return; if (!this.grip) { if (fresh && (!this.saws || S === 'L')) { const o = this.nearest(i), D = this.doorAt?.(p); if (o && o.d < (this.brute?.C.reach || C.reach) * .72 && !(D && o.d > .2)) { q.used = true; this.mine('hold', o.id, S, o.v); g.buzz(h, 1, 160); return; } const b = P.touch(p, .35, 'n'); if (b && this.rip(b, S, p)) { q.used = true; g.buzz(h, .7, 60); } else if (this.takeWall(i, p)) q.used = true; } return; }
      if (this.grip.side === S) { if (!on) this.letGo(q.top.clone().multiplyScalar(1.25)); return; } if (this.saws || this.keeps) return;          // his right hand holds the cleaver: brute.saw
      const got = this.pull ? null : this.plucks(i), hs = this.hand(this.grip.side); this.hint = got || ''; if (this.hint && this.hint !== this.last_) g.buzz(h, .3, 25); this.last_ = this.hint;
      if (fresh && this.hint && this.grip.t > .25) { q.used = true; this.pull = { part: this.hint, off: p.clone().sub(hs) }; g.sound.rattle(p); } if (!on) this.pull = null;
      if (this.pull) { const far = p.clone().sub(hs).sub(this.pull.off).length(); this.pull.far = far; if ((this.creak = (this.creak || 0) - dt) < 0) { this.creak = .16; g.buzz(h, Math.min(1, .3 + far * 2), 90); g.sound.thud(p, 1 + far * 3, 300 + Math.random() * 300, .06, 'bandpass'); if (far > .12 && Math.random() < .5) { g.burst(this.hang().p.add(V(0, -.14, 0)), GORE, 8, 1); if (far > .18) g.sound.crack(p); } } if (far > (this.pull.part === 'half' ? .34 : this.pull.part === 'head' ? .28 : this.pull.part.startsWith('e') ? .12 : .2)) { const k = this.pull.part; g.buzzAll(1, 220); this.mine('rip', this.grip.id, k); this.fatal(this.grip?.id, k); this.pull = null; } }
    });
  }
  punch(b, at, v) { const u = v.clone().normalize(), r = q => Math.round(q * 100) / 100; this.act('punch', b.id, '', [at.x, at.y, at.z, u.x, u.y, u.z].map(r)); }
  /* take hold of a net anywhere and pull. Both hands can hold it. Every cord that snaps costs energy */
  rip(b, S, p) { const g = this.g, w = this.soft_.web(b.id); if (!w?.hold(S, p)) return false; (this.ripping ||= {})[S] = { b, w, t: 0, from: p.clone() }; g.sound.rattle(p); return true; }
  slack(S) { const r = this.ripping?.[S]; if (!r) return; r.w.let(S); delete this.ripping[S]; if (!Object.keys(this.ripping).length) this.ripping = null; }
  strain(dt) {
    const g = this.g, c = TUNE.beMonster; this.power = Math.min(100, this.power + c.rest * dt * (this.ripping ? .3 : 1)); const R = this.ripping; if (this.cuts_?.length && ((this.cutT -= dt) < 0 || this.cuts_.length > 30)) { const by = {}; for (const [id, i] of this.cuts_) (by[id] ||= []).push(i); for (const id in by) if (this.solo) this.solo.cut('me', id, by[id]); else g.net.say({ t: 'grab', g: this.tag, do: 'cut', id, e: by[id] }); this.cuts_ = []; } if (!R) return;
    for (const S of Object.keys(R)) { const r = R[S]; r.t += dt; if (!g.vr) { const k = Math.min(1, r.t / 1.1); r.w.pull(S, r.from.clone().addScaledVector(r.back, .75 * Math.sin(k * 1.57)).addScaledVector(r.down, 1.15 * k)); if (r.t > 1.25) this.slack(S); } }
    for (const w of new Set(Object.values(this.ripping || {}).map(r => r.w))) { const got = w.tick(dt, Math.floor(this.power)); if (got.length) { this.power -= got.length; w.cut(got); const more = w.run(); if (more.length) { w.cut(more); got.push(...more); g.sound.thud(w.b.p, 3, 1300, .5, 'bandpass'); } (this.cuts_ ||= []).push(...got.map(i => [w.b.id, i])); if (!(this.cutT > 0)) this.cutT = .1; const p = Object.values(this.ripping)[0]; g.sound.thud(p.w.holds[Object.keys(p.w.holds)[0]]?.p || w.b.p, 1.8, 700 + Math.random() * 1100, .12, 'bandpass'); g.buzzAll(.8, 45); for (const a of this.bots) if (!a.gone && a.w.p.distanceTo(w.b.p) < 7) a.panic = Math.max(a.panic, 2); } else if (this.power < 1) { g.say('TOO TIRED. WAIT FOR ENERGY', 1.2); } }
  }
  /* ---------- slides and trampolines ---------- */
  slip_(dt) {
    if (this.brute?.own) return; const g = this.g, P = this.soft_; if (this.waking && this.hunter) return; let r = this.ride_; if (!r) { const s = !this.grip && !this.spotFor(this.me) && P.mouth(g.head); if (s) { r = this.ride_ = { s, d: .1, v: 2, h: g.head.clone() }; g.freeze = true; g.sound.tone(null, 300, .5, .12, 'sine', 0, 520); } }
    else if (this.spotFor(this.me)) this.ride_ = null; else if (r.d >= r.s.len) { const f = r.s.d, e = P.along(r.s, r.s.len).f; this.ride_ = null; g.freeze = false; g.vel.copy(flat(e).normalize().multiplyScalar(3)).setY(1); g.sound.thud(g.head, 1.5, 300, .15); }
    if (!g.freeze && P.bouncy(g.head) && g.vel.y < .4 && g.head.y < .34 + .95 * g.k && !((this.boing = (this.boing || 0) - dt) > 0)) { this.boing = .35; g.vel.y = 6.2; g.sound.tone(flat(g.head), 150, .35, .5, 'sine', 0, 420); g.buzzAll(.4, 60); }
  }
  /* how far a fingertip is from anywhere on an arm */
  limb(id, n, p) { const a = this.apeOf(id), S = n[3], s = wpos(a.b['upper' + S]), e = wpos(a.b['hand' + S]), d = e.clone().sub(s), k = T.MathUtils.clamp(p.clone().sub(s).dot(d) / (d.lengthSq() || 1), .15, 1); return s.addScaledVector(d, k).distanceTo(p) * .85; }
  fatal(id, k) { if (!id || this.dead.has(id)) return; if (k === 'head' || k === 'half') this.die(id, k); }
  letGo(v) { const id = this.grip.id, h = this.hang(); if (!h) return; if (v.length() < 2.6) return this.mine('drop', id); const p = World.sweep(this.face, h.p, .2).p, u = v.clampLength(5, 14), r = q => Math.round(q * 100) / 100; this.mine('throw', id, '', [p.x, p.y, p.z, u.x, u.y, u.z].map(r)); }
  /* computer players: click a grub to pick it up, then click the part to pull off, or click past it to throw */
  click(ray) {
    if (!this.hunter && !this.tag) return this.help(ray); if (!this.hunter || this.waking || this.s.phase !== 'play') return; const g = this.g; if (!this.grip) { const o = this.prey().filter(([, p]) => p.distanceTo(g.head) < 2.9).map(([id, p]) => [id, Math.min(ray.distanceToPoint(p), ray.distanceToPoint(p.clone().add(V(0, -.35, 0))))]).sort((a, b) => a[1] - b[1])[0]; if (o && o[1] < .45) this.mine('hold', o[0], 'L', this.seizeAt(o[0], ray)); else { const q = this.soft_.aim(ray, 2.9); if (q && q.b.net) { this.slack('R'); if (this.rip(q.b, 'R', q.at)) { const r = this.ripping.R; r.back = ray.direction.clone().negate(); r.down = V(0, -1, 0); if (q.b.k === 'z') r.down = flat(ray.direction).normalize().negate(); } } else if (q) this.punch(q.b, q.at, ray.direction); } return; }
    if (this.grip.t < .35) return; const k = this.aim(ray); if (k && this.keeps) { if (this.brute.kind === 'taxi') this.sewing_ = 1.8; return; } if (k && this.saws) this.brute.begin(k); else if (!k && this.clickWall(ray)) return; else if (k) { const id = this.grip.id; this.mine('rip', id, k); this.fatal(id, k); } else this.letGo(ray.direction.clone().multiplyScalar(13));
  }
  aim(ray) { const size = { earL: .06, earR: .06, eyeL: .03, eyeR: .03, head: .17, armL: .12, armR: .12, legL: .13, legR: .13, half: .16 }, o = this.points(this.grip.id).map(([n, p]) => [n, ray.distanceToPoint(p) / size[n]]).sort((a, b) => a[1] - b[1])[0]; return o && o[1] < 1 ? o[0] : ''; }

  think(a, dt, foe) {                                   // computer grubs wander, and run for the far doorways when the monster is close
    const g = this.g, c = TUNE.beMonster, nav = this.nav, w = a.w, d = w.p.distanceTo(foe), L = w.ape.lost || new Set(), eyes = 2 - L.has('eyeL') - L.has('eyeR'), ears = 2 - L.has('earL') - L.has('earR'), up = v => v.clone().add(V(0, .7, 0)); a.safe = (a.safe || 0) - dt; if (this.stuffed_?.size && this.rescue(a, dt, foe)) return; const P = this.soft_;
    if (a.ride) { a.ride.v = Math.min(6, a.ride.v + 4 * dt); a.ride.d += a.ride.v * dt; const o = P.along(a.ride.s, Math.min(a.ride.d, a.ride.s.len)); w.put(o.p.x, o.p.z, Math.atan2(o.f.x, o.f.z), o.p.y); for (const h of w.feet) h.y += .3 * w.k; if (a.ride.d >= a.ride.s.len) { a.ride = a.slide = null; w.put(o.p.x + o.f.x, o.p.z + o.f.z, w.yaw, 0); a.at = nav.nearest(w.p); a.to = undefined; a.stuck = 0; a.panic = Math.max(a.panic, 1); } return; }
    const fy = World.floor(w.p); if (w.p.y - fy > .5 && !(a.air > 1.5)) { a.air = (a.air || 0) + dt; w.p.y = Math.max(fy, w.p.y - (2 + a.air * 9) * dt); if (w.p.y - fy < .02) { a.air = 0; a.at = nav.nearest(w.p); a.to = undefined; a.panic = 3; } return; } a.air = 0;
    if (!a.slide && a.panic > 0 && (a.idea = (a.idea || 0) - dt) < 0) { a.idea = .5; a.slide = P.slides.find(s => Math.abs(s.p[0].y - w.p.y) < .4 && w.p.distanceTo(s.p[0]) < 5 && World.see(up(w.p), up(s.p[0]), .1, true)) || null; a.late = 4; } if (a.slide) { if ((a.late -= dt) < 0) a.slide = null; else { if (w.go(a.slide.p[0], c.apeSpeed, dt) < .75) { a.ride = { s: a.slide, d: 0, v: 1.5 }; g.sound.tone(w.p, 800, .6, .25, 'triangle', 0, 1300); } a.panic -= dt; return; } }
    if ((a.peek = (a.peek || 0) - dt) < 0) { a.peek = .25 + Math.random() * .1; const front = foe.clone().sub(w.p).normalize().dot(w.f) > .2; a.scared = !this.waking && !this.pool && d < 8 && ((d < 1.2 + ears * 1.2 && ears > 0) || (eyes > 0 && (ears === 2 || front) && World.see(up(w.p), up(foe), 0, true))); }
    if (a.scared) { if (a.panic <= 0 && Math.random() < .5) g.sound.tone(w.p, 700 + Math.random() * 300, .5, .25, 'triangle', 0, 1300); a.panic = Math.max(a.panic, 2.2); } a.panic -= dt; const run = a.panic > 0;
    if (a.to === undefined && !run) { const h = this.exit_ ? this.exit_.hop(a) : -1; if (h >= 0) a.to = h; }
    if (a.to === undefined && (run || (a.rest -= dt) < 0)) { const opts = nav.next(a.at), score = n => { const p = nav.n[n], dir = p.clone().sub(w.p).normalize().dot(foe.clone().sub(w.p).normalize()); return p.distanceTo(foe) - dir * 6 + nav.next(n).length * .4 + (n === a.prev ? -1.5 : 0) + Math.random() * (eyes ? 2 : 14); }; a.to = run ? [...opts].sort((m, n) => score(n) - score(m))[0] : opts[Math.floor(Math.random() * opts.length)]; a.rest = 1 + Math.random() * 3; if (a.to === undefined) return; }
    if (a.to !== undefined) { const n = nav.n[a.to], tight = this.M.tight(n, w, a.to); a.stuck = (a.stuck || 0) + dt; if (a.daze > 0) a.daze -= dt; const sp = (run ? c.apeSpeed : a.job ? 2.1 : 1.1) * (a.daze > 0 ? .45 : 1) * (L.has('armL') || L.has('armR') ? .72 : 1); if (w.go(tight ? n : n.clone().add(a.off), sp, dt) < .5 || a.stuck > 7) { if (a.stuck > 7) a.at = nav.nearest(w.p); else { a.prev = a.at; a.at = a.to; } a.to = undefined; a.stuck = 0; } else if (a.scared && d < 3 && a.to !== a.at && n.clone().sub(w.p).normalize().dot(foe.clone().sub(w.p).normalize()) > .5) { const o = a.to; a.to = a.at; a.at = o; a.stuck = 0; } }
    for (const b of this.bots) if (b !== a && !b.gone && Math.abs(b.w.p.y - w.p.y) < .5) { const e = w.p.clone().sub(b.w.p).setY(0), l = e.length(); if (l < .55 && l > .01) w.p.addScaledVector(e, (.55 - l) / l * Math.min(1, dt * 4)); }
  }
  wake() {                                              // out of the locked room, as far from everybody as it can be
    const g = this.g, N = this.nav, who = this.prey().map(q => q[1]); let best = null, bd = -1; for (let i = 0; i < 40; i++) { const n = N.n[N.doors + Math.floor(Math.random() * (N.n.length - N.doors))], q = n.clone().add(V(0, 1.4, 0)), t = q.clone(); if (!this.M.ok(n)) continue; World.boxes = g.areas[this.map].boxes; if (World.pushOut(t, .34)) continue; const d = Math.min(...who.map(p => p.distanceTo(n)), 30); if (d > bd) { bd = d; best = q; } }
    g.black(0); this.stand_(best || N.n[N.doors].clone().add(V(0, 1.4, 0)), Math.random() * 6); g.fadeOut = 1; g.say('KILL THEM ALL', 3); g.sound.growl(g.head, 3, 1.8, 40); this.tip = 12;
  }
  tick(dt) {
    const g = this.g, c = TUNE.beMonster, s = this.s; if (this.solo) this.solo.tick(dt); this.clock = Math.max(0, this.solo ? this.clock - dt : (this.ends - performance.now()) / 1000); this.n = (this.n || 0) + 1; if (this.s !== s) return; this.vox?.warm?.();
    const start = this.waking, on = this.s.phase === 'play' && !start; if (on && !this.woke) { this.woke = true; if (this.hunter) this.wake(); else if (!this.out) { g.say('IT IS IN THE BUILDING', 3); g.sound.growl(null, 1, 2.4, 40); } }
    if (this.hunter && start && !this.M.wake) g.black(1); this.brute?.tick(dt); if (this.tv) { const o = g.net.others.get(this.monster), n = o?.now; if (n && this.monster) this.tv.tick(dt, V(n[0], n[1], n[2]), new T.Quaternion(n[3], n[4], n[5], n[6]), [this.brute?.f.root, o.giant?.root]); }
    if (this.grip) { this.grip.t += dt; if (!this.hunter && !g.net.others.get(this.monster)) { const id = this.grip.id; this.grip = null; this.ground(id); } } this.soar(dt); const foe = this.hunter ? g.head : start ? null : g.net.others.get(this.monster)?.p, look = foe || g.head; g.speed = (this.hunter ? this.brute ? 1 : this.dash(dt) : g.lostArm ? 1.1 : 1.3) * (this.stun > 0 && !this.hunter ? .6 : 1); this.maulTick(dt); if (!this.tag) this.guestTick(dt); const feet = this.runs ? V(look.x, World.floor(look, 0), look.z) : null;
    this.bots.forEach((a, i) => {
      if (a.gone) return; const w = a.w, id = 'b' + a.i, sewn = this.stuffed_?.get(id); if (sewn) { w.p.set(sewn.p.x, sewn.p.y - .84, sewn.p.z); if ((this.n + i) % 6 === 0) this.stiff(id, w.ape, sewn); return; } const held = this.spotFor(id); if (held) { w.p.set(held.p.x, Math.max(0, held.p.y - .81), held.p.z); w.yaw = Math.atan2(held.d.x, held.d.z); const f = this.flail(held.p, held.d, id); w.ape.root.visible = true; void f; this.floppy(id, w.ape, held.p, held.d, dt); w.ape.env(g.probe(held.p)); if ((a.drip = (a.drip || 0) - dt) < 0 && w.ape.lost?.size) { a.drip = .25; g.gore.drops.push({ p: held.p.clone().add(V(Math.random() * .2 - .1, -.2, Math.random() * .2 - .1)), v: V(), s: .8, t: 3 }); } return; }
      this.rags?.delete(id); if (this.runs) { if (this.s.phase === 'play') this.think(a, dt, feet); } else if (a.net) { w.ape.root.visible = true; const d = w.p.distanceTo(a.net); if (d > 4) w.put(a.net.x, a.net.z, w.yaw, a.net.y); else if (d > .06) w.go(a.net, Math.min(6, d * 5), dt, false); w.p.y += (a.net.y - w.p.y) * Math.min(1, dt * 9); }
      a.dt = (a.dt || 0) + dt; const far = w.p.distanceTo(g.head); if ((this.n + i) % (far > 12 ? 6 : far > 7 ? 4 : far > 3.5 ? 2 : 1)) return; const run = a.panic > 0; this.poseBot(a, a.dt, { look: run && Math.sin(performance.now() / 300 + i) > .3 ? look : null, jaw: run ? .35 : 0 }); a.dt = 0; w.ape.env(g.probe(w.p));
    });
    if (this.hunter && this.s.phase === 'play' && !this.solo && (this.sent += dt) > .125) { this.sent = 0; const r = v => Math.round(v * 100) / 100; g.net.say({ t: 'bots', g: this.tag, b: this.bots.filter(a => !a.gone && !this.spotFor('b' + a.i)).flatMap(a => [a.i, r(a.w.p.x), r(a.w.p.z), r(a.w.p.y), r(a.w.yaw), a.panic > 0 ? 1 : 0]) }); }
    if (this.hunter && on && !this.pool) { this.batter(dt); if (g.vr) this.hands_(dt); else if (this.grip) { const r = new T.Raycaster(); r.setFromCamera(new T.Vector2(0, 0), g.el.camera); this.hint = this.aim(r.ray); } if (this.grip && !this.near(this.grip.id) && !/^b/.test(this.grip.id)) { this.act('drop', this.grip.id); this.grip = this.pull = null; } } if (!this.hunter && g.freeze && !this.spotFor(this.me) && !this.ride_ && !this.legged) g.freeze = false; if (this.hunter && on) this.strain(dt); this.slip_(dt); this.soft_.tick(dt, [flat(g.head).setY(g.head.y - .6 * g.k), ...this.bots.filter(a => !a.gone).map(a => a.w.p), ...[...g.net.others.values()].filter(o => o.p && o.area === g.place_()).map(o => flat(o.p).setY(o.p.y - .6))]);
    if (foe && !this.pool && !this.hunter && !this.out && !this.hoard_?.under(foe)) { const d = foe.distanceTo(g.head); g.flicker = T.MathUtils.clamp(1 - d / 8, 0, 1); if ((this.voice = (this.voice || 3) - dt) < 0) { this.voice = 4 + Math.random() * 4; if (Math.random() < .6 && d < 16) this.vo = g.sound.voice(this.brute ? this.brute.kind + '_' + pick(['alone', 'back', 'breathe', 'mine', 'next', 'dinner', ...this.brute.kind === 'tenant' ? ['knock', 'legs', 'door', 'knock'] : []]) : 'monster_' + ['smell', 'run', 'hide', 'hungry', 'out', 'hear'][Math.floor(Math.random() * 6)], foe, 3); else g.sound.growl(foe, 2, 1.2, 50); } this.vo?.at(foe); const G = g.net.others.get(this.monster)?.giant; if (G && this.vo?.busy) G.turn('jaw', JAWX, this.vo.level() * .45); } else g.flicker = 0;
    this.tip = Math.max(0, (this.tip || 0) - dt); const h = this.hint && PARTNAME[this.hint], S = this.s, tip = (this.keeps ? this.guestTip() : !this.hunter || !this.grip && (this.exit_ || this.dark_) ? '' : this.saws ? this.grip ? this.brute.touch ? `   SAWING ${PARTNAME[this.brute.touch] || ''} ${Math.round(this.brute.done * 100)}%` : g.vr ? '   SAW BACK AND FORTH WITH THE CLEAVER' : '   CLICK A PART TO SAW IT' : this.tip ? g.vr ? '   LEFT STICK WALKS. GRAB WITH YOUR LEFT HAND' : '   W A S D WALKS. CLICK A GRUB' : '' : this.grip ? h ? `   ${g.vr ? this.pull ? 'PULL' : 'SQUEEZE' : 'CLICK'}: ${h}` : g.vr ? '   PULL A PART, DRAG IT ON A WALL, OR THROW IT' : '   LOOK AT A PART, OR CLICK TO THROW' : this.tip ? g.vr ? '   GRAB GRUBS AND NETS. PUNCH FOAM' : '   CLICK GRUBS, NETS AND FOAM' : '') + (this.moreTip?.() || ''); const en = Math.round(this.power / 12.5), bar = this.hunter && this.power < 97 ? `   ENERGY ${'#'.repeat(en)}${'-'.repeat(8 - en)}` : '';
    this.hud_(S.phase === 'wait' ? (this.solo ? 'STARTING...' : `STARTS IN ${Math.ceil(this.clock)}   PLAYERS ${S.in.length}`) : S.phase === 'play' ? (start ? `${this.hunter ? 'LOCKED IN' : 'HIDE!'} ${Math.ceil(this.clock - S.seconds)}` : `${clock(this.clock)}   ${S.left} LEFT${this.out ? '   WATCHING' + (this.moreTip?.() || '') : (this.keeps ? '' : bar) + tip}`) : '');
  }
  stop() { this.clear(); this.vox?.reset(); this.kill_ = null; this.note.mesh.removeFromParent(); this.note.mesh.material.map.dispose(); this.ghost(false); this.g.freeze = false; if (!this.solo) this.g.net.say({ t: 'arena', g: this.tag, on: false }); this.s = { phase: 'none' }; this.g.net.others.forEach(o => { if (o.giant) o.giant.root.visible = false; }); }
}
