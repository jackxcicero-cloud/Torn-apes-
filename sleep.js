/* The Sleepover. Up the stairs in the loft is an attic with a spirit board. Touch it and Tucker wakes up. You wake up in a blanket fort, all over the place:
   half a minute to find each other, then he comes. Shoot him with foam darts, stuff corridors shut with pillows, last until the sun comes up. */
const LEVELS = [null, { name: 'SLEEPY', walk: 1.4, run: 2.1, tear: 5.5, see: 9, away: 9 }, { name: 'SCARY', walk: 1.7, run: 2.6, tear: 3.6, see: 12, away: 7.5 }, { name: 'NIGHTMARE', walk: 2, run: 3.05, tear: 2.2, see: 15, away: 6 }], SLEEPS = ['away', 'seek', 'hunt', 'flee', 'hold'];
/* The way up: a stair in the loft, and a hatch */
class AtticStairs {
  constructor(g) {
    this.g = g; const L = g.areas.lobby, o = this.o = g.parts.atticstair.clone(true), P = this.at = V(7.3, 2.45, 6.92); o.position.copy(P); o.traverse(m => { if (m.isMesh) { m.material = m.material.clone(); if (m.material.isMeshStandardMaterial) { m.material.envMap = L.probes[3].t; m.material.envMapIntensity = 1.15; L.lit.push(m.material); } } }); L.group.add(o);
    const box = (x0, x1, y0, y1, z0, z1, step) => L.boxes.push({ a: V(P.x + x0, P.y + y0, P.z + z0), b: V(P.x + x1, P.y + y1, P.z + z1), step: !!step }); for (let k = 0; k < 18; k++) box(-2.45, .06 - k * .131, k * .136, (k + 1) * .136, -.45, .45, true); box(-3.2, -2.45, 2.35, 2.45, -.66, .66, true); box(-3.2, -3.12, 2.2, 3.75, -.66, .66); for (const s of [-1, 1]) box(-3.15, -2.42, 2.2, 3.75, s < 0 ? -.68 : .6, s < 0 ? -.6 : .68); L.boxes.grid = null;
    const s = panel(1.3, .3, 512); s.draw('x', (c, w, h) => { c.font = '900 92px Impact,"Arial Black",sans-serif'; c.lineWidth = 14; c.strokeStyle = '#1a0f08'; c.strokeText('SLEEPOVER', w / 2, h / 2, w - 20); c.fillStyle = '#c9b4ff'; c.fillText('SLEEPOVER', w / 2, h / 2, w - 20); }); s.mesh.position.set(P.x - 2.33, P.y + 2.10, P.z - .0); s.mesh.rotation.y = Math.PI / 2; s.mesh.scale.setScalar(.85); L.group.add(s.mesh);
  }
  tick() { const g = this.g, h = g.head, P = this.at; if (h.y > P.y + 2.35 && h.x < P.x - 1.75 && h.x > P.x - 3.3 && Math.abs(h.z - P.z) < .85) { g.sound.tone(null, 160, .3, .9, 'sine', 0, 60); g.launch(Sleepover); } }
}
class Tucker extends Man {
  constructor(g) { super(g, g.tpl.tucker, 'tucker'); this.tall = 2.64; this.happy = false; this.grip = .85; this.fold = 0; this.skin2 = this.mats.find(m => m.name === 'tucker2'); for (const m of [this.skin, this.skin2]) { m.normalMap = g.tuckerTex.normal; m.roughness = .85; m.metalness = 0; } this.level(1); }
  outfit() { this.happy = false; }
  /* what is wrong with him gets worse */
  level(n) { this.n = n; for (const m of [this.skin, this.skin2]) { m.map = n > 2 ? this.g.tuckerTex.gore : this.g.tuckerTex.paint; m.needsUpdate = true; } this.root.traverse(o => { if (o.isMesh) { const k = o.material.name; if (k === 'tucker2') o.visible = n > 2; if (['eye2', 'pupil2', 'tooth2'].includes(k)) o.visible = n > 1; } }); for (const m of this.mats) if (/^pupil/.test(m.name)) { m.emissive.set(n > 2 ? 0xff1505 : 0); m.emissiveIntensity = n > 2 ? 2.4 : 0; } }
  speak(n) { return super.speak('tucker_' + n); }
  /* the fort is too low for him: he folds up */
  room(dt) { if ((this.peek = (this.peek || 0) - dt) < 0) { this.peek = .2; const q = this.p.clone().add(V(0, .6, 0)), F = V(Math.sin(this.face), 0, Math.cos(this.face)).multiplyScalar(.7); this.low = World.boxes.length > 200 && (!World.see(q, q.clone().add(V(0, 2.2, 0)), .1) || !World.see(q.clone().add(F), q.clone().add(F).add(V(0, 2.2, 0)), .1)); } this.fold += ((this.low ? 1 : 0) - this.fold) * Math.min(1, dt * 5); }
  pose(dt, o = {}) { this.room(dt); const k = this.fold; super.pose(dt, { ...o, stoop: Math.max(o.stoop || 0, .62 * k), sink: .62 * k + (o.sink || 0) }); if (this.n > 2) { const t = performance.now() / 1000; ['L', 'R'].forEach((S, i) => { const s = i ? -1 : 1, w = Math.sin(t * 5 + i * 2) * .22; this.turn('xupper' + S, V(0, .5 * s, -s).normalize(), .75 + w); this.turn('xfore' + S, V(0, -s, 0), .9 + Math.sin(t * 7 + i) * .35); }); } }
}
class Sleepover {
  constructor(g) { this.g = g; }
  get place() { return this.g.areaName === 'attic' ? 'SLEEPATTIC' : 'SLEEPFORT'; }
  get mine() { return this.P.get(this.me); }
  get host() { return this.s.host === this.me; }
  get L() { return LEVELS[this.s.level || 1]; }
  start() {
    const g = this.g; this.s = { phase: 'none', p: [] }; this.P = new Map(); this.root = new T.Group(); g.scene.add(this.root); this.free = []; this.grips = new Map(); this.guns = new Map(); this.walls = new Map(); this.cut = new Set(); this.darts = []; this.husks = []; this.sent = 0; this.clip = 6; this.m = { s: 'away', t: 0 }; this.soft_ = g.areas.play.soft ||= new SoftPlay(g); this.nav = NAV.play;
    const geo = n => { const o = []; g.tpl.fort.getObjectByName(n).traverse(q => { if (q.isMesh) o.push(q); }); return o; }, col = { toyblue: 0x2f7fd6, toygrey: 0x565d66, toyorange: 0xff7a1a, toydark: 0x101216, toytip: 0xff5a1a, case0: 0xf1ead8, case1: 0x9fb8dd, case2: 0xe0a9a0, case3: 0xb9d3a4 }, env = this.soft_.mats.foam.envMap; this.mats = {}; const mat = n => this.mats[n] ||= new T.MeshStandardMaterial({ color: col[n], roughness: n.startsWith('case') ? .95 : .45, envMap: env, envMapIntensity: 2.2, map: n.startsWith('case') ? g.tex.white_c : null }); this.kit = {}; for (const n of ['blaster', 'stuffed', 'dart']) this.kit[n] = geo(n).map(q => [q.geometry, mat(q.material.name)]);
    this.shots = this.kit.dart.map(([a, b]) => { const m = new T.InstancedMesh(a, b, 60); m.count = 0; m.frustumCulled = false; m.renderOrder = 3; this.root.add(m); return m; });
    /* every open doorway between two squares of the maze can be stuffed shut */
    this.slots = this.nav.e.map(([a, b], i) => { const p = this.nav.n[a], q = this.nav.n[b], x = Math.abs(p.x - q.x), z = Math.abs(p.z - q.z), m = p.clone().add(q).multiplyScalar(.5); if (p.y !== q.y || Math.abs(x + z - 3) > .1 || Math.min(x, z) > .1 || Math.abs(m.x) > 22.4 || Math.abs(m.z) > 13.6) return null; const w = x > z ? V(.26, 0, 1.4) : V(1.4, 0, .26); return { i, m, turn: x > z, key: a < b ? a * 1000 + b : b * 1000 + a, box: { a: m.clone().sub(w), b: m.clone().add(w).setY(m.y + 2.28), step: false } }; });
    const w = this.w = new Tucker(g); this.root.add(w.root); w.root.visible = false; this.board(); this.attic();
    if (g.net.room) { this.me = g.net.id; g.net.say({ t: 'party', g: 'sleep', on: true }); } else { this.me = 'me'; this.solo = new SleepParty(d => this.party(d), () => {}, {}); this.solo.join('me'); }
  }
  attic() { const g = this.g; this.soft_.fort(false); this.nav.slow = null; g.enter('attic', V(0, .8, 3.2), 0); g.sound.setHum(.8); g.boost = 1; this.root.children.forEach(o => { if (o.userData.attic) o.visible = true; }); }
  /* the board, and three cards that say how badly you want it */
  board() {
    const g = this.g, add = o => { o.userData.attic = true; this.root.add(o); return o; }, b = panel(.78, .54, 1024); b.draw('x', (c, w, h) => { c.fillStyle = '#b98a52'; c.fillRect(0, 0, w, h); c.strokeStyle = '#2a1408'; c.lineWidth = 14; c.strokeRect(22, 22, w - 44, h - 44); c.fillStyle = '#2a1408'; const arc = (t, y, r, s) => [...t].forEach((l, i) => { const a = (i - (t.length - 1) / 2) * s; c.save(); c.translate(w / 2 + Math.sin(a) * r, y - Math.cos(a) * r); c.rotate(a); c.font = '900 74px Georgia,serif'; c.fillText(l, 0, 0); c.restore(); }); arc('ABCDEFGHIJKLM', h * 1.16, h * .84, .13); arc('NOPQRSTUVWXYZ', h * 1.36, h * .84, .13); c.font = '900 58px Georgia,serif'; c.fillText('AWAKE', w * .16, h * .13); c.fillText('ASLEEP', w * .83, h * .13); c.font = '700 54px Georgia,serif'; c.fillText('1 2 3 4 5 6 7 8 9 0', w / 2, h * .80); c.fillText('GOOD NIGHT', w / 2, h * .92); });
    b.mesh.rotation.x = -Math.PI / 2; b.mesh.position.set(0, .131, 0); add(b.mesh); const p = this.planch = add(new T.Mesh(new T.CylinderGeometry(.055, .055, .014, 3), new T.MeshStandardMaterial({ color: 0x3a1c0c, roughness: .5, envMap: g.areas.attic.probes[0].t, envMapIntensity: 3 }))); p.position.set(0, .142, 0);
    this.cards = [1, 2, 3].map(n => { const c = panel(.62, .40, 512), at = V((n - 2) * .86, .86, -1.55 + (n === 2 ? 0 : .22)); c.mesh.position.copy(at); c.mesh.rotation.y = (2 - n) * .32; add(c.mesh); const txt = ['', 'HE IS SLOW', 'HE HEARS YOU', 'FOUR ARMS'][n], col = ['', '#8dffb5', '#ffc04a', '#ff5a48'][n]; c.draw(n, (x, w, h) => { x.fillStyle = '#170b0b'; x.fillRect(0, 0, w, h); x.strokeStyle = col; x.lineWidth = 12; x.strokeRect(10, 10, w - 20, h - 20); x.fillStyle = col; x.font = '900 88px Impact,"Arial Black",sans-serif'; x.fillText(LEVELS[n].name, w / 2, h * .40, w - 50); x.font = '700 44px "Courier New",monospace'; x.fillStyle = '#fff'; x.fillText(txt, w / 2, h * .76, w - 50); }); const s = { area: 'attic', p: at, r: .22, fn: () => { if (this.s.phase === 'wait' && !this.s.armed) { this.do('summon', String(n)); g.buzzAll(.6, 120); } } }; g.things.add(s); this.free.push(() => g.things.delete(s)); return c.mesh; });
    const s = this.sign = panel(3.2, .7, 1024); s.mesh.applyMatrix4(g.areas.attic.anchors.sign); s.mesh.scale.setScalar(.8); s.mesh.position.set(0, 3.72, -4.0); s.mesh.rotation.set(0, 0, 0); add(s.mesh);
  }
  note(a, b) { this.sign.draw(a + b, (c, w, h) => { c.font = '900 104px Impact,"Arial Black",sans-serif'; c.lineWidth = 14; c.strokeStyle = '#120808'; c.strokeText(a, w / 2, h * .34, w - 30); c.fillStyle = '#ffd9b0'; c.fillText(a, w / 2, h * .34, w - 30); c.font = '700 50px "Courier New",monospace'; c.strokeText(b, w / 2, h * .78, w - 30); c.fillStyle = '#fff'; c.fillText(b, w / 2, h * .78, w - 30); }); }
  do(what, id = '') { if (this.solo) this.solo.act('me', what, id); else this.g.net.say({ t: 'do', g: 'sleep', do: what, id }); }
  hides(id) { return this.P.get(id)?.st === 'dead'; }
  eyes(id) { return id === this.me ? this.g.head : this.g.net.others.get(id)?.p; }
  calm() { return this.mine?.st === 'held'; }
  ghost(on) { const g = this.g; g.ghost = on; if (g.me === g.bodies.ape) g.me.root.visible = g.twin.root.visible = !on; }
  /* somewhere near an edge of the fort, a different place for everybody */
  spot(i) { const L = this.nav.n.filter(n => n.y === 0 && Math.abs(n.x) < 22 && Math.abs(n.z) < 13), P = [[-1, -1], [1, 1], [1, -1], [-1, 1], [0, 1], [0, -1], [-1, 0], [1, 0]][i % 8], at = V(P[0] * 16, 0, P[1] * 9); return L.sort((a, b) => a.distanceTo(at) - b.distanceTo(at))[Math.floor(i / 8) % L.length].clone(); }
  party(d) {
    const g = this.g, was = this.s, old = this.mine?.st, h = d.hit; this.s = d; this.P = new Map(d.p.map(([id, st, n]) => [id, { st, n }])); this.clock = d.time; this.ends = performance.now() + d.time * 1000; const a = this.mine;
    if (h?.what === 'summon') { this.rise = 0; this.w.level(d.level); this.w.put(0, -2.9, 0); this.w.root.visible = true; this.w.speak('rise'); g.sound.tone(null, 48, 1, 5, 'sawtooth', 0, 30); g.sound.setHum(2); g.buzzAll(1, 500); }
    if (a && d.phase === 'play' && g.areaName === 'attic') return this.begin(d);
    if (d.phase === 'wait' && was.phase !== 'wait' && was.phase !== 'none') return this.reset();
    if (d.phase === 'play' || d.phase === 'end') { if (g.areaName !== 'attic') { this.sync(d); if (h) this.news(h, d); } if (a && a.st !== old) this.changed(a.st, old); }
    if (this.op && this.P.get(this.op.id)?.st !== 'held') this.op = null;
    if (d.phase === 'end' && was.phase === 'play' && g.areaName !== 'attic') { const n = [...this.P.values()].filter(q => q.st !== 'dead').length; if (d.result === 'dawn') { this.op = null; g.freeze = false; this.sun = 0; this.w.speak('sun'); g.sound.chime(); g.say(a?.st === 'dead' ? 'THE SUN IS UP. ' + n + ' MADE IT' : 'THE SUN IS UP. YOU MADE IT!', 6); if (a && a.st !== 'dead') g.best('sleep' + d.level, 1); } else g.say('EVERYBODY IS ASLEEP', 6); }
  }
  begin(d) {
    const g = this.g, i = [...this.P.keys()].indexOf(this.me); this.clear(); this.root.children.forEach(o => { if (o.userData.attic) o.visible = false; }); this.soft_.reset(); this.soft_.fort(true); const p = this.spot(i), c = V(0, 0, 0); g.enter('play', p.clone().setY(1), Math.atan2(p.x - c.x, p.z - c.z)); this.ghost(false); g.fadeOut = 1.4; g.sound.setHum(1.2); this.w.level(d.level); this.w.root.visible = false; this.m = { s: 'away', t: 0 }; this.net = null; this.sync(d); this.clip = 6; this.said = this.came = false;
    g.say(d.time > d.seconds ? 'FIND YOUR FRIENDS. HE IS COMING' : 'HE IS ALREADY IN HERE', 5);
  }
  reset() { this.clear(); this.ghost(false); this.g.black(0); this.attic(); this.g.fadeOut = 1; }
  clear() { const g = this.g; g.freeze = false; g.flicker = 0; g.boost = 1; this.op = this.rise = this.sun = this.ride_ = undefined; for (const i of [...this.walls.keys()]) this.unwall(i, true); this.cut.clear(); this.darts = []; this.shots.forEach(m => { m.count = 0; }); this.husks.forEach(a => { a.root.removeFromParent(); a.mats.forEach(m => m.dispose()); }); this.husks = []; this.w.vo?.stop(); this.w.root.visible = false; this.guns.forEach(o => { o.visible = false; }); }
  /* the referee's list is what counts: every screen builds exactly those walls and those cuts */
  sync(d) {
    const on = new Set(d.walls); for (const i of [...this.walls.keys()]) if (!on.has(i)) this.unwall(i); for (const i of on) if (!this.walls.has(i) && this.slots[i]) this.wall(i); for (const id of d.cuts) if (!this.cut.has(id)) { this.cut.add(id); this.slice(id); }
  }
  wall(i) { const g = this.g, s = this.slots[i], o = new T.Group(); for (const [a, b] of this.kit.stuffed) { const m = new T.Mesh(a, b); m.renderOrder = 2; o.add(m); } o.position.copy(s.m).y += 1.14; if (s.turn) o.rotation.y = Math.PI / 2; this.root.add(o); World.boxes.push(s.box); World.boxes.grid = null; (this.nav.slow ||= new Set()).add(s.key); this.walls.set(i, o); g.sound.thud(s.m, 5, 180, .3); }
  unwall(i, quiet) { const s = this.slots[i], B = this.g.areas.play.boxes, k = B.indexOf(s.box); if (k >= 0) B.splice(k, 1); B.grid = null; this.nav.slow?.delete(s.key); this.walls.get(i).removeFromParent(); this.walls.delete(i); if (!quiet) { this.g.sound.thud(s.m, 4, 260, .3); this.soft_.fluff(s.m.clone().setY(s.m.y + 1.1), V(0, .4, 0), 30, 2.4); } }
  slice(id) { const P = this.soft_, b = P.all.get(id); if (!b || b.broken) return; b.broken = true; P.fresh = true; const B = P.A.boxes, k = B.indexOf(b.box); if (k >= 0) B.splice(k, 1); B.grid = null; P.put(P.parts[b.part].mesh, b.i, LIMP); P.fluff(b.p, V(0, .2, 0), 8, 2.6); for (let i = 0; i < 14; i++) P.fluff(b.p, V(0, .2, 0), 1, 2.6, i % 6); this.g.sound.tone(b.p, 2300, .5, .35, 'sawtooth', 0, 700); this.g.sound.thud(b.p, 3, 1800, .4, 'bandpass'); }
  news(h) {
    const g = this.g, w = this.w; if (h.what === 'hit') { g.sound.tone(w.root.position, 420, .5, .10, 'triangle', 0, 240); w.flinch = .25; }
    if (h.what === 'flee') { w.speak('hurt'); g.sound.growl(w.root.position, 2, 1, 90); w.flinch = .6; Object.assign(this.m, { s: 'flee', t: this.L.away, at: null }); g.say('HE RAN AWAY!', 2); }
    if (h.what === 'catch') { this.op = { id: h.id, t: 0, from: (this.eyes(h.id) || w.p).clone() }; w.root.visible = true; w.speak('tuck'); g.say(h.id === this.me ? this.s.in === 1 ? 'HE HAS YOU! SHOOT HIM!' : 'HE HAS YOU! FRIENDS CAN SHOOT HIM' : 'HE HAS ' + (g.net.others.get(h.id)?.name || 'SOMEBODY') + '! SHOOT HIM!', 4); }
    if (h.what === 'dead') this.stab(h.id);
  }
  changed(st, old) {
    const g = this.g; if (st === 'held') { g.freeze = true; this.ride_ = null; g.buzzAll(1, 400); } if (st === 'in' && old === 'held') { g.freeze = false; this.op = null; g.vel.set(0, 1, 0); g.loose(); g.say('YOU ARE FREE. RUN!', 3); }
    if (st === 'dead') { g.freeze = false; g.buzzAll(1, 600); g.flash(0xb00000, 1.2); this.ghost(true); this.w.speak('night'); g.say(this.P.size > 1 ? 'YOU ARE ASLEEP NOW. WATCH YOUR FRIENDS' : 'GOOD NIGHT', 5); }
  }
  stab(id) { const g = this.g, o = this.hang(), p = o?.p || this.eyes(id)?.clone(); this.op = null; if (!p) return; const at = p.clone().add(V(0, -.35, 0)); g.sound.splat(at); g.sound.crack(at); g.burst(at, GORE, 70, 2.2); const q = g.net.others.get(id), a = new Ape(g.tpl.lite), y = World.floor(p); a.order(3); a.color(id === this.me ? g.profile.color : q?.ape.tintOn.value ? q.ape.tint.value.clone().convertLinearToSRGB().toArray().map(v => (v - .03) / .97 * 9) : null); a.root.position.copy(p).y = y + .15; a.root.rotation.set(-Math.PI / 2, 1 + this.husks.length, 0, 'YXZ'); this.root.add(a.root); a.root.updateMatrixWorld(true); a.turn('jaw', V(1, 0, 0), .4); a.env(g.probe(p)); YourTurnDead.prototype.slit.call(this, a); g.gore.pool(p.clone().setY(y), 1.2); this.husks.push(a); }
  /* where he holds somebody: by the collar, right in front of his face */
  hang() { const o = this.op, w = this.w; if (!o) return null; const f = V(Math.sin(w.face), 0, Math.cos(w.face)), k = smooth(Math.min(1, o.t / .7)), e = w.root.position; return { p: o.from.clone().lerp(V(e.x, e.y - .22, e.z).addScaledVector(f, .62), k), d: f.negate(), k }; }
  spotFor(id) { return this.op?.id === id ? this.hang() : null; }
  pin(id, h, L, R) { this.grips.set(id, { p: R.p.clone(), q: R.q.clone() }); const o = this.spotFor(id); if (!o) return; h.p.copy(o.p); h.q.setFromUnitVectors(V(0, 0, -1), o.d); }
  glide(dt) { const g = this.g, R = this.ride_; if (R) { R.d = Math.min(R.s.len, R.d + R.v * dt); const o = this.soft_.along(R.s, R.d); R.v = Math.min(R.s.tube ? 5.5 : 6.5, R.v + (1 - o.f.y * 7) * dt); const h = wpos(g.cam); o.p.y += R.s.tube ? .74 : .62; g.rig.position.addScaledVector(o.p.sub(h), 1 - Math.exp(-(6 + R.d * 5) * dt)); g.rig.updateMatrixWorld(true); return; } const o = this.spotFor(this.me); if (!o) return; const h = wpos(g.cam); g.rig.position.addScaledVector(o.p.clone().sub(h), 1 - Math.exp(-9 * dt)); g.rig.updateMatrixWorld(true); }

  /* ---- your hands: the blaster in the right one, pillows in the left ---- */
  sewnHand(S) { const g = this.g; if (g.vr || S !== 'R' || !this.armed) return null; const f = g.ahead_(), l = UP.clone().cross(flat(f).normalize()); return { p: g.head.clone().addScaledVector(f, .42).addScaledVector(l, -.17).add(V(0, -.17, 0)), q: handQuat('R', f, l.clone().negate()) }; }
  get armed() { const a = this.mine?.st; return (a === 'in' || (a === 'held' && this.s.in === 1)) && this.g.areaName === 'play'; }
  aim(id) { const h = id === this.me ? this.g.handPose[1] : this.grips.get(id); if (!h) return null; const f = id === this.me && !this.g.vr ? this.g.ahead_() : V(-1, 0, 0).applyQuaternion(h.q).normalize(); return { p: h.p, f }; }
  hold(id, on) {
    let o = this.guns.get(id); if (!on) { if (o) o.visible = false; return; } if (!o) { o = new T.Group(); for (const [a, b] of this.kit.blaster) { const m = new T.Mesh(a, b); m.renderOrder = 3; o.add(m); } this.guns.set(id, o); this.root.add(o); }
    const a = this.aim(id); if (!a) { o.visible = false; return; } o.visible = true; const z = a.f, x = UP.clone().cross(z); if (x.lengthSq() < 1e-4) x.set(1, 0, 0); x.normalize(); o.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(x, z.clone().cross(x), z)); o.position.copy(a.p).addScaledVector(z, .07).add(V(0, .01, 0));
  }
  shoot() { const g = this.g, now = performance.now(); if (!this.armed || this.clip < 1 || now < (this.next || 0)) { if (this.armed && this.clip < 1) g.sound.lock(g.handPose[1].p); return; } this.next = now + 260; this.clip--; const a = this.aim(this.me), p = a.p.clone().addScaledVector(a.f, .30).add(V(0, .06, 0)), r = v => Math.round(v * 100) / 100, v = [p.x, p.y, p.z, a.f.x, a.f.y, a.f.z].map(r); this.fire(v, true); g.buzz(g.hands[1], .7, 50); if (!this.solo) g.net.say({ t: 'team', k: 'DART', v }); }
  fire(v, own) { const p = V(v[0], v[1], v[2]), g = this.g; if (this.darts.length > 58) this.darts.shift(); this.darts.push({ p, v: V(v[3], v[4], v[5]).normalize().multiplyScalar(24), own, t: 5 }); g.sound.thud(p, 1.6, 900, .10, 'bandpass'); g.sound.tone(p, 520, .25, .09, 'square', 0, 180); }
  team(k, v) { if (k === 'DART' && Array.isArray(v) && v.length === 6 && v.every(Number.isFinite) && this.g.areaName === 'play') this.fire(v, false); }
  fly(dt) {
    const w = this.w, e = w.root.position, foot = w.p, M = new T.Matrix4(), one = V(1, 1, 1); this.darts = this.darts.filter(d => (d.t -= dt) > 0);
    this.darts.forEach((d, i) => {
      if (!d.down) { d.v.y -= 4 * dt; const to = d.p.clone().addScaledVector(d.v, dt); if (w.root.visible && !d.hit && this.m.s !== 'flee') { const a = V(foot.x, foot.y + .3, foot.z), L = new T.Line3(a, V(e.x, e.y + .2, e.z)), c = L.closestPointToPoint(d.p, true, V()), c2 = L.closestPointToPoint(to, true, V()); if (c.distanceTo(d.p) < .42 || c2.distanceTo(to) < .42) { d.hit = true; d.v.multiplyScalar(-.12).add(V(0, 1, 0)); if (d.own) this.do('hit'); } } const far = d.v.length() * dt, s = far > .02 ? World.sweep(d.p, d.p.clone().addScaledVector(d.v, dt), .05) : { p: to, hit: true }; if (s.hit) { d.v.multiplyScalar(-.10); d.n = (d.n || 0) + 1; if (d.n > 2) d.down = true; } d.p.copy(s.p); if (d.v.lengthSq() > .5) d.q = Q().setFromUnitVectors(V(0, 0, 1), d.v.clone().normalize()); }
      this.shots.forEach(m => m.setMatrixAt(i, M.compose(d.p, d.q || Q(), one)));
    }); this.shots.forEach(m => { m.count = this.darts.length; m.instanceMatrix.needsUpdate = true; });
  }
  /* the doorway you are next to */
  door() { const h = this.g.head, p = this.g.vr ? this.g.handPose[0].p : h; let b = null, bd = 1.7; for (const s of this.slots) { if (!s || h.y < s.m.y || h.y > s.m.y + 2.4) continue; const d = Math.hypot(s.m.x - p.x, s.m.z - p.z); if (d < bd) { bd = d; b = s; } } return b; }
  stuff() {
    const g = this.g, s = this.armed && this.door(); if (!s) return; if (this.walls.has(s.i)) return this.do('pull', String(s.i)); if (!this.mine.n) return g.say('NO PILLOWS LEFT. YOU GET MORE SOON', 1.6);
    const mid = s.m, near = p => p && Math.abs(p.y - mid.y - 1) < 1.5 && Math.abs((s.turn ? p.x : p.z) - (s.turn ? mid.x : mid.z)) < .5 && Math.abs((s.turn ? p.z : p.x) - (s.turn ? mid.z : mid.x)) < 1.4; if ([...this.P.keys()].some(id => this.P.get(id).st !== 'dead' && near(this.eyes(id)))) return g.say('SOMEBODY IS IN THE WAY', 1.4); this.do('block', String(s.i)); g.buzz(g.hands[0], .7, 90);
  }
  click() { this.shoot(); }
  push() { if (this.g.keys.KeyE && !this.g.vr) this.stuff(); }

  /* ---- Tucker. One player's game thinks for him, everybody else follows ---- */
  brain(dt) {
    const g = this.g, m = this.m, w = this.w, c = this.L, N = this.nav, n = this.s.level, up = v => v.clone().add(V(0, 1, 0)), alive = [...this.P].filter(([, a]) => a.st === 'in').map(([id]) => ({ id, p: this.eyes(id) })).filter(q => q.p); m.t -= dt; m.cool = (m.cool || 0) - dt; m.dash = (m.dash || 0) - dt;
    if (this.op) { m.s = 'hold'; const h = flat(this.op.from).sub(flat(w.p)); if (this.op.t < .3 && h.lengthSq() > .01) w.face = Math.atan2(h.x, h.z); return; } if (m.s === 'hold') m.s = 'seek';
    if (m.s === 'away') { let best = null, bd = -1; for (const q of N.n) { if (q.y !== 0 || Math.abs(q.x) > 22 || Math.abs(q.z) > 13) continue; const d = Math.min(40, ...alive.map(a => flat(a.p).distanceTo(q))); if (d > bd) { bd = d; best = q; } } w.put(best.x, best.z, Math.atan2(-best.x, -best.z), 0); w.root.visible = true; m.s = 'seek'; m.t = 0; return; }
    w.root.visible = true; if (!alive.length) return; const go = (to, v) => this.advance(to, v, dt);
    if (m.s === 'flee') { if (!m.at) { const o = [...N.n].filter(q => Math.abs(q.x) < 23 && Math.abs(q.z) < 14).sort((a, b) => Math.min(...alive.map(q => q.p.distanceTo(b))) - Math.min(...alive.map(q => q.p.distanceTo(a)))); m.at = o[Math.floor(Math.random() * 6)]; } go(m.at, 4.4); if (m.t < 0) { m.s = 'seek'; m.t = 0; } return; }
    if ((m.look = (m.look || 0) - dt) < 0) { m.look = .15; const e = w.root.position; let best = null, bd = c.see; for (const a of alive) { const d = a.p.distanceTo(e), to = flat(a.p).sub(flat(w.p)).normalize(), front = to.x * Math.sin(w.face) + to.z * Math.cos(w.face); if (d < bd && (front > -.1 || d < 2.2) && World.see(e, a.p, 0, true)) { bd = d; best = a; } } m.prey = best?.id || null;
      if (!best && n > 1) for (const a of alive) { const o = g.net.others.get(a.id), l = a.id === this.me ? g.sound.talking() : o && performance.now() - (o.spoke || 0) < 200 ? o.loud : 0; if (l > .3 && a.p.distanceTo(e) < 15) { m.last = this.under(a.p); m.s = 'hunt'; m.t = 6; } } }
    const prey = alive.find(a => a.id === m.prey); if (prey) { if (m.s !== 'hunt') { w.speak(n > 1 && Math.random() < .4 ? 'feet' : 'sleep'); g.sound.growl(w.root.position, 2, .8, 60); } m.s = 'hunt'; m.t = 5; m.last = this.under(prey.p); }
    if (m.s === 'hunt') {
      if (prey) { const d = Math.hypot(prey.p.x - w.p.x, prey.p.z - w.p.z), y = prey.p.y - w.p.y; if (d < 1.15 && y > -.4 && y < 2.6) { if (m.cool < 0) { m.cool = 2; this.do('catch', prey.id); } return; } if (n > 2 && d > 2.2 && d < 6 && m.dash < -7) { m.dash = .55; g.sound.tone(w.root.position, 900, .8, .5, 'sawtooth', 0, 300); } }
      if (n > 2 && !prey && m.cool < 0) { const a = alive.map(q => [q, q.p.distanceTo(w.root.position)]).sort((p, q) => p[1] - q[1])[0]; if (a && a[1] < 4 && Math.abs(this.under(a[0].p).y - w.p.y) < .3) { const b = this.between(up(w.p), up(this.under(a[0].p))); if (b) { m.cool = 9; w.face = Math.atan2(b.p.x - w.p.x, b.p.z - w.p.z); this.do('slash', b.id); m.last = this.under(a[0].p); m.t = 4; } } }
      const d = go(m.last, m.dash > 0 ? 6 : c.run); if ((d < .5 && !prey) || m.t < 0) { m.s = 'seek'; m.t = 0; } return;
    }
    if (m.t < 0 || !m.at) { const a = alive[Math.floor(Math.random() * alive.length)], o = N.n.filter(q => { const d = q.distanceTo(a.p); return d > 1.5 && d < 9 + 3 * (3 - n) && (Math.abs(q.x) < 32); }); m.at = o[Math.floor(Math.random() * o.length)] || N.n[0]; m.t = 16; } if (go(m.at, c.walk) < .7) m.t = Math.min(m.t, .6 + Math.random());
  }
  under(p) { return V(p.x, World.floor(p, .1), p.z); }
  between(p, q) { const d = q.clone().sub(p), len = d.length(), ray = new T.Ray(p, d.normalize()), box = new T.Box3(), at = V(); let best = null, bd = len; for (const b of this.soft_.list) { if (b.broken || b.k === 'z') continue; box.min.copy(b.box.a); box.max.copy(b.box.b); if (ray.intersectBox(box, at) && at.distanceTo(p) < bd) { bd = at.distanceTo(p); best = b; } } return best; }
  /* walks there, and rips through pillows that are in the way */
  advance(to, v, dt) {
    const w = this.w, m = this.m, next = w.path?.length ? this.nav.n[w.path[0]] : to, d = flat(next).sub(flat(w.p)), l = d.length(); if (l > .05) { d.divideScalar(l); for (const i of this.walls.keys()) { const s = this.slots[i], e = flat(s.m).sub(flat(w.p)), k = e.length(); if (Math.abs(s.m.y - w.p.y) > .6 || k > 1.15 || k > l + .3 || e.dot(d) < k * .75) continue; if (m.wall !== i) { m.wall = i; m.rip = this.L.tear; if (Math.random() < .5) w.speak('pillow'); } w.face = turnTo(w.face, Math.atan2(e.x, e.z), dt * 5); m.ripping = .3; if ((m.rip -= dt) < 0) { m.wall = null; this.do('tear', String(i)); } return 9; } }
    w.speed = 0; return w.hunt(this.nav, to, v, dt);
  }
  pups(b) { if (b.length < 8) return; this.net = V(b[0], b[2], b[1]); this.net.yaw = b[3]; const s = SLEEPS[b[4]]; if (this.m.s !== s) this.m.s = s; this.gaze = V(b[5], b[6], b[7]); this.m.ripping = b[8] ? .3 : 0; }
  follow(dt) { const w = this.w, n = this.net; if (!n) return; w.root.visible = this.m.s !== 'away'; const d = flat(w.p).distanceTo(flat(n)); if (d > 4 || Math.abs(n.y - w.p.y) > 2) w.put(n.x, n.z, n.yaw, n.y); else { if (d > .06) w.walk(n, Math.min(7, d * 6), dt, false); else w.face = turnTo(w.face, n.yaw, dt * 6); w.p.y += (n.y - w.p.y) * Math.min(1, dt * 8); } }
  body(dt) {
    const g = this.g, w = this.w, m = this.m; if (!w.root.visible) return; const f = V(Math.sin(w.face), 0, Math.cos(w.face)), o = { look: this.gaze, jaw: Math.max(w.mouth * .7, m.s === 'hunt' ? .3 : .05), raise: m.s === 'hunt' || m.dash > 0 ? 1 - .5 * w.fold : 0, twitch: this.s.level > 1 && m.s !== 'seek' };
    if (m.ripping > 0) { m.ripping -= dt; const t = performance.now() / 110, e = w.root.position.clone().addScaledVector(f, .6); o.left = e.clone().add(V(0, -.45 + .3 * Math.sin(t), 0)); o.right = e.clone().add(V(0, -.45 - .3 * Math.sin(t), 0)); if ((this.rasp = (this.rasp || 0) - dt) < 0) { this.rasp = .22; g.sound.thud(e, 2, 900 + Math.random() * 900, .2, 'bandpass'); this.soft_.fluff(e, f, 2, 1.6); } }
    if (this.op) { this.op.t += dt; const h = this.hang(), l = V(f.z, 0, -f.x), k = smooth(T.MathUtils.clamp((this.op.t - 1) / 1.5, 0, 1)); o.look = h.p; o.raise = 0; o.left = h.p.clone().addScaledVector(f, -.05).add(V(0, -.17, 0)); o.right = h.p.clone().addScaledVector(l, -.42).addScaledVector(f, -.12).add(V(0, -.35 + .5 * k + .03 * Math.sin(this.op.t * 9), 0)); if (this.op.t > 9) this.op = null; }
    w.flinch = Math.max(0, (w.flinch || 0) - dt); if (w.flinch > 0) o.sink = .12 * Math.sin(w.flinch * 20) ** 2; if (this.rise !== undefined) { o.up = -2.9 * (1 - smooth(Math.min(1, this.rise / 4.2))); o.look = g.head; } w.pose(dt, o); w.vo?.at(w.root.position); w.env(g.probe(w.p), g.areaName === 'attic' ? 4.5 : 3.2);
  }
  tick(dt) {
    const g = this.g, s = this.s, w = this.w; if (this.solo) { this.solo.tick(dt); if (this.s !== s) return; } this.clock = Math.max(0, this.solo ? this.clock - dt : (this.ends - performance.now()) / 1000); const a = this.mine;
    if (!this.solo && s.phase === 'play' && s.host !== this.me && !g.net.others.has(s.host)) { /* the referee names somebody new in a moment */ }
    if (g.areaName === 'attic') {
      const t = performance.now() / 1000; if (this.rise !== undefined) { this.rise += dt; g.boost = .35 + .15 * Math.sin(t * 9); this.planch.rotation.y += dt * 9; this.planch.position.set(Math.sin(t * 5) * .22, .142, Math.cos(t * 7) * .12); g.black(smooth((this.rise - 4.6) / 1.2)); if (this.rise > 3 && !this.said) { this.said = true; w.speak('sleep2'); } } else { this.said = false; this.planch.position.set(Math.sin(t * .4) * .1, .142, Math.cos(t * .3) * .05); this.planch.rotation.y = Math.sin(t * .5); }
      this.cards.forEach((c, i) => { c.visible = s.phase === 'wait' && !s.armed; c.position.y = .86 + Math.sin(t * 1.4 + i) * .02; }); if (s.phase === 'wait') this.note(s.armed ? 'HE IS AWAKE' : 'THE SLEEPOVER', s.armed ? LEVELS[s.level].name : g.vr ? 'TOUCH A CARD TO WAKE HIM UP' : 'CLICK A CARD TO WAKE HIM UP'); else if (s.phase === 'play' || s.phase === 'end') this.note('THEY ARE ASLEEP', 'WAIT FOR THE NEXT NIGHT'); this.body(dt); return g.hud(s.phase === 'wait' ? s.armed ? `HE COMES IN ${Math.ceil(this.clock)}` : `PLAYERS ${s.in}` : s.phase === 'play' ? clock(this.clock) : '');
    }
    const night = s.phase === 'play' && this.clock <= s.seconds; if (night && !this.came) { this.came = true; g.say('HERE HE COMES', 3); g.sound.voice('tucker_awake', null, 2.4); g.sound.growl(null, 2, 1.4, 40); }
    if (night) { if (this.host) { this.brain(dt); const q = this.m.prey && this.eyes(this.m.prey); this.gaze = q ? q.clone() : w.root.position.clone().add(V(Math.sin(w.face + .7 * Math.sin(performance.now() / 900)), -.1, Math.cos(w.face + .7 * Math.sin(performance.now() / 900)))); if (!this.solo && (this.sent += dt) > .1) { this.sent = 0; const r = v => Math.round(v * 100) / 100, l = this.gaze; g.net.say({ t: 'pups', g: 'sleep', b: [r(w.p.x), r(w.p.z), r(w.p.y), r(w.face), SLEEPS.indexOf(this.m.s), r(l.x), r(l.y), r(l.z), this.m.ripping > 0 ? 1 : 0] }); } } else this.follow(dt); } else if (s.phase === 'play') w.root.visible = false;
    if (this.sun !== undefined) { this.sun += dt; g.boost = 1 + 1.3 * smooth(this.sun / 3); this.w.p.y -= dt * .9; if (this.sun > 2.6) w.root.visible = false; } else { const dim = night && s.level > 1 && (this.clock % 38) < 5; g.boost += ((dim ? .22 : 1) - g.boost) * Math.min(1, dt * 4); if (dim && !this.dim) g.sound.tone(null, 70, .8, 1.2, 'sine', 0, 32); this.dim = dim; }
    this.body(dt); const live = a?.st === 'in'; this.hold(this.me, this.armed); for (const [id, o] of g.net.others) this.hold(id, this.P.get(id)?.st === 'in' && o.area === this.place && !!o.now); this.fly(dt);
    if (this.clip < 6 && (this.load_ = (this.load_ || 0) + dt) > 1.3) { this.load_ = 0; this.clip++; if (live) g.sound.lock(g.handPose[1].p); }
    if (this.armed && g.vr) { const R = g.pad.right, on = (R?.buttons[0]?.value || 0) > .5; if (on && !this.trig) this.shoot(); this.trig = on; const l = squeezed(g.pad.left); if (l && !this.sq && live) this.stuff(); this.sq = l; }
    if (live && s.phase === 'play') BeMonster.prototype.slip_.call(this, dt); this.soft_.tick(dt, [flat(g.head).setY(g.head.y - .6), ...(w.root.visible ? [w.p] : [])]);
    const d = w.root.visible && s.phase === 'play' ? w.root.position.distanceTo(g.head) : 99; g.flicker = live ? T.MathUtils.clamp(1 - d / 7, 0, .8) : 0; if (live && d < 9 && (this.beat = (this.beat || 0) - dt) < 0) { this.beat = T.MathUtils.clamp(d / 8, .34, 1); g.sound.tone(null, 54, .7, .14, 'sine', 0, 40); } if (night && !this.op && (this.talk = (this.talk || 6) - dt) < 0) { this.talk = 7 + Math.random() * 6; if (d < 22) w.speak(['sleep', 'eyes', 'awake', 'sleep2'][Math.floor(Math.random() * 4)]); }
    if (s.phase !== 'play') return g.hud(''); const F = [...this.P].filter(([id, q]) => id !== this.me && q.st !== 'dead').map(([id]) => this.eyes(id)?.distanceTo(g.head)).filter(Boolean), near = F.length ? `   FRIEND ${Math.round(Math.min(...F))}M` : '', door = live && this.door(), tip = door ? this.walls.has(door.i) ? `   ${g.vr ? 'LEFT GRIP' : 'E'}: TAKE IT DOWN` : a.n ? `   ${g.vr ? 'LEFT GRIP' : 'E'}: BLOCK` : '' : '';
    if (a?.st === 'held') return g.hud('HE HAS YOU', '#ff5a48'); if (!live) return g.hud(`${clock(Math.min(this.clock, s.seconds))}   WATCHING`); g.hud(night ? `${clock(this.clock)}   DARTS ${this.clip}   PILLOWS ${a.n}${tip || near}` : `HE COMES IN ${Math.ceil(this.clock - s.seconds)}${near || tip}`);
  }
  stop() { const g = this.g; this.clear(); this.soft_.fort(false); this.nav.slow = null; this.ghost(false); g.black(0); this.free.forEach(f => f()); this.w.drop(); this.root.traverse(o => { if (o.isInstancedMesh) o.dispose(); }); this.root.removeFromParent(); Object.values(this.mats).forEach(m => m.dispose()); if (!this.solo) g.net.say({ t: 'party', g: 'sleep', on: false }); this.s = { phase: 'none', p: [] }; }
}
