/* Walls that break in every other building. The walls of those places are part of one big model, so a wall is only cut into little blocks at the moment
   somebody hits it for the first time: its own triangles are taken out of the big model, cut along the blocks, and keep their picture and their light. */
class Rubble extends Vox {
  constructor(g, A) {
    super(g, A); this.group = new T.Group(); A.group.add(this.group); this.doors = []; this.jobs = new Set(); this.fly = []; this.puffs = []; this.took = []; this.gear();
    this.mats = [, , , 'lath', 'crumb'].map(n => { const m = new T.MeshStandardMaterial({ roughness: .95 }); m.normalScale.set(1, -1); g.texture(n, true).then(t => { m.map = m.emissiveMap = t; m.emissive.setHex(0x2c2c2c); m.needsUpdate = true; }); g.texture(n + '_n').then(t => { m.normalMap = t; m.needsUpdate = true; }); return m; });
    this.walls = []; for (const o of [...A.boxes]) {
      const dx = o.b.x - o.a.x, dz = o.b.z - o.a.z, h = o.b.y - o.a.y, thin = Math.min(dx, dz), long = Math.max(dx, dz); if (o.step || o.net || thin > .46 || long < .5 || long > 45 || h < 1.7 || thin === long) continue;
      const ax = dx < dz ? 1 : 0, n = Math.max(3, Math.round(long / CELL)), tall = Math.min(h, 3), m = Math.max(6, Math.round(tall / CELL)), y0 = o.a.y, H = thin / 2, at = ax ? (o.a.x + o.b.x) / 2 : -(o.a.z + o.b.z) / 2, lo = ax ? -o.b.z : o.a.x;
      const w = new Panel({ id: this.walls.length, ax, at, lo, n, m, cs: long / n, cz: tall / m, half: H, skin: Math.min(.05, H * .5), sty: [-1, -1], bare: true, gut: 3, edge: 4, core: 4, tone: 0xb8ac96, put: ax ? (s, z, t) => [at + t, y0 + z, -(lo + s)] : (s, z, t) => [lo + s, y0 + z, -(at + t)], light: () => () => [0, 0] });
      w.flip = !!ax; w.y0 = y0; w.top = o.b.y; w.len = long; w.box0 = o; w.boxes = [o]; w.mid = V(...w.put(long / 2, Math.min(1.5, tall / 2), 0)); w.key = w; o.vox = w; this.walls.push(w);
    }
  }
  on(w, at, from) { const u = w.ax ? -at.z - w.lo : at.x - w.lo, t = w.ax ? from.x - w.at : -from.z - w.at; return { s: u, z: at.y - w.y0, side: t > 0 ? 1 : 0 }; }
  /* can this spot be broken at all? The walls around the whole building cannot */
  can(h) { this.open(h.w); return !h.w.no[Math.min(h.w.m - 1, Math.max(0, Math.floor(h.z / h.w.cz))) * h.w.n + Math.min(h.w.n - 1, Math.max(0, Math.floor(h.s / h.w.cs)))]; }
  /* is there a room here? */
  inside(p, y) { const N = NAV[Object.keys(this.g.areas).find(k => this.g.areas[k] === this.A)]; if (!N) return true; for (const n of N.n) if (Math.abs(n.y - y) < 1.3 && Math.hypot(n.x - p.x, n.z - p.z) < 5 && World.see(V(n.x, p.y, n.z), p, 0)) return true; return false; }
  open(w) {
    if (w.no) return; w.no = new Uint8Array(w.n * w.m); const keep = World.boxes; World.boxes = this.A.boxes; const step = 4; for (let i = 0; i < w.n; i += step) { const s = Math.min(w.n - .5, i + step / 2) * w.cs, bad = [-1, 1].some(k => { const p = V(...w.put(s, Math.min(1.1, w.m * w.cz * .5), k * (w.half + .30))); return !this.inside(p, w.y0); }); if (bad) for (let k = i; k < Math.min(w.n, i + step); k++) for (let j = 0; j < w.m; j++) w.no[j * w.n + k] = 1; } World.boxes = keep; if (w.no.every(v => v)) return; this.lift(w);
  }
  /* where every triangle of the building is, worked out once: finding the ones of a wall is then quick */
  corners(o) { const M = this.flat_ ||= new Map(); let F = M.get(o); if (F) return F; const I = o.geometry.index, P = o.geometry.attributes.position, v = V(); F = new Float32Array(I.count * 3); for (let i = 0; i < I.count; i++) v.fromBufferAttribute(P, I.getX(i)).applyMatrix4(o.matrixWorld).toArray(F, i * 3); M.set(o, F); return F; }
  /* before the round starts: a little of that work every frame */
  warm() { if (this.warmed) return; const T0 = performance.now(); if (!this.todo) { this.A.group.updateMatrixWorld(true); this.todo = []; this.A.group.traverse(o => { if (o.isMesh && o.geometry.index && !Array.isArray(o.material) && o.parent !== this.group && !o.isInstancedMesh && !this.flat_?.has(o)) this.todo.push(o); }); } while (this.todo.length && performance.now() - T0 < 1.5) this.corners(this.todo.pop()); if (!this.todo.length) this.warmed = true; }
  /* take this wall's own triangles out of the building and cut them up */
  lift(w) {
    const lenS = w.n * w.cs, lenZ = w.m * w.cz, H = w.half + .06, sOf = p => w.ax ? -p[2] - w.lo : p[0] - w.lo, tOf = p => w.ax ? p[0] - w.at : -p[2] - w.at, box = new T.Box3(), v = V(); w.boxes.concat(w.box0).forEach(b => { box.expandByPoint(b.a); box.expandByPoint(b.b); }); box.expandByScalar(.07); w.took = []; w.skins = [];
    const meshes = []; this.A.group.updateMatrixWorld(true); this.A.group.traverse(o => { if (o.isMesh && o.geometry.index && !Array.isArray(o.material) && o.parent !== this.group && !o.isInstancedMesh) meshes.push(o); });
    for (const o of meshes) {
      const G = o.geometry, A = G.attributes; if (!G.boundingBox) G.computeBoundingBox(); if (!G.boundingBox.clone().applyMatrix4(o.matrixWorld).intersectsBox(box)) continue; const I = G.index, P = A.position, names = Object.keys(A).filter(k => k !== 'tangent'), sizes = names.map(k => A[k].itemSize), W = 3 + names.reduce((s, k, i) => s + (k === 'position' ? 0 : sizes[i]), 0), nm = new T.Matrix3().getNormalMatrix(o.matrixWorld), cells = new Map(), rest = [];
      const get = i => { const out = [...v.fromBufferAttribute(P, i).applyMatrix4(o.matrixWorld).toArray()]; for (const k of names) { if (k === 'position') continue; if (k === 'normal') out.push(...v.fromBufferAttribute(A.normal, i).applyMatrix3(nm).normalize().toArray()); else for (let j = 0; j < A[k].itemSize; j++) out.push(A[k].getComponent(i, j)); } return out; };
      const cut = (L, f, c) => { const lo = [], hi = []; for (let i = 0; i < L.length; i++) { const a = L[i], b = L[(i + 1) % L.length], x = f(a) - c, y = f(b) - c; (x <= 0 ? lo : hi).push(a); if (x === 0) hi.push(a); if (x < 0 && y > 0 || x > 0 && y < 0) { const t = x / (x - y), m = a.map((q, j) => q + (b[j] - q) * t); lo.push(m); hi.push(m); } } return [lo.length > 2 ? lo : null, hi.length > 2 ? hi : null]; }, zOf = p => p[1] - w.y0;
      let used = false; const F = this.corners(o), ix = w.ax ? 0 : 2, sg = w.ax ? 1 : -1; for (let i = 0; i < I.count; i += 3) {
        const e = i * 3; if (Math.abs(sg * F[e + ix] - w.at) > H || Math.abs(sg * F[e + 3 + ix] - w.at) > H || Math.abs(sg * F[e + 6 + ix] - w.at) > H) continue;
        const a = I.getX(i), b = I.getX(i + 1), c = I.getX(i + 2); if (a === b || b === c) continue; let out = false, s0 = 1e9, s1 = -1e9, z0 = 1e9, z1 = -1e9; for (let q = 0; q < 9; q += 3) { const p = [F[e + q], F[e + q + 1], F[e + q + 2]], s = sOf(p), z = zOf(p); s0 = Math.min(s0, s); s1 = Math.max(s1, s); z0 = Math.min(z0, z); z1 = Math.max(z1, z); } if (out || s1 < .001 || s0 > lenS - .001 || z1 < .001 || z0 > lenZ - .001) continue;
        w.took.push([I, i, a, b, c]); I.setX(i + 1, a); I.setX(i + 2, a); used = true; let L = [a, b, c].map(get), r;
        for (const [f, c0, up] of [[sOf, 0, 0], [sOf, lenS, 1], [zOf, 0, 0], [zOf, lenZ, 1]]) { if (!L) break; r = cut(L, f, c0); const o_ = up ? r[1] : r[0]; if (o_) rest.push(o_); L = up ? r[0] : r[1]; }
        for (let x = Math.max(0, Math.floor(s0 / w.cs)); L && x < w.n; x++) { r = cut(L, sOf, (x + 1) * w.cs); let C = r[0]; L = r[1]; for (let y = Math.max(0, Math.floor(z0 / w.cz)); C && y < w.m; y++) { r = cut(C, zOf, (y + 1) * w.cz); C = r[1]; if (r[0]) { const t = r[0].reduce((s, q) => s + tOf(q), 0) / r[0].length, k = (y * w.n + x) * 2 + (t > 0 ? 1 : 0); if (!cells.has(k)) cells.set(k, []); cells.get(k).push(r[0]); } } }
      }
      if (!used) continue; I.needsUpdate = true; const V_ = [], N_ = new T.BufferGeometry(), idx = new Map(), put = L => { const b = V_.length, t = []; V_.push(...L); for (let i = 1; i + 1 < L.length; i++) t.push(b, b + i, b + i + 1); return t; }; const always = rest.flatMap(put); for (const [k, L] of cells) idx.set(k, L.flatMap(put)); let off = 3; names.forEach((k, i) => { const z = sizes[i], arr = new Float32Array(V_.length * z), at = k === 'position' ? 0 : off; if (k !== 'position') off += z; V_.forEach((q, j) => { for (let e = 0; e < z; e++) arr[j * z + e] = q[at + e]; }); N_.setAttribute(k, new T.BufferAttribute(arr, z)); }); void W;
      N_.setIndex([...always, ...[...idx.values()].flat()]); N_.computeBoundingSphere(); N_.computeBoundingBox(); const mesh = new T.Mesh(N_, o.material); mesh.renderOrder = o.renderOrder; this.group.add(mesh); w.skins.push({ mesh, always, idx });
    }
  }
  smash(v, quiet) { const w = this.walls[v[0]]; if (!w) return 0; this.open(w); if (!w.skins) { if (!quiet) this.g.sound.thud(V(...w.put(v[1], v[2], 0)), 4, 80, .25); return 0; } return super.smash(v, quiet); }
  draw(w) { for (const s of w.skins) { const out = s.always.slice(); for (const [k, t] of s.idx) { const q = k >> 1, bit = k & 1 ? 2 : 1; if (w.st[q] !== GONE && !(w.st[q] & bit)) out.push(...t); } s.mesh.geometry.setIndex(out); } const L = {}; w.build(L); w.view = this.mesh(L, w.view, this.group); }
  solid(w) {
    const B = this.A.boxes, old = new Set(w.boxes); let k = 0; for (let i = 0; i < B.length; i++) if (!old.has(B[i])) B[k++] = B[i]; B.length = k; const H = w.half, make = (s0, s1, z0, z1) => { const p = w.put(s0, z0, -H), q = w.put(s1, z1, H); return { a: V(Math.min(p[0], q[0]), p[1], Math.min(p[2], q[2])), b: V(Math.max(p[0], q[0]), q[1], Math.max(p[2], q[2])), step: false, vox: w }; };
    w.boxes = blocks(w.n, w.m, (i, j) => w.st[j * w.n + i] !== GONE).map(([i, j, a, h]) => make(i * w.cs, (i + a) * w.cs, j * w.cz, (j + h) * w.cz)); const t = w.m * w.cz; if (w.top - w.y0 > t + .02) w.boxes.push(make(0, w.len, t, w.top - w.y0)); B.push(...w.boxes); B.grid = null;
  }
  shut() {}
  /* the building is whole again */
  reset() {
    const B = this.A.boxes; for (const w of this.walls || []) { if (!w.hits && !w.skins) continue; w.st.fill(0); w.hits = 0; const old = new Set(w.boxes); let k = 0; for (let i = 0; i < B.length; i++) if (!old.has(B[i])) B[k++] = B[i]; B.length = k; w.boxes = [w.box0]; B.push(w.box0); B.grid = null; if (w.view) { w.view.geometry.dispose(); w.view.removeFromParent(); w.view = null; } if (w.skins) { for (const s of w.skins) { s.mesh.geometry.dispose(); s.mesh.removeFromParent(); } for (const [I, i, a, b, c] of w.took) { I.setX(i, a); I.setX(i + 1, b); I.setX(i + 2, c); I.needsUpdate = true; } w.skins = null; w.no = null; } }
    this.jobs?.clear(); this.fly = []; if (this.bits) this.bits.count = 0; this.puffs?.forEach(p => p.o.removeFromParent()); this.puffs = [];
  }
}
