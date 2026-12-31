/* Walls and doors made of little blocks. A wall has three layers: wallpaper on plaster, wooden slats, and the plaster of the room behind.
   The first hit takes the plaster off, the next one goes through. Every screen works it out the same way, so only the hit itself is sent. */
const CELL = .125, WALLT = .1, SKIN = .045, WSTYLE = ['damr', 'damg', 'damb', 'lath', 'crumb', 'olddoor'], GONE = 7;
const rnd3 = (a, b, c) => { let h = (a * 374761393 + b * 668265263 + c * 2147483647) | 0; h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };          // the same number on every headset
/* as few rectangles as possible around the cells where test is true */
function blocks(n, m, test) {
  const used = new Uint8Array(n * m), out = []; for (let j = 0; j < m; j++) for (let i = 0; i < n; i++) { if (used[j * n + i] || !test(i, j)) continue; let w = 1, h = 1; while (i + w < n && !used[j * n + i + w] && test(i + w, j)) w++; grow: while (j + h < m) { for (let k = 0; k < w; k++) if (used[(j + h) * n + i + k] || !test(i + k, j + h)) break grow; h++; } for (let y = 0; y < h; y++) used.fill(1, (j + y) * n + i, (j + y) * n + i + w); out.push([i, j, w, h]); } return out;
}
/* one panel: n by m cells. half: half its thickness, skin: how thick the outside layers are */
class Panel {
  constructor(o) { Object.assign(this, o); this.st = new Uint8Array(this.n * this.m); this.hits = 0; }
  is(i, j) { return i < 0 || j < 0 || i >= this.n || j >= this.m ? -1 : this.st[j * this.n + i]; }
  /* s along it, z up, side 0 or 1: which side was hit. Returns the cells that lost something: [i, j, what was there before] */
  smash(s, z, side, r, deep) {
    const out = [], bit = side ? 2 : 1, back = side ? 1 : 2, I = s / this.cs, J = z / this.cz, k = r / this.cs, tall = deep === 3 ? .45 : 1, kj = r / this.cz / tall, seed = ++this.hits;
    for (let j = Math.max(0, Math.floor(J - kj - 1)); j <= Math.min(this.m - 1, J + kj + 1); j++) for (let i = Math.max(0, Math.floor(I - k - 1)); i <= Math.min(this.n - 1, I + k + 1); i++) {
      const q = j * this.n + i, was = this.st[q]; if (was === GONE || this.no?.[q]) continue; const d = deep === 4 ? -9 : Math.hypot(i + .5 - I, (j + .5 - J) * this.cz / this.cs * tall) + (rnd3(i, j, seed) - .5) * 1.5; if (d > k) continue;
      if (deep > 1 || (was & bit && d < k * .86 && deep)) this.st[q] = GONE; else if (!(was & bit)) this.st[q] |= bit; else continue; if (this.st[q] === GONE || this.st[q] !== was) out.push([i, j, was]); void back;
    }
    if (out.some(([i, j]) => this.is(i, j) === GONE)) this.loose(out); return out;
  }
  /* blocks that nothing holds up anymore come down as well */
  loose(out) {
    const { n, m, st } = this, ok = new Uint8Array(n * m), S = []; const add = (i, j) => { const q = j * n + i; if (i >= 0 && j >= 0 && i < n && j < m && !ok[q] && st[q] !== GONE) { ok[q] = 1; S.push(q); } };
    for (let i = 0; i < n; i++) { if (!this.door) add(i, 0); if (!this.door) add(i, m - 1); } for (let j = 0; j < m; j++) { add(0, j); if (!this.door) add(n - 1, j); } while (S.length) { const q = S.pop(), i = q % n, j = (q - i) / n; add(i + 1, j); add(i - 1, j); add(i, j + 1); add(i, j - 1); }
    for (let q = 0; q < n * m; q++) if (!ok[q] && st[q] !== GONE) { out.push([q % n, (q - q % n) / n, st[q]]); st[q] = GONE; }
  }
  get gone() { let k = 0; for (const v of this.st) if (v === GONE) k++; return k / this.st.length; }
  /* the picture of it, as lists of corners per material. put(s, z, t): from the panel into the world */
  build(L) {
    const { n, m, cs, cz, half: H, skin: D, st } = this, face = (k, P, N, uv, lu) => { const o = L[k] ||= { p: [], n: [], u: [], l: [], i: [] }, b = o.p.length / 3; for (let q = 0; q < 4; q++) { const v = this.put(...P[q]); o.p.push(v[0], v[1], v[2]); o.n.push(...N); o.u.push(...uv(P[q])); o.l.push(...lu(P[q])); } o.i.push(b, b + 1, b + 2, b, b + 2, b + 3); };
    const uvs = this.uv || (p => [(this.lo + p[0]) / 2, (3 - p[1]) / 3]), dir = (a, b, c) => { const o = this.put(0, 0, 0), q = this.put(a, b, c); const v = [q[0] - o[0], q[1] - o[1], q[2] - o[2]], l = Math.hypot(...v); return v.map(x => x / l); }, turned = this.flip;
    const quad = (k, P, N, uv, lu) => face(k, turned ? [P[0], P[3], P[2], P[1]] : P, N, uv, lu);
    for (const side of [0, 1]) {
      const style = this.sty[side]; if (style < 0 && !this.bare) continue; const t = side ? H : -H, bit = side ? 2 : 1, lu = this.light(side), N = dir(0, 0, side ? 1 : -1), in_ = side ? t - D : t + D;
      const R = ([i, j, w, h], tt) => { const a = i * cs, b = (i + w) * cs, c = j * cz, d = (j + h) * cz; return side ? [[b, c, tt], [a, c, tt], [a, d, tt], [b, d, tt]] : [[a, c, tt], [b, c, tt], [b, d, tt], [a, d, tt]]; };
      if (!this.bare) for (const r of blocks(n, m, (i, j) => !(st[j * n + i] & bit))) quad(style, R(r, t), N, uvs, lu);
      for (const r of blocks(n, m, (i, j) => { const v = st[j * n + i]; return v & bit && v !== GONE; })) quad(this.gut, R(r, in_), N, uvs, lu);
      if (!this.hits) continue;
      /* the edges of the holes: plaster outside, broken wood inside */
      const rim = (i, j, di, dj, t0, t1, k) => { const a = (i + (di > 0 ? 1 : 0)) * cs, c = (j + (dj > 0 ? 1 : 0)) * cz, Nn = dir(di, dj, 0); let P = di ? [[a, c, t0], [a, c, t1], [a, c + cz, t1], [a, c + cz, t0]] : [[a, c, t0], [a + cs, c, t0], [a + cs, c, t1], [a, c, t1]]; const e = [0, 1, 2].map(x => P[1][x] - P[0][x]), f = [0, 1, 2].map(x => P[3][x] - P[0][x]), cr = di ? (e[1] * f[2] - e[2] * f[1]) * di : (e[2] * f[0] - e[0] * f[2]) * dj; if (cr > 0) P = [P[0], P[3], P[2], P[1]]; quad(k, P, Nn, p => [(p[0] + p[2]) * 2.2, (p[1] + p[2]) * 2.2], lu); };
      for (let q = 0; q < n * m; q++) { const v = st[q]; if (v === GONE) continue; const i = q % n, j = (q - i) / n; for (const [di, dj] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const w = this.is(i + di, j + dj); if (w < 0) continue; if (!(v & bit) && w & bit) rim(i, j, di, dj, t, in_, this.edge); if (w === GONE) rim(i, j, di, dj, in_, 0, this.core); } }
    }
  }
}
/* several shapes as one, so the headset draws them in one go */
function oneMesh(L) { const G = new T.BufferGeometry(), I = []; let o = 0; for (const g of L) { for (const i of g.index.array) I.push(i + o); o += g.attributes.position.count; } for (const k of ['position', 'normal', 'uv']) { const n = L[0].attributes[k].itemSize, a = new Float32Array(o * n); let at = 0; for (const g of L) { a.set(g.attributes[k].array, at); at += g.attributes[k].array.length; } G.setAttribute(k, new T.BufferAttribute(a, n)); } G.setIndex(I); return G; }
class Vox {
  constructor(g, A, light) {
    this.g = g; this.A = A; if (!light) return; const d = A.data; this.group = new T.Group(); A.group.add(this.group); light.flipY = false; light.channel = 1; light.colorSpace = T.SRGBColorSpace; light.anisotropy = 4;
    this.mats = WSTYLE.map((n, i) => { const m = new T.MeshStandardMaterial({ roughness: i === 5 ? .55 : i > 2 ? .95 : .72, lightMap: i === 5 ? null : light }); m.normalScale.set(1, -1); g.texture(n, true).then(t => { m.map = t; m.needsUpdate = true; A.pics.add(t); }); g.texture(n + '_n').then(t => { m.normalMap = t; m.needsUpdate = true; A.pics.add(t); }); if (i < 5) A.lit.push(m); return m; }); A.pics.add(light); this.mats[5].envMapIntensity = .9;
    this.wood = this.mats[4].clone(); const den = d.dens; this.base = A.boxes.slice(); this.jobs = new Set(); this.fly = []; this.puffs = [];
    this.walls = d.walls.map(([ax, at, lo, n, a, b, ua, ub, holes], id) => {
      const w = new Panel({ id, ax, at, lo, n, m: 24, cs: CELL, cz: CELL, half: a < 0 || b < 0 ? 0 : WALLT, skin: SKIN, sty: [a, b], gut: 3, edge: 4, core: 4, hard: a < 0 || b < 0, flip: false, put: ax ? (s, z, t) => [at + t, z, -(lo + s)] : (s, z, t) => [lo + s, z, -(at + t)], light: side => { const [x, y] = side ? ub : ua; return p => [x / d.size + p[0] * den, y / d.size + (3 - p[1]) * den]; } });
      w.flip = !!ax; w.holes = holes; w.mid = V(...w.put(n * CELL / 2, 1.5, 0)); w.len = n * CELL; return w;
    });
    this.doors = d.doors.map(([ax, at, c, wd, h, hinge, ang], id) => {
      const o = new T.Group(), k = new Panel({ id, door: true, n: 8, m: 16, cs: wd / 8, cz: h / 16, half: .022, skin: .008, sty: [5, 5], gut: 4, edge: 4, core: 4, put: (s, z, t) => [s, z, -t], light: () => () => [0, 0], uv: p => [p[0] / wd, 1 - p[1] / h] });
      /* the hinge is at one end; the door swings around it */
      const m = ax ? V(at, .012, -c) : V(c, .012, -at), along = ax ? V(0, 0, -1) : V(1, 0, 0); k.c = m.clone(); k.along = along; k.w = wd; k.h = h; o.position.copy(m).addScaledVector(along, -hinge * wd / 2); k.yaw0 = Math.atan2(-along.z * hinge, along.x * hinge); k.o = o; k.ax = ax; k.at = at; k.pos = c; k.nz = ax ? V(1, 0, 0) : V(0, 0, 1); k.rest = ang * (id % 2 ? 1 : -1); k.a = k.to = k.rest; this.group.add(o);
      const kn = new T.Group(); { const b = new T.Mesh(Vox.knob ||= oneMesh([-1, 1].flatMap(s => [new T.SphereGeometry(.030, 12, 8).translate(0, 0, s * .062), new T.CylinderGeometry(.011, .018, .05, 8).rotateX(Math.PI / 2).translate(0, 0, s * .042)])), this.brass ||= new T.MeshStandardMaterial({ color: 0xb98a3a, metalness: .9, roughness: .3 })); b.position.set(wd - .085, .98, 0); kn.add(b); } o.add(kn); k.kn = kn; o.rotation.y = k.yaw0 + k.a; return k;
    });
    this.gear(); this.reset();
  }
  /* crumbs and dust */
  gear() {
    this.bits = new T.InstancedMesh(new T.BoxGeometry(1, 1, 1), new T.MeshStandardMaterial({ roughness: .9 }), 320); this.bits.frustumCulled = false; this.bits.count = 0; for (let i = 0; i < 320; i++) this.bits.setColorAt(i, new T.Color(1, 1, 1)); this.group.add(this.bits);
    { const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'); for (let i = 0; i < 26; i++) { const a = i * 2.4, r = 30 * Math.sqrt(i / 26), q = x.createRadialGradient(64 + Math.cos(a) * r, 64 + Math.sin(a) * r, 0, 64 + Math.cos(a) * r, 64 + Math.sin(a) * r, 24); q.addColorStop(0, 'rgba(210,196,170,.16)'); q.addColorStop(1, 'rgba(210,196,170,0)'); x.fillStyle = q; x.fillRect(0, 0, 128, 128); } this.dustT = new T.CanvasTexture(c); }
  }
  /* everything whole again */
  reset() {
    for (const w of this.walls) { w.st.fill(0); w.hits = 0; for (const [i, k, h] of w.holes) for (let j = 0; j < h; j++) w.st.fill(GONE, j * w.n + i, j * w.n + i + k); } for (const d of this.doors) { d.st.fill(0); d.hits = 0; d.a = d.to = d.rest; d.o.rotation.y = d.yaw0 + d.a; d.kn.visible = d.o.visible = true; this.drawDoor(d); }
    this.fly = []; this.bits.count = 0; this.puffs.forEach(p => p.o.removeFromParent()); this.puffs = []; const C = new Map(); for (const w of this.walls) { const k = Math.floor((w.mid.x + 18) / 9.01) + ',' + Math.floor((w.mid.z + 15) / 7.51); if (!C.has(k)) C.set(k, []); C.get(k).push(w); w.key = k; } this.chunks = C; for (const k of C.keys()) this.draw(k); for (const w of this.walls) this.solid(w); for (const d of this.doors) this.solid(d); this.shut();
  }
  mesh(L, old, parent) {
    if (old) { old.geometry.dispose(); old.removeFromParent(); } const G = new T.BufferGeometry(), K = Object.keys(L), nv = K.reduce((s, k) => s + L[k].p.length / 3, 0); if (!nv) return null; const p = new Float32Array(nv * 3), n = new Float32Array(nv * 3), u = new Float32Array(nv * 2), l = new Float32Array(nv * 2), I = []; let o = 0; const M = []; K.forEach((k, i) => { const q = L[k]; p.set(q.p, o * 3); n.set(q.n, o * 3); u.set(q.u, o * 2); l.set(q.l, o * 2); const s = I.length; for (const x of q.i) I.push(x + o); G.addGroup(s, I.length - s, i); M.push(this.mats[k]); o += q.p.length / 3; });
    G.setAttribute('position', new T.BufferAttribute(p, 3)); G.setAttribute('normal', new T.BufferAttribute(n, 3)); G.setAttribute('uv', new T.BufferAttribute(u, 2)); G.setAttribute('uv1', new T.BufferAttribute(l, 2)); G.setIndex(I); G.computeBoundingSphere(); const m = new T.Mesh(G, M); parent.add(m); return m;
  }
  draw(key) { const L = {}; for (const w of this.chunks.get(key)) w.build(L); (this.shown ||= new Map()).set(key, this.mesh(L, this.shown.get(key), this.group)); }
  drawDoor(d) { const L = {}; for (const k of [5, 4]) L[k] = { p: [], n: [], u: [], l: [], i: [] }; d.build(L); if (!L[4].p.length) delete L[4]; if (!L[5].p.length) delete L[5]; const M = this.mats[4]; this.mats[4] = this.splint ||= new T.MeshStandardMaterial({ color: 0x8a5c34, roughness: .95 }); d.view = this.mesh(L, d.view, d.o); this.mats[4] = M; const k = Math.floor((d.w - .085) / d.cs), r = Math.floor(.98 / d.cz); d.kn.visible = d.is(k, r) !== GONE; }
  solid(w) {
    if (w.door) { w.boxes = Math.abs(w.a) > .35 ? [] : blocks(w.n, w.m, (i, j) => w.st[j * w.n + i] !== GONE).map(([i, j, k, h]) => { const e = s => w.o.position.clone().add(V(Math.cos(w.yaw0) * s, 0, -Math.sin(w.yaw0) * s)), p = e(i * w.cs), q = e((i + k) * w.cs), t = w.nz.clone().multiplyScalar(.035); return { a: V(Math.min(p.x, q.x), .012 + j * w.cz, Math.min(p.z, q.z)).sub(t), b: V(Math.max(p.x, q.x), .012 + (j + h) * w.cz, Math.max(p.z, q.z)).add(t), step: false, vox: w }; }); return; }
    if (w.hard) { w.boxes = []; return; }
    w.boxes = blocks(w.n, w.m, (i, j) => w.st[j * w.n + i] !== GONE).map(([i, j, k, h]) => { const p = w.put(i * CELL, j * CELL, -WALLT), q = w.put((i + k) * CELL, (j + h) * CELL, WALLT); return { a: V(Math.min(p[0], q[0]), p[1], Math.min(p[2], q[2])), b: V(Math.max(p[0], q[0]), q[1], Math.max(p[2], q[2])), step: false, vox: w }; });
  }
  shut() { const B = this.A.boxes; B.length = 0; B.push(...this.base); for (const w of this.walls) B.push(...w.boxes); for (const d of this.doors) B.push(...d.boxes); B.grid = null; }
  /* what somebody's fist meets between p and q: { w, s, z, side, p } */
  hit(p, q) {
    let best = null, bd = 1; const d = q.clone().sub(p); for (const o of this.A.boxes) { if (!o.vox) continue; let t0 = 0, t1 = 1; for (const k of ['x', 'y', 'z']) { if (Math.abs(d[k]) < 1e-6) { if (p[k] < o.a[k] || p[k] > o.b[k]) t1 = -1; continue; } const m = (o.a[k] - p[k]) / d[k], n = (o.b[k] - p[k]) / d[k]; t0 = Math.max(t0, Math.min(m, n)); t1 = Math.min(t1, Math.max(m, n)); } if (t0 <= t1 && t0 < bd) { bd = t0; best = o.vox; } }
    return best && { w: best, p: p.clone().addScaledVector(d, bd), ...this.on(best, p.clone().addScaledVector(d, bd), p) };
  }
  /* a point in the panel's own measures. from: the side it is looked at from */
  on(w, at, from) { if (w.door) { const r = at.clone().sub(w.o.position), y = w.yaw0 + w.a, s = r.x * Math.cos(y) - r.z * Math.sin(y), f = from.clone().sub(w.o.position), t = -(f.x * Math.sin(y) + f.z * Math.cos(y)); return { s, z: r.y, side: t > 0 ? 1 : 0 }; } const u = w.ax ? -at.z - w.lo : at.x - w.lo, t = w.ax ? from.x - w.at : -from.z - w.at; return { s: u, z: at.y, side: t > 0 ? 1 : 0 }; }
  /* a door, or a bit of wall that has been hit before: an arm fits through that */
  weak(h) { return h.w.door || h.w.is(Math.floor(h.s / h.w.cs), Math.floor(h.z / h.w.cz)) > 0; }
  code(w) { return w.door ? w.id + 200 : w.id; }
  of(n) { return n >= 200 ? this.doors[n - 200] : this.walls[n]; }
  /* somebody hit a wall. v: [which, along, height, side, how wide, how deep]. quiet: no noise or flying pieces, for people who come in late */
  smash(v, quiet) {
    const w = this.of(v[0]), g = this.g; if (!w || w.hard) return 0; if (w.door && v[5] === 4 && w.gone < .7) this.spare(w); const out = w.smash(v[1], v[2], v[3], v[4], v[5]); if (!out.length) return 0; const through = out.filter(([i, j]) => w.is(i, j) === GONE).length; if (w.door) { if (w.gone > .62) { for (const [i, j] of blocks(w.n, w.m, (i, j) => w.is(i, j) !== GONE).flatMap(([i, j, a, b]) => [...Array(a * b).keys()].map(k => [i + k % a, j + Math.floor(k / a)]))) { out.push([i, j, 0]); w.st[j * w.n + i] = GONE; } } }
    if (quiet) { this.late = true; return out.length; } this.jobs.add(w); this.solid(w); this.shut(); const at = (i, j) => w.door ? w.o.localToWorld(V((i + .5) * w.cs, (j + .5) * w.cz, 0)) : V(...w.put((i + .5) * CELL, (j + .5) * CELL, v[3] ? .08 : -.08)), n = w.door ? w.nz.clone().applyAxisAngle(UP, w.a).multiplyScalar(v[3] ? -1 : 1) : V(...w.put(0, 0, v[3] ? 1 : -1)).sub(V(...w.put(0, 0, 0))).normalize(), c = at(v[1] / w.cs - .5, v[2] / w.cz - .5);
    const COL = [0x7a2a24, 0x4c6a40, 0x52587c], out2 = out.length > 34 ? out.filter(() => Math.random() < 34 / out.length) : out; for (const [i, j, was] of out2) { const p = at(i, j), full = w.is(i, j) === GONE, dir = n.clone().multiplyScalar(full && Math.random() < .6 ? -1 : 1); for (let k = full ? 2 : 1; k--;) this.toss(p.clone().add(V(Math.random() - .5, Math.random() - .5, Math.random() - .5).multiplyScalar(.1)), dir.multiplyScalar(1 + Math.random() * 2.4).add(V(Math.random() - .5, Math.random() * 1.6, Math.random() - .5)), w.door ? 0x5a3418 : was & (v[3] ? 2 : 1) ? 0x8a6a44 : !w.tone && Math.random() < .45 ? COL[w.sty[v[3]]] : 0xb8ac96, w.door || was ? [.03, .02 + Math.random() * .09, .03] : [.02 + Math.random() * .05, .02 + Math.random() * .06, .02]); }
    this.puff(c, .5 + out.length * .02); g.sound.thud(c, 5, w.door ? 190 : 90, .3); g.sound.thud(c, 3, 1500, .12, 'bandpass'); if (through) { g.sound.crack(c); g.sound.thud(c, 3.5, 420, .35, 'bandpass'); } return out.length;
  }
  /* the door as it is now, to be carried around */
  spare(d) { d.o.updateMatrixWorld(true); const o = d.o.clone(true), G = new T.Group(); o.visible = true; o.position.set(-d.w / 2, -d.h / 2, 0); o.rotation.set(0, 0, 0); o.traverse(m => { if (m.isMesh) { m.geometry = m.geometry.clone(); m.renderOrder = 3; m.frustumCulled = false; } }); G.add(o); G.position.copy(d.o.localToWorld(V(d.w / 2, d.h / 2, 0))); G.quaternion.copy(d.o.getWorldQuaternion(Q())); d.off = G; }
  /* a lot of old hits at once */
  replay(L) { for (const v of L) this.smash(v, true); for (const w of this.walls) if (w.hits) { this.jobs.add(w); this.solid(w); } for (const d of this.doors) if (d.hits) { this.jobs.add(d); this.solid(d); } this.shut(); }
  toss(p, v, col, size) { if (this.fly.length >= 320) this.fly.shift(); this.fly.push({ p, v, col, size, q: new T.Quaternion().random(), w: V(Math.random() - .5, Math.random() - .5, Math.random() - .5).multiplyScalar(14), t: 9 + Math.random() * 5 }); this.recol = true; }
  puff(p, s) { const o = new T.Sprite(new T.SpriteMaterial({ map: this.dustT, transparent: true, depthWrite: false, opacity: .7, color: 0x8a7f6c })); o.position.copy(p); this.group.add(o); this.puffs.push({ o, t: 0, s }); if (this.puffs.length > 10) { const q = this.puffs.shift(); q.o.removeFromParent(); q.o.material.dispose(); } }
  /* doors: to is the angle it swings to */
  swing(id, to) { const d = this.doors[id]; if (!d || d.gone >= 1 || d.mine > performance.now()) return; const far = Math.abs(to - d.to); d.to = to; if (far < .3) return; const p = d.c.clone().setY(1); this.g.sound.thud(p, 1.6, to ? 700 : 260, .15, 'bandpass'); this.g.sound.tone(p, 210 + Math.random() * 90, .5, .10, 'sawtooth', .05, 330 + Math.random() * 120); }
  nearDoor(p, r = 1.1) { let b = null, bd = r; for (const d of this.doors) { const l = Math.hypot(d.c.x - p.x, d.c.z - p.z); if (l < bd) { bd = l; b = d; } } return b; }
  /* a hand on a door. S: which hand. held: it holds on to the door, otherwise it only pushes. Gives back how far the hand is from the wood, or nothing */
  push(d, p, S, held) {
    const y0 = d.o.position.y, r = p.clone().sub(d.o.position), s = Math.hypot(r.x, r.z), wrap = v => Math.atan2(Math.sin(v), Math.cos(v)); if (d.gone > .8 || !held && (s > d.w + .10 || s < .12) || p.y < y0 - .1 || p.y > y0 + d.h + .15) return null; const rel = wrap(Math.atan2(-r.z, r.x) - d.yaw0), off = wrap(rel - d.a), far = s * Math.sin(off), K = d.near ||= {}; let to = null;
    if (held) { K[S] ||= { side: Math.sign(far) || 1, off: T.MathUtils.clamp(off, -.25, .25) }; if (K[S].off === undefined) K[S].off = T.MathUtils.clamp(off, -.25, .25); to = rel - K[S].off; } else { if (Math.abs(off) > 1.2) { delete K[S]; return null; } const was = K[S]; if (Math.abs(far) > .09 && (!was || was.side === Math.sign(far))) { K[S] = { side: Math.sign(far) }; return Math.abs(far) < .2 ? Math.abs(far) : null; } const side = was?.side ?? (Math.sign(far) || 1); K[S] = { side }; const want = rel - side * Math.asin(Math.min(1, .075 / Math.max(.12, s))); if ((want - d.a) * -side <= 0) return Math.abs(far); to = want; }
    to = T.MathUtils.clamp(to, -1.75, 1.75); const step = T.MathUtils.clamp(to - d.a, -.35, .35), was = Math.abs(d.a) > .35, still = Math.abs(d.a) < .02; d.a += step; d.to = d.a; d.v = step; d.o.rotation.y = d.yaw0 + d.a; d.mine = performance.now() + 300; if (was !== Math.abs(d.a) > .35) { this.solid(d); this.shut(); } if (still && Math.abs(step) > .01 || Math.random() < Math.abs(step) * .8) this.g.sound.tone(p, 200 + Math.random() * 120, .25, .07, 'sawtooth', 0, 300 + Math.random() * 100); return Math.abs(far);
  }
  /* which way a door opens away from p */
  away(d, p) { const y = d.yaw0, t = -((p.x - d.o.position.x) * Math.sin(y) + (p.z - d.o.position.z) * Math.cos(y)); return t > 0 ? -1.75 : 1.75; }
  tick(dt) {
    const g = this.g; if (this.jobs.size) { const K = new Set(); for (const w of this.jobs) w.door ? this.drawDoor(w) : K.add(w.key); for (const k of K) this.draw(k); this.jobs.clear(); }
    let moved = false; for (const d of this.doors) { const near = d.c.distanceToSquared(g.head) < 420; d.o.visible = near && d.gone < 1; if (d.a === d.to) continue; const was = Math.abs(d.a) > .35, e = d.to - d.a; d.a += Math.sign(e) * Math.min(Math.abs(e), dt * (d.to ? 4.6 : 5.5)); d.o.rotation.y = d.yaw0 + d.a; if (was !== Math.abs(d.a) > .35 || d.a === d.to) { this.solid(d); moved = true; } if (d.a === d.to && !d.to) g.sound.thud(d.c, 3, 130, .22); } if (moved) this.shut();
    const env = g.probe(g.head); for (const m of [this.mats[5], this.splint, this.brass, this.bits.material]) if (m && m.envMap !== env) { const had = m.envMap; m.envMap = env; if (!had) m.needsUpdate = true; }
    if (this.fly.length) { const M = this.M ||= new T.Matrix4(), c = new T.Color(), s = V(); this.fly = this.fly.filter(b => (b.t -= dt) > 0); this.fly.forEach((b, i) => { const f = .012; if (!b.still) { b.v.y -= 9 * dt; b.p.addScaledVector(b.v, dt); const l = b.w.length(); if (l > .1) b.q.premultiply(Q().setFromAxisAngle(b.w.clone().divideScalar(l), l * dt)); if (b.p.y < f + b.size[0] / 2) { b.p.y = f + b.size[0] / 2; b.v.multiplyScalar(.42).y *= -.6; b.w.multiplyScalar(.4); if (Math.abs(b.v.y) < .35) b.still = true; } } s.set(...b.size).multiplyScalar(Math.min(1, b.t)); M.compose(b.p, b.q, s); this.bits.setMatrixAt(i, M); this.bits.setColorAt(i, c.setHex(b.col)); }); this.bits.count = this.fly.length; this.bits.instanceMatrix.needsUpdate = this.bits.instanceColor.needsUpdate = true; } else this.bits.count = 0;
    this.puffs = this.puffs.filter(p => { p.t += dt; const k = p.t / 1.3; if (k >= 1) { p.o.removeFromParent(); p.o.material.dispose(); return false; } p.o.scale.setScalar(p.s * (1 + k * 2.2)); p.o.material.opacity = .55 * (1 - k); p.o.position.y += dt * .12; return true; });
  }
}
