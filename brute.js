/* Monsters on two legs that a player can be: the Butcher, who saws, and the Pale One, who is far too tall and can go down on all fours.
   They walk with the joystick. The Pale One clicks the right stick to crawl, and then moves on his hands like everybody else. */
class Pale extends Man {
  constructor(g, kind = 'pale', tex = g.paleTex, tall = 2.70) { super(g, g.tpl[kind], kind); this.tall = tall; this.grip = .12; this.skin.map = tex.paint; this.skin.normalMap = tex.normal; this.skin.roughness = .62; this.skin.needsUpdate = true; if (!this.lean) this.lean = 1.33; for (const m of this.mats) if (m.name === 'pupil') { m.emissive.setHex(0xffffff); m.emissiveIntensity = 1.6; } }
  outfit() { this.happy = false; }
  speak() {}
  /* on all fours: his back is flat, his knees are higher than his back */
  crouch(dt, head, look, L, R, v, jaw = 0) {
    const F = V(Math.sin(this.face), 0, Math.cos(this.face)), Lf = V(F.z, 0, -F.x), lean = this.lean, gy = World.floor(head, 0), air = Math.max(0, head.y - gy - (this.airy || 1.15)); this.gait = (this.gait || 0) + dt * (2 + v * 3.2) * (v > .15 ? 1 : 0); this.root.position.copy(head); this.root.rotation.set(lean, this.face, Math.sin(this.gait) * .05, 'YXZ'); this.root.updateMatrixWorld(true);
    const d = look.clone(), py = T.MathUtils.clamp(Math.atan2(d.y, Math.hypot(d.x, d.z)), -1, .7) + lean, yw = T.MathUtils.clamp(Math.atan2(Math.sin(Math.atan2(d.x, d.z) - this.face), Math.cos(Math.atan2(d.x, d.z) - this.face)), -1.3, 1.3); this.look(py, yw, 0); this.turn('jaw', V(1, 0, 0), jaw);
    ['L', 'R'].forEach((S, i) => { const s = i ? -1 : 1, hip = wpos(this.b['thigh' + S]), k = this.gait + i * Math.PI, foot = hip.clone().addScaledVector(Lf, s * .34).addScaledVector(F, .12 + .20 * Math.sin(k)); foot.y = air ? hip.y - .7 : gy + .13 + Math.max(0, Math.cos(k)) * .12 * Math.min(1, v); this.leg(S, foot, UP.clone().addScaledVector(Lf, s * .9)); const h = i ? R : L; this.reach(S, h.p, h.q, V(0, .5, 0).addScaledVector(Lf, s)); const c = this.fing?.[i] || [.15, .15, .1]; this.curl(S, ...c); });
    this.p.set(head.x, gy, head.z); this.feet.forEach((f, i) => f.copy(this.spot(i, 0)));
  }
}
const BRUTES = { butcher: { big: 1.4, eye: 2.05, speed: 5.4, reach: .85, hold: 'L' }, pale: { big: 1.55, eye: 2.70, speed: 4.6, reach: 1.15, low: 1.12, lowEye: .84 }, tenant: { big: 1.12, eye: 1.72, speed: 3.7, reach: .62, low: 1, lowEye: .66 },
  taxi: { big: 1.3, eye: 1.62, speed: 4, reach: .95, low: 1.3, lowEye: 1.12, hands: true }, butler: { big: 1.4, eye: 2.24, speed: 4.3, reach: 1.05 }, stray: { big: 1.2, eye: 1.3, speed: 4, reach: .95, low: 1.15, lowEye: .98, run: 1.55, hands: true }, drown: { big: 1.4, eye: 2.14, speed: 4.1, reach: 1.05 } };          // hands: he always walks on his hands, like a gorilla
const SAWS = { earL: .5, earR: .5, armL: 1.4, armR: 1.4, head: 1.9, half: 2.6 };          // metres of blade it takes

/* joystick walking for somebody too heavy to swing on their arms. o: { base } the floor they stand on */
function stickWalk(g, o, dt, speed) {
  const r = g.rig, K = g.keys, L = g.raw.left, R = g.raw.right, S = g.settings, x = g.vr ? L?.axes[2] || 0 : (K.KeyD ? 1 : 0) - (K.KeyA ? 1 : 0), z = g.vr ? -(L?.axes[3] || 0) : (K.KeyW ? 1 : 0) - (K.KeyS ? 1 : 0), f = g.ahead_().setY(0).normalize(), rt = f.clone().cross(UP), go = V().addScaledVector(rt, Math.abs(x) > .12 ? x : 0).addScaledVector(f, Math.abs(z) > .12 ? z : 0).clampLength(0, 1);
  const spin = a => { const h = wpos(g.cam); r.position.sub(h).applyAxisAngle(UP, a).add(h); r.rotation.y += a; r.updateMatrixWorld(true); }, tx = g.vr ? R?.axes[2] || 0 : 0; if (S.smooth) { if (Math.abs(tx) > .2) spin(-tx * dt * S.turn * .55); } else { if (Math.abs(tx) > .7 && !o.snap) { o.snap = true; spin(-Math.sign(tx) * S.turn * Math.PI / 20); } if (Math.abs(tx) < .4) o.snap = false; }
  const h = wpos(g.cam), fl = o.base ?? 0, to = V(h.x, 0, h.z), n = Math.max(1, Math.ceil(speed * dt / .12)); for (let i = 0; i < n; i++) { to.addScaledVector(go, dt * speed / n); for (const y of [.5, 1.3]) { const p = to.clone().setY(fl + y); World.pushOut(p, .3, true); to.x = p.x; to.z = p.z; } } r.position.x += to.x - h.x; r.position.z += to.z - h.z; const fy = World.floor(V(to.x, fl, to.z)), nb = fl + T.MathUtils.clamp(fy - fl, -6 * dt, 3.4 * dt); r.position.y += nb - fl; o.base = nb; r.updateMatrixWorld(true); o.pace = go.length() * speed; o.go = go;
}

const C_ = b => b.C.run || 1.3;
/* the body, worn by you (own) or by a friend */
class Brute {
  constructor(m, kind, own) { this.m = m; const g = this.g = m.g; this.kind = kind; this.own = own; this.C = BRUTES[kind]; this.f = kind === 'taxi' ? new Collector(g) : kind === 'butler' ? new Pale(g, 'butler', g.guestTex.butler, 2.20) : kind === 'stray' ? new Stray(g) : kind === 'drown' ? new Drown(g) : kind === 'tenant' ? new Tenant(g) : kind === 'pale' ? new Pale(g) : new Man(g); this.f.outfit(false); g.scene.add(this.f.root); this.low = !!this.C.hands; this.cut = new Map(); this.done = 0; if (own) this.f.b.head.scale.setScalar(.001); else this.f.root.visible = false; }
  drop() { this.f.vo?.stop?.(); this.f.root.removeFromParent(); this.f.mats.forEach(m => m.dispose()); }
  /* you become him, wherever you are standing now */
  wear(p) { const g = this.g, C = this.C; this.low = !!C.hands; this.base = World.floor(V(p.x, p.y, p.z)); this.sink = 0; this.size(C.hands ? C.low : C.big, V(p.x, this.base + (C.hands ? C.lowEye : C.eye), p.z)); g.me.root.visible = g.twin.root.visible = false; g.ghost = true; g.freeze = !C.hands; this.f.put(p.x, p.z, g.rig.rotation.y + Math.PI, this.base); }
  size(k, head) { const g = this.g; g.k = k; g.rig.scale.setScalar(k); g.rig.updateMatrixWorld(true); const h = wpos(g.cam); g.rig.position.add(head).sub(h); g.rig.updateMatrixWorld(true); g.head.copy(wpos(g.cam)); g.loose(); g.vel.set(0, 0, 0); }
  room(p, h) { const s = World.sweep(p, p.clone().add(V(0, h, 0)), .12); return s.p.y; }
  /* down on all fours, or up again if there is space */
  toggle(force) {
    const g = this.g, C = this.C; if (!C.low || C.hands || !force && (this.m.grip || this.stay)) return; const h = g.head.clone();
    if (!this.low) { this.low = true; g.freeze = false; this.size(C.low, V(h.x, this.base + C.lowEye, h.z)); g.sound.crack(h); g.say(g.vr ? 'CRAWLING. PUSH OFF WITH YOUR HANDS' : 'CRAWLING. C TO STAND UP', 2.5); }
    else { const b = World.floor(h, .1), up = this.room(h, 3) - b; if (up < 1.9) return g.say('NO SPACE TO STAND UP', 1.6); this.low = false; this.base = b; this.sink = Math.max(0, C.eye - up + .16); this.size(C.big, V(h.x, b + C.eye - this.sink, h.z)); g.freeze = true; g.sound.crack(h); }
    g.sound.growl(h, 2, .8, 52); g.share('crawl', this.low ? 1 : 0);
  }
  walk(dt) { const m = this.m; stickWalk(this.g, this, dt, m.waking || m.s.phase !== 'play' ? 0 : this.C.speed * (m.grip ? .6 : 1) * (this.f.pace?.() ?? 1) * (m.dash?.(dt) || 1) * (m.pool ? 2.1 : 1) * (m.blind_ > 0 ? .25 : 1)); this.duck(dt); m.ram?.(dt, this); }
  /* low ceilings: he bends his knees */
  duck(dt) { const g = this.g, h = g.head, p = V(h.x, this.base + 1, h.z), top = this.room(p, 2.4), want = Math.max(this.m.pool ? this.C.eye - .62 : 0, this.C.eye - (top - this.base) + .14), d = T.MathUtils.clamp(want - this.sink, -2.5 * dt, 6 * dt); this.sink += d; g.rig.position.y -= d; g.rig.updateMatrixWorld(true); }
  tick(dt) {
    const g = this.g, f = this.f, m = this.m;
    if (this.own) {
      const stick = g.vr ? g.raw.right?.buttons[3]?.pressed : g.keys.KeyC; if (stick && !this.was && m.s.phase === 'play' && !m.waking) this.toggle(); this.was = stick; if (this.low && (this.tell = (this.tell || 0) - dt) < 0) { this.tell = 2; g.share('crawl', 1); }
      const a = g.ahead_(), y = Math.atan2(a.x, a.z), [L, R] = g.handPose; f.root.visible = !this.off; f.fing = this.kind === 'butcher' ? null : g.fing;
      if (this.low) { let q = y - f.face; q = Math.atan2(Math.sin(q), Math.cos(q)); f.face += q * Math.min(1, dt * 6); f.crouch(dt, g.head.clone().addScaledVector(flat(a).normalize(), -.10), a, L, R, Math.hypot(g.vel.x, g.vel.z) + (g.phase ? 1.5 : 0)); g.speed = C_(this) * (m.blind_ > 0 ? .4 : 1); }
      else { const h = V(g.head.x, this.base, g.head.z).addScaledVector(V(Math.sin(y), 0, Math.cos(y)), -.12); if (f.p.distanceTo(h) > .004) f.speed = Math.max(.1, Math.min(3.2, this.pace || 0)); f.p.copy(h); f.face = y; f.pose(dt, {}); f.root.position.y = f.p.y + Math.min(f.tall || 2.15, g.head.y - f.p.y); f.root.updateMatrixWorld(true); f.reach('L', L.p, L.q, V(.5, -.8, 0).applyAxisAngle(UP, y)); f.reach('R', R.p, R.q, V(-.5, -.8, 0).applyAxisAngle(UP, y)); if (g.fing) { f.curl('L', ...g.fing[0]); if (this.kind !== 'butcher') f.curl('R', ...g.fing[1]); } }
    } else {
      const o = g.net.others.get(m.monster), P = o?.p, on = !!P && !!o.now && o.area === g.place_(); f.root.visible = on && !this.off; if (!on) return; const fg = o.fing; f.fing = fg ? [fg.slice(0, 3), fg.slice(3)] : null; const q = new T.Quaternion(...o.now.slice(3, 7)), look = V(0, 0, -1).applyQuaternion(q), L = { p: V(o.now[7], o.now[8], o.now[9]), q: new T.Quaternion(...o.now.slice(10, 14)) }, R = { p: V(o.now[14], o.now[15], o.now[16]), q: new T.Quaternion(...o.now.slice(17, 21)) };
      if (this.low) { let w = Math.atan2(look.x, look.z) - f.face; w = Math.atan2(Math.sin(w), Math.cos(w)); f.face += w * Math.min(1, dt * 6); const v = this.lp ? P.distanceTo(this.lp) / Math.max(dt, .004) : 0; this.v = (this.v || 0) + (v - (this.v || 0)) * .15; this.lp = P.clone(); f.crouch(dt, P, look, L, R, this.v, .06 + (o.gape || 0) * .5); }
      else { const p = V(P.x, World.floor(P, 0), P.z), d = f.p.distanceTo(p); if (d > 3) f.put(p.x, p.z, f.face, p.y); else if (d > .05) f.walk(p, Math.min(7, d * 7), dt, false); f.p.y += (p.y - f.p.y) * Math.min(1, dt * 10); f.pose(dt, { look: P.clone().add(look), left: L.p, right: R.p, sink: Math.max(0, (f.tall || 2.12) - (P.y - p.y)), jaw: .05 + (o.gape || 0) * .5 }); f.reach('L', L.p, L.q, V(.5, -.8, 0).applyAxisAngle(UP, f.face)); f.reach('R', R.p, R.q, V(-.5, -.8, 0).applyAxisAngle(UP, f.face)); if (f.fing) { f.curl('L', ...f.fing[0]); if (this.kind !== 'butcher') f.curl('R', ...f.fing[1]); } }
    }
    f.env(g.probe(f.root.position), 1.3); if (this.own && this.kind === 'butcher') this.saw(dt);
  }
  /* ---------- the cleaver ---------- */
  edge() { const f = this.f, w = (x, y, z) => f.b.handR.localToWorld(V(x, y, z).applyMatrix4(f.rest.handR.inv)); f.b.handR.updateWorldMatrix(true, false); return [w(-1.27, -.425, .10), w(-1.27, -.425, .44), w(-1.10, -.425, .27)]; }
  marks(id) { const m = this.m, a = m.apeOf(id); if (!a) return []; const w = (b, x, y, z) => a.b[b].localToWorld(V(x, y, z).applyMatrix4(a.rest[b].inv)); return [['earL', w('head', ...earOf(a, 1).toArray())], ['earR', w('head', ...earOf(a, -1).toArray())], ['head', w('head', 0, -.13, .02)], ['armL', between(wpos(a.b.upperL), wpos(a.b.foreL), .4)], ['armR', between(wpos(a.b.upperR), wpos(a.b.foreR), .4)], ['half', w('spine', 0, -.60, .04)]].filter(([n]) => !a.lost?.has(n)); }
  begin(part) { if (this.auto) return; this.auto = { part: part.startsWith('eye') ? 'head' : part, t: .8 }; }          // computer players: one click is a few strokes
  hand() { const A = this.auto, m = this.m; if (!A || !m.grip) return null; const p = this.marks(m.grip.id).find(q => q[0] === A.part)?.[1]; if (!p) return null; const g = this.g, f = g.ahead_(), l = UP.clone().cross(flat(f).normalize()).normalize(), s = Math.sin(performance.now() / 45) * .10; return { p: p.clone().addScaledVector(f, -.26).addScaledVector(l, -.27 + s), q: handQuat('R', f, UP) }; }
  saw(dt) {
    const g = this.g, m = this.m, G = m.grip; this.touch = ''; if (!G || m.waking || m.s.phase !== 'play' || G.t < .35) { this.auto = null; this.last = null; return; } const [a, b, c] = this.edge(), mid = between(a, b, .5), d = b.clone().sub(a), L2 = d.lengthSq(); let best = null, bd = .2;
    for (const [n, p] of this.marks(G.id)) { const t = T.MathUtils.clamp(p.clone().sub(a).dot(d) / L2, 0, 1), e = a.clone().addScaledVector(d, t).distanceTo(p) - (n === 'half' ? .09 : n === 'head' ? .04 : 0); if (e < bd) { bd = e; best = [n, p]; } }
    let s = 0, dir = 0; if (this.last) { const v = mid.clone().sub(this.last), n = mid.clone().sub(c).normalize(); v.addScaledVector(n, -v.dot(n)); s = Math.min(.2, v.length()); dir = Math.sign(v.dot(d)); if (s / Math.max(dt, .004) < .3) s = 0; } this.last = mid.clone();
    if (this.auto) { best = this.marks(G.id).find(q => q[0] === this.auto.part); s = 1.5 * dt; dir = Math.sign(Math.cos(performance.now() / 45)); if ((this.auto.t -= dt) < 0) this.auto = null; } if (!best) return; const [n, p] = best; this.touch = n; if (!s) return;
    const k = G.id + n, was = this.cut.get(k) || 0, now = was + s, need = SAWS[n]; this.cut.set(k, now); this.done = Math.min(1, now / need); const turn = dir && dir !== this.dir; if (dir) this.dir = dir; g.buzz(g.hands[1], .55 + this.done * .4, 30);
    if (turn || Math.floor(now / .22) > Math.floor(was / .22)) { const r = q => Math.round(q * 100) / 100; if (!((this.sent = (this.sent || 0)) > performance.now())) { this.sent = performance.now() + 120; m.mine('saw', G.id, n, [r(p.x), r(p.y), r(p.z), r(this.done), dir || 1, 0]); } }
    if (now >= need) { this.cut.delete(k); this.auto = null; m.mine('rip', G.id, n); m.fatal(G.id, n); }
  }
}
/* Where the blade has been: the hole gets deeper and wider with every stroke. Runs on every screen */
function sawn(m, id, part, v) {
  const g = m.g, a = m.apeOf(id); if (!a || !v) return; const p = V(v[0], v[1], v[2]), k = v[3], side = part.endsWith('L') ? 1 : -1, W = m.sawn_ ||= new Map(), key = id + part; let w = W.get(key);
  if (!w || w.ape !== a || !w.o.parent) { const at = { earL: ['head', earOf(a, 1, 0), V(1, 0, 0)], earR: ['head', earOf(a, -1, 0), V(-1, 0, 0)], head: ['head', V(0, -.13, .085), V(0, 0, 1)], half: ['spine', V(0, -.60, .115), V(0, 0, 1)] }[part] || ['upper' + part[3], V().setFromMatrixPosition(a.rest['upper' + part[3]].inv.clone().invert()).add(V(side * .10, .03, .045)), V(0, .5, 1).normalize()]; w = { ape: a, o: g.gore.stick(a, at[0], 'wound1', at[1], Q().setFromUnitVectors(UP, at[2]), .3) }; W.set(key, w); (a.sores ||= []).push(w.o); (a.lost ||= new Set()).add('sawn'); }
  w.o.piece.scale.set(.45 + k * (part === 'half' ? 1.7 : 1.0), .5 + k * .5, .4 + k * .55); const out = p.clone().sub(a.root.position).setY(.25).normalize().add(V(v[4] * .5, .1, 0)); g.burst(p, GORE, 14 + Math.round(k * 26), 1.5 + k, out); if (k > .35 && Math.random() < .5) g.gore.chunk(p, out.clone().multiplyScalar(1.6)); g.sound.thud(p, 2.4, (v[4] > 0 ? 1500 : 1050) + Math.random() * 200, .13, 'bandpass'); g.sound.thud(p, 1.6, 260, .1); if (k > .5) g.sound.crack(p); if (Math.random() < .35) g.sound.splat(p);
  const now = performance.now(); if (now > (m.yell || 0)) { m.yell = now + 700; g.sound.tone(p, 850 + Math.random() * 350, .6, .55, 'triangle', 0, 1500); if (id === m.me) { g.flash(0x900000, .35); g.say('HE IS SAWING ' + (part === 'head' ? 'YOUR HEAD' : part === 'half' ? 'YOU IN HALF' : part[0] === 'e' ? 'YOUR EAR' : 'YOUR ARM') + ' OFF!', .8); } } if (id === m.me) g.buzzAll(.8, 90);
}

/* The little television you get when you are dead: it shows what the monster sees. */
class SpyTV {
  constructor(g, name = '● WHAT IT SEES') { this.g = g; this.rt = new T.WebGLRenderTarget(288, 200); this.eye = new T.PerspectiveCamera(78, 288 / 200, .12, 40); const o = this.o = g.parts.spytv.clone(true); o.visible = true; o.traverse(m => { if (m.isMesh) { m.material = m.material.clone(); m.material.envMap = g.probe(g.head); m.material.envMapIntensity = 1.6; m.renderOrder = 60; } }); this.pic = new T.Mesh(new T.PlaneGeometry(.335, .232), new T.MeshBasicMaterial({ map: this.rt.texture, toneMapped: false, fog: false })); this.pic.position.set(-.038, .163, .1555); this.pic.renderOrder = 61; const l = this.tag = panel(.40, .062, 512); l.draw('x', (c, w, h) => { c.fillStyle = '#0a0a0a'; c.fillRect(0, 0, w, h); c.font = '900 46px "Courier New",monospace'; c.fillStyle = '#ff5a40'; c.fillText(name, w / 2, h / 2 + 2, w - 20); }); l.mesh.position.set(0, .375, .13); this.g_ = new T.Group(); this.g_.add(o, this.pic, l.mesh); g.scene.add(this.g_); this.n = 0; this.g_.position.copy(this.want()); }
  want() { const g = this.g, f = flat(g.ahead_()).normalize(), r = f.clone().cross(UP); return g.head.clone().addScaledVector(f, .92).addScaledVector(r, .34).add(V(0, -.46, 0)); }
  /* p, q: the monster's eyes. hide: what must not be in the picture */
  tick(dt, p, q, hide = []) {
    const g = this.g, w = this.want(), d = w.distanceTo(this.g_.position); if (d > 4) this.g_.position.copy(w); else if (d > .3 || this.go) { this.go = d > .05; this.g_.position.lerp(w, 1 - Math.exp(-3.5 * dt)); } const h = g.head; this.g_.rotation.set(0, Math.atan2(h.x - this.g_.position.x, h.z - this.g_.position.z), 0);
    if (!p || ++this.n % 5) return; const r = g.el.renderer, xr = r.xr.enabled, old = r.getRenderTarget(), off = [this.g_, g.hudP.mesh, g.msgP.mesh, g.shade, g.me.root, ...hide].filter(Boolean).map(o => [o, o.visible]); off.forEach(o => { o[0].visible = false; }); this.eye.position.copy(p); this.eye.quaternion.copy(q); this.eye.updateMatrixWorld(true); r.xr.enabled = false; r.setRenderTarget(this.rt); r.clear(); r.render(g.scene, this.eye); r.setRenderTarget(old); r.xr.enabled = xr; off.forEach(([o, v]) => { o.visible = v; });
  }
  stop() { this.g_.removeFromParent(); this.rt.dispose(); this.tag.mesh.material.map.dispose(); this.o.traverse(m => m.isMesh && m.material.dispose()); }
}
