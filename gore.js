/* Everything wet. The pieces are modeled in Blender (art/gore.py); this file only moves them.
   Meat and bones fall, tumble, bounce off the room and each other, and roll when a hand hits them. Drops fly, stretch, and leave a splat on
   whatever they land on: floor, wall or ceiling. Strings and thread ends hang and swing. Pools spread slowly. */
const MEAT = ['meat0', 'meat1', 'meat2', 'meat3', 'bone0', 'bone1'], SIZE = [.034, .031, .028, .023, .018, .013], FALL = 9.8;
class Gore {
  constructor(g) {
    this.g = g; const t = this.t = g.tpl.gore; t.updateMatrixWorld(true); this.bits = []; this.drops = []; this.strings = new Set(); this.next = {}; this.pools = []; this.fresh = []; this.hands = [];
    t.traverse(o => { if (o.isMesh && o.material.name === 'ape') this.meat = o.material; if (o.isMesh && o.material.name === 'blood') this.wet = o.material; });
    this.set = {}; for (const [n, max] of [...MEAT.map(n => [n, 12]), ['gut', 150], ['drop', 150], ['splat0', 60], ['splat1', 60], ['splat2', 60], ['pool0', 10]]) {
      const src = t.getObjectByName(n), wet = src.material === this.wet, m = wet ? this.wet.clone() : this.meat.clone(); if (!wet) this.dyeEach(m); const I = this.set[n] = new T.InstancedMesh(src.geometry, m, max); I.count = 0; I.visible = false; I.frustumCulled = false; I.renderOrder = 3; I.max = max; if (!wet) for (let i = 0; i < max; i++) I.setColorAt(i, new T.Color(-1, -1, -1)); g.scene.add(I); this.next[n] = 0;
    } this.kinds = ['']; this.kit = {}; this.last = ''; this.lastT = 0; this.M = new T.Matrix4(); this.O = new T.Matrix4().makeScale(0, 0, 0);
  }
  /* the cartoon bleeds ink and sausages, the sock monkey stuffing and yarn: the same pieces, modeled again in their own style (art/kits.py) */
  style(kind, tpl) {
    tpl.updateMatrixWorld(true); let m; tpl.traverse(o => { if (o.isMesh) m = o.material; }); this.kinds.push(kind); this.kit[kind] = { t: tpl, m };
    for (const [n, max] of [...MEAT.map(n => [n, 8]), ['gut', 70], ['drop', 110], ['splat0', 40], ['splat1', 40], ['splat2', 40], ['pool0', 6]]) { const I = this.set[kind + n] = new T.InstancedMesh(tpl.getObjectByName(n).geometry, m.clone(), max); I.count = 0; I.visible = false; I.frustumCulled = false; I.renderOrder = 3; I.max = max; this.g.scene.add(I); this.next[kind + n] = 0; }
  }
  /* which style: whoever bled last, for a moment */
  now() { return performance.now() - this.lastT < 2500 ? this.last : ''; }
  /* one draw for many pieces, each with the fur color of the grub it came off */
  dyeEach(m) { m.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <color_fragment>', '{ vec3 g=sqrt(diffuseColor.rgb); float k=smoothstep(.19,.25,(g.g-g.b)/max(g.r,.01))*step(0.,vColor.r); float l=dot(diffuseColor.rgb,vec3(.3,.6,.1))/.20; diffuseColor.rgb=mix(diffuseColor.rgb,vColor.rgb*l+vec3(.012)*l,k); if(vColor.r<-1.5) diffuseColor.rgb*=.05; }'); }; m.customProgramCacheKey = () => 'goreEach'; }
  /* a modeled piece to put on somebody. ape: whose fur it wears */
  part(name, ape, tex, kind = ape?.kind || '') { const K = this.kit[kind], o = (K?.t.getObjectByName(name) || this.t.getObjectByName(name) || this.g.gorex.getObjectByName(name)).clone(true); o.position.set(0, 0, 0); o.userData.kind = K ? kind : ''; o.traverse(m => { if (!m.isMesh) return; m.material = (K && m.material.name === 'kit' ? K.m : m.material).clone(); if (ape) ape.dye(m.material); m.material.envMap = tex || ape?.mats[0].envMap || null; m.material.envMapIntensity = 1; m.renderOrder = ape?.ord || 3; m.frustumCulled = false; if (ape) ape.mats.push(m.material); }); return o; }
  /* on a bone, placed in the ape's own space */
  stick(ape, bone, name, at, turn, size = 1) { const s = new T.Group(), o = this.part(name, ape); ape.rest[bone].inv.decompose(s.position, s.quaternion, s.scale); o.position.copy(at); if (turn) o.quaternion.copy(turn); o.scale.setScalar(size); s.add(o); s.piece = o; s.drop = () => { s.removeFromParent(); s.strands?.forEach(q => { this.strings.delete(q); q.tip?.removeFromParent(); }); o.traverse(m => { if (m.isMesh) { ape.mats = ape.mats.filter(q => q !== m.material); m.material.dispose(); } }); }; ape.b[bone].add(s); return s; }
  /* where an arm or a head used to be */
  stump(ape, where) {
    if (where === 'head') { const s = this.stick(ape, 'spine', 'neck', V(0, -.185, -.035), Q().setFromAxisAngle(V(0, 0, 1), Math.PI / 2 - .1), .98); s.strands = [this.string(s.piece, V(.03, .02, .03), 5, .8), this.string(s.piece, V(.03, -.04, .02), 7, .7)]; return s; }
    const l = where.endsWith('L'), s = this.stick(ape, 'spine', 'stump', V().setFromMatrixPosition(ape.rest[where].inv.clone().invert()).add(V(l ? .006 : -.006, 0, 0)), l ? null : Q().setFromAxisAngle(UP, Math.PI), 1.12); s.strands = [this.string(s.piece, V(.02, -.02, .015), 6, .62), this.string(s.piece, V(.025, .01, -.02), 4, .5)]; return s;
  }
  /* a wound lying on a round part of the body. dir points out of it */
  wound(ape, bone, which, centre, radii, dir, size) { const d = dir.clone().normalize(), k = 1 / Math.sqrt((d.x / radii.x) ** 2 + (d.y / radii.y) ** 2 + (d.z / radii.z) ** 2), n = V(d.x / radii.x ** 2, d.y / radii.y ** 2, d.z / radii.z ** 2).normalize(); return this.stick(ape, bone, which, centre.clone().addScaledVector(d, k).addScaledVector(n, .012 * size), Q().setFromUnitVectors(UP, n), size); }
  /* something that hangs: strings of flesh, or thread when black */
  string(o, at, n, size, black) { const s = { kind: o.userData.kind || '', o, at, n, size, black, p: null, l: .034 * size }; this.strings.add(s); return s; }

  splat(p, n, size = 1, kind = this.now()) { const k = kind + 'splat' + Math.floor(Math.random() * 3), I = this.set[k], i = this.next[k]++ % I.max, q = Q().setFromUnitVectors(UP, n).multiply(Q().setFromAxisAngle(UP, Math.random() * 6.3)); I.count = Math.min(I.max, this.next[k]); I.visible = true; this.fresh.push({ I, i, p: p.clone().addScaledVector(n, .002), q, s: size, t: 0 }); }
  spill(p, size = 1) { this.splat(p.clone().setY(.003), UP, size); }
  pool(p, size = 1, kind = this.now()) { const k = kind + 'pool0', I = this.set[k], i = this.next[k]++ % I.max; I.count = Math.min(I.max, this.next[k]); I.visible = true; this.fresh.push({ I, i, p: p.clone().setY(.004 + i * .0004), q: Q().setFromAxisAngle(UP, Math.random() * 6.3), s: size, t: 0, slow: 7 }); }
  owner(p) { const g = this.g; let b = null, bd = .9; const see = (a, q) => { const d = q.distanceTo(p); if (d < bd) { bd = d; b = a; } }; if (g.me) see(g.bodies.ape, g.head); for (const o of g.net.others.values()) if (o.p) see(o.ape, o.p); return b; }
  chunk(p, v, k = Math.floor(Math.random() * 4), tint, kind = this.now()) {
    const same = this.bits.filter(b => b.k === k && b.kind === kind); if (same.length >= (kind ? 8 : 12)) this.bits.splice(this.bits.indexOf(same[0]), 1); const b = { k, kind, p: p.clone(), v: v.clone(), q: new T.Quaternion().random(), w: V(Math.random() - .5, Math.random() - .5, Math.random() - .5).multiplyScalar(26), r: SIZE[k], t: 24 + Math.random() * 6, wet: 3, tint }; this.bits.push(b); return b;
  }
  burst(p, n, v = 2.2, dir) {
    this.here(); const g = this.g, a = this.owner(p), tint = a?.tintOn.value ? a.tint.value : null, kind = this.kit[a?.kind] ? a.kind : '', out = () => V(Math.random() - .5, Math.random() * .9, Math.random() - .5).addScaledVector(dir || UP, dir ? .3 + Math.random() * .8 : .15).multiplyScalar(v * (.6 + Math.random())); this.light(g.probe(p)); this.last = kind; this.lastT = performance.now();
    for (let i = 0; i < Math.min(110, n * .9); i++) { if (this.drops.length > 148) this.drops.shift(); this.drops.push({ kind, p: p.clone().add(V(Math.random() - .5, Math.random() - .5, Math.random() - .5).multiplyScalar(.07)), v: out(), s: .35 + Math.random() ** 2 * 1.1, t: 3 }); }
    for (let i = 0; i < Math.min(7, n / 16 | 0); i++) this.chunk(p, out(), i === 5 && n > 70 ? 4 : undefined, tint); if (n >= 60) this.pool(p.clone().add(V(Math.random() * .2 - .1, 0, Math.random() * .2 - .1)), Math.min(1.25, n / 130));
  }
  light(tex) { for (const k in this.set) { const m = this.set[k].material, had = m.envMap; m.envMap = tex; m.envMapIntensity = (this.g.night ? .5 : 1.2) * (m.name === 'kit' ? 1.3 : 1); if (!had) m.needsUpdate = true; } }
  clear() { this.bits = []; this.drops = []; this.fresh = []; for (const k in this.set) { this.set[k].count = 0; this.set[k].visible = false; this.next[k] = 0; } }
  /* moves a ball through the room; tells what it hit and which way that surface faces */
  move(o, dt, r) {
    const to = o.p.clone().addScaledVector(o.v, dt), s = World.sweep(o.p, to, r); let n = null; if (s.hit) { n = s.p.clone().sub(to); if (n.lengthSq() < 1e-10) n = o.v.clone().negate(); const m = Math.max(Math.abs(n.x), Math.abs(n.y), Math.abs(n.z)); n.set(Math.abs(n.x) === m ? Math.sign(n.x) : 0, Math.abs(n.y) === m ? Math.sign(n.y) : 0, Math.abs(n.z) === m ? Math.sign(n.z) : 0).normalize(); } o.p.copy(s.p); if (o.p.y < r) { o.p.y = r; n = UP.clone(); } return n;
  }
  here() { if (this.area !== this.g.areaName) { this.area = this.g.areaName; this.clear(); } }
  tick(dt) {
    const g = this.g, M = this.M; this.here(); dt = Math.min(dt, .034);
    if (this.drops.length || this.wetAir) { this.wetAir = this.drops.length > 0; this.drops = this.drops.filter(d => { d.t -= dt; if (d.kind === 'sock') { d.v.multiplyScalar(Math.exp(-2.6 * dt)); d.v.y -= 2.2 * dt; } else d.v.y -= FALL * dt; const n = this.move(d, dt, .008); if (!n) return d.t > 0; if (d.s > .5 && Math.random() < .55) this.splat(d.p.clone().addScaledVector(n, -.008), n, .35 + d.s * .55, d.kind); return false; }); for (const K of this.kinds) { const I = this.set[K + 'drop']; let c = 0; for (const d of this.drops) { if (d.kind !== K || c >= I.max) continue; const l = d.v.length(); I.setMatrixAt(c++, M.compose(d.p, Q().setFromUnitVectors(UP, d.v.clone().divideScalar(-l || 1)), V(d.s, d.s * (K === 'sock' ? 1 : 1 + Math.min(1.8, l * .35)), d.s))); } I.count = c; I.visible = c > 0; I.instanceMatrix.needsUpdate = true; } }
    if (this.fresh.length) this.fresh = this.fresh.filter(f => { f.t += dt; const k = Math.min(1, f.t / (f.slow || .12)), e = 1 - (1 - k) ** 3, s = f.s * (f.slow ? .12 + .88 * e : .3 + .7 * e); f.I.setMatrixAt(f.i, M.compose(f.p, f.q, V(s, f.slow ? .5 + .5 * e : 1, s))); f.I.instanceMatrix.needsUpdate = true; return k < 1; });
    const hands = g.handPose.map((h, i) => { const l = this.hands[i] || h.p.clone(), v = h.p.clone().sub(l).divideScalar(Math.max(dt, .005)).clampLength(0, 6); this.hands[i] = h.p.clone(); return { p: h.p, v }; });
    if (this.bits.length || this.busy) {
      this.busy = this.bits.length > 0; for (const b of this.bits) {
        b.t -= dt; for (const h of hands) { const d = b.p.clone().sub(h.p), l = d.length(); if (l < b.r + .075 && l > .001) { b.v.addScaledVector(d.divideScalar(l), 1.2 + h.v.length() * .8).addScaledVector(h.v, .3).clampLength(0, 5); b.asleep = false; b.w.set(Math.random() - .5, Math.random() - .5, Math.random() - .5).multiplyScalar(18); } } if (b.asleep) continue;
        b.v.y -= FALL * dt; const n = this.move(b, dt, b.r); if (n) { const vn = b.v.dot(n); if (vn < 0) { const hard = -vn; b.v.addScaledVector(n, -vn * (hard > 1 ? 1.28 : 1)); const roll = V().crossVectors(n, b.v).divideScalar(b.r); b.w.lerp(roll, .5); b.v.multiplyScalar(hard > 1 ? .72 : Math.exp(-5 * dt)); if (hard > 1.1 && b.wet-- > 0) { this.splat(b.p.clone().addScaledVector(n, -b.r), n, .6 + Math.random() * .5, b.kind); if (g.head.distanceTo(b.p) < 6) g.sound.thud(b.p, Math.min(2.2, hard * .5), b.k > 3 ? 1500 : 420, .07); } if (n.y > .5 && b.v.length() < .16) { b.asleep = true; b.v.set(0, 0, 0); b.w.set(0, 0, 0); } } }
        const l = b.w.length(); if (l > .01) b.q.premultiply(Q().setFromAxisAngle(b.w.clone().divideScalar(l), l * dt));
      }
      for (let i = 0; i < this.bits.length; i++) for (let j = i + 1; j < this.bits.length; j++) { const a = this.bits[i], b = this.bits[j], r = a.r + b.r; if (Math.abs(a.p.x - b.p.x) > r || Math.abs(a.p.z - b.p.z) > r || (a.asleep && b.asleep)) continue; const d = a.p.clone().sub(b.p), l = d.length(); if (l < r && l > 1e-4) { d.divideScalar(l); const push = (r - l) * .5; a.p.addScaledVector(d, push); b.p.addScaledVector(d, -push); const rel = a.v.clone().sub(b.v).dot(d); if (rel < 0) { a.v.addScaledVector(d, -rel * .6); b.v.addScaledVector(d, rel * .6); } if (rel < -.4) a.asleep = b.asleep = false; } }
      this.bits = this.bits.filter(b => b.t > 0); for (const K of this.kinds) { const c = MEAT.map(() => 0); for (const b of this.bits) { if (b.kind !== K) continue; const I = this.set[K + MEAT[b.k]], i = c[b.k]++, s = Math.min(1, b.t); I.setMatrixAt(i, M.compose(b.p, b.q, V(s, s, s))); if (!K) I.setColorAt(i, b.tint || Gore.none); } MEAT.forEach((n, k) => { const I = this.set[K + n]; I.count = c[k]; I.visible = c[k] > 0; I.instanceMatrix.needsUpdate = true; if (!K) I.instanceColor.needsUpdate = true; }); }
    }
    if (this.strings.size || this.hung) {
      this.hung = this.strings.size > 0; const N = {}; for (const K of this.kinds) N[K] = 0; for (const s of this.strings) {
        let top = s.o; while (top.parent) top = top.parent; if (top !== g.scene.parent && top !== g.scene) { this.strings.delete(s); s.tip?.removeFromParent(); continue; } let vis = true; for (let q = s.o; q; q = q.parent) if (!q.visible) vis = false; if (s.tip) s.tip.visible = vis; if (!vis) continue; const a = s.o.localToWorld(s.at.clone()); if (a.distanceTo(g.head) > 9) { if (s.tip) s.tip.visible = false; continue; } if (!s.p || s.p[0].distanceTo(a) > 1) { s.p = Array.from({ length: s.n + 1 }, (_, i) => a.clone().add(V(0, -i * s.l, 0))); s.q = s.p.map(p => p.clone()); }
        s.p.forEach((p, i) => { if (!i) return; const o = s.q[i], v = p.clone().sub(o).multiplyScalar(.975); s.q[i] = p.clone(); p.add(v).y -= FALL * dt * dt; }); for (let k = 0; k < 5; k++) { s.p[0].copy(a); for (let i = 1; i <= s.n; i++) { const p = s.p[i], o = s.p[i - 1], d = p.clone().sub(o), l = d.length() || 1e-4, e = (l - s.l) / l * (i === 1 ? 1 : .5); p.addScaledVector(d, -e); if (i > 1) o.addScaledVector(d, e); } } for (const p of s.p) if (p.y < .012) p.y = .012; for (const h of hands) for (let i = 1; i <= s.n; i++) { const d = s.p[i].clone().sub(h.p), l = d.length(); if (l < .06 && l > .001) s.p[i].addScaledVector(d, (.06 - l) / l); }
        if (s.tip) { const e = s.p[s.n], d = s.p[s.n - 1].clone().sub(e); if (e.y < .04) e.y = .04; if (d.lengthSq() > 1e-8) { d.normalize(); s.tip.quaternion.setFromUnitVectors(V(0, 0, -1), d); s.tip.position.copy(e).addScaledVector(d, -.036 * s.tip.scale.x); } }          // something heavy at the end: an eye on its nerve
        const k_ = s.black ? '' : s.kind, I = this.set[k_ + 'gut']; for (let i = 0; i < s.n && N[k_] < I.max; i++) { const x = s.p[i], y = s.p[i + 1], d = y.clone().sub(x), l = d.length() || 1e-4, w = s.black ? .15 : s.size * (.62 - .36 * i / s.n); I.setMatrixAt(N[k_], M.compose(between(x, y, .5), Q().setFromUnitVectors(V(1, 0, 0), d.divideScalar(l)), V(l / .043, w, w))); if (!k_) I.setColorAt(N[k_], s.black ? Gore.dark : Gore.none); N[k_]++; }
      } for (const K of this.kinds) { const I = this.set[K + 'gut'], c = N[K]; I.count = c; I.visible = c > 0; I.instanceMatrix.needsUpdate = true; if (!K) I.instanceColor.needsUpdate = true; if (c && !I.material.envMap) this.light(g.probe(g.head)); }
    }
  }
}
Gore.none = new T.Color(-1, -1, -1); Gore.dark = new T.Color(-2, -2, -2);
