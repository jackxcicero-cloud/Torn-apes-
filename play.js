/* The play place: nets the monster rips open, foam it punches through, slides, trampolines and a ball pit.
   Which pieces are where comes from art/play.py; what they look like comes from art/softplay.py. */
const FOAM = [0xb8402f, 0x3d74a8, 0xdcaa36, 0x4f9a45, 0x7a4a9c, 0x2f6f66].map(c => new T.Color(c)), LIMP = new T.Matrix4().makeScale(0, 0, 0);
const WARM = [0xffffff, 0xf2c9a0, 0xc9d8f2, 0xf5b8a8, 0xd9f0c4, 0xe3c6ee].map(c => new T.Color(c));
class SoftPlay {
  constructor(g) {
    this.g = g; const A = this.A = g.areas.play, P = this.P = A.data.play, t = g.tpl.soft, by = (b, c) => { const n = 'xyz'; return [V(b[0], b[2], -b[1]), n]; }; this.root = new T.Group(); A.group.add(this.root); this.geo = {}; t.updateMatrixWorld(true);
    for (const n of ['net', 'pad', 'padhole', 'padsoft', 'claw', 'scrap0', 'scrap1', 'cord1', 'tuft0', 'tuft1', 'tuft2', 'ball']) { this.geo[n] = []; t.getObjectByName(n).traverse(o => { if (o.isMesh) this.geo[n].push([o.geometry, o.material.name]); }); }
    const env = g.probe.call({ area: A }, V(0, 0, 0)), mat = (c, r, k) => new T.MeshStandardMaterial({ color: c, roughness: r, envMap: env, envMapIntensity: k }); this.mats = { foam: mat(0xffffff, .5, 1.5), cord: mat(0xcfc4a4, .9, 1.5), stuffing: mat(0x9c9684, 1, 1.5), slit: mat(0x140a08, 1, .6), ball: mat(0xffffff, .35, 1.6) };
    this.mats.slit.side = this.mats.stuffing.side = T.DoubleSide; this.all = new Map(); this.parts = {}; const count = { n: 0, f: 0 }; this.list = P.breaks.map(([t_, k, x, y, z, c]) => {
      const id = t_ + count[t_]++, m = new T.Matrix4(), p = V(x, z + 1.14, -y), q = Q(), s = V(1, 1, 1), net = t_ === 'n'; if (k === 'y') q.setFromAxisAngle(UP, Math.PI / 2); if (k === 'z') { q.setFromAxisAngle(V(1, 0, 0), -Math.PI / 2); p.y = z - (net ? .03 : .09); s.set(1.05, 1.29, 1); } m.compose(p, q, s);
      const w = net ? .05 : .09, box = k === 'z' ? { a: V(x - 1.5, z - .2, -y - 1.5), b: V(x + 1.5, z, -y + 1.5), step: true } : k === 'x' ? { a: V(x - 1.42, z, -y - w), b: V(x + 1.42, z + 2.3, -y + w), step: false } : { a: V(x - w, z, -y - 1.42), b: V(x + w, z + 2.3, -y + 1.42), step: false }; box.net = net; box.id = id;
      const b = { id, net, k, m, p, q, c, box, hits: 0, broken: false, part: (net ? 'net' : 'pad') + (x > 0 ? 1 : 0) + (y > 0 ? 1 : 0) }; this.all.set(id, b); return b;
    });
    for (const b of this.list) (this.parts[b.part] ||= []).push(b); for (const k in this.parts) { const L = this.parts[k]; L.mesh = this.inst(k.replace(/\d+$/, ''), L.length); L.forEach((b, i) => { b.i = i; }); }
    this.holes = this.inst('padhole', 157); this.tufts = ['tuft0', 'tuft1', 'tuft2', 'scrap0', 'scrap1'].map(k => this.inst(k, 50)); this.webs = new Map(); this.hurt = new Map(); this.bits = [];
    this.slides = P.slides.map(s => { const p = s.pts.map(q => V(q[0], q[2], -q[1])), at = [0]; for (let i = 1; i < p.length; i++) at.push(at[i - 1] + p[i].distanceTo(p[i - 1])); return { tube: s.kind === 'tube', p, at, len: at[at.length - 1], d: flat(p[1]).sub(flat(p[0])).normalize() }; }); this.tramp = P.tramp.map(q => [q[0], q[1], -q[3], -q[2]]);
    const [x0, x1, y0, y1] = P.pit; this.pit = { x0, x1, z0: -y1, z1: -y0 }; this.balls = this.inst('ball', 260); this.orb = Array.from({ length: 260 }, (_, i) => { const p = V(x0 + .2 + (x1 - x0 - .4) * ((i * .618) % 1), .47 + .06 * ((i * .37) % 1), -y1 + .2 + (y1 - y0 - .4) * ((i * .7549) % 1)); return { h: p, p: p.clone(), v: V() }; });
    this.balls.forEach(m => { this.orb.forEach((_, i) => m.setColorAt(i, FOAM[(i * 7) % 5])); m.count = 260; }); this.nav = NAV.play; this.near0 = this.nav.near_.map(l => [...l]); this.open = 0; this.fresh = true; this.reset(); this.shake(0, [], true);
  }
  inst(n, max) { return this.geo[n].map(([geo, name]) => { const m = new T.InstancedMesh(geo, this.mats[name], max); m.count = 0; m.renderOrder = 1; this.root.add(m); if (name === 'foam' || name === 'ball') for (let i = 0; i < max; i++) m.setColorAt(i, FOAM[0]); return m; }); }
  put(L, i, M, c) { for (const m of L) { m.setMatrixAt(i, M); m.instanceMatrix.needsUpdate = true; if (c !== undefined && m.instanceColor) { m.setColorAt(i, FOAM[c]); m.instanceColor.needsUpdate = true; } m.count = Math.max(m.count, i + 1); m.boundingSphere = null; } }
  /* everything whole again */
  reset() {
    if (!this.fresh) return; this.fresh = false; for (const b of this.list) { b.hits = 0; b.broken = b.open = false; this.put(this.parts[b.part].mesh, b.i, b.m, b.c); } for (const L of [this.holes, ...this.tufts]) L.forEach(m => { m.count = 0; }); this.used = 0; this.webs.forEach(w => w.drop()); this.webs.clear(); this.hurt.forEach(h => h.drop()); this.hurt.clear(); this.bits = []; this.nav.near_ = this.near0.map(l => [...l]);
    const B = this.A.boxes, keep = B.filter(q => !q.id); B.length = 0; B.push(...keep, ...this.list.map(b => b.box)); B.grid = null;
  }
  /* The Sleepover: the same building as a blanket fort. Nets become blankets nobody can see through, foam becomes cushions, balls become pillows */
  fort(on) {
    if (!!this.cozy === on) return; this.cozy = on; const g = this.g, tex = n => g.tex[n + '_c'], F = g.tpl.fort, geo = n => F.getObjectByName(n).geometry, cloth = n => this.mats[n + '_f'] ||= new T.MeshStandardMaterial({ color: 0xffffff, map: tex(n), roughness: .95, side: T.DoubleSide, envMap: this.mats.foam.envMap, envMapIntensity: 2 });
    for (const k in this.parts) { const L = this.parts[k], net = k.startsWith('net'); for (const m of L.mesh) { m.userData.was ||= [m.geometry, m.material]; [m.geometry, m.material] = on ? [geo(net ? 'blanket' : 'cushion'), cloth(net ? 'quilt' : 'white')] : m.userData.was; if (net) { if (on) L.forEach((b, i) => m.setColorAt(i, WARM[(i * 5 + (b.k === 'z' ? 2 : 0)) % WARM.length])); else m.instanceColor = null; if (m.instanceColor) m.instanceColor.needsUpdate = true; } m.boundingSphere = null; } }
    for (const m of this.balls) { m.userData.was ||= [m.geometry, m.material]; [m.geometry, m.material] = on ? [geo('pillow'), cloth('white')] : m.userData.was; } for (const b of this.list) b.box.net = on ? false : b.net; this.shake(0, [], true);
    const big = this.big ||= (() => { const t = tex('quilt').clone(); t.repeat.setScalar(.42); t.needsUpdate = true; return t; })(), swap = { floor: 'rug', mats: 'rug', ceil: 'wood', '': 'quilt' }; this.A.group.traverse(o => { const m = o.material; if (!o.isMesh || !m?.isMeshStandardMaterial || !(m.vertexColors || swap[m.userData.name])) return; m.userData.map ||= m.map; m.map = on ? m.vertexColors ? big : tex(swap[m.userData.name]) : m.userData.map; });
  }
  /* the breakable piece at this point, if any */
  touch(p, r, kind) { let best = null, bd = r; for (const b of this.list) { if (b.broken || b.open || (kind && b.id[0] !== kind) || Math.abs(b.p.x - p.x) > 2.2 || Math.abs(b.p.z - p.z) > 2.2 || Math.abs(b.p.y - p.y) > 2.2) continue; const d = p.clone().clamp(b.box.a, b.box.b).distanceTo(p); if (d < bd) { bd = d; best = b; } } return best; }
  aim(ray, far) { const box = new T.Box3(), q = V(); let best = null, bd = far; for (const b of this.list) { if (b.broken || b.open || b.p.distanceTo(ray.origin) > far + 2.2) continue; box.min.copy(b.box.a); box.max.copy(b.box.b); if (ray.intersectBox(box, q)) { const d = q.distanceTo(ray.origin); if (d < bd && World.see(ray.origin, ray.origin.clone().lerp(q, .9), 0, true)) { bd = d; best = { b, at: q.clone() }; } } } return best; }
  fluff(p, dir, n, v, c) { for (let i = 0; i < n; i++) { if (this.bits.length > 150) this.bits.shift(); this.bits.push({ c, k: c === undefined ? i % 3 : 3 + Math.floor(Math.random() * 2), p: p.clone().add(V(Math.random() - .5, Math.random() - .5, Math.random() - .5).multiplyScalar(n > 20 || c !== undefined ? 1.2 : .15)), v: dir.clone().multiplyScalar(v * (.3 + Math.random())).add(V(Math.random() - .5, Math.random() * .8, Math.random() - .5).multiplyScalar(v)), q: new T.Quaternion().random(), s: .7 + Math.random() * .9, t: 14 + Math.random() * 8 }); } }
  /* a fist lands on foam: twice it dents, twice it scratches open, and the fifth time it bursts */
  hit(id, n, v) {
    const b = this.all.get(id), g = this.g; if (!b || b.broken) return; this.fresh = true; b.hits = n; const at = v ? V(v[0], v[1], v[2]) : b.p.clone(), dir = v ? V(v[3], v[4], v[5]) : V(0, 0, 0), nrm = V(0, 0, 1).applyQuaternion(b.q), side = Math.sign(nrm.dot(dir)) || 1; g.sound.thud(at, 5, 120, .26);
    if (n >= 5) return this.burst(b, nrm.multiplyScalar(side), at);
    let h = this.hurt.get(id); if (!h) { this.hurt.set(id, h = new Hurt(this, b)); this.put(this.parts[b.part].mesh, b.i, LIMP); } const l = at.sub(b.p).applyQuaternion(b.q.clone().invert()); h.punch(l.x, l.y, side, n > 2, n);
    if (n > 2) { g.sound.thud(b.p, 2.4, 1500, .35, 'bandpass'); this.fluff(v ? V(v[0], v[1], v[2]) : b.p, dir.clone().negate().add(V(0, -.6, 0)), 3, 1.6); } else g.sound.tone(b.p, 95, .5, .18, 'sine', 0, 60);
  }
  burst(b, dir, at) {
    b.broken = true; const g = this.g, B = this.A.boxes; B.splice(B.indexOf(b.box), 1); B.grid = null; this.put(this.parts[b.part].mesh, b.i, LIMP); this.hurt.get(b.id)?.drop(); this.hurt.delete(b.id); this.put(this.holes, this.used++, b.m, b.c); this.prune(b);
    this.fluff(b.p, dir, 50, 4.4); for (let i = 0; i < 26; i++) { this.fluff(b.p, dir, 1, 5.2, b.c); } g.sound.thud(b.p, 9, 80, .6); g.sound.thud(b.p, 5, 800, .45, 'bandpass'); g.sound.thud(b.p, 3, 2600, .3, 'bandpass');
  }
  /* no floor here any more: nobody plans a walk across it */
  prune(b) { if (b.k !== 'z') return; const N = this.nav; N.near_.forEach((l, i) => { N.near_[i] = l.filter(j => { const p = N.n[i], q = N.n[j]; for (let t = 0; t <= 1; t += .1) { const x = p.x + (q.x - p.x) * t, z = p.z + (q.z - p.z) * t, y = p.y + (q.y - p.y) * t; if (Math.abs(y - b.box.b.y) < .3 && Math.abs(x - b.p.x) < 1.4 && Math.abs(z - b.p.z) < 1.4) return false; } return true; }); }); }
  /* the net somebody has their hands on: from then on every cord in it moves by itself */
  web(id) { const b = this.all.get(id); if (!b?.net) return null; let w = this.webs.get(id); if (!w) { this.fresh = true; this.webs.set(id, w = new Web(this, b)); } return w; }
  /* where along a slide: the middle of the rider, and which way it is going */
  along(s, d) { let i = 1; while (i < s.at.length - 1 && s.at[i] < d) i++; const k = T.MathUtils.clamp((d - s.at[i - 1]) / (s.at[i] - s.at[i - 1]), 0, 1); return { p: s.p[i - 1].clone().lerp(s.p[i], k), f: s.p[i].clone().sub(s.p[i - 1]).normalize() }; }
  mouth(p) { for (const s of this.slides) { const m = s.p[0], e = flat(p).sub(flat(m)), a = e.dot(s.d); if (p.y > m.y + .1 && p.y < m.y + 2.3 && a > -.15 && a < 1.2 && e.addScaledVector(s.d, -a).length() < (s.tube ? .7 : 1.1)) return s; } return null; }
  bouncy(p) { return this.tramp.some(q => p.x > q[0] && p.x < q[1] && p.z > q[2] && p.z < q[3]); }
  shake(dt, who, all) {                                 // balls get out of the way of anybody wading through
    const P = this.pit, g = this.g; if (!all && (g.head.distanceTo(V(0, 0, (P.z0 + P.z1) / 2)) > 24)) return; const L = who.filter(p => p.x > P.x0 - .5 && p.x < P.x1 + .5 && p.z > P.z0 - .5 && p.z < P.z1 + .5 && p.y < 2.4), M = new T.Matrix4(), q = Q(), s = V(1, 1, 1); let moved = all; this.orb.forEach((o, i) => { for (const p of L) { const d = V(o.p.x - p.x, 0, o.p.z - p.z), l = d.length(); if (l < .42) o.v.addScaledVector(d.divideScalar(l || 1), dt * 14 * (.42 - l) / .42).add(V(0, dt * 3, 0)); } if (all || o.v.lengthSq() > 1e-5 || o.p.distanceToSquared(o.h) > 1e-4) { moved = true; o.v.addScaledVector(o.h.clone().sub(o.p), dt * 5).multiplyScalar(Math.exp(-3 * dt)); o.p.addScaledVector(o.v, dt); this.balls.forEach(m => m.setMatrixAt(i, M.compose(o.p, this.cozy ? o.r ||= Q().setFromEuler(new T.Euler(1.2 + Math.sin(i * 7) * .5, i * 2.4, Math.sin(i * 3) * .5)) : q, s))); } });
    if (moved) this.balls.forEach(m => { m.instanceMatrix.needsUpdate = true; if (all) m.boundingSphere = null; }); if (L.length && (this.clack = (this.clack || 0) - dt) < 0) { this.clack = .12 + Math.random() * .2; if (this.orb.some(o => o.v.lengthSq() > .3)) g.sound.thud(L[0], .5, 1900, .04, 'bandpass'); }
  }
  tick(dt, who) {
    dt = Math.min(dt, .05); this.shake(dt, who); const M = new T.Matrix4(); this.hurt.forEach(h => h.tick(dt)); this.webs.forEach(w => { if (!Object.keys(w.holds).length) w.tick(dt); });
    if (!this.bits.length && !this.busy) return; this.busy = this.bits.length > 0; const n = [0, 0, 0, 0, 0]; this.bits = this.bits.filter(b => (b.t -= dt) > 0); for (const b of this.bits) {
      if (!b.down) { b.v.y -= 4.2 * dt; b.v.multiplyScalar(Math.exp(-1.5 * dt)); if ((b.look = (b.look || 0) - dt) < 0) { b.look = .15; b.y = World.floor(b.p, .1) + .035; } b.p.addScaledVector(b.v, dt); b.q.multiply(Q().setFromAxisAngle(V(.6, .5, .62), dt * b.v.length() * 3)); if (b.p.y < b.y) { b.p.y = b.y; b.down = true; } } if (n[b.k] < 50) { const s = b.s * Math.min(1, b.t); for (const m of this.tufts[b.k]) { m.setMatrixAt(n[b.k], M.compose(b.p, b.q, V(s, s, s))); if (b.c !== undefined && m.instanceColor) { m.setColorAt(n[b.k], FOAM[b.c]); m.instanceColor.needsUpdate = true; } } n[b.k]++; }
    } this.tufts.forEach((L, k) => L.forEach(m => { m.count = n[k]; m.instanceMatrix.needsUpdate = true; m.boundingSphere = null; }));
  }
}

/* a foam panel that has been hit: the cover bends in where the fists landed, then splits */
class Hurt {
  constructor(P, b) {
    this.P = P; this.dents = []; this.root = new T.Group(); this.root.matrixAutoUpdate = false; this.root.matrix.copy(b.m); P.root.add(this.root); const [g] = P.geo.padsoft[0]; this.geo = g.clone(); this.base = g.attributes.position.array; const m = P.mats.foam.clone(); m.color.copy(FOAM[b.c]); m.side = T.DoubleSide; this.mat = m; this.root.add(new T.Mesh(this.geo, m)); this.claws = [];
  }
  /* how far the cover is pushed in at a point */
  depth(x, y) { let z = 0; for (const d of this.dents) { const r = Math.hypot(x - d.x, y - d.y) / d.r, k = Math.min(1, d.t / .07) * (1 + .35 * Math.sin(Math.min(d.t, .5) * 25) * Math.exp(-d.t * 9)); z += d.s * d.d * k * (Math.exp(-r * r * 1.7) - .16 * Math.exp(-((r - 1.55) ** 2) * 5)); } return T.MathUtils.clamp(z, -.42, .42); }
  punch(x, y, s, open, n) {
    x = T.MathUtils.clamp(x, -1.02, 1.02); y = T.MathUtils.clamp(y, -.78, .78); this.dents.push({ x, y, s, d: open ? .07 : .19, r: open ? .34 : .42, t: 0 }); this.t = .6;
    if (open) for (const [g, name] of this.P.geo.claw) { const q = g.clone(), m = new T.Mesh(q, this.P.mats[name]), o = n % 2 ? .24 : -.24; m.renderOrder = 2; this.root.add(m); this.claws.push({ q, base: g.attributes.position.array, x: x + o, y: y - .08 * o, s, a: n * 1.1 + .5 }); }
  }
  tick(dt) {
    if (!(this.t > 0)) return; this.t -= dt; for (const d of this.dents) d.t += dt; const A = this.geo.attributes.position, B = this.base; for (let i = 0; i < B.length; i += 3) A.array[i + 2] = B[i + 2] + this.depth(B[i], B[i + 1]); A.needsUpdate = true; this.geo.computeVertexNormals();
    for (const c of this.claws) { const P = c.q.attributes.position, co = Math.cos(c.a), si = Math.sin(c.a); for (let i = 0; i < c.base.length; i += 3) { const u = c.base[i] * c.s * 1.35, v = c.base[i + 1] * 1.35, x = c.x + u * co - v * si, y = c.y + u * si + v * co; P.setXYZ(i / 3, x, y, -c.s * (.098 + Math.abs(c.base[i + 2])) + this.depth(x, y)); } P.needsUpdate = true; c.q.computeVertexNormals(); }
  }
  drop() { this.root.removeFromParent(); this.geo.dispose(); this.mat.dispose(); this.claws.forEach(c => c.q.dispose()); }
}

/* a net somebody is tearing: knots joined by cords. Pull a knot and its cords stretch until they snap, and a cord next to a hole snaps sooner, so a tear runs on */
class Web {
  constructor(P, b) {
    const nx = this.nx = 12, ny = this.ny = 10; this.P = P; this.b = b; this.n = []; this.e = []; this.holds = {}; this.awake = 1; this.inv = b.m.clone().invert(); for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) { const p = V(-1.4 + 2.8 * i / nx, -1.14 + 2.28 * j / ny, 0).applyMatrix4(b.m); this.n.push({ p, o: p.clone(), h: p.clone(), pin: i === 0 || j === 0 || i === nx || j === ny, cut: 0, u: i / nx, v: j / ny }); }
    const at = (i, j) => j * (nx + 1) + i, add = (a, c) => this.e.push({ a, c, l: this.n[a].p.distanceTo(this.n[c].p), off: false }); for (let j = 1; j < ny; j++) for (let i = 0; i < nx; i++) add(at(i, j), at(i + 1, j)); for (let i = 1; i < nx; i++) for (let j = 0; j < ny; j++) add(at(i, j), at(i, j + 1));
    const [g] = P.geo.cord1[0]; this.mesh = new T.InstancedMesh(g, P.mats.cord, this.e.length + 4); this.mesh.renderOrder = 1; this.mesh.boundingSphere = new T.Sphere(b.p.clone(), 2.4); P.root.add(this.mesh); P.put(P.parts[b.part].mesh, b.i, LIMP);
    const B = P.A.boxes; B.splice(B.indexOf(b.box), 1); this.patch = []; const px = 7, py = 5; for (let y = 0; y < py; y++) for (let x = 0; x < px; x++) { const t = V(), box = { net: true, id: b.id, step: b.box.step, a: b.box.a.clone(), b: b.box.b.clone() }, q = new T.Box3(); for (const [u, v] of [[x, y], [x + 1, y + 1]]) q.expandByPoint(t.set(-1.4 + 2.8 * u / px, -1.14 + 2.28 * v / py, 0).applyMatrix4(b.m)); for (const k of ['x', 'y', 'z']) if (q.max[k] - q.min[k] > .1) { box.a[k] = q.min[k]; box.b[k] = q.max[k]; } const E = this.e.filter(e => { const m = this.n[e.a], n = this.n[e.c], u = (m.u + n.u) / 2 * px, v = (m.v + n.v) / 2 * py; return u >= x && u < x + 1 && v >= y && v < y + 1; }); this.patch.push({ box, E, off: false }); B.push(box); } B.grid = null; this.draw();
  }
  near(p, r) { let b = -1, d = r; this.n.forEach((n, i) => { if (n.pin || n.cut > 2) return; const e = n.p.distanceTo(p); if (e < d) { d = e; b = i; } }); return b; }
  /* a fist closes round a few knots */
  hold(S, p) { const i = this.near(p, .4); if (i < 0) return false; const c = this.n[i].p; this.holds[S] = { p: p.clone(), k: this.n.map((n, j) => [j, n.p.clone().sub(p)]).filter(([j]) => !this.n[j].pin && this.n[j].p.distanceTo(c) < .27) }; this.awake = 2; return true; }
  let(S) { delete this.holds[S]; this.awake = 2; }
  pull(S, p) { const h = this.holds[S]; if (h) { h.p.copy(p); this.awake = 1; } }
  /* these cords are gone. Runs on every screen */
  cut(list) {
    for (const i of list) { const e = this.e[i]; if (!e || e.off) continue; e.off = true; this.n[e.a].cut++; this.n[e.c].cut++; } this.awake = 2.5; this.dirty = true; let gone = 0; const B = this.P.A.boxes; for (const q of this.patch) { if (!q.off && q.E.length && q.E.filter(e => e.off).length / q.E.length >= .34) { q.off = true; const i = B.indexOf(q.box); if (i >= 0) B.splice(i, 1); B.grid = null; } if (q.off) gone++; }
    if (gone >= 6 && !this.holed) { this.holed = true; this.P.prune(this.b); } if (gone === this.patch.length) this.b.open = true;
  }
  /* a big enough hole in a wall of net runs on down to the floor, two squares wide, so whoever made it can climb through */
  run() {
    if (this.b.k === 'z' || this.ran) return []; const off = (x, y) => this.patch[y * 7 + x]?.off, n = [0, 1, 2, 3, 4, 5, 6].map(x => [0, 1, 2, 3, 4].filter(y => off(x, y)).length); let best = -1; for (let x = 0; x < 6; x++) if (n[x] + n[x + 1] >= 4 && n[x] && n[x + 1] && (best < 0 || n[x] + n[x + 1] > n[best] + n[best + 1])) best = x; if (best < 0) return []; this.ran = true;
    const out = []; for (let y = 0; y < 4; y++) for (const x of [best, best + 1]) { const q = this.patch[y * 7 + x]; if (!q.off) q.E.forEach(e => { if (!e.off) out.push(this.e.indexOf(e)); }); } return out;
  }
  /* returns the cords that snapped this moment */
  tick(dt, may = 0) {
    const out = []; if (!(this.awake > 0)) return out; this.awake -= dt; const h = Math.min(dt, .033) / 2, held = new Set();
    for (let s = 0; s < 2; s++) {
      for (const n of this.n) { if (n.pin) continue; const v = n.p.clone().sub(n.o).multiplyScalar(.965); n.o.copy(n.p); if (n.cut || this.b.k !== 'z') v.y -= (n.cut ? 7 : 1.2) * h * h; n.p.add(v.clampLength(0, .12)); if (!n.cut) n.p.addScaledVector(n.h.clone().sub(n.p), .05); }
      for (const S in this.holds) for (const [j, o] of this.holds[S].k) { this.n[j].p.copy(this.holds[S].p).add(o); held.add(j); }
      for (let k = 0; k < 5; k++) for (const e of this.e) { if (e.off) continue; const a = this.n[e.a], c = this.n[e.c], d = c.p.clone().sub(a.p), l = d.length(); if (l <= e.l || l < 1e-6) continue; const fa = a.pin || held.has(e.a) ? 0 : 1, fc = c.pin || held.has(e.c) ? 0 : 1, w = fa + fc; if (!w) continue; d.multiplyScalar((l - e.l) / l / w * .8); if (fa) a.p.add(d); if (fc) c.p.sub(d); }
    }
    if (may > 0 && Object.keys(this.holds).length) { const T_ = this.e.map((e, i) => { if (e.off) return null; const a = this.n[e.a], c = this.n[e.c], l = a.p.distanceTo(c.p) / e.l, lim = a.cut || c.cut ? Web.SNAP[1] : Web.SNAP[0]; return l > lim ? [l / lim, i] : null; }).filter(Boolean).sort((a, b) => b[0] - a[0]).slice(0, Math.min(Web.SNAP[2], may)); T_.forEach(q => out.push(q[1])); }
    this.draw(); return out;
  }
  draw() {
    const M = new T.Matrix4(), q = Q(), z = V(0, 1, 0), d = V(), m = this.mesh; let n = 0; const line = (a, c, r) => { d.copy(c).sub(a); const l = d.length() || .001; q.setFromUnitVectors(z, d.divideScalar(l)); m.setMatrixAt(n++, M.compose(a, q, V(r, l, r))); };
    for (const e of this.e) if (!e.off) line(this.n[e.a].p, this.n[e.c].p, .011); const nx = this.nx, ny = this.ny, C = [0, nx, (nx + 1) * (ny + 1) - 1, (nx + 1) * ny].map(i => this.n[i].p); C.forEach((c, i) => line(c, C[(i + 1) % 4], .024)); m.count = n; m.instanceMatrix.needsUpdate = true;
  }
  drop() { const B = this.P.A.boxes; for (const q of this.patch) { const i = B.indexOf(q.box); if (i >= 0) B.splice(i, 1); } this.mesh.removeFromParent(); this.mesh.dispose(); }
}
Web.SNAP = [1.2, 1.04, 4];          // how far a whole cord stretches, how far one at the edge of a hole does, and how many can go at once
