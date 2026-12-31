/* Floppy bodies. Whoever is picked up, thrown or knocked flying hangs, swings and flops, in Incursion and in Be the Monster.
   And what the giant does to the ground: craters, rocks to pick up and throw, and people dragged along the floor. */
class Rag {
  constructor(a, at, f) { const k = this.k = a.scale; this.a = a; this.f = flat(f || V(0, 0, 1)).normalize(); const p = (x, y, z) => { const q = at.clone().add(V(x, y, z).multiplyScalar(k)); return { p: q, o: q.clone() }; }; this.H = p(0, 0, 0); this.B = p(0, -.62, 0); this.N = p(this.f.x * .2, 0, this.f.z * .2); this.A = [p(.3, -.45, 0), p(-.3, -.45, 0)]; this.sh = [V(.17, -.24, -.04), V(-.17, -.24, -.04)]; this.arm = (a.L1 + a.L2) * .97; this.acc = 0; this.q = Q(); this.turn(); }
  turn() { const up = this.H.p.clone().sub(this.B.p).normalize(); this.f.addScaledVector(up, -this.f.dot(up)); if (this.f.lengthSq() < .02) this.f.set(up.y, 0, up.x + .3).addScaledVector(up, -this.f.dot(up)); this.f.normalize(); const x = V().crossVectors(up, this.f); this.q.setFromRotationMatrix(new T.Matrix4().makeBasis(x, up, this.f)); }
  /* at: where the head is held. o.boxes: what is solid, o.stand 0 to 1: getting up again, o.pull: a hand somebody else holds, o.wall: which way the face is pushed */
  step(dt, at, o = {}) {
    const k = this.k = this.a.scale, keep = World.boxes; if (this.H.p.distanceTo(at) > 9 * k + 6) { const d = at.clone().sub(this.H.p); for (const q of [this.H, this.B, this.N, ...this.A]) { q.p.add(d); q.o.add(d); } } World.boxes = o.boxes || []; this.acc = Math.min(.07, this.acc + dt); const h = 1 / 60, from = this.H.p.clone(), n = Math.floor(this.acc / h); let i = 0;
    while (this.acc >= h) {
      this.acc -= h; i++; const G = o.hold; if (!G) { this.H.p.lerpVectors(from, at, i / n); World.pushOut(this.H.p, .13 * k); } const move = (q, r, drag) => { const v = q.p.clone().sub(q.o).multiplyScalar(drag); if (v.length() > .9 * k) v.setLength(.9 * k); q.o.copy(q.p); q.p.add(v); q.p.y -= 13 * Math.sqrt(k) * h * h; const was = q.p.clone(); if (World.pushOut(q.p, r)) q.o.lerp(q.p, .22); void was; };
      if (G) { (this.gp ||= G.p.clone()).lerp(G.p, 1 / Math.max(1, n - i + 1)); move(this.H, .12 * k, .985); } else this.gp = null; move(this.B, .20 * k, .992); move(this.N, .02, .93); this.A.forEach(q => move(q, .06 * k, .985));
      if (o.stand) { const s = o.stand * .25; this.B.p.lerp(this.H.p.clone().add(V(0, -.62 * k, 0)), s); this.B.o.lerp(this.B.p, s); }
      if (G) this.grab(G, k); else { const d = this.B.p.clone().sub(this.H.p), l = d.length() || 1e-3; this.B.p.copy(this.H.p).addScaledVector(d, .62 * k / l); } if (o.wall) this.f.lerp(o.wall, .16); this.turn();
      const nose = G?.f && G.part < 2 ? G.f.clone().multiplyScalar(.2 * k).add(this.H.p) : V(0, -.03, .2).applyQuaternion(this.q).multiplyScalar(k).add(this.H.p); this.N.p.lerp(nose, G?.part < 2 ? .6 : .10 + .5 * (o.stand || 0)); const e = this.N.p.clone().sub(this.H.p); this.N.p.copy(this.H.p).add(e.setLength(.2 * k));
      this.A.forEach((q, j) => { const s = this.sh[j].clone().applyQuaternion(this.q).multiplyScalar(k).add(this.H.p), c = q.p.clone().sub(s), m = c.length(); if (m > this.arm) { q.p.copy(s).addScaledVector(c, this.arm / m); } else if (m < this.arm * .45) q.p.copy(s).addScaledVector(c, this.arm * .45 / (m || 1e-3)); const b = q.p.clone().sub(this.H.p).applyQuaternion(this.q.clone().invert()).divideScalar(k); if (Math.abs(b.x) < .2 && b.y < 0 && b.y > -.7 && Math.abs(b.z) < .2) { b.x = (j ? -1 : 1) * .2; q.p.copy(b.multiplyScalar(k).applyQuaternion(this.q).add(this.H.p)); } if (o.pull && o.pull.i === j) { q.p.copy(o.pull.p); q.o.copy(q.p); } if (G && G.part === 3 + j) { q.p.copy(this.gp); q.o.copy(q.p); } });
    }
    World.boxes = keep; if (!i) this.H.p.lerp(at, .5);
  }
  /* held at one spot: the rest of the body hangs from there. k: that spot measured from the head, p: where the hand is */
  grab(G, k) {
    for (let i = 0; i < 4; i++) {
      const d = this.B.p.clone().sub(this.H.p), l = d.length() || 1e-3, e = (l - .62 * k) / l; this.H.p.addScaledVector(d, e * .45); this.B.p.addScaledVector(d, -e * .55); if (G.f && G.part < 3) this.f.lerp(G.f, G.part < 2 ? .35 : .15); this.turn();
      let at, t, err; if (G.part === 3 || G.part === 4) { at = this.sh[G.part - 3].clone().applyQuaternion(this.q).multiplyScalar(k).add(this.H.p); t = .38; err = this.gp.clone().sub(at); const m = err.length(), a = this.arm * .97; err.multiplyScalar(m > a ? (m - a) / m : 0); } else { at = G.k.clone().applyQuaternion(this.q).multiplyScalar(k).add(this.H.p); t = T.MathUtils.clamp(-G.k.y / .62, -.1, 1.35); err = this.gp.clone().sub(at); }
      const w = 1 / ((1 - t) ** 2 + t * t); this.H.p.addScaledVector(err, (1 - t) * w); this.B.p.addScaledVector(err, t * w);
    }
    World.pushOut(this.H.p, .12 * k); World.pushOut(this.B.p, .15 * k);
  }
  pose(jaw = .45) {
    const a = this.a, k = this.k, R = a.root; R.position.copy(this.H.p); R.quaternion.copy(this.q); R.translateZ(-.09 * k); R.updateMatrixWorld(true); const e = this.N.p.clone().sub(this.H.p).applyQuaternion(this.q.clone().invert()), c = v => T.MathUtils.clamp(v, -.95, .95); a.look(c(Math.atan2(e.y, Math.hypot(e.x, e.z)) - .05), c(Math.atan2(e.x, e.z)), c(e.x * 2 / k)); a.turn('jaw', a.jawed ? V(1, .5, .35).normalize() : V(1, 0, 0), jaw + (a.jawed || 0) * .35);
    ['L', 'R'].forEach((S, j) => { const s = j ? -1 : 1, up = a.b['upper' + S], sh = wpos(up); this.sh[j] = R.worldToLocal(sh.clone()).multiplyScalar(a.scale / k).add(V(0, 0, -.09)); if (a.lost?.has('arm' + S)) return; const p = this.A[j].p, d = p.clone().sub(sh).normalize(), out = V(s, .2, -.1).applyQuaternion(this.q); if (Math.abs(out.dot(d)) > .95) out.copy(this.f); a.reach(S, p.clone().addScaledVector(d, -.05 * k), handQuat(S, d, out), out.clone().addScaledVector(this.f, -.6)); a.curl(S, .25, .3, .2); }); a.yaw = undefined; R.updateMatrixWorld(true);
  }
}

/* ---------- Incursion: who is floppy right now ---------- */
Object.assign(HeroWar.prototype, {
  carried() { return this.is(this.me, 'lift'); },
  limpT(id) { return (this.limp_?.get(id) || 0) - performance.now(); },
  isLimp(id) { return this.is(id, 'lift') || this.limpT(id) > 0; },
  floor_(p, z = 1) { return this.top(p.x, p.z, p.y + .4 * z); },
  ragged(id, a, p, dt) {
    const R = this.rags ||= new Map(); let r = R.get(id); if (!this.isLimp(id) || this.P.get(id)?.st !== 'in') { if (r) R.delete(id); return false; } const z = this.size(id), held = this.is(id, 'lift'), left = this.limpT(id), low = p.y - this.floor_(p, z) < 1.0 * z; if (!r || r.a !== a) { const d = V(0, 0, 1).applyQuaternion(a.root.quaternion); r = new Rag(a, p, d); R.set(id, r); }
    if (!held && !low && left < 1100 && (r.air = (r.air || 0) + dt) < 6) this.limp_.set(id, performance.now() + 1100); const lie = held ? 0 : low ? Math.min(1, left / 350) : 0; r.lie = (r.lie || 0) + (lie - (r.lie || 0)) * Math.min(1, dt * 9); const at = p.clone().add(V(0, -.54 * z * r.lie, 0)), near = R.size < 4 || p.distanceTo(this.g.head) < 6 * this.g.k + 4;
    const drag = held && this.touch_(p, z), up = !held && low && left < 350 ? 1 - Math.max(0, left) / 350 : 0; r.step(dt, at, { boxes: near ? this.g.area.boxes : null, stand: up, wall: drag ? drag.clone().negate() : null }); r.pose(); return true;
  },
  /* is somebody pressed against something? Gives back which way the surface faces */
  touch_(p, z) { const keep = World.boxes, q = p.clone(); World.boxes = this.g.area.boxes; const on = World.pushOut(q, .30 * z); World.boxes = keep; if (!on) return null; const n = q.sub(p); return n.lengthSq() > 1e-6 ? n.normalize() : UP.clone(); },

  /* ---------- craters and rocks ---------- */
  slab_() { const k = this.k; if (!k.pools.slab) { const G = k.geo.chunk0; k.pools.slab = new Pool(k.fx, G, k.mat[G.userData.m], 260); k.pools.slab.begin(); G.boundingSphere || G.computeBoundingSphere(); k.slabR = G.boundingSphere.radius || 1; } return k.pools.slab; },
  crater(p, r, seed) {
    this.slab_(); const C = this.pits ||= [], K = this.rocks ||= new Map(), sp = this.k.sp, H = i => hash_(seed * 17.3 + i); if (C.length > 11) C.shift(); const sl = []; for (let i = 0, n = 13; i < n; i++) { const e = (i + H(i) * .7) / n * 6.283, d = V(Math.cos(e), 0, Math.sin(e)), s = r * (.26 + .20 * H(i + 20)), at = p.clone().addScaledVector(d, r * (.86 + .22 * H(i + 40))); at.y = this.floor_(at.clone().setY(p.y + r * .5)); const x = V(d.z, 0, -d.x), q = Q().setFromAxisAngle(x, .55 + .5 * H(i + 60)).multiply(Q().setFromAxisAngle(UP, H(i + 80) * 6)); sl.push({ p: at, q, s }); } C.push({ p: p.clone(), r, sl, t: 0, turn: H(99) * 6 });
    for (let i = 0; i < 6; i++) { const e = H(i + 100) * 6.283, far = r * (1.2 + 1.5 * H(i + 110)), end = p.clone().add(V(Math.cos(e) * far, 0, Math.sin(e) * far)), s = r * (.16 + .16 * H(i + 120)), id = Math.round(seed) * 10 + i; end.y = this.floor_(end.clone().setY(p.y + r)) + s * .45; const T1 = 1.0 + .7 * H(i + 130) + Math.sqrt(r) * .12, v = end.clone().sub(p).divideScalar(T1); v.y += 4.9 * T1; K.set(id, { id, s, p: p.clone(), v, end, T1, t: 0, a: V(H(i + 1) - .5, H(i + 2) - .5, H(i + 3) - .5).normalize(), w: 4 + 6 * H(i + 4), q: Q(), life: 45 }); } while (K.size > 48) K.delete(K.keys().next().value);
    const S = this.g.sound; sp.smoke(p, Math.min(2.4, r * .7), '#a89880', 4, 1.6); sp.shock(V(p.x, p.y + .1, p.z), r * 1.8, '#ffe2b0', .45); sp.sparks(p, 12, '#ffcf8a', 5 + r, UP, .06 * Math.sqrt(r)); this.k.debris(p, 10, Math.min(3, .5 + r * .3)); S.thud(p, Math.min(9, 4 + r), 42, 1.1); S.thud(p, 3, 900, .3, 'bandpass'); S.crack(p); this.jolt(p, r * 2);
  },
  rockNear(p, r) { let b = null, bd = r; for (const k of this.rocks?.values() || []) { if (k.by) continue; const d = k.p.distanceTo(p) - k.s; if (d < bd) { bd = d; b = k; } } return b; },
  pound(p, r, n) { const seed = Math.floor(Math.random() * 900) + 1; this.fx('crater', [p, r, seed]); this.area(p, r * 1.7, n, 11, 'crater', null, 1.1); this.smash(p, r * 1.1, 14); },
  ground_(dt) {          // what is broken in the ground, and the rocks that came out of it
    if (this.pitA !== this.g.areaName) { this.pitA = this.g.areaName; this.pits = []; this.smears = []; this.rocks?.clear(); } const k = this.k, sp = k.sp, M = new T.Matrix4(); if (!this.pits?.length && !this.rocks?.size && !this.smears?.length) return; const P = this.slab_(), R = k.slabR;
    for (const c of this.pits || []) { c.t += dt; const e = Math.min(1, c.t * 7), f = Math.min(1, (40 - c.t) / 3), y = V(c.p.x, c.p.y + .04 + .02 * c.r, c.p.z); sp.now(SP.glow, y, c.r * 2.5 * e, col_('#0d0806'), 1, UP, 2, c.turn, 0, f); sp.now(SP.glow, y, c.r * 1.7 * e, col_('#050302'), 1, UP, 2, c.turn, 0, f); sp.now(SP.crack, y, c.r * 4.6 * e, col_('#120b08'), 1, UP, 2, c.turn, 0, f * .9); if (c.t < 2) sp.now(SP.crack, y, c.r * 3.4, col_('#ff8a2a'), 1 - c.t / 2, UP, 2, c.turn, 1); for (const s of c.sl) { const z = s.s * e * f / R; P.add(M.compose(V(s.p.x, s.p.y - s.s * (1 - e * f), s.p.z), s.q, V(z, z * .7, z))); } } if (this.pits) this.pits = this.pits.filter(c => c.t < 40);
    for (const o of this.rocks?.values() || []) {
      o.life -= dt; if (o.life <= 0 && !o.by) { this.rocks.delete(o.id); continue; } if (o.by) { o.p.lerp(o.to, 1 - Math.exp(-16 * dt)); if ((o.idle += dt) > 1.5) { o.by = null; o.fly = V(); } } else if (o.fly) { o.fly.y -= 9.8 * dt; o.p.addScaledVector(o.fly, dt); o.q.premultiply(Q().setFromAxisAngle(o.a, dt * o.w)); const fy = this.floor_(o.p.clone().add(V(0, o.s, 0))), v = o.fly.length(); if (o.mine) { const who = this.folk().find(f => f.p.distanceTo(o.p) < o.s + .5 * f.k + .2), wall = v > 6 && this.g.areaName === 'hero' && this.ray(o.p, o.fly.clone().normalize(), v * dt + o.s, this.me, 1), hit = wall && !wall.ground && wall.piece !== -1; if (who || hit || o.p.y < fy + o.s * .5 && v > 9) { this.area(o.p, o.s * 1.6 + 1.5, Math.min(160, 25 + v * 2.2), 13, 'rock', null, .8); this.smash(o.p, o.s + 1, 12); if (o.p.y < fy + o.s * 1.5 && v > 14 && o.s > .4) this.pound(V(o.p.x, fy, o.p.z), o.s * 1.4, 20); this.fx('rkx', [o.id, o.p]); continue; } } if (o.p.y < fy + o.s * .45) { o.p.y = fy + o.s * .45; o.fly = null; o.mine = false; o.t = o.T1; o.end = o.p.clone(); } if (Math.random() < .5) sp.smoke(o.p, o.s * .35, '#a89880', 1, .6); }
      else if (o.t < o.T1) { o.t += dt; if (o.t >= o.T1) { o.p.copy(o.end); this.g.sound.thud(o.p, 1.6, 160, .16); sp.smoke(o.p, o.s * .6, '#a89880', 1, .7); } else { o.p.addScaledVector(o.v, dt); o.v.y -= 9.8 * dt; o.q.premultiply(Q().setFromAxisAngle(o.a, dt * o.w)); } } const z = o.s * Math.min(1, o.life) / R; P.add(M.compose(o.p, o.q, V(z, z, z)));
    }
    for (const s of this.smears || []) { s.t -= dt; sp.now(SP.splat, s.p, s.s, s.c, 1, s.n, 2, s.r, 0, Math.min(1, s.t / 4) * .95, s.l); } if (this.smears) this.smears = this.smears.filter(s => s.t > 0);
  },
  smear(p, n, d, z) { const L = this.smears ||= []; if (L.length > 110) L.shift(); const a = V().crossVectors(Math.abs(n.y) > .9 ? V(1, 0, 0) : V(0, 1, 0), n).normalize(), b = V().crossVectors(n, a), r = Math.atan2(d.dot(b), d.dot(a)); L.push({ p: p.clone().addScaledVector(n, .035 + .004 * (L.length % 5)), n, r: r + (Math.random() - .5) * .3, s: z * (.45 + Math.random() * .3), l: 1.2 + Math.random(), t: 26, c: col_(Math.random() < .5 ? '#6e070b' : '#8c0c10') }); },
  /* the giant's fists on the ground */
  fistsDown(dt) {
    const g = this.g; if (!g.vr || !this.live || this.stuck()) return; const big = this.boss || ['titan', 'hippo'].includes(this.my?.hero) || g.k > 1.8; if (!big) return; this.fd = (this.fd || [0, 0]).map(v => v - dt); g.hands.forEach((h, i) => { const b = g.raw[h.side]?.buttons, v = h.flow; if (!v || this.fd[i] > 0 || !b?.[1]?.pressed || !b?.[0]?.pressed || this.boss && this.giant.held[i] || v.y > -2.2 * g.k) return; const p = wpos(h.el.object3D), y = this.floor_(p.clone().setY(p.y + .3 * g.k), g.k); if (p.y - y > .14 * g.k) return; this.fd[i] = .4; const s = Math.min(1.6, -v.y / g.k / 2.5); this.pound(V(p.x, y, p.z), (this.boss ? .34 : .8) * (this.boss ? g.k : 1) * (.7 + .5 * s), this.boss ? 130 : 30); g.buzz(h, 1, 220); });
  }
});
{ const show = HeroWar.prototype.show, news = HeroWar.prototype.news, fly = HeroWar.prototype.fly, runs = HeroWar.prototype.runBots;
  HeroWar.prototype.show = function (k, a, z, by) {
    const v = i => V(a[i], a[i + 1], a[i + 2]), who = this.P.get(by), big = this.lord(by) || who?.hero === 'titan' || this.size(by) > 1.8; if (k === 'crater') { if (big) this.crater(v(0), Math.max(.3, Math.min(14, a[3])), a[4] || 1); return; }
    if (k === 'rk') { const o = this.rocks?.get(a[0]); if (o && this.lord(by)) { o.by = by; o.to = v(1); o.idle = 0; o.fly = null; o.life = Math.max(o.life, 20); } return; } if (k === 'rkt') { const o = this.rocks?.get(a[0]); if (o && this.lord(by)) { o.by = null; o.p.copy(v(1)); o.fly = v(4); o.mine = by === this.me; o.life = Math.max(o.life, 15); } return; } if (k === 'rkx') { const o = this.rocks?.get(a[0]); if (o && this.lord(by)) { this.rocks.delete(o.id); const p = v(1); this.k.debris(p, 12, Math.min(3, o.s * 1.6)); this.k.sp.smoke(p, Math.min(2, o.s * 1.3), '#a89880', 3, 1.2); this.k.sp.put({ p, s: o.s * 2, s1: o.s * 5, c: '#ffe2b0', t: .18, tile: SP.hit }); this.g.sound.thud(p, 5, 80, .5); this.g.sound.crack(p); this.jolt(p, o.s * 3); } return; }
    if (k === 'smear') { if (!this.lord(by)) return; const p = v(0), n = v(3).normalize(), d = v(6); this.smear(p, n, d.lengthSq() ? d.normalize() : V(1, 0, 0), a[9] || 1); this.k.gush(p.clone().addScaledVector(n, .1), 4, n); if (Math.random() < .4) this.k.sp.smoke(p, .25 * (a[9] || 1), '#a89880', 1, .6); this.g.sound.thud(p, 1.8, 420 + Math.random() * 300, .16, 'bandpass'); return; } return show.call(this, k, a, z, by);
  };
  HeroWar.prototype.news = function (e) { const L = this.limp_ ||= new Map(), more = t => L.set(e.id, Math.max(L.get(e.id) || 0, performance.now() + t)); if (e.what === 'hit' && !e.dead && e.id !== this.me && (e.s === 'splat' || Math.hypot(...e.k) > 12)) more(e.s === 'splat' ? 2200 : 1300); if (e.what === 'st' && e.s === 'lift' && !e.n) more(900); return news.call(this, e); };
  HeroWar.prototype.fly = function (dt) { fly.call(this, dt); this.fistsDown(dt); this.ground_(dt); };
}

/* ---------- the giant's hands: dragging people, throwing them, and holding rocks ---------- */
Object.assign(Giant.prototype, {
  rub(dt) {
    const w = this.w, r = v => Math.round(v * 100) / 100; this.rubs ||= [{}, {}]; this.held.forEach((id, i) => { const s = this.rubs[i]; if (typeof id !== 'string') { s.p = null; return; } const p = w.at(id), z = w.size(id), n = p && w.touch_(p, z); if (!n) { s.p = null; return; } if (!s.p) { s.p = p.clone(); s.t = 0; return; } s.t += dt; const d = p.clone().sub(s.p), l = d.length(); if (l < .35 * z || s.t < .09) return; const at = p.clone(), v = l / s.t, keep = World.boxes; World.boxes = w.g.area.boxes; for (let j = 0; j < 8; j++) { at.addScaledVector(n, -.05 * z); const q = at.clone(); if (World.pushOut(q, .03)) break; } World.boxes = keep; s.p = p.clone(); s.t = 0; if (v < 1.2) return; w.fx('smear', [at, n, d, Math.min(3, z * (1 + l * .5))]); w.hit(id, Math.min(24, 4 + v * .7), V(), 'scrape'); w.g.buzz(w.g.hands[i], .6, 60); if (Math.random() < .12) this.voice('laugh'); });
  },
  fling(id, v) { (this.flung ||= []).push({ id, t: 0, v: v.length(), last: this.w.at(id)?.clone() }); },
  crash_(dt) {
    const w = this.w; if (!this.flung?.length) return; this.flung = this.flung.filter(f => { const p = w.at(f.id); f.t += dt; if (!p || f.t > 5 || w.P.get(f.id)?.st !== 'in' || w.is(f.id, 'lift')) return false; const s = p.distanceTo(f.last) / Math.max(dt, .005); f.last.copy(p); f.s = (f.s || f.v) * .6 + s * .4; f.top = Math.max(f.top || 0, f.s); const z = w.size(f.id), y = w.floor_(p, z), low = p.y - y < .95 * z; if (f.t < .08 || !(low || f.s < f.top * .4)) return true; if (f.top > 9) { if (low) w.fx('crater', [V(p.x, y, p.z), Math.min(4.5, (.5 + f.top * .05) * Math.max(1, z)), Math.floor(Math.random() * 900) + 1]); else w.fx('boom', [p, 2.4], '#ffb060'); w.fx('smear', [V(p.x, low ? y : p.y, p.z), low ? UP : w.touch_(p, z) || UP, f.last.clone().sub(p).add(V(.1, 0, .1)), 2 * z]); w.hit(f.id, Math.min(260, f.top * 3.2), V(0, 7, 0), 'splat'); } return false; });
  }
});

/* ---------- Be the Monster ---------- */
Object.assign(BeMonster.prototype, {
  /* holding or throwing: the same floppy body. Used for computer grubs and for real players */
  floppy(id, a, p, d, dt) { const R = this.rags ||= new Map(); let r = R.get(id); if (!r || r.a !== a) R.set(id, r = new Rag(a, p, d)); r.seen = this.n; if (r.done === this.n) return r.pose(.4); const S = this.pull && this.grip?.id === id && /^arm/.test(this.pull.part) ? this.pull.part[3] : '', c = this.grip?.id === id && this.press_(p); r.step(dt, p, { boxes: World.boxes, wall: c ? c.clone().negate() : null, pull: S ? { i: S === 'L' ? 0 : 1, p: this.hand(other(this.grip.side)) } : null }); r.pose(.4); },
  press_(p) { const q = p.clone(); if (!World.pushOut(q, .27)) return null; q.sub(p); return q.lengthSq() > 1e-6 ? q.normalize() : null; },
  ragged(id, a, p, dt) { const o = this.spotFor(id); if (!o) { this.rags?.delete(id); return false; } this.floppy(id, a, o.p, o.d, dt); return true; },
  scraped(id, v) { const g = this.g, n = V(v[3], v[4], v[5]).normalize(), p = V(v[0], v[1], v[2]), at = World.sweep(p, p.clone().addScaledVector(n, -.6), .02).p; for (let i = 0; i < 3; i++) g.gore.splat(at.clone().add(V((Math.random() - .5) * .25, (Math.random() - .5) * .25, (Math.random() - .5) * .25).projectOnPlane(n)), n, 1 + Math.random() * 1.2); g.burst(at, GORE, 22, 1.6, n); g.gore.drops.push({ p: at.clone().addScaledVector(n, .08), v: n.clone(), s: .8, t: 3 }); g.sound.thud(at, 2.2, 380 + Math.random() * 300, .18, 'bandpass'); if (Math.random() < .35) g.sound.splat(at); if (id === this.me) { g.flash(0xa01010, .45); g.buzzAll(1, 120); } else if (Math.random() < .3) g.sound.tone(p, 850 + Math.random() * 400, .5, .3, 'triangle', 0, 1300); }
});
