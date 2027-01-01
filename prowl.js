/* Two more monsters and two more games in Be the Monster.
   The Stray runs on his hands, sees the smell that grubs leave behind, and pounces. The Drowned walks, turns into a puddle that is twice as fast, and pulls grubs through the floor.
   Escape: find five fuses, fix the exit, get out. Lights Out: it is pitch dark, everybody has a headlamp, and the monster hates it when you shine it in his face. */
async function loadProwl(g, glb, pic) {
  const [a, b, k, ...t] = await Promise.all([glb('stray.glb'), glb('drown.glb'), glb('escape.glb'), ...['stray_paint', 'stray_normal', 'drown_paint', 'drown_normal'].map(n => pic(`assets/${n}.jpg`))]); for (const q of t) { q.flipY = false; q.anisotropy = 4; } t[0].colorSpace = t[2].colorSpace = T.SRGBColorSpace;
  g.guestTex.stray = { paint: t[0], normal: t[1] }; g.guestTex.drown = { paint: t[2], normal: t[3] }; g.kit2 = {}; for (const o of [...k.scene.children]) { o.traverse(m => { if (m.isMesh && m.material.name === 'eglow') m.material = new T.MeshBasicMaterial({ vertexColors: true, toneMapped: false }); }); g.kit2[o.name] = o; } g.tpl.stray = a.scene; g.tpl.drown = b.scene;
}
class Stray extends Pale { constructor(g) { super(g, 'stray', g.guestTex.stray, 1.60); this.lean = 1.12; this.airy = 1.30; } }
class Drown extends Pale { constructor(g) { super(g, 'drown', g.guestTex.drown, 2.14); this.skin.roughness = .30; } }
/* a copy of something from the box. Everything standing in one place shares its materials */
function kitPart(g, name, M, env) { const o = g.kit2[name].clone(true); o.position.set(0, 0, 0); o.traverse(m => { if (m.isMesh && m.material.isMeshStandardMaterial) m.material = M[m.material.name] ||= Object.assign(m.material.clone(), { envMap: env, envMapIntensity: m.material.metalness > .5 ? 4 : 2.2 }); m.renderOrder = 1; }); return o; }

/* ---------- Escape ---------- */
class ExitJob {
  constructor(m, seed) {
    this.m = m; const g = this.g = m.g, N = m.nav, r = rng_(seed * 131 + m.at * 7 + 3), ok = i => i >= (N.doors || 0) && m.M.ok(N.n[i]), L = N.n.map((_, i) => i).filter(ok); for (let i = L.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [L[i], L[j]] = [L[j], L[i]]; }
    this.seed = seed; this.M = {}; this.e = { in: 0, taken: [], carry: [], fled: [] }; this.hops = new Map(); this.root = new T.Group(); g.scene.add(this.root); let spot = null; for (const high of [2.72, 2.34, 0]) { for (const i of L) if (N.n[i].y < .1 && (spot = this.wall(N.n[i], high))) { this.node = i; break; } if (spot) { this.sign = high > 2.5; break; } } spot ||= { p: N.n[L[0]].clone(), d: V(0, 0, 1) }; this.node ??= L[0];
    this.p = spot.p; this.out = spot.d; this.fuses = []; for (const far of [8, 5, 2]) for (const i of L) { const n = N.n[i]; if (this.fuses.length < 8 && n.distanceTo(this.p) > far && this.fuses.every(f => f.p.distanceTo(n) > far)) this.fuses.push({ node: i, p: n.clone().add(V(0, .85, 0)) }); }
    const env = this.env = g.probe(this.p), o = this.door = new T.Group(); o.position.copy(this.p); o.rotation.y = Math.atan2(this.out.x, this.out.z); this.root.add(o); o.add(kitPart(g, 'exitframe', this.M, env)); const h = this.hinge = new T.Group(); h.position.set(-.64, 0, .05); const d = kitPart(g, 'exitdoor', this.M, env); d.position.x = .64; h.add(d); o.add(h);
    this.bulbs = [0, 1, 2, 3, 4].map(k => { const b = kitPart(g, 'bulb', this.M, env), m = new T.MeshBasicMaterial({ color: 0xff2a1a, toneMapped: false }); b.traverse(q => { if (q.isMesh && q.material.isMeshBasicMaterial) q.material = m; }); b.position.set(1.37, 1.44 - k * .10, .145); o.add(b); return m; });
    this.slots = [0, 1, 2, 3, 4].map(k => { const f = kitPart(g, 'fuse', this.M, env); f.rotation.z = Math.PI / 2; f.scale.setScalar(.72); f.position.set(1.13, 1.44 - k * .10, .185); f.visible = false; o.add(f); return f; });
    for (const f of this.fuses) { f.o = kitPart(g, 'fuse', this.M, env); f.o.position.copy(f.p); f.o.scale.setScalar(1.35); this.root.add(f.o); } this.root.updateMatrixWorld(true); this.ask = new Map();
  }
  /* a straight piece of wall, wide enough for the door and the box next to it */
  wall(n, high) {
    for (const d of [V(1, 0, 0), V(-1, 0, 0), V(0, 0, 1), V(0, 0, -1)]) {
      const s = V(-d.z, 0, d.x), at = (h, k, b) => V(n.x, n.y + h, n.z).addScaledVector(s, k).addScaledVector(d, b), len = (a, v) => World.sweep(a, a.clone().add(v), .05).p.distanceTo(a), L = len(at(1.2, 0, 0), d.clone().multiplyScalar(4)); if (L < .9 || L > 3.6) continue;
      if (high && [-.65, 0, .65].some(k => [.22, .6, 1.2].some(h => len(at(h, 0, 0), s.clone().multiplyScalar(k)) < Math.abs(k) - .03 || Math.abs(len(at(h, k, 0), d.clone().multiplyScalar(4)) - L) > .06))) continue;          // a desk or a bench in front of it
      if (high && len(at(.6, 0, L - .5), V(0, high - .6, 0)) < high - .68) continue; let flat_ = true; for (const k of [-.85, -.4, .4, .9, 1.45]) { if (len(at(1.2, 0, L - .5), s.clone().multiplyScalar(k)) < Math.abs(k) - .03) { flat_ = false; break; } for (const h of high ? [.35, 1.2, 2.1] : [.35, 1.2]) if (Math.abs(len(at(h, k, L - .5), d.clone().multiplyScalar(1)) - .5) > .06) { flat_ = false; break; } if (!flat_) break; }
      if (flat_ || !high && L < 3) return { p: at(0, 0, L + .02), d: d.clone().negate() };
    }
    return null;
  }
  sync(e) {
    const g = this.g, m = this.m, was = this.e; if (!e) return; this.e = e; const open = e.in >= e.need;
    if (e.in > was.in) { const at = this.p.clone().add(V(0, 1.3, 0)); g.sound.lock(at); g.sound.tone(null, 300 + e.in * 90, .3, .3, 'triangle', 0, 600 + e.in * 90); g.burst(at, [0xffe08a, 0xffffff, 0x9fe8ff], 40, 2.5); if (!open) g.say(m.hunter ? `THEY FIXED ${e.in} OF ${e.need} FUSES` : `${e.in} OF ${e.need} FUSES!`, 2.5); }
    if (open && !this.open) { this.open = true; g.sound.tone(null, 660, .4, 1.6, 'square', 0, 660); g.sound.thud(this.p, 5, 90, .8); g.say(m.hunter ? 'THE EXIT IS OPEN! STOP THEM!' : 'THE EXIT IS OPEN! RUN!', 4); }
    for (const id of e.fled) if (!was.fled.includes(id)) { if (/^b\d/.test(id)) m.slip(+id.slice(1)); else m.dead.add(id); g.sound.chime(!m.hunter); if (id === m.me) { g.flash(0xffffff, 1); g.say('YOU GOT OUT!', 4); if (!m.solo && g.parts.spytv) m.tv ||= new SpyTV(g); } else if (m.hunter || !/^b/.test(id)) g.say(`${m.name(id)} GOT OUT!`, 1.6); }
    const mine = e.carry.find(c => c[0] === m.me); if (mine && !was.carry.some(c => c[0] === m.me)) { g.sound.tone(null, 520, .3, .2, 'triangle', 0, 1040); g.buzzAll(.6, 90); g.say('BRING IT TO THE EXIT!', 2.5); }
    this.bulbs.forEach((b, i) => { b.color.setHex(i < e.in ? 0x45ff7a : 0xff2a1a); }); this.slots.forEach((s, i) => { s.visible = i < e.in; });
  }
  ask_(k, ...a) { const n = performance.now(); if ((this.ask.get(k) || 0) > n) return; this.ask.set(k, n + 700); this.m.act(...a); }
  tick(dt) {
    const g = this.g, m = this.m, e = this.e, t = performance.now() / 1000, on = m.s.phase === 'play' && !m.waking; this.hinge.rotation.y += ((this.open ? -1.75 : 0) - this.hinge.rotation.y) * Math.min(1, dt * 2.5); const held = new Map(e.carry.map(([id, n]) => [n, id])), gone = new Set(e.taken);
    this.fuses.forEach((f, i) => { const who = held.get(i); if (who) { const p = who === m.me ? g.head.clone().addScaledVector(flat(g.ahead_()).normalize(), .5).addScaledVector(UP.clone().cross(flat(g.ahead_()).normalize()), .28).add(V(0, -.36, 0)) : m.where(who)?.clone().add(V(0, /^b/.test(who) ? .42 : .45, 0)); f.o.visible = !!p; if (p) f.o.position.copy(p); } else { f.o.visible = !gone.has(i); f.o.position.y = f.p.y + Math.sin(t * 2 + i) * .06; f.o.position.x = f.p.x; f.o.position.z = f.p.z; } f.o.rotation.set(.35, t * 1.3 + i, 0); });
    if (!on) return; const near = (p, q, r) => Math.hypot(p.x - q.x, p.z - q.z) < r && Math.abs(p.y - q.y) < 1.5, door = this.p.clone().addScaledVector(this.out, .5).add(V(0, .9, 0));
    if (!m.hunter && !m.out && !m.spotFor(m.me)) { const mine = e.carry.some(c => c[0] === m.me); if (this.open) { if (near(g.head, door, .95)) this.ask_('me', 'flee', ''); } else if (mine) { if (near(g.head, door, 1.7)) this.ask_('me', 'plug', ''); } else this.fuses.forEach((f, i) => { if (!gone.has(i) && (near(g.head, f.p, .75) || g.handPose.some(h => h.p.distanceTo(f.p) < .5))) this.ask_('me', 'fuse', 'f' + i); }); }
    if (m.runs) for (const a of m.bots) { const id = 'b' + a.i; if (a.gone || m.spotFor(id) || m.stuffed_?.has(id)) continue; const p = a.w.p.clone().add(V(0, .8, 0)), has = e.carry.some(c => c[0] === id); if (this.open) { if (near(p, door, 1.5)) this.ask_(id, 'flee', '', id); } else if (has) { if (near(p, door, 1.9)) this.ask_(id, 'plug', '', id); } else if (this.worker(a)) this.fuses.forEach((f, i) => { if (!gone.has(i) && near(p, f.p, 1.1)) this.ask_(id, 'fuse', 'f' + i, id); }); }
  }
  worker(a) { return a.i % 5 === 1; }
  /* which way computer grubs walk to get somewhere */
  field(t) { let F = this.hops.get(t); if (F) return F; const N = this.m.nav; F = new Int32Array(N.n.length).fill(-1); F[t] = t; const q = [t]; for (let i = 0; i < q.length; i++) for (const v of N.next(q[i])) if (F[v] < 0) { F[v] = q[i]; q.push(v); } this.hops.set(t, F); return F; }
  hop(a) { const e = this.e, id = 'b' + a.i; a.job = false; let t = -1; if (this.open || e.carry.some(c => c[0] === id)) t = this.node; else if (this.worker(a)) { const free = this.fuses.map((_, i) => i).filter(i => !e.taken.includes(i)); if (free.length) t = this.fuses[free[a.i % free.length]].node; } if (t < 0 || t === a.at) return -1; const n = this.field(t)[a.at]; if (n < 0) return -1; a.job = true; return n; }
  tip() { const m = this.m, e = this.e, g = this.g, d = Math.round(Math.hypot(this.p.x - g.head.x, this.p.z - g.head.z)); if (m.out) return `   OUT ${e.fled.length}`; if (m.hunter) return this.open ? `   EXIT OPEN ${d} M   OUT ${e.fled.length}` : `   FUSES ${e.in}/${e.need || 5}`; return this.open ? `   EXIT ${d} M. RUN!` : e.carry.some(c => c[0] === m.me) ? `   BRING IT TO THE EXIT: ${d} M` : `   FUSES ${e.in}/${e.need || 5}. FIND ONE`; }
  drop() { this.root.removeFromParent(); for (const k in this.M) this.M[k].dispose(); this.bulbs.forEach(b => b.dispose()); }
}

/* ---------- Lights Out ---------- */
class DarkJob {
  constructor(m) {
    this.m = m; const g = this.g = m.g, N = m.nav, r = rng_(m.at * 19 + 5), L = N.n.filter((n, i) => i >= (N.doors || 0) && m.M.ok(n)); this.M = {}; this.root = new T.Group(); g.scene.add(this.root); this.power = 100; this.on = true; this.off = new Set(); this.hot = 0; this.cool = 0; this.dim = [];
    /* real lights: one on your own head, one for whoever is close to you. They are here from the start, so nothing stops while they are made */
    this.lamps = [0, 1].map(() => { const l = new T.SpotLight(0xfff0d2, 0, 17, .50, .65, 1.5); this.root.add(l, l.target); return l; });
    const G = new T.CylinderGeometry(.06, 1.25, 4.2, 18, 1, true); G.translate(0, -2.1, 0); G.rotateX(-Math.PI / 2); const c = [], P = G.attributes.position; for (let i = 0; i < P.count; i++) { const k = Math.max(0, 1 - Math.abs(P.getZ(i)) / 4.2) ** 1.6 * .085; c.push(k, k * .92, k * .72); } G.setAttribute('color', new T.Float32BufferAttribute(c, 3)); this.beam = new T.InstancedMesh(G, new T.MeshBasicMaterial({ vertexColors: true, transparent: true, blending: T.AdditiveBlending, depthWrite: false, side: T.DoubleSide, fog: false, toneMapped: false }), 28); this.beam.count = 0; this.beam.frustumCulled = false; this.beam.renderOrder = 5; this.root.add(this.beam);
    this.cells = []; if (!m.hunter) for (let t = 0; t < 400 && this.cells.length < 16; t++) { const n = L[Math.floor(r() * L.length)]; if (this.cells.every(q => q.p.distanceTo(n) > 6)) { const o = kitPart(g, 'battery', this.M, g.probe(n)); o.position.copy(n).add(V(0, .55, 0)); o.scale.setScalar(1.5); this.root.add(o); this.cells.push({ p: o.position.clone(), o, t: 0 }); } }
    this.area = g.areas[m.map].group; const seen = new Set(); this.area.traverse(o => { const q = o.material; if (q?.isMeshBasicMaterial && !seen.has(q)) { seen.add(q); this.dim.push([q, q.color.clone()]); q.color.multiplyScalar(m.hunter ? .35 : .03); } }); this.shade(); for (const k in this.M) this.M[k].envMapIntensity = .7;
  }
  shade() { const h = this.m.hunter; this.g.boost = h ? .30 : this.m.out ? .22 : .035; Ape.dim = h ? .55 : this.m.out ? .4 : .09; }
  /* everybody who has a lamp: where it is and where it points */
  lit() { const m = this.m, g = this.g, L = []; for (const [id, o] of g.net.others) if (id !== m.monster && !this.off.has(id) && o.now && m.near(id)) L.push({ id, p: o.p, d: V(0, 0, -1).applyQuaternion(new T.Quaternion(o.now[3], o.now[4], o.now[5], o.now[6])) }); for (const a of m.bots) if (a.i % 3 === 0 && !a.gone && !m.spotFor('b' + a.i)) L.push({ id: 'b' + a.i, p: a.w.ape.root.position, d: V(a.w.f.x, -.12, a.w.f.z), a }); return L; }
  tick(dt) {
    const g = this.g, m = this.m, live = m.s.phase === 'play' && !m.out && !m.hunter, head = g.head, look = g.ahead_(); this.shade(); this.cool -= dt;
    if (live) {
      const press = g.vr ? !!g.raw.right?.buttons[3]?.pressed : !!g.keys.KeyC; if (press && !this.was) { this.on = !this.on; g.sound.thud(null, .8, 2200, .04, 'bandpass'); g.share('lamp', this.on ? 1 : 0); this.say_ = this.on; } this.was = press; if (this.on) this.power = Math.max(0, this.power - dt * 1.15); if (this.on && !this.power) { this.on = false; g.share('lamp', 0); g.say('YOUR LAMP IS DEAD. FIND A BATTERY!', 3); g.sound.tone(null, 300, .3, .5, 'sine', 0, 60); }
      for (const q of this.cells) { q.t -= dt; q.o.visible = q.t <= 0; q.o.rotation.y += dt * 1.5; if (q.t <= 0 && (Math.hypot(head.x - q.p.x, head.z - q.p.z) < .7 && Math.abs(head.y - q.p.y) < 1.3 || g.handPose.some(h => h.p.distanceTo(q.p) < .45))) { if (this.power > 92) continue; q.t = 45; this.power = Math.min(100, this.power + 55); if (!this.on) { this.on = true; g.share('lamp', 1); } g.sound.tone(null, 440, .3, .25, 'triangle', 0, 1320); g.buzzAll(.5, 80); g.say('BATTERY!', 1.2); } }
      /* right in his eyes */
      const foe = m.waking ? null : g.net.others.get(m.monster)?.p, to = foe?.clone().sub(head), d = to?.length() || 99; if (this.on && foe && !m.pool && this.cool < 0 && d < 7 && [0, .5, 1].some(k => foe.clone().add(V(0, -k, 0)).sub(head).normalize().dot(look) > .965) && World.see(head, foe, .1, true)) { this.hot += dt; if ((this.bz = (this.bz || 0) - dt) < 0) { this.bz = .1; g.sound.tone(null, 500 + this.hot * 700, .12, .08, 'square'); g.buzzAll(.3, 40); } if (this.hot > .9) { this.hot = 0; this.cool = 9; this.power = Math.max(1, this.power - 20); m.act('dazzle', ''); } } else this.hot = Math.max(0, this.hot - dt * 2);
    }
    const [A, B] = this.lamps, weak = this.power < 14 && Math.sin(performance.now() / 41) * Math.sin(performance.now() / 173) > .2 ? .25 : 1, mine = live && this.on, aim = (l, p, d, k) => { l.position.copy(p).addScaledVector(d, .12).add(V(0, .08, 0)); l.target.position.copy(p).addScaledVector(d, 4); l.intensity = k; }, L = this.lit();
    if ((this.pickT = (this.pickT || 0) - dt) < 0) { this.pickT = .4; L.sort((a, b) => a.p.distanceTo(head) - b.p.distanceTo(head)); this.two = L.filter(q => q.p.distanceTo(head) < 13 && World.see(head, q.p, .1, true)).slice(0, mine ? 1 : 2).map(q => q.id); }
    const at = id => L.find(q => q.id === id), one = mine ? null : at(this.two?.[0]), two = at(this.two?.[mine ? 0 : 1]); if (mine) aim(A, head, look, 30 * weak); else if (one) aim(A, one.p, one.d.clone().normalize(), 18); else A.intensity = 0; if (two) aim(B, two.p, two.d.clone().normalize(), 18); else B.intensity = 0;
    const X = new T.Matrix4(); let n = 0; for (const q of L) if (n < 28 && q.p.distanceTo(head) < 24) this.beam.setMatrixAt(n++, X.compose(q.p.clone().add(V(0, .08, 0)), Q().setFromUnitVectors(V(0, 0, 1), q.d.clone().normalize()), V(1, 1, 1))); this.beam.count = n; this.beam.instanceMatrix.needsUpdate = true;
    /* computer grubs are brave sometimes */
    if (m.runs && !m.waking && !m.pool && this.cool < 0) for (const q of L) if (q.a && q.p.distanceTo(head) < 3.8 && q.p.distanceTo(head) > 1.3 && !m.grip && Math.random() < dt * .09 && World.see(head, q.p, .1, true)) { this.cool = 14; q.a.w.yaw = Math.atan2(head.x - q.p.x, head.z - q.p.z); m.act('dazzle', '', q.id); break; }
  }
  tip() { const m = this.m; return m.out ? '' : m.hunter ? '   YOU SEE IN THE DARK. BEWARE OF LAMPS' : `   LAMP ${Math.ceil(this.power)}%${this.hot > 0 ? '   HOLD IT ON HIM!' : this.on ? '' : this.power ? '   OFF' : '   FIND A BATTERY'}`; }
  drop() { const g = this.g; g.boost = 1; Ape.dim = 1; this.dim.forEach(([q, c]) => q.color.copy(c)); this.root.removeFromParent(); this.lamps.forEach(l => l.dispose()); this.beam.geometry.dispose(); this.beam.material.dispose(); this.beam.dispose(); for (const k in this.M) this.M[k].dispose(); }
}

class EscapeGame extends BeMonster { get rule() { return 'escape'; } }
class LightsOut extends BeMonster { get rule() { return 'dark'; } }
Object.assign(BeMonster.prototype, {
  /* what the referee says about the game on top of the game */
  ruleSync(d, round) {
    const g = this.g, on = d.phase === 'play' || d.phase === 'end'; for (const n of d.slip || []) this.slip(n); if (!on || !g.kit2) return;
    if (d.rule === 'escape') { if (!this.exit_) { this.exit_ = new ExitJob(this, d.seed || 1); if (!this.hunter && !this.out) g.say('FIND FUSES. FIX THE EXIT. GET OUT!', 5); } this.exit_.sync(d.esc); }
    if (d.rule === 'dark' && !this.dark_) { this.dark_ = new DarkJob(this); if (!this.hunter && !this.out) g.say('THE POWER IS OUT! LOOK FOR BATTERIES', 5); }
  },
  /* gone without dying: out of the door, or a real player took over */
  slip(n) { const a = this.bots[n]; if (!a || a.gone) return; a.gone = true; this.dead.add('b' + n); a.w.ape.root.visible = false; this.fly.delete('b' + n); },
  prowlGone() { this.exit_?.drop(); this.exit_ = null; this.dark_?.drop(); this.dark_ = null; this.smell_?.drop(); this.smell_ = null; this.pud_?.removeFromParent(); this.pudM && Object.values(this.pudM).forEach(m => m.dispose()); this.pud_ = this.pudM = null; this.pool = false; this.poolT = 0; this.pnc = 0; this.pncT = 0; },
  team(k, v, id) { if (id !== this.monster && k === 'LAMP' && this.dark_) v ? this.dark_.off.delete(id) : this.dark_.off.add(id); if (k === 'PUDDLE' && id === this.monster && !!v !== !!this.pool) this.melt(!!v); },
  dazzled(id) { const g = this.g, me = this.hunter, p = me ? null : this.face, at = this.where(id); g.sound.growl(p, 4, 1, 95); g.sound.tone(p, 1400, .6, .5, 'sawtooth', 0, 200); if (this.dark_) this.dark_.cool = Math.max(this.dark_.cool, 8); if (me) { g.flash(0xffffff, 1); this.blind_ = 2.2; g.buzzAll(1, 500); g.say('THE LIGHT! MY EYES!', 2.4); } else if (id === this.me) g.say('GOT HIM! RUN!', 2.4); else if (at && !this.out) g.say('SOMEBODY BLINDED IT!', 1.8); },
  prowlTick(dt) {
    this.exit_?.tick(dt); this.dark_?.tick(dt); const g = this.g, k = this.brute?.kind, on = this.s.phase === 'play' && !this.waking; if (this.blind_ > 0) { this.blind_ -= dt; if ((this.blT = (this.blT || 0) - dt) < 0) { this.blT = .25; g.flash(0xffffff, Math.min(1, this.blind_ / 1.6)); } } if (k !== 'stray' && k !== 'drown') return;
    const stick = g.vr ? !!g.raw.right?.buttons[3]?.pressed : !!g.keys.KeyC, press = this.hunter && on && stick && !this.pst_; this.pst_ = stick;
    if (k === 'stray' && this.hunter) { if (on) (this.smell_ ||= new Smell(this)).tick(dt); this.pncT = (this.pncT || 0) - dt; if (press && !this.grip) { if (this.pncT > 0) g.say(`POUNCE IN ${Math.ceil(this.pncT)}`, .8); else this.pounce(); } if (this.pnc > 0) this.leaping(dt); }
    if (k === 'drown') this.poolTick(dt, press, on);
  },
  /* ---------- the Stray ---------- */
  pounce() { const g = this.g, d = g.ahead_(); this.pnc = .95; this.pncT = 5; g.loose(); g.vel.copy(d.clone().setY(0).normalize().multiplyScalar(8.4)).setY(3 + Math.max(0, d.y) * 5); g.sound.growl(g.head, 4, .8, 95); g.sound.voice('stray_bark', null, 1.6); g.buzzAll(1, 200); },
  leaping(dt) {
    const g = this.g; this.pnc -= dt; const o = this.prey().map(([id, p]) => [id, p, p.distanceTo(g.head)]).sort((a, b) => a[2] - b[2])[0]; if (!o || o[2] > 1.35 || this.grip) return; this.pnc = 0; const d = flat(g.ahead_()).normalize(), r = q => Math.round(q * 100) / 100; g.buzzAll(1, 260); g.sound.thud(o[1], 4, 160, .25); g.vel.multiplyScalar(.25);
    const i = g.vr ? g.hands.findIndex(h => squeezed(g.pad[h.side])) : 0; if (i >= 0) { this.sq[i].used = true; return this.mine('hold', o[0], i ? 'R' : 'L', g.vr ? undefined : undefined); } this.act('pounce', o[0], '', [o[1].x, o[1].y, o[1].z, d.x * 7, 2.6, d.z * 7].map(r));
  },
  /* ---------- the Drowned ---------- */
  melt(on) {
    const g = this.g, b = this.brute; if (!b || !!this.pool === on) return; this.pool = on; b.off = on; this.poolT = 7; const p = this.hunter ? V(g.head.x, b.base, g.head.z) : V(b.f.p.x, b.f.p.y, b.f.p.z); if (this.hunter) g.share('puddle', on ? 1 : 0); if (!this.pud_ && g.kit2) { this.pudM = {}; this.pud_ = kitPart(g, 'puddle', this.pudM, g.probe(p)); g.scene.add(this.pud_); } if (this.pud_) { this.pud_.position.copy(p).add(V(0, .012, 0)); this.pud_.scale.setScalar(.15); }
    g.burst(p.clone().add(V(0, on ? .9 : .3, 0)), [0x0c1a18, 0x23403a, 0x7fa8a0], 70, 2.6); g.sound.splat(p); g.sound.tone(this.hunter ? null : p, on ? 320 : 70, this.hunter ? .4 : 2.4, .6, 'sine', 0, on ? 50 : 300); if (!on) g.sound.growl(this.hunter ? g.head : p, 3, 1.2, 46); if (!on && !this.hunter && !this.out && p.distanceTo(flat(g.head).setY(p.y)) < 4) { g.flash(0x0c2a26, .6); g.say('IT CAME OUT OF THE FLOOR!', 2); }
  },
  poolTick(dt, press, on) {
    const g = this.g, b = this.brute, P = this.pud_; this.poolT = (this.poolT || 0) - dt;
    if (this.hunter) { if (this.pool && (!on || press || this.poolT < 0)) { this.melt(false); } else if (press && !this.grip) { if (this.poolT > 0) g.say(`PUDDLE IN ${Math.ceil(this.poolT)}`, .8); else { this.melt(true); g.say(g.vr ? 'YOU ARE A PUDDLE. CLICK TO RISE' : 'YOU ARE A PUDDLE. C TO RISE', 1.6); } } if (this.pool && (this.tellT = (this.tellT || 0) - dt) < 0) { this.tellT = 1; g.share('puddle', 1); }
      const G = this.grip, h = G && on && G.t > .7 && this.hang(); if (h) { const low = h.p.y - b.base < (g.vr ? .72 : 0) || !g.vr && press; this.pushT = low ? (this.pushT || 0) + dt : 0; if (this.pushT > (g.vr ? .35 : 0) && !(this.sunk > performance.now())) { this.sunk = performance.now() + 900; this.act('sink', G.id); } } }
    if (!P) return; const o = this.hunter ? g.head : g.net.others.get(this.monster)?.p; P.visible = (this.pool || P.scale.x > .2) && !!o; if (!P.visible) return; const s = P.scale.x + ((this.pool ? 1 : .1) - P.scale.x) * Math.min(1, dt * 5), t = performance.now() / 1000; P.scale.set(s, s, s); if (this.pool) { const y = World.floor(o, .1) + .012, q = V(o.x, y, o.z), d = q.clone().sub(P.position).setY(0); if (d.length() > .02) { const a = Math.atan2(d.x, d.z), e = a - P.rotation.y; P.rotation.y += Math.atan2(Math.sin(e), Math.cos(e)) * Math.min(1, dt * 7); } P.position.lerp(q, Math.min(1, dt * 14)); P.scale.x *= 1 + Math.sin(t * 9) * .05; P.scale.z *= 1 + Math.cos(t * 8) * .05; if ((this.drip_ = (this.drip_ || 0) - dt) < 0) { this.drip_ = .38; g.sound.tone(P.position, 500 + Math.random() * 700, 1.1, .07, 'sine', 0, 1500); } }
  },
  drowned_(id, a) { const g = this.g, p = this.where(id)?.clone(); if (!p) return false; const f = V(p.x, World.floor(p, 0) + .03, p.z); for (let i = 0; i < 4; i++) g.burst(f.clone().add(V(Math.random() * .6 - .3, .1 + i * .2, Math.random() * .6 - .3)), [0x0c1a18, 0x1f3a34, 0x8fb8b0], 40, 3.2, UP); g.sound.splat(f); g.sound.tone(f, 260, 2, .9, 'sine', 0, 40); for (let i = 0; i < 7; i++) g.sound.tone(f, 300 + Math.random() * 500, 1.2, .09, 'sine', .3 + i * .16, 1200); a.root.visible = false; return true; },
  moreTip() {
    const g = this.g, k = this.brute?.kind, c = g.vr ? 'RIGHT STICK CLICK' : 'C'; let t = this.exit_?.tip() || this.dark_?.tip() || ''; if (!this.hunter || this.grip && k !== 'drown') return t; if (k === 'stray') t += this.pncT > 0 ? `   POUNCE IN ${Math.ceil(this.pncT)}` : `   ${c}: POUNCE`; if (k === 'drown') t += this.grip ? g.vr ? '   PUSH THEM INTO THE FLOOR' : '   C: PULL THEM UNDER' : this.pool ? `   ${c}: RISE` : this.poolT > 0 ? `   PUDDLE IN ${Math.ceil(this.poolT)}` : `   ${c}: TURN INTO A PUDDLE`; return t;
  }
});

/* Only the Stray sees this: where everybody has been in the last few seconds. Bright is fresh */
class Smell {
  constructor(m) { this.m = m; const g = m.g, n = this.n = 560, c = document.createElement('canvas'); c.width = c.height = 32; const x = c.getContext('2d'), q = x.createRadialGradient(16, 16, 0, 16, 16, 16); q.addColorStop(0, '#fff'); q.addColorStop(1, '#000'); x.fillStyle = q; x.fillRect(0, 0, 32, 32); const G = this.G = new T.BufferGeometry(); G.setAttribute('position', new T.BufferAttribute(new Float32Array(n * 3), 3)); G.setAttribute('color', new T.BufferAttribute(new Float32Array(n * 3), 3)); G.setDrawRange(0, 0); this.o = new T.Points(G, new T.PointsMaterial({ size: .42, map: new T.CanvasTexture(c), vertexColors: true, transparent: true, blending: T.AdditiveBlending, depthWrite: false, fog: false, toneMapped: false })); this.o.frustumCulled = false; this.o.renderOrder = 4; g.scene.add(this.o); this.L = []; this.t = 0; this.was = new Map(); }
  tick(dt) {
    if ((this.t -= dt) > 0) return; const step = .12 - this.t; this.t = .12; for (const q of this.L) q.a += step; while (this.L.length && this.L[0].a > 13) this.L.shift();
    for (const [id, p] of this.m.prey()) { const w = this.was.get(id); if (w && w.distanceTo(p) < .55) continue; this.was.set(id, p.clone()); this.L.push({ p: p.clone().add(V(Math.random() * .2 - .1, -.25 + Math.random() * .2, Math.random() * .2 - .1)), a: 0 }); } if (this.L.length > this.n) this.L.splice(0, this.L.length - this.n);
    const P = this.G.attributes.position, C = this.G.attributes.color; this.L.forEach((q, i) => { const k = Math.max(0, 1 - q.a / 13), e = k * k * .9; P.setXYZ(i, q.p.x + Math.sin(q.a * 1.7 + i) * .05, q.p.y + q.a * .018, q.p.z + Math.cos(q.a * 1.3 + i) * .05); C.setXYZ(i, e * (.35 + .65 * k), e * .45 * k, e * (.55 - .4 * k)); }); P.needsUpdate = C.needsUpdate = true; this.G.setDrawRange(0, this.L.length);
  }
  drop() { this.o.removeFromParent(); this.G.dispose(); this.o.material.map.dispose(); this.o.material.dispose(); }
}
