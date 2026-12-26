/* The Thing Wearing Steve. In the dark it kills somebody in the house and wears them. It moves the way they really moved and says things
   they really said. Its body falls apart after a while, and then it needs another one. Put it in the fireplace. */

/* The last two minutes of how you move. Kept in memory on your own headset, never sent anywhere, and only while MONSTER COPIES ME is on.
   If it kills you, your own headset plays them back as you, so friends see and hear exactly what they saw and heard before. */
class Memory {
  constructor(g) { this.g = g; this.f = []; this.t = 0; }
  tick(dt) {
    const g = this.g; if (!g.settings.copy) { this.f = []; return; } this.t += dt; if (this.t < .08) return; this.t -= .08; if (this.t > .08) this.t = 0; if (g.k !== 1 || g.freeze || g.ghost || g.lostArm) { this.last = null; return; }
    const h = g.head, d = g.ahead_(), a = Math.atan2(d.x, d.z), u = Q().setFromAxisAngle(UP, -a), L = this.last, v = L ? Math.hypot(h.x - L.x, h.z - L.z) / .08 : 0; this.last = { x: h.x, z: h.z, a }; if (!L || v > 9) return; const rel = q => u.clone().multiply(q), arm = i => ({ p: g.handPose[i].p.clone().sub(h).applyQuaternion(u), q: rel(g.handPose[i].q) });
    this.f.push({ v, y: g.areaName === 'lobby' && h.y > 1.7 ? .8 : T.MathUtils.clamp(h.y, .4, 1.4), q: rel(g.cam.getWorldQuaternion(Q())), l: arm(0), r: arm(1), da: Math.atan2(Math.sin(a - L.a), Math.cos(a - L.a)) }); if (this.f.length > 1500) this.f.shift();
  }
  /* how somebody walks before there is anything to copy */
  static plain() {
    const F = V(0, 0, 1), face = Q().setFromAxisAngle(UP, Math.PI), hq = S => handQuat(S, V(0, -.3, 1).normalize(), UP), out = []; const arm = (S, s, z, y) => ({ p: V(s * .27, y, z), q: hq(S) });
    for (let i = 0; i < 90; i++) { const t = i * .08, step = o => { const u = ((t / .72 + o) % 1 + 1) % 1; return u < .5 ? [.62 - u * 2 * .68, -.76] : [-.06 + (u - .5) * 2 * .68, -.76 + Math.sin((u - .5) * 2 * Math.PI) * .26]; }, [z0, y0] = step(0), [z1, y1] = step(.5); out.push({ v: 1.9, y: .8 + Math.abs(Math.sin(t / .72 * Math.PI * 2)) * .05, q: face.clone(), l: arm('L', 1, z0, y0), r: arm('R', -1, z1, y1), da: 0 }); }
    for (let i = 0; i < 90; i++) { const t = i * .08; out.push({ v: 0, y: .8 + Math.sin(t * 1.3) * .01, q: face.clone().premultiply(Q().setFromAxisAngle(UP, Math.sin(t * .8) * .5)), l: arm('L', 1, .3, -.74 + Math.max(0, Math.sin(t * .9)) * .2), r: arm('R', -1, .33, -.74), da: 0 }); } return out;
  }
}
/* Walks a recording around a house: real steps when it needs to go somewhere, real fidgeting when it stands. */
class Puppet {
  constructor(nav, p, frames) { this.nav = nav; this.p = flat(p); this.yaw = Math.random() * 6; this.wait = 1 + Math.random() * 3; this.path = []; const B = Memory.plain(), cut = (f, ok, n) => { const s = []; let a = -1; f.forEach((q, i) => { if (ok(q)) { if (a < 0) a = i; } else { if (a >= 0 && i - a >= n) s.push([a, i]); a = -1; } }); if (a >= 0 && f.length - a >= n) s.push([a, f.length]); return s.map(([x, y]) => f.slice(x, y)); }, len = s => s.reduce((n, q) => n + q.length, 0), go = q => q.v > .7, still = q => q.v < .35, m = frames || []; this.go = cut(m, go, 8); this.still = cut(m, still, 12); if (len(this.go) < 40) this.go = cut(B, go, 8); if (len(this.still) < 40) this.still = cut(B, still, 12); this.seg = this.still[0]; this.i = 0; this.at = this.nav.nearest(p); }
  next(list) { this.seg = list[Math.floor(Math.random() * list.length)]; this.i = Math.random() < .5 ? 0 : Math.floor(Math.random() * this.seg.length * .4); }
  to(n) { this.path = this.nav.route(this.nav.nearest(this.p), n); }
  step(dt, people) {
    const walking = this.path.length > 0; if (!walking && (this.wait -= dt) < 0) { this.wait = 2 + Math.random() * 7; const near = people.filter(p => p.distanceTo(this.p) > 1.5); this.to(near.length && Math.random() < .45 ? this.nav.nearest(near[Math.floor(Math.random() * near.length)]) : Math.floor(Math.random() * this.nav.n.length)); }
    const list = this.path.length ? this.go : this.still; if (!list.includes(this.seg)) this.next(list); this.i += dt / .08; if (this.i >= this.seg.length - 1) this.next(list); const f = this.seg[Math.floor(this.i)]; let turn = 0;
    if (this.path.length) { const n = this.nav.n[this.path[0]], d = n.clone().sub(this.p), l = d.length(); turn = Math.atan2(d.x, d.z) - this.yaw; turn = Math.atan2(Math.sin(turn), Math.cos(turn)); this.yaw += T.MathUtils.clamp(turn, -3.4 * dt, 3.4 * dt); this.p.addScaledVector(d.normalize(), Math.min(l, T.MathUtils.clamp(f.v, .5, 3.2) * dt * (Math.abs(turn) > 1.2 ? .25 : 1))); if (l < .4) this.path.shift(); }
    else { this.yaw += f.da * dt / .08; const w = people.reduce((b, p) => p.distanceTo(this.p) < (b?.distanceTo(this.p) ?? 4.5) ? p : b, null); if (w && w.distanceTo(this.p) > .3) { let a = Math.atan2(w.x - this.p.x, w.z - this.p.z) - this.yaw; a = Math.atan2(Math.sin(a), Math.cos(a)); if (Math.abs(a) > .5) this.yaw += T.MathUtils.clamp(a, -1.6 * dt, 1.6 * dt); if (w.distanceTo(this.p) < .7) this.p.addScaledVector(this.p.clone().sub(w).setY(0).normalize(), dt * .8); } }
    for (const p of people) { const d = this.p.clone().sub(p).setY(0), l = d.length(); if (l < .6 && l > .001) this.p.addScaledVector(d, (.6 - l) / l * Math.min(1, dt * 4)); } const b = this.p.clone().setY(.5); World.pushOut(b, .24); this.p.set(b.x, 0, b.z); const u = Q().setFromAxisAngle(UP, this.yaw), k = 1 - Math.exp(-16 * dt), h = this.p.clone().setY(f.y), O = this.o ||= { y: f.y, q: f.q.clone(), l: { p: f.l.p.clone(), q: f.l.q.clone() }, r: { p: f.r.p.clone(), q: f.r.q.clone() } }; O.y += (f.y - O.y) * k; O.q.slerp(f.q, k); for (const s of ['l', 'r']) { O[s].p.lerp(f[s].p, k); O[s].q.slerp(f[s].q, k); } h.y = O.y; const w = s => { const p = O[s].p.clone().applyQuaternion(u).add(h); p.y = Math.max(.04, p.y); return { p, q: u.clone().multiply(O[s].q) }; };
    return this.now = { h, q: u.clone().multiply(O.q), L: w('l'), R: w('r') };
  }
  static pack(n) { const r = v => Math.round(v * 1000) / 1000, a = []; for (const [p, q] of [[n.h, n.q], [n.L.p, n.L.q], [n.R.p, n.R.q]]) a.push(r(p.x), r(p.y), r(p.z), r(q.x), r(q.y), r(q.z), r(q.w)); return a; }
  static wear(ape, n) { ape.stand(n.h, V(0, 0, -1).applyQuaternion(n.q), S => S === 'L' ? n.L : n.R); }
}

NAV.steve = new Nav([[.6, 2.4], [.6, .3], [.7, -1.2], [-1, 4], [-3.5, 3.6], [-4.6, 1.8], [-4.8, -.5], [-3.9, -1.2], [-3.9, -3], [-2.4, -5], [-1.9, -6.1], [.4, -6.1], [.7, -3.2], [1.2, -3.7], [2.8, -3.7], [3.1, -5], [7.1, -5], [7.1, -1.1], [5.1, -1.1], [2.9, -1.1], [5.1, 1.1], [3.2, 2.4], [3.2, 1.1]],
  [[0, 1], [1, 2], [0, 3], [3, 4], [4, 5], [5, 6], [6, 7], [2, 7], [7, 8], [8, 9], [9, 10], [10, 11], [11, 12], [12, 13], [2, 12], [13, 14], [14, 15], [15, 16], [16, 17], [17, 18], [18, 19], [19, 14], [18, 20], [20, 22], [22, 21], [21, 0]]);
const ROUND = { head: [V(0, .035, -.025), V(.158, .146, .148)], spine: [V(0, -.5, -.025), V(.168, .165, .153)], upperL: [V(.33, -.243, -.047), V(.11, .049, .049)], upperR: [V(-.33, -.243, -.047), V(.11, .049, .049)] };
const ROT = [['head', 'wound0', V(.8, .75, .6), .8], ['spine', 'wound2', V(.5, .35, 1), .95], ['upperR', 'wound1', V(0, .3, 1), .8], ['head', 'wound1', V(-1, .35, .75), .8], ['spine', 'wound0', V(-.6, -.35, 1), 1], ['upperL', 'wound1', V(.2, .5, 1), .85]];
class TheThing {
  constructor(g) { this.g = g; this.place = 'STEVE'; }
  start() {
    const g = this.g; this.A = g.areas.steve; this.root = new T.Group(); g.scene.add(this.root); this.bots = new Map(); this.s = { phase: 'none', p: [] }; this.P = new Map(); this.sent = 0; this.husks = []; this.rots = new Map(); g.sound.setHum(1); this.spawn();
    this.board = panel(1.14, .94, 1024); this.board.mesh.applyMatrix4(this.A.anchors.board); this.root.add(this.board.mesh); this.fire = spotOf(this.A, 'fire'); this.free = []; for (let i = 0; i < 21; i++) { const p = V(-.38 + (i % 3) * .38, .33 - Math.floor(i / 3) * .115, 0).applyMatrix4(this.A.anchors.board); this.free.push(g.interact({ p, r: .062, fn: () => this.vote(i) })); }
    if (g.net.room) { this.me = g.net.id; g.net.say({ t: 'party', g: 'thing', on: true }); } else { this.me = 'me'; this.solo = new ThingParty(d => this.party(d), (id, d) => this.party(d), { wait: 3 }); this.solo.join('me'); }
    g.say('SOMETHING IN THIS HOUSE IS NOT WHO IT LOOKS LIKE', 6);
  }
  spawn() { const n = NAV.steve.n[Math.floor(Math.random() * 23)]; this.g.enter('steve', V(n.x, .8, n.z), Math.random() * 6); }
  get mine() { return this.P.get(this.me)?.st; }
  get host() { return this.s.host === this.me; }
  get hush() { return this.s.phase === 'play' && (this.mine !== 'in' || !!this.worn); }                  // the dead cannot warn anybody
  hides(id) { const a = this.P.get(id); return !!a && a.st !== 'in'; }
  name(id) { return id === this.me ? this.g.profile.name : this.g.net.others.get(id)?.name || PUPILS.filter(p => p !== 'ME')[+id.slice(1) % 11]; }
  eyes(id) { return id === this.me ? this.worn ? this.worn.now?.h : this.g.head : this.bots.get(id)?.now?.h || this.g.net.others.get(id)?.p; }
  body(id) { return id === this.me ? this.worn ? this.shell : this.g.twins.ape : this.bots.get(id)?.ape || this.g.net.others.get(id)?.ape; }
  ghost(on) { const g = this.g; g.ghost = on; if (g.me === g.bodies.ape) g.me.root.visible = g.twin.root.visible = !on; }
  do(what, id) { if (this.solo) this.solo.act('me', what, id); else this.g.net.say({ t: 'do', g: 'thing', do: what, id }); }
  vote(i) { const g = this.g, id = [...this.P.keys()][i]; if (!id || this.s.phase !== 'play') return; if (this.mine !== 'in' || this.worn) return g.say('THE DEAD CANNOT VOTE', 2); if (id === this.me) return g.say('THAT IS YOU', 2); if (this.P.get(id).st !== 'in') return; g.sound.click(g.head); this.do('vote', id); }
  drop(ape) { ape.root.removeFromParent(); ape.mats.forEach(m => m.dispose()); }
  clear() { this.bots.forEach(b => this.drop(b.ape)); this.bots.clear(); this.husks.forEach(h => this.drop(h)); this.husks = []; this.rots.forEach(l => l.forEach(m => m.drop())); this.rots.clear(); if (this.shell) { this.drop(this.shell); this.shell = null; } this.worn = null; this.dark = 0; this.g.boost = 1; this.g.lamp.intensity = 5; this.ghost(false); }
  party(d) {
    const g = this.g; if (d.you) return this.taken(d.you); const was = this.s, old = this.mine; this.s = d; this.P = new Map(d.p.map(([id, st, n]) => [id, { st, n }])); this.clock = d.time; this.ends = performance.now() + d.time * 1000; const h = d.hit;
    if (d.phase === 'play' && was.phase !== 'play') { this.clear(); this.spawn(); for (const [id, a] of this.P) if (id[0] === 'b') { const ape = new Ape(g.tpl.lite), i = a.n, hats = ['', ...Object.keys(HATS)], k = hats[(i * 5 + 1) % hats.length]; ape.order(3); ape.color([(i * 5 + 2) % 10, (i * 3 + 4) % 10, (i * 7 + 1) % 10]); if (k) ape.wear(g.slot(k), g.hats[k]); this.root.add(ape.root); this.bots.set(id, { ape, pup: new Puppet(NAV.steve, NAV.steve.n[(i * 5 + 3) % 23], g.memory.f), tag: null }); } if (!this.P.has(this.me)) { this.ghost(true); g.say('ROUND IN PROGRESS. YOU ARE WATCHING', 4); } else g.say('STAY TOGETHER. THE LIGHTS WILL GO OUT', 6); this.draw(); return; }
    if (d.phase === 'wait' && was.phase !== 'wait') { this.clear(); if (was.phase !== 'none') this.spawn(); this.draw(); return; }
    if (h) { const p = this.eyes(h.id)?.clone(), n = this.name(h.id);
      if (h.what === 'dark') { this.dark = 3.4; this.old = h.id; g.sound.thud(null, 5, 120, .6); const all = [...this.P.keys()].map(i => this.eyes(i)).filter(Boolean), at = all[Math.floor(Math.random() * all.length)] || g.head; setTimeout(() => { g.sound.growl(at, 4, 1.6, 40); }, 700); setTimeout(() => { g.sound.crack(at); g.sound.splat(at); }, 1900); if (h.id && p) this.husk(h.id, p); if (h.id === this.me) { this.worn = null; if (this.shell) this.shell.root.visible = false; } }
      if (h.what === 'rot') this.rotten(h.id, h.n); if (h.what === 'vote') g.sound.tone(this.fire, 300, .5, .12, 'square');
      if (h.what === 'burn') { g.burst(this.fire.clone().add(V(0, .4, 0)), [0xff8a2a, 0xffd24a, 0xff3a18, 0x301008], 120, 3); g.sound.thud(this.fire, 7, 700, .9); g.sound.tone(this.fire, 900, .9, 1.4, 'sawtooth', 0, 240); g.sound.tone(this.fire, 1250, .5, 1.2, 'triangle', .1, 420); g.say(h.it ? n + ' WAS THE THING! IT IS BURNING!' : n + ' WAS NOT THE THING', 6); if (h.it) g.sound.growl(this.fire, 6, 3, 90); if (h.id === this.me) { this.worn = null; if (this.shell) this.shell.root.visible = false; if (!h.it) { g.flash(0xff6a10, 1.4); g.buzzAll(1, 700); } } } }
    this.bots.forEach((b, id) => { b.ape.root.visible = this.P.get(id)?.st === 'in'; }); if (this.mine && this.mine !== 'in' && old === 'in') this.ghost(true);
    if (d.phase === 'end' && was.phase === 'play') { if (d.result === 'won') { if (this.mine === 'in') g.best('thing', Math.round(d.seconds - d.time), true); setTimeout(() => g.sound.chime(), 900); } else g.say(d.result === 'time' ? 'MORNING. IT WALKED OUT THE FRONT DOOR' : 'IT WORE EVERYONE', 6); } this.draw();
  }
  /* it has picked somebody. Only their own game hears about it. */
  taken(id) { const g = this.g; if (id !== this.me) { this.bad = id; return; } const p = new Puppet(NAV.steve, flat(g.head), g.settings.copy ? g.memory.f : null); p.yaw = Math.atan2(g.ahead_().x, g.ahead_().z); this.worn = p; this.shell = new Ape(g.tpl.ape); this.shell.order(3); g.dress(this.shell, g.profile); this.root.add(this.shell.root); p.step(.016, []); this.ghost(true); g.black(1); this.wake = 3; this.talk = 9; g.sound.crack(g.head); g.sound.splat(g.head); g.buzzAll(1, 700); g.say(g.settings.copy ? 'IT IS WEARING YOU NOW. WATCH WHAT IT DOES' : 'IT IS WEARING YOU NOW. WATCH', 7); }
  fake() { return this.worn?.now ? Puppet.pack(this.worn.now) : null; }
  husk(id, p) { const g = this.g, src = this.P.get(id), a = new Ape(g.tpl.lite), o = g.net.others.get(id); a.order(3); if (id[0] === 'b') { const i = src.n; a.color([(i * 5 + 2) % 10, (i * 3 + 4) % 10, (i * 7 + 1) % 10]); } else a.color(id === this.me ? g.profile.color : o?.ape.tintOn.value ? o.ape.tint.value.clone().convertLinearToSRGB().toArray().map(v => (v - .03) / .97 * 9) : null); this.root.add(a.root); a.root.scale.set(1.1, 1.1, .32); a.root.position.set(p.x, .09, p.z); a.root.rotation.set(-Math.PI / 2, p.x * 3, 0, 'YXZ'); a.turn('jaw', V(1, 0, 0), .9); a.env(g.probe(p)); this.husks.push(a); g.gore.light(g.probe(p)); g.gore.pool(p, 1.5); }
  /* a piece of it comes off: raw underneath, and the piece on the floor */
  rotten(id, n) {
    const g = this.g, a = this.body(id); if (!a) return; const L = this.rots.get(id) || []; this.rots.set(id, L); while (L.length < n && L.length < ROT.length) { const [bone, w, dir, k] = ROT[L.length], s = g.gore.wound(a, bone, w, ...ROUND[bone], dir, k); s.strands = [g.gore.string(s.piece, V(.02, 0, .02), 3 + L.length % 3, .5)]; L.push(s); }
    const p = this.eyes(id); if (!p) return; g.gore.light(g.probe(p)); g.gore.chunk(p.clone().add(V(.1, -.1, .1)), V(Math.random() - .5, .6, Math.random() - .5), n % 2 ? 0 : 2, a.tintOn.value ? a.tint.value : null); g.sound.splat(p); g.burst(p, GORE, 16, 1);
  }
  draw() {
    const s = this.s, v = new Map(s.votes || []), L = [...this.P].slice(0, 21); this.board.draw(JSON.stringify([s.phase, L, s.votes, s.need]), (c, w, h) => { c.fillStyle = '#d8c7a0'; c.fillRect(0, 0, w, h); c.fillStyle = '#7c0a0c'; c.font = '900 46px Impact,"Arial Black",sans-serif'; c.fillText(s.phase === 'play' ? `WHO IS IT?  ${s.need} VOTES = FIRE` : 'WHO IS IT?', w / 2, 28, w - 30); L.forEach(([id, a], i) => { const x = w / 2 + (-.38 + (i % 3) * .38) / 1.14 * w, y = h / 2 - (.33 - Math.floor(i / 3) * .115) / .94 * h, on = a.st === 'in', n = v.get(id) || 0; c.fillStyle = !on ? '#8d7f62' : n ? '#b3161a' : '#3a2a1c'; c.fillRect(x - 162, y - 47, 324, 94); c.fillStyle = on ? '#fff' : '#4a3f2c'; c.font = '900 36px "Courier New",monospace'; c.fillText(this.name(id), x, y - (n ? 14 : 0), 300); if (n) { c.font = '900 30px "Courier New",monospace'; c.fillText('X'.repeat(Math.min(n, 12)), x, y + 24, 300); } if (!on) { c.fillStyle = '#5c0504'; c.fillRect(x - 150, y - 3, 300, 7); } }); });
  }
  tick(dt) {
    const g = this.g, s = this.s; if (this.solo) { this.solo.tick(dt); if (this.s !== s) return; } this.clock = Math.max(0, this.solo ? this.clock - dt : (this.ends - performance.now()) / 1000); if (this.wake > 0) { this.wake -= dt; g.black(this.wake > 1.2 ? 1 : this.wake / 1.2); if (this.wake <= 0) g.black(0); }
    if (this.dark > 0) { this.dark -= dt; const on = this.dark > .35 ? 0 : 1; g.boost = on ? .6 : .015; g.lamp.intensity = on ? 3 : 0; if (this.dark <= 0) { g.boost = 1; g.lamp.intensity = 5; if (this.old && s.phase === 'play') g.say(this.name(this.old) + ' WAS EMPTY. IT IS SOMEBODY ELSE NOW', 6); else if (s.phase === 'play' && !this.worn) g.say('SOMEBODY DIED IN THE DARK. IT IS WEARING THEM', 6); } }
    const crowd = [...this.P].filter(([, a]) => a.st === 'in').map(([id]) => this.eyes(id)).filter(Boolean).map(flat); if (s.phase === 'play' || s.phase === 'end') {
      this.bots.forEach((b, id) => { if (this.P.get(id)?.st !== 'in') return; if (this.host) b.now = b.pup.step(dt, crowd.filter(p => p.distanceTo(b.pup.p) > .05)); else if (b.to) { const k = 1 - Math.exp(-12 * dt), N = b.now ||= b.to; if (N !== b.to) { N.h.lerp(b.to.h, k); N.q.slerp(b.to.q, k); for (const S of ['L', 'R']) { N[S].p.lerp(b.to[S].p, k); N[S].q.slerp(b.to[S].q, k); } } else b.now = { h: N.h.clone(), q: N.q.clone(), L: { p: N.L.p.clone(), q: N.L.q.clone() }, R: { p: N.R.p.clone(), q: N.R.q.clone() } }; } if (b.now) { Puppet.wear(b.ape, b.now); b.ape.env(g.probe(b.now.h)); if (b.vo) b.ape.turn('jaw', V(1, 0, 0), b.vo() * .5); } });
      if (this.host && !this.solo && this.bots.size && (this.sent += dt) > .15) { this.sent = 0; let b = []; for (const [id, q] of this.bots) if (q.now && this.P.get(id)?.st === 'in') { b.push(+id.slice(1), ...Puppet.pack(q.now)); if (b.length > 150) { g.net.say({ t: 'pups', g: 'thing', b }); b = []; } } if (b.length) g.net.say({ t: 'pups', g: 'thing', b }); }
      if (this.worn) { const n = this.worn.step(dt, crowd.filter(p => p.distanceTo(this.worn.p) > .05)); Puppet.wear(this.shell, n); this.shell.env(g.probe(n.h)); this.shell.turn('jaw', V(1, 0, 0), g.voice.saying ? g.voice.saying() * .5 : 0); if ((this.talk -= dt) < 0) { this.talk = 9 + Math.random() * 14; g.voice.replay(n.h, true); } }
      else if (this.solo && this.bad && this.P.get(this.bad)?.st === 'in') { const b = this.bots.get(this.bad); if ((this.talk = (this.talk ?? 8) - dt) < 0) { this.talk = 10 + Math.random() * 14; if (b?.now) { g.voice.replay(b.now.h, false); b.vo = g.voice.saying; } } }
    }
    if ((this.crackle = (this.crackle || 0) - dt) < 0) { this.crackle = .15 + Math.random() * .4; g.sound.thud(this.fire, .7, 1800, .04, 'bandpass'); }
    g.hud(s.phase === 'wait' ? `STARTS IN ${Math.ceil(this.clock)}   PLAYERS ${s.in}` : s.phase === 'play' ? this.worn ? 'IT IS WEARING YOU' : this.mine !== 'in' ? clock(this.clock) + '   WATCHING' : `${clock(this.clock)}   ${this.s.rot === undefined ? '' : 'FIND IT. VOTE BY THE FIREPLACE'}` : '');
  }
  pups(b) { for (let i = 0; i + 21 < b.length; i += 22) { const q = this.bots.get('b' + b[i]), at = (o, j) => V(b[i + 1 + o], b[i + 2 + o], b[i + 3 + o]), r = o => new T.Quaternion(b[i + 4 + o], b[i + 5 + o], b[i + 6 + o], b[i + 7 + o]).normalize(); if (q) q.to = { h: at(0), q: r(0), L: { p: at(7), q: r(7) }, R: { p: at(14), q: r(14) } }; } }
  stop() { const g = this.g; this.free.forEach(f => f()); this.clear(); this.root.removeFromParent(); g.black(0); if (!this.solo) g.net.say({ t: 'party', g: 'thing', on: false }); this.s = { phase: 'none', p: [] }; }
}
