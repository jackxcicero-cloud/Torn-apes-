/* What the secret skins can do. Everybody's game works it out from how that player moves their hands and head, so nothing extra is sent.
   bones: pull your head off and throw it, you come back together where it lands.  tank: beat your chest four times, the roar throws everyone near.
   gloop: bounces.  pygmy: petting gives it the zoomies.  bolt: a boop on the nose launches it.  hippo: arms up and yell, the scream knocks people over. */
/* the skull is not joined to the neck, so it can come off without pulling the bones between them like gum */
function loosen(o) {
  const g = o.geometry, J = g.attributes.skinIndex, W = g.attributes.skinWeight, up = o.skeleton.bones.map(b => b.name === 'head' || b.name === 'jaw'), n = J.count, top = new Uint8Array(n); if (!g.index) return;
  for (let i = 0; i < n; i++) { let h = 0, all = 0; for (let k = 0; k < 4; k++) { const w = W.getComponent(i, k); all += w; if (up[J.getComponent(i, k)]) h += w; } if (h > 0 && h < all) { const keep = h > all / 2, s = all / (keep ? h : all - h); for (let k = 0; k < 4; k++) W.setComponent(i, k, up[J.getComponent(i, k)] === keep ? W.getComponent(i, k) * s : 0); } top[i] = h > all / 2 ? 1 : 0; }
  const I = g.index.array, out = []; for (let i = 0; i < I.length; i += 3) if (top[I[i]] === top[I[i + 1]] && top[I[i]] === top[I[i + 2]]) out.push(I[i], I[i + 1], I[i + 2]); g.setIndex(out); W.needsUpdate = true;
}
class Tricks {
  constructor(g) { this.g = g; this.S = new WeakMap(); this.fx = []; this.set = {}; this.zoom = 0; this.last = new Map(); }
  async load(glb) { const t = (await glb('charms.glb')).scene; for (const [n, max] of [['heart', 24], ['ring', 6], ['puff', 40]]) { const src = t.getObjectByName(n), m = src.material.clone(); if (n === 'ring') { m.transparent = true; m.opacity = .5; m.depthWrite = false; } const I = this.set[n] = new T.InstancedMesh(src.geometry, m, max); I.count = 0; I.visible = false; I.frustumCulled = false; I.renderOrder = 4; I.max = max; this.g.scene.add(I); } }
  add(n, p, v, t, a, b) { if (this.fx.filter(f => f.n === n).length < (this.set[n]?.max || 0)) this.fx.push({ n, p: p.clone(), v, t, all: t, a, b, r: Math.random() * 6 }); }
  /* everyone here with a body, and where their head and hands are */
  *folk() {
    const g = this.g; if (g.me === g.bodies.ape && !g.ghost) yield { id: 'me', a: g.me, me: true, h: g.head, f: g.cam.getWorldDirection(V()).negate(), L: g.handPose[0], R: g.handPose[1], loud: g.voice.level || 0 };
    for (const [id, o] of g.net.others) if (o.now && o.ape.root.visible && o.p) { const n = o.now, P = i => ({ p: V(n[i], n[i + 1], n[i + 2]), q: new T.Quaternion(n[i + 3], n[i + 4], n[i + 5], n[i + 6]) }); yield { id, a: o.ape, h: o.p, f: V(0, 0, -1).applyQuaternion(P(0).q), L: P(7), R: P(14), loud: performance.now() - (o.spoke || 0) < 200 ? o.loud : 0 }; }
  }
  /* may a power move me right now? */
  free_() { const g = this.g; return !g.freeze && !g.ghost && g.k === 1 && g.me === g.bodies.ape && !g.mode?.calm?.(); }
  fling(v) { const g = this.g; if (!this.free_()) return; g.vel.copy(v); g.lift_ = .35; g.strokes = []; g.hist = []; }
  blast(from, far, pow, me, cone) {
    const g = this.g, d = g.head.clone().sub(from); if (g.loose_) for (const q of g.gore?.bits || []) if (q.p.distanceTo(from) < far) { q.asleep = false; q.v.add(q.p.clone().sub(from).normalize().multiplyScalar(pow)).y += 2; }
    if (me || d.length() > far || (cone && d.clone().normalize().dot(cone) < .55)) return; const k = 1 - .5 * d.length() / far; d.setY(0); if (d.lengthSq() < .01) d.set(1, 0, 0); this.fling(d.normalize().multiplyScalar(pow * k).add(V(0, pow * .8 * k, 0))); for (const h of g.hands) g.buzz(h, 1, 250);
  }
  tick(dt) {
    const g = this.g, all = [...this.folk()], fast = new Map(); this.zoom = Math.max(0, this.zoom - dt); for (const w of all) for (const S of ['L', 'R']) { const k = w.id + S, was = this.last.get(k), rel = w[S].p.clone().sub(w.h); fast.set(k, was ? rel.distanceTo(was) / Math.max(dt, .005) : 0); this.last.set(k, rel); }
    this.speed = fast; this.all = all; const twin = g.twins.ape; let mine = false;
    for (const w of all) {
      const a = w.a; let s = this.S.get(a); if (!s || s.kind !== a.kind) { if (s) this.home(a, s); this.S.set(a, s = { kind: a.kind, cd: 0 }); } s.cd -= dt; const f = this[a.kind]; if (typeof f === 'function' && ['bones', 'tank', 'gloop', 'pygmy', 'bolt', 'hippo'].includes(a.kind)) { f.call(this, w, s, dt); if (w.me) mine = true; }
      if (w.me && (s.moved || s.was)) { s.was = s.moved; twin.b.head.position.copy(a.b.head.position); twin.b.head.quaternion.copy(a.b.head.quaternion); if (s.jaw) twin.b.jaw.quaternion.copy(a.b.jaw.quaternion); }
    }
    if (!mine) this.zoom = 0; this.show(dt);
  }
  home(a, s) { if (s.moved) { a.b.head.position.copy(a.rest.head.p); if (a.own && !a.worn.body) a.b.head.scale.setScalar(.001); s.moved = false; } a.jelly?.value.set(0, 0, 0, 0); s.skull = s.held = null; }
  jaw(w, s, dt, k) { if (s.jaw > 0) { s.jaw -= dt; w.a.turn('jaw', V(1, 0, 0), s.jaw > 0 ? k : 0); } }
  put(a, s, p, q) { const b = a.b.head; a.root.updateMatrixWorld(true); if (q) a.setWorld(b, q); b.position.copy(b.parent.worldToLocal(p.clone().add(V(0, -.05, 0)))); if (a.own && !a.worn.body) b.scale.setScalar(1); b.updateMatrixWorld(true); s.moved = true; }
  /* skeleton: hold your skull by both sides for a moment and it comes off. Throw it */
  bones(w, s, dt) {
    const g = this.g, a = w.a, mid = between(w.L.p, w.R.p, .5), gap = w.L.p.distanceTo(w.R.p), turn = () => w.L.q.clone().slerp(w.R.q, .5);
    if (s.skull) {
      const o = s.skull; o.t += dt; o.v.y -= 9 * dt; const n = g.gore?.move(o, dt, .1); if (n) { const k = o.v.dot(n); if (k < -.8) g.sound.thud(o.p, Math.min(2, -k), 900, .07, 'bandpass'); o.v.addScaledVector(n, -k * 1.45).multiplyScalar(.7); if (n.y > .5) o.down = (o.down || 0) + dt; } o.w.multiplyScalar(Math.exp(-(o.down ? 5 : .4) * dt)); const l = o.w.length(); if (l > .01) o.q.premultiply(Q().setFromAxisAngle(o.w.clone().divideScalar(l), l * dt));
      this.put(a, s, o.p, o.q); if (o.t > 3 || (o.t > .35 && o.down && o.v.length() < .9)) { this.crumble(o.p); if (w.me && this.free_()) this.warp(o.p); else if (w.me) g.sound.rattle(g.head); this.home(a, s); s.cd = 1.2; } return;
    }
    if (s.held) {
      const v = s.at ? mid.clone().sub(s.at).divideScalar(Math.max(dt, .005)) : V(); s.v = (s.v || V()).lerp(v, Math.min(1, dt * 18)); s.at = mid; const rel = mid.clone().sub(w.h), rv = s.rel ? rel.distanceTo(s.rel) / Math.max(dt, .005) : 0; s.rel = rel; s.rv = (s.rv || 0) + (rv - (s.rv || 0)) * Math.min(1, dt * 20); if (s.rv > (s.top || 0)) { s.top = s.rv; s.best = s.v.clone(); } else s.top *= Math.exp(-2 * dt); const flick = s.top > 1.5 && s.rv < s.top * .6; const q = turn().multiply(s.held.clone().invert()).multiply(s.q0); this.put(a, s, mid, q);
      if (flick || gap > s.gap + .2) { s.held = null; if (s.top > 1) s.v.copy(s.best); if (mid.distanceTo(w.h) < .3 && s.v.length() < 1.2) { g.sound.lock(w.h); this.home(a, s); s.cd = .8; } else { s.skull = { p: mid.clone(), v: s.v.clone().multiplyScalar(2.2).clampLength(0, 12).add(V(0, 1.4, 0)), q, w: V(Math.random() - .5, Math.random() - .5, Math.random() - .5).multiplyScalar(14), t: 0 }; if (w.me) g.sound.tone(mid, 300, .4, .35, 'sine', 0, 900); } } return;
    }
    const side = w.f.clone().cross(UP).normalize(), l = w.L.p.clone().sub(w.h).dot(side), r = w.R.p.clone().sub(w.h).dot(side), on = w.L.p.distanceTo(w.h) < .27 && w.R.p.distanceTo(w.h) < .27 && l * r < 0 && gap > .12; s.hold = on && s.cd <= 0 ? (s.hold || 0) + dt : 0;
    if (s.hold > .3) { s.hold = 0; s.held = turn(); s.gap = gap; s.top = s.rv = 0; s.rel = null; s.q0 = Q().setFromRotationMatrix(new T.Matrix4().lookAt(w.f, V(), UP)); s.at = null; s.v = V(); g.sound.crack(w.h); if (w.me) { for (const h of g.hands) g.buzz(h, 1, 160); if (!s.told) { s.told = 1; g.say('THROW IT!', 2.5); } } }
  }
  crumble(p) { const G = this.g.gore; this.g.sound.rattle(p); if (!G) return; for (let i = 0; i < 6; i++) G.chunk(p.clone(), V(Math.random() - .5, .6 + Math.random(), Math.random() - .5).multiplyScalar(2.4), i, undefined, G.kit.bones ? 'bones' : ''); }
  warp(p) { const g = this.g, to = p.clone(); this.crumble(g.head.clone().add(V(0, -.3, 0))); to.y = Math.max(World.floor(to, .1) + .8, to.y); World.pushOut(to, .3); g.rig.position.add(to.sub(wpos(g.cam))); g.rig.updateMatrixWorld(true); g.lastHead = null; g.vel.set(0, 0, 0); g.hands.forEach(h => { h.last = null; }); g.fadeOut = .8; g.sound.tone(null, 700, .3, .3, 'sine', 0, 180); }
  /* silverback */
  tank(w, s, dt) {
    const g = this.g, f = w.f.clone().setY(0).normalize(), c = w.h.clone().add(V(0, -.33, 0)).addScaledVector(f, .06); s.t = (s.t || 0) - dt; if (s.t < 0) s.n = 0;
    for (const S of ['L', 'R']) { const d = w[S].p.distanceTo(c), near = d < .24, k = 'in' + S; if (near && !s[k] && this.speed.get(w.id + S) > .9 && s.cd <= 0) { s.n = (s.n || 0) + 1; s.t = 1.6; g.sound.thud(c, 4, 95, .22); g.sound.thud(c, 1.2, 900, .04, 'bandpass'); if (w.me) g.hands.forEach(h => g.buzz(h, .9, 70)); this.add('puff', w[S].p, V(0, .3, 0), .4, .4, .9); if (s.n >= 4) this.roar(w, s, c); } if (near || d > .30) s[k] = near; }
    this.jaw(w, s, dt, .5);
  }
  roar(w, s, c) { const g = this.g; s.n = 0; s.cd = 3; s.jaw = 1.3; g.sound.growl(w.h, 5, 1.5, 42); g.sound.thud(c, 6, 60, .5); for (let i = 0; i < 3; i++) this.add('ring', c.clone().setY(Math.max(.05, c.y - .4 + i * .15)), V(), .7 + i * .15, .3, 6); this.blast(c, 6, 6.5, w.me); }
  /* slime: the body swings and stretches behind the head */
  gloop(w, s, dt) {
    const a = w.a; if (!a.jelly) return; const h = w.h, v = s.at ? h.clone().sub(s.at).divideScalar(Math.max(dt, .005)).clampLength(0, 9) : V(); s.at = h.clone(); s.x ||= V(); s.xv ||= V(); const to = v.clone().multiplyScalar(-.085); s.xv.addScaledVector(to.sub(s.x), 150 * dt).multiplyScalar(Math.exp(-5.5 * dt)); s.x.addScaledVector(s.xv, dt).clampLength(0, .42);
    s.ph = (s.ph || 0) + dt * 17; const l = s.x.clone().applyQuaternion(a.root.quaternion.clone().invert()); a.jelly.value.set(l.x, l.z, l.y, Math.min(.022, s.xv.length() * .012) * Math.sin(s.ph)); if (w.me) this.g.twins.ape.jelly?.value.copy(a.jelly.value);
  }
  bounce(v) { const g = this.g; g.vel.y = Math.min(8.5, v * .93); g.lift_ = .16; g.sound.tone(g.head, 130, .7, .28, 'sine', 0, 420); g.sound.thud(g.head, 1.6, 420, .12); const s = this.S.get(g.me); s?.xv?.add(V(0, 2.4, 0)); g.gore?.splat(g.head.clone().setY(World.floor(g.head, .1) + .004), UP, .8, g.gore.kit.gloop ? 'gloop' : ''); }
  /* baby hippo: any hand stroking its head */
  pygmy(w, s, dt) {
    const g = this.g, top = w.h.clone().add(V(0, .10, 0)); let rub = 0; for (const o of this.all) for (const S of ['L', 'R']) { const v = this.speed.get(o.id + S); if (o[S].p.distanceTo(top) < .24 && v > .12 && v < 3) rub = Math.max(rub, v); } s.rub = rub ? (s.rub || 0) + rub * dt : Math.max(0, (s.rub || 0) - dt * .3); s.z = Math.max(0, (s.z || 0) - dt);
    if (s.rub > .28 && s.cd <= 0) { s.rub = 0; s.cd = .35; s.n = (s.n || 0) + 1; const f = 900 + Math.random() * 350; g.sound.tone(w.h, f, .5, .14, 'triangle', 0, f * 1.5); g.sound.tone(w.h, f * 1.2, .35, .12, 'triangle', .13, f * 1.8); this.add('heart', w.h.clone().add(V((Math.random() - .5) * .3, .26, (Math.random() - .5) * .3)), V(0, .45, 0), 1.5, 1, 1.5); s.jaw = .25; if (s.n >= 3) { s.n = 0; if (s.z < 1) { g.sound.tone(w.h, 500, .5, .6, 'triangle', 0, 1700); if (w.me) g.say('ZOOMIES!', 2); } s.z = 8; if (w.me) this.zoom = 8; } }
    if (s.z > 0 && (s.tr = (s.tr || 0) + dt) > .22) { s.tr = 0; this.add('heart', w.h.clone().add(V((Math.random() - .5) * .3, -.4, (Math.random() - .5) * .3)), V(0, .15, 0), 1.2, .8, .3); } this.jaw(w, s, dt, .35);
  }
  /* robot: press the nose */
  bolt(w, s, dt) {
    const g = this.g, nose = w.h.clone().addScaledVector(w.f, .10).add(V(0, -.03, 0)); if (s.cd <= 0) for (const o of this.all) for (const S of ['L', 'R']) if (o[S].p.distanceTo(nose) < .13 && this.speed.get(o.id + S) > .35) { s.cd = 1.6; s.sp = .001; g.sound.tone(nose, 330, .8, .12, 'square'); g.sound.tone(nose, 660, .8, .16, 'square', .13); g.sound.tone(nose, 180, .5, .7, 'sawtooth', .2, 900); s.go = .28; if (o.me) g.hands.forEach(h => g.buzz(h, .8, 90)); break; }
    if (s.go > 0 && (s.go -= dt) <= 0) { s.puff = .7; g.sound.thud(w.h, 5, 200, .5); if (w.me) this.fling(g.vel.clone().setY(9)); } if (s.puff > 0) { s.puff -= dt; for (let i = 0; i < 2; i++) this.add('puff', w.h.clone().add(V((Math.random() - .5) * .2, -.75, (Math.random() - .5) * .2)), V((Math.random() - .5) * .8, -1.6, (Math.random() - .5) * .8), .7, .6, 2.4); }
    if (s.sp) { s.sp += dt; const e = Math.exp(-2.2 * s.sp), b = w.a.b.head; if (e < .03) { s.sp = 0; b.position.copy(w.a.rest.head.p); s.moved = false; } else { const r = w.a.root, up = b.parent.worldToLocal(wpos(b.parent).add(V(0, .16 * e * Math.sin(s.sp * 21), 0))); b.position.copy(w.a.rest.head.p).add(up); w.a.turn('head', V(0, 0, 1), 0); s.moved = true; } }
  }
  /* hippo: both arms up and loud */
  hippo(w, s, dt) {
    const g = this.g, up = w.L.p.y > w.h.y + .1 && w.R.p.y > w.h.y + .1; s.y = up && w.loud > .3 ? (s.y || 0) + dt : Math.max(0, (s.y || 0) - dt); if (s.y > .45 && s.cd <= 0) { s.y = 0; s.cd = 2.5; const f = w.f.clone(); s.jaw = 1; g.sound.growl(w.h, 5, 1.1, 85); g.sound.tone(w.h, 240, 1, .9, 'sawtooth', 0, 90); for (let i = 0; i < 4; i++) this.add('ring', w.h.clone().addScaledVector(f, .3 + i * .1), f.clone().multiplyScalar(7), .65 + i * .1, .15, 1.6); this.blast(w.h, 8, 8, w.me, f); } this.jaw(w, s, dt, .75);
  }
  show(dt) {
    if (!this.fx.length && !this.on) return; this.on = this.fx.length > 0; const M = new T.Matrix4(), c = {}, eye = this.g.head; this.fx = this.fx.filter(f => { f.t -= dt; f.p.addScaledVector(f.v, dt); return f.t > 0; });
    for (const f of this.fx) { const I = this.set[f.n], u = 1 - f.t / f.all, i = c[f.n] = (c[f.n] ?? -1) + 1; let q = Q(), k; if (f.n === 'heart') { q.setFromAxisAngle(UP, Math.atan2(eye.x - f.p.x, eye.z - f.p.z) + Math.sin(f.r + u * 7) * .4); k = (f.a + (f.b - f.a) * u) * Math.min(1, u * 8, (1 - u) * 4); } else if (f.n === 'ring') { if (f.v.lengthSq()) q.setFromUnitVectors(UP, f.v.clone().normalize()); k = f.a + (f.b - f.a) * (1 - (1 - u) ** 2); } else { q.setFromAxisAngle(UP, f.r); k = (f.a + (f.b - f.a) * u) * Math.min(1, (1 - u) * 3); } I.setMatrixAt(i, M.compose(f.p, q, V(k, f.n === 'ring' ? k * (1 - u) + .01 : k, k))); }
    for (const n in this.set) { const I = this.set[n]; I.count = (c[n] ?? -1) + 1; I.visible = I.count > 0; I.instanceMatrix.needsUpdate = true; if (I.visible) { I.material.envMap = this.g.probe(eye); I.material.envMapIntensity = .8; } }
  }
}
