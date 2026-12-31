/* The monster's hands. Everything in Be the Monster that is about taking hold of somebody exactly where you touch them, swinging them, smashing their face in,
   clawing, breaking bones, running through walls and throwing pieces of the building. */
const HOLDN = ['head', 'neck', 'body', 'armL', 'armR', 'legL', 'legR'], SNUG = [.40, .62, .30, .85, .85, .78, .78];          // how far the fingers can close around each part
const spin3 = () => V(Math.random() - .5, Math.random() - .5, Math.random() - .5);

/* what comes out with a head: rags of neck, the bones of the back swinging below it, and strings of meat */
class Spine {
  constructor(g, ape, b) {
    this.g = g; this.b = b; const kit = g.gore.kit[ape?.kind] ? ape.kind : '', env = g.probe(g.head), get = n => { const o = g.gore.part(n, kit ? null : ape, env, kit); if (!kit && ape) o.traverse(m => { if (m.isMesh) ape.mats = ape.mats.filter(q => q !== m.material); }); return o; }; this.kit = kit; this.root = new T.Group(); g.scene.add(this.root); this.n = 9; this.l = kit ? .040 : .036;
    if (!kit) { const r = this.rag = get('rag'); r.position.set(0, -.125, -.025); r.scale.set(1.02, 1.05, .98); b.o.add(r); }
    this.v = Array.from({ length: this.n }, (_, i) => { const o = get(kit ? 'bone' + i % 2 : 'vert'), s = kit ? 1.1 : 1.28 - .045 * i; o.scale.setScalar(s); this.root.add(o); return o; }); this.at = V(0, -.15, -.035); const a = this.anchor(), up = V(0, 1, 0).applyQuaternion(b.q); this.p = Array.from({ length: this.n + 1 }, (_, i) => a.clone().addScaledVector(up, -i * this.l)); this.o = this.p.map(p => p.clone());
    const str = (o, at, n, size) => this.g.gore.string(o, at, n, size); const top = this.rag || b.o, y = this.rag ? -.03 : -.15; this.strings = [str(top, V(.055, y, .03), 7, .75), str(top, V(-.05, y, .02), 5, .9), str(top, V(.02, y, .06), 9, .5), str(top, V(-.03, y, -.05), 6, .55), ...[2, 4, 5, 7, 8].map((i, j) => str(this.v[i], V(j % 2 ? .02 : -.02, 0, .012), 3 + j % 3, .42 + .1 * (j % 2)))];
  }
  anchor() { return this.at.clone().applyQuaternion(this.b.o.quaternion).add(this.b.o.position); }
  tick(dt) {
    const h = Math.min(dt, .034), a = this.anchor(), P = this.p, O = this.o, bq = this.b.o.quaternion; if (this.still > 1.5 && a.distanceToSquared(P[0]) < 1e-6) return; if (a.distanceTo(P[0]) > 2) { const d = a.clone().sub(P[0]); P.forEach((p, i) => { p.add(d); O[i].add(d); }); } let moved = a.distanceTo(P[0]);
    for (let i = 1; i <= this.n; i++) { const v = P[i].clone().sub(O[i]).multiplyScalar(.97).clampLength(0, .3); O[i].copy(P[i]); P[i].add(v); P[i].y -= FALL * h * h; moved = Math.max(moved, v.length()); } const stiff = V(0, -1, 0).applyQuaternion(bq);
    for (let k = 0; k < 6; k++) { P[0].copy(a); P[1].lerp(a.clone().addScaledVector(stiff, this.l), .5); for (let i = 1; i <= this.n; i++) { const d = P[i].clone().sub(P[i - 1]), l = d.length() || 1e-4, e = (l - this.l) / l; if (i === 1) P[i].addScaledVector(d, -e); else { P[i].addScaledVector(d, -e * .5); P[i - 1].addScaledVector(d, e * .5); } if (i > 1) { const m = between(P[i - 2], P[i], .5); P[i - 1].lerp(m, .18); } } }          // bones do not bend sharply
    for (let i = 1; i <= this.n; i++) { if (P[i].y < .02) { P[i].y = .02; O[i].lerp(P[i], .4); } if (!(i % 3)) { const q = P[i].clone(); if (World.pushOut(q, .016)) { P[i].copy(q); O[i].lerp(q, .4); } } }
    const back = V(0, 0, 1).applyQuaternion(bq); this.v.forEach((o, i) => { const up = P[i].clone().sub(P[i + 1]).normalize(), x = up.clone().cross(back); if (x.lengthSq() < .01) x.set(1, 0, 0); x.normalize(); o.position.copy(between(P[i], P[i + 1], .5)); if (this.kit) o.quaternion.setFromUnitVectors(V(1, 0, 0), up); else o.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(x, up, x.clone().cross(up))); }); this.root.visible = this.b.o.visible; this.still = moved < .0012 && this.b.hand === null ? (this.still || 0) + dt : 0; if (this.b.t < 1) this.root.children.forEach(o => o.scale.multiplyScalar(.93));
  }
  drop() { this.strings.forEach(s => this.g.gore.strings.delete(s)); this.root.removeFromParent(); this.root.traverse(m => { if (m.isMesh) m.material.dispose(); }); }
}

/* an eye comes out and hangs on its nerve */
function popEye(g, ape, part) {
  if (!ape || (ape.lost ||= new Set()).has(part)) return false; ape.lost.add(part); const L = part.endsWith('L'), s = L ? 1 : -1; ape.cut.value[L ? 'z' : 'w'] = 1; const G = g.gore, w = G.stick(ape, 'head', 'wound1', eyeOf(ape, s, 0), Q().setFromUnitVectors(UP, V(s * .35, 0, 1).normalize()), .74), kit = !!G.kit[ape.kind], e = G.part(kit ? 'eyeball' : 'ball', kit ? null : ape, g.probe(g.head), kit ? ape.kind : '');
  if (!kit) e.traverse(m => { if (m.isMesh) ape.mats = ape.mats.filter(q => q !== m.material); }); e.scale.setScalar(kit ? 1 : 1.18); e.traverse(m => { m.renderOrder = ape.ord || 3; m.frustumCulled = false; }); g.scene.add(e); const n = G.string(w.piece, V(0, .012, 0), 5, .62), m = G.string(w.piece, V(.012, .008, .006), 3, .4); n.tip = e; e.position.copy(wpos(w.piece)); w.strands = [n, m]; (ape.sores ||= []).push(w); return true;
}
/* marks of a beating. n: how hurt they are, 0 to 7 */
const BASHED = [[.075, -.055, .125, .42], [-.05, .085, .125, .46], [.0, -.075, .165, .38], [-.105, -.035, .10, .5], [.09, .07, .11, .4]];
function beatUp(g, ape, was, n) {
  if (!ape) return []; ape.hurt.value = Math.min(1, n / 6.3); const got = []; for (let i = 1; i <= 5; i++) if (was < i && n >= i) { const [x, y, z, s] = BASHED[i - 1], w = g.gore.stick(ape, 'head', i % 2 ? 'wound2' : 'wound0', V(x, y, z), Q().setFromUnitVectors(UP, V(x * 4, y * 2, 1).normalize()).multiply(Q().setFromAxisAngle(UP, i * 2.1)), s); w.strands = [g.gore.string(w.piece, V(0, .006, 0), 2 + i % 3, .3)]; (ape.sores ||= []).push(w); }
  if (n >= 3) ape.jawed = Math.min(1, (n - 2) / 3); if (was < 4 && n >= 4 && popEye(g, ape, 'eyeR')) got.push('eyeR'); if (was < 5.5 && n >= 5.5 && popEye(g, ape, 'eyeL')) got.push('eyeL'); return got;
}

Object.assign(BeMonster.prototype, {
  /* ---------- where the hands are, and what they touch ---------- */
  handAt(S) { const i = S === 'L' ? 0 : 1; return this.hunter ? this.g.handPose[i] : this.g.net.others.get(this.monster)?.hp?.[i]; },
  size_() { return this.hunter ? this.g.k : this.brute ? this.brute.low ? this.brute.C.low : this.brute.C.big : TUNE.monsterSize; },
  palm(S) { const h = this.handAt(S); if (!h) return null; const k = this.size_(), s = S === 'L' ? 1 : -1; return h.p.clone().add(V(s * .085 * k, -.035 * k, 0).applyQuaternion(h.q)); },
  /* the body as a few simple shapes, measured from the root: [part, from, to, how thick] */
  shapes(id) {
    const a = this.apeOf(id); if (!a) return []; a.root.updateMatrixWorld(true); const w = (x, y, z) => a.root.localToWorld(V(x, y, z)), o = [[0, w(0, .02, 0), w(0, .02, 0), .165], [1, w(0, -.19, -.03), w(0, -.19, -.03), .085], [2, w(0, -.29, -.03), w(0, -.58, -.02), .15]]; if (a.b.head) { const h = a.b.head.localToWorld(V(0, .02, .02).applyMatrix4(a.rest.head.inv)); if (h.distanceTo(o[0][1]) < .3) o[0][1] = o[0][2] = h; }
    ['L', 'R'].forEach((S, i) => { if (!a.lost?.has('arm' + S)) o.push([3 + i, between(wpos(a.b['upper' + S]), wpos(a.b['fore' + S]), .35), wpos(a.b['fore' + S]), .055], [3 + i, wpos(a.b['fore' + S]), wpos(a.b['hand' + S]), .05]); }); if (this.tag === 'fight') ['L', 'R'].forEach((S, i) => { if (!a.lost?.has('leg' + S)) { const h = this.g.legs.hip(a, S), at = this.g.legs.of.get(a)?.ends?.[S] || w(S === 'L' ? .09 : -.09, -1.24, .02); o.push([5 + i, between(h, at, .15), at, .075]); } }); return o;
  },
  near1(s, p) { const d = s[2].clone().sub(s[1]), t = d.lengthSq() ? T.MathUtils.clamp(p.clone().sub(s[1]).dot(d) / d.lengthSq(), 0, 1) : 0, c = s[1].clone().addScaledVector(d, t); return { c, d: c.distanceTo(p) - s[3] }; },
  /* take hold of somebody exactly there. Gives back [part, that spot on the body, where it lies in the hand, how the body is turned in the hand] */
  seize(id, S, p = this.palm(S), hq = this.handAt(S)?.q) {
    const a = this.apeOf(id); if (!a || !p) return null; let best = null; for (const s of this.shapes(id)) { const n = this.near1(s, p), d = n.d + (s[0] === 1 ? .02 : 0); if (!best || d < best.d) best = { d, c: n.c, s }; } if (!best) return null; const { c, s } = best, inv = hq.clone().invert(), rq = a.root.getWorldQuaternion(Q()), k = a.root.worldToLocal(c.clone()).sub(V(0, 0, .09)), D = c.clone().sub(p); if (D.lengthSq() < 1e-4) D.set(0, -1, 0).applyQuaternion(hq); D.setLength(s[3] * .92).applyQuaternion(inv); const q = inv.multiply(rq), r = v => Math.round(v * 1000) / 1000; return { d: best.d, v: [s[0], ...k.toArray(), ...D.toArray(), q.x, q.y, q.z, q.w].map(r) };
  },
  nearest(i) { const S = i ? 'R' : 'L', p = this.palm(S); let best = null; for (const [id, q] of this.prey()) { if (q.distanceTo(p) > 1.9) continue; const s = this.seize(id, S, p); if (s && (!best || s.d < best.d)) best = { id, ...s }; } return best; },
  /* computer players take hold of what they click on */
  seizeAt(id, ray) { const a = this.apeOf(id), g = this.g; if (!a) return null; let best = null; for (const s of this.shapes(id)) for (let i = 0; i <= 4; i++) { const c = s[1].clone().lerp(s[2], i / 4), d = ray.distanceToPoint(c) / s[3]; if (!best || d < best.d) best = { d, c, r: s[3] }; } const f = g.ahead_(), hq = handQuat('L', UP, f.clone().negate()); return this.seize(id, 'L', best.c.clone().addScaledVector(f, -best.r), hq)?.v; },
  loose1(id) { if (this.stuffed_?.has(id)) return false; const f = this.fly.get(id); return !f || !!f.hit || f.t > .4; },
  seat(id) { const a = this.apeOf(id), R = this.rags ||= new Map(); if (!a) return; if (R.get(id)?.a !== a) { const me = id === this.me, p = me ? this.g.head.clone() : a.root.localToWorld(V(0, 0, .09)); R.set(id, new Rag(a, p, V(0, 0, 1).applyQuaternion(a.root.getWorldQuaternion(Q())))); } R.get(id).gp = null; },
  /* the body hangs from the hand */
  swing_(dt) {
    const G = this.grip, R = G && this.rags?.get(G.id), h = G && this.handAt(G.side), face = this.face; if (!R || !h || !face) return; const v = G.v, H = {}; let to;
    if (v) { const D = V(v[4], v[5], v[6]).applyQuaternion(h.q), q = h.q.clone().multiply(new T.Quaternion(v[7], v[8], v[9], v[10])); to = this.palm(G.side).add(D); H.part = v[0]; H.k = V(v[1], v[2], v[3]); if (v[0] < 3) H.f = V(0, 0, 1).applyQuaternion(q); }
    else { const d = flat(h.p).sub(flat(face)); if (d.lengthSq() < .01) d.set(0, 0, 1); d.normalize(); to = h.p.clone().addScaledVector(d, .10).add(V(0, .02, 0)); H.part = 1; H.k = V(0, -.19, -.10); H.f = d.negate(); }
    to = World.sweep(face, to, .09).p; if (!G.from) G.from = H.part > 2 && H.part < 5 ? R.A[H.part - 3].p.clone() : H.k.clone().applyQuaternion(R.q).multiplyScalar(R.k).add(R.H.p); H.p = G.from.clone().lerp(to, smooth(Math.min(1, G.t / .16)));
    const pull = this.pull && /^arm/.test(this.pull.part) ? { i: this.pull.part[3] === 'L' ? 0 : 1, p: this.hand(other(G.side)) } : null; R.step(dt, R.H.p, { boxes: World.boxes, hold: H, pull: pull && H.part !== 3 + pull.i ? pull : null }); R.done = this.n;
  },
  /* how far the fingers can close: they stop at what they hold */
  clasp(S, v) {
    if (!this.hunter) return null; const i = S === 'L' ? 0 : 1, vr = this.g.vr; let c = null; if (this.grip?.side === S) c = SNUG[this.grip.v?.[0] ?? 1]; else if (this.junk?.some(j => j.hand === i && j.own)) c = .42; else if (this.bit?.hand === i) c = .40; else if (this.pull && this.grip) c = this.pull.part[0] === 'a' || this.pull.part[0] === 'l' ? .85 : this.pull.part[0] === 'e' ? .7 : .4; if (c === null) return vr ? null : this.jab && this.jab.S === S ? [1, 1, 1] : null; return vr ? [Math.min(v[0] * 1.1, c), Math.max(Math.min(v[1], c), this.grip?.side === S ? c * .85 : 0), v[2]] : [c, c, .9];
  },
  /* which part the other hand is about to pull at. Ears and eyes only when they are pinched: trigger alone, right on top of them */
  plucks(i) {
    const g = this.g, S = i ? 'R' : 'L', G = this.grip, b = g.raw[g.hands[i].side]?.buttons, pinch = (b?.[1]?.value || 0) < .35, p = this.palm(S), f = this.brute?.f || g.me, tip = wpos(f.b['f1b' + S]), held = G.v?.[0] ?? 1, a = this.apeOf(G.id);
    if (pinch) { let e = null, bd = .085; for (const [n, q] of this.points(G.id)) if (/^e/.test(n)) { const d = q.distanceTo(tip); if (d < bd) { bd = d; e = n; } } if (e) return e; }
    let best = null, bd = .24; for (const s of this.shapes(G.id)) { const { d } = this.near1(s, p); if (d < bd) { bd = d; best = s[0]; } } if (best === null) return ''; let n = best < 2 ? 'head' : best === 2 ? 'half' : HOLDN[best]; if (held < 2 && n === 'half') n = 'head'; if (held > 2 && (n === 'half' || n === HOLDN[held])) n = HOLDN[held]; return a?.lost?.has(n) ? '' : n;
  },

  /* ---------- smashing and dragging along walls ---------- */
  batter(dt) {
    const g = this.g, G = this.grip, s = this.rub_ ||= {}; s.cool = (s.cool || 0) - dt; if (!G || G.t < .2) { s.p = s.h = null; return; } if (s.id !== G.id) { s.id = G.id; s.p = s.h = null; } const R = this.rags?.get(G.id), h = this.hang(); if (!R || !h) return;
    const pts = [h.p, R.B.p], was = s.h || pts.map(p => p.clone()), r = q => Math.round(q * 100) / 100; s.v = pts.map((p, i) => (s.v?.[i] || V()).lerp(p.clone().sub(was[i]).divideScalar(Math.max(dt, .005)), .5)); s.h = pts.map(p => p.clone()); let n = null, k = 0; for (k = 0; k < 2 && !n; k++) n = this.press_(pts[k]); k--; const top = s.top ||= [V(), V()]; top.forEach((t, i) => { if (s.v[i].length() > t.length() || (s.age = (s.age || 0) + dt) > .25) { t.copy(s.v[i]); s.age = 0; } });
    if (!n) { s.p = null; s.off = (s.off || 0) + dt; return; } const at = pts[k], into = -top[k].dot(n); if (into > 1.7 && s.off > .04 && s.cool < 0) { s.cool = .22; s.off = 0; top.forEach(t => t.set(0, 0, 0)); this.act('slam', G.id, '', [at.x, at.y, at.z, n.x, n.y, n.z].map(r)); const w = this.vox?.hit(at.clone().addScaledVector(n, .1), at.clone().addScaledVector(n, -.7)); if (w && !w.w.door) this.act('smash', '', '', [this.vox.code(w.w), r(w.s), r(w.z), w.side, into > 4 ? .30 : .21, 1]); g.buzzAll(1, 180); s.p = at.clone(); s.t = 0; return; }
    s.off = 0; s.t = (s.t || 0) + dt; if (!s.p) { s.p = at.clone(); return; } const l = at.distanceTo(s.p); if (l < .28 || s.t < .13) return; const v = l / s.t; s.p.copy(at); s.t = 0; if (v < .7) return; this.act('scrape', G.id, '', [at.x, at.y, at.z, n.x, n.y, n.z].map(r)); g.buzz(g.hands[G.side === 'L' ? 0 : 1], .8, 70);
  },
  /* computer players: a click on a wall right in front smashes them into it */
  clickWall(ray) { const g = this.g, G = this.grip, h = this.vox?.hit(g.head, g.head.clone().addScaledVector(ray.direction, 1.7)); if (!G || !h) return false; if (this.ram_) return true; this.ram_ = { t: 0, p: h.p.clone(), S: G.side }; return true; },
  felt(what, id, part, v, n) {
    const g = this.g, S = g.sound, me = id === this.me, a = this.apeOf(id), p = v && V(v[0], v[1], v[2]), d = v && v.length > 5 && V(v[3], v[4], v[5]);
    if (what === 'smash') { this.vox?.smash(v); if (this.hoard_) { const w = this.vox?.walls?.[v[0]]; if (w) this.hoard_.hole(V(...w.put(v[1], v[2], 0)), v[4]); } this.jabbed?.(v); return; } if (what === 'log') return this.vox?.replay(v); if (what === 'pick' || what === 'hurl') { if (!this.hunter) what === 'pick' ? this.junkMake(id, part, null) : this.junkFly(id, p, d); return; }
    if (what === 'lose') { this.tear(id, part); if (part.startsWith('arm') || part.startsWith('leg')) this.scream(p || this.where(id), me); return; } if (!a || !p) return;
    if (what === 'knock') { if (this.grip?.id === id) this.grip = this.pull = null; const q = (this.where(id) || p).clone(); this.fly.set(id, { p: q, v: d.clone(), t: 0, down: 1.3 }); this.seat(id); g.burst(p, GORE, 50, 2.4, d.clone().normalize()); S.crack(p); S.thud(p, 5, 120, .35); this.scream(p, me); if (me) { g.freeze = true; g.flash(0xb00000, .8); g.buzzAll(1, 400); } return; }
    if (what === 'slash') return this.slashed(id, a, part, p, d); if (what === 'sock') { g.burst(p, GORE, 24, 2, d); S.thud(p, 5, 140, .25); S.splat(p); this.daze_(id, .9); return; }
    if (what === 'snap') { for (const q of me ? [a, g.twins.ape] : [a]) { (q.snap ||= new Set()).add(part); q.sores ||= []; } S.crack(p); setTimeout(() => S.crack(p), 70); S.thud(p, 5, 170, .3); g.burst(p, GORE, 26, 1.6, d); this.scream(p, me); this.daze_(id, 1.4); if (me) { g.buzzAll(1, 500); g.flash(0xb00000, .7); g.say(this.legs ? 'IT BROKE YOUR LEG! HOP!' : 'BOTH LEGS ARE BROKEN. USE YOUR HANDS', 3); } return; }
    if (what === 'maul') { const M = this.mauls ||= new Map(), was = M.get(id) || 0; M.set(id, n); if (part === 'scrape') this.scraped(id, v); else if (part !== 'slash') this.slammed(id, v); const got = beatUp(g, a, was, n); if (me) { beatUp(g, g.twins.ape, was, n); for (const e of got) g.senses.lose(e); if (got.length) g.say(got.includes('eyeL') ? 'YOU ARE BLIND. LISTEN FOR IT' : 'YOUR EYE POPPED OUT!', 3); } if (got.length) { const e = a.b.head.localToWorld(V(0, .02, .16).applyMatrix4(a.rest.head.inv)); S.splat(e); S.tone(e, 300, .12, .5, 'sine', 0, 900); g.burst(e, GORE, 40, 1.8, V(0, .2, 0).add(d)); } }
  },
  scream(p, me) { if (!p) return; const now = performance.now(); if (now < (this.yell_ || 0)) return; this.yell_ = now + 350; this.g.sound.tone(p, 900 + Math.random() * 250, .7, me ? .5 : .7, 'triangle', .03, 1600); },
  daze_(id, t) { if (id === this.me) this.stun = Math.max(this.stun || 0, t); else { const b = /^b\d/.test(id) && this.bots[+id.slice(1)]; if (b) { b.daze = Math.max(b.daze || 0, t); b.panic = 4; } } },
  slammed(id, v) { const g = this.g, p = V(v[0], v[1], v[2]), n = V(v[3], v[4], v[5]).normalize(), at = World.sweep(p, p.clone().addScaledVector(n, -.6), .02).p; g.burst(p.clone().addScaledVector(n, -.08), GORE, 60, 2.6, n); g.gore.splat(at, n, 1.5 + Math.random() * .8); for (let i = 0; i < 3; i++) g.gore.splat(at.clone().add(spin3().multiplyScalar(.7).projectOnPlane(n)), n, .5 + Math.random() * .7); g.sound.crack(p); g.sound.splat(p); g.sound.thud(p, 5, 100, .4); this.scream(p, id === this.me); if (id === this.me) { g.flash(0xb00000, .8); g.buzzAll(1, 400); } },
  /* a beaten head that came off looks beaten too */
  bruise(o, a) { const out = [a.lost?.has('eyeL') && 1, a.lost?.has('eyeR') && -1].filter(Boolean); o.traverse(m => { if (!m.isMesh) return; const n = m.material.name; if (n.startsWith('ape')) m.material.color.multiply(new T.Color(.72, .42, .46)); if (out.length && /^(eye|pupil|claw|iris|button)/.test(n) && m.geometry.index) { const G = m.geometry.clone(), P = G.attributes.position, I = G.index.array, k = []; for (let i = 0; i < I.length; i += 3) { const x = P.getX(I[i]); if (!out.some(s => x * s > 0)) k.push(I[i], I[i + 1], I[i + 2]); } G.setIndex(k); m.geometry = G; } }); },
  /* the torn neck that stays on the body */
  stub(a) { const g = this.g; if (!g.gorex || g.gore.kit[a?.kind]) return new T.Group(); const r = g.gore.part('rag', null, g.probe(g.head)); a?.dye && r.traverse(m => { if (m.isMesh) m.material.envMapIntensity = .9; }); r.rotation.x = Math.PI; r.position.set(0, .215, -.03); r.scale.set(.82, .8, .82); return r; },

  /* ---------- claws and fists ---------- */
  claws(dt) {
    const g = this.g, C = this.claw_ ||= [{}, {}], k = g.k, need = this.brute ? 2.1 : 3; if (!g.vr || this.keeps) return; let L = null;
    g.hands.forEach((h, i) => {
      const S = i ? 'R' : 'L', q = C[i], P = g.handPose[i].p, tip = this.palm(S).add(V((i ? -1 : 1) * .06 * k, 0, 0).applyQuaternion(g.handPose[i].q)), rel = tip.clone().sub(g.head), v = q.rel ? rel.clone().sub(q.rel).divideScalar(Math.max(dt, .005)) : V(); q.rel = rel; q.v = (q.v || V()).lerp(v, .55); q.cool = (q.cool || 0) - dt; const from = q.tip || tip; q.tip = tip.clone(); const b = g.raw[h.side]?.buttons, f0 = b?.[0]?.value || 0, f1 = b?.[1]?.value || 0, blade = this.saws && i, open = blade || f0 < .4 && f1 < .4, fist = f0 > .5 && f1 > .5; if (P.y < -9 || q.cool > 0 || this.grip?.side === S || this.pull || this.junk?.some(j => j.hand === i && j.own) || !open && !fist) return; const sp = q.v.length(); if (sp < (open ? need : need * 1.05) * Math.sqrt(k)) return;
      L ||= this.prey().filter(([id, p]) => id !== this.grip?.id && p.distanceTo(g.head) < 2.6 * k); let best = null, bd = blade ? .30 : .10; for (const [id] of L) for (const s of this.shapes(id)) for (let j = 0; j <= 2; j++) { const n = this.near1(s, from.clone().lerp(tip, j / 2)); if (n.d < bd) { bd = n.d; best = [id, s[0], n.c, s[3], from.clone().lerp(tip, j / 2)]; } } if (!best) return; q.cool = .34; const [id, n, c, rad, e] = best, out = e.sub(c).setLength(rad), at = c.clone().add(out), dir = q.v.clone().normalize(), r = x => Math.round(x * 1000) / 1000; this.act(open ? 'slash' : 'sock', id, n < 2 ? 'head' : HOLDN[n], [...at.toArray(), ...dir.toArray()].map(r)); g.buzz(h, 1, open ? 110 : 160);
    });
  },
  slashed(id, a, part, p, d) {
    const g = this.g, me = id === this.me, leg = part.startsWith('leg'), kit = !!g.gore.kit[a.kind], name = kit ? 'wound1' : 'claw'; g.burst(p, GORE, 46, 2.4, d); g.sound.thud(p, 3, 2300, .12, 'bandpass'); g.sound.thud(p, 2.5, 1200, .18, 'bandpass', .03); g.sound.splat(p); this.scream(p, me); this.daze_(id, leg ? 1.8 : .9); const wall = World.sweep(p, p.clone().addScaledVector(d, 1.4), .03); if (wall.hit) g.gore.splat(wall.p, d.clone().negate(), 1.2);
    for (const q of me ? [a, g.twins.ape] : [a]) {
      q.sores ||= []; const inv = a.root.getWorldQuaternion(Q()).invert(), dl = d.clone().applyQuaternion(inv), nl = V(), lp = a.root.worldToLocal(p.clone()); if (leg) { const o = g.gore.part(name, null, g.probe(p), kit ? a.kind : ''); o.scale.setScalar(kit ? .6 : .82); g.legs.root.add(o); (q.gash ||= {})[part[3]]?.removeFromParent(); q.gash[part[3]] = o; continue; }
      let bone = 'spine', at, n, size = 1; if (part === 'head') { bone = 'head'; nl.copy(lp).sub(V(0, .02, 0)).normalize(); if (nl.z > -.2) nl.z += .35; nl.normalize(); at = nl.clone().multiply(V(.172, .168, .158)).add(V(0, .01, 0)); n = nl; size = .86; } else if (part === 'body') { n = V(lp.x, 0, lp.z + .02).normalize(); at = V(n.x * .165, T.MathUtils.clamp(lp.y, -.56, -.30), n.z * .135 - .02); } else { const S = part[3], s = S === 'L' ? 1 : -1, A = V().setFromMatrixPosition(q.rest['fore' + S].inv.clone().invert()), B = V().setFromMatrixPosition(q.rest['hand' + S].inv.clone().invert()); bone = 'fore' + S; n = V(0, .6, .8).normalize(); at = A.lerp(B, .45).addScaledVector(n, .047); dl.set(s, .2, .3); size = .5; }
      const x = dl.addScaledVector(n, -dl.dot(n)); if (x.lengthSq() < .01) x.set(1, 0, 0).addScaledVector(n, -n.x); x.normalize(); const turn = Q().setFromRotationMatrix(new T.Matrix4().makeBasis(x, n, x.clone().cross(n))), w = g.gore.stick(q, bone, name, at, turn, size); w.strands = [g.gore.string(w.piece, V(.03, .006, .02), 4, .34), g.gore.string(w.piece, V(-.04, .006, -.01), 3, .3)]; q.sores.push(w);
    }
    if (me) { g.buzzAll(1, 350); g.flash(0xb00000, .75); g.say(leg ? 'IT SLASHED YOUR LEG!' : part === 'head' ? 'IT SLASHED YOUR FACE!' : part === 'body' ? 'IT SLASHED YOU!' : 'IT SLASHED YOUR ARM!', 1.6); }
  },

  /* ---------- running, and running through walls ---------- */
  dash(dt) {
    if (!this.hunter) return 1; const g = this.g, on = g.vr ? !!g.raw.left?.buttons[3]?.pressed : !!g.keys.ShiftLeft, still = this.brute && !((this.brute.pace || 0) > .3) && this.running; this.wind ??= 1; if (this.waking || this.s.phase !== 'play') { this.running = false; return 1; }
    if (g.vr) { if (on && !this.dashed) { this.running = !this.running && this.wind > .15; if (this.running) g.sound.growl(g.head, 2.5, .8, 55); } this.dashed = on; } else this.running = on && this.wind > .02; if (still && (this.idle_ = (this.idle_ || 0) + dt) > .4) this.running = false; if (!still) this.idle_ = 0;
    this.wind = T.MathUtils.clamp(this.wind + dt * (this.running ? -1 / 7 : 1 / 6), 0, 1); if (this.wind <= 0) this.running = false; return this.running ? this.brute ? 1.75 : 1.4 : 1;
  },
  burst_(h, big) { const r = q => Math.round(q * 1000) / 1000, g = this.g; this.pcool = .1; this.act('smash', '', '', h.w.door ? [this.vox.code(h.w), .5, 1, h.side, .75, 4] : [this.vox.code(h.w), r(h.s), r(h.z), h.side, big, 3]); g.sound.growl(g.head, 3, .7, 60); g.buzzAll(1, 260); g.flash(0x8a7f6c, .25); },
  /* on two legs: a run takes the wall with it, and leaning on a broken wall brings the rest down */
  ram(dt, b) {
    this.rcool = (this.rcool || 0) - dt; const go = b.go, X = this.vox; if (!X || this.rcool > 0 || !go || go.length() < .35 || this.waking) return; const g = this.g, d = go.clone().normalize(), run = this.running; for (const y of [1.0, .5, 1.45]) {
      const p = V(g.head.x, b.base + y, g.head.z), h = X.hit(p, p.clone().addScaledVector(d, run ? .85 : .48)); if (!h) continue; if (h.w.door) { if (run) { this.rcool = .3; this.unhinge(h.w, null, d); } else if (!h.w.to) { this.rcool = .5; X.doors && this.toggleDoor(h.w, g.head); } return; } if (!run && !h.w.hits || X.can && !X.can(h)) { if (run) { this.rcool = .6; g.sound.thud(h.p, 5, 70, .3); g.buzzAll(1, 120); this.running = false; } return; }
      if (!run && (this.lean = (this.lean || 0) + dt) < .22) return; this.lean = 0; this.rcool = run ? .25 : .35; h.z += 1.0 - y; this.burst_(h, run ? .56 : .50); return; }
    this.lean = 0;
  },
  /* the climbing one jumps through */
  leap(dt) { const g = this.g, X = this.vox, v = g.vel, s = v.length(); this.rcool = (this.rcool || 0) - dt; if (!X || this.brute?.own && !this.brute.low || this.rcool > 0 || s < 3 || !(this.running || g.vr && g.hands.some(h => { const b = g.raw[h.side]?.buttons; return b?.[0]?.value > .5 && b?.[1]?.value > .5; }))) return; const d = v.clone().normalize(); if (Math.abs(d.y) > .85) return; const h = X.hit(g.head, g.head.clone().addScaledVector(d, .45 * g.k + s * .06)); if (!h || X.can && !X.can(h)) return; this.rcool = .3; h.z -= .15; this.burst_(h, Math.min(.75, .62 * g.k)); if (h.w.door) this.junkFly('d' + h.w.id, h.p, d.multiplyScalar(5), true); },
  /* fists of the climbing one against walls: both buttons, and hit it */
  fists(dt) {
    const g = this.g, X = this.vox; if (!X || this.tag === 'fight' || !g.vr) return; this.pcool = Math.max(0, (this.pcool || 0) - dt); const F = this.fist_ ||= [{}, {}]; g.hands.forEach((h, i) => { const S = i ? 'R' : 'L', q = F[i], p = this.brute ? g.handPose[i].p : wpos(h.el.object3D), rel = p.clone().sub(g.head), v = q.rel ? rel.clone().sub(q.rel).divideScalar(Math.max(dt, .005)) : V(); q.rel = rel; q.v = (q.v || V()).lerp(v, .5); q.rest = (q.rest || 0) - dt; const b = g.raw[h.side]?.buttons, fist = b?.[0]?.value > .5 && b?.[1]?.value > .5; if (this.pcool > 0 || q.rest > 0 || this.grip?.side === S || !fist && !this.brute || this.pull || q.v.length() < (this.brute ? 1.6 : 2)) return; const w = X.hit(g.head, p.clone().addScaledVector(rel.clone().normalize(), .10 * g.k)); if (!w) return; q.rest = .2; this.strike(w, q.v.length(), S); });
  },
  strike(h, speed, S) { if (this.pcool > 0) return; this.pcool = .14; const r = q => Math.round(q * 1000) / 1000, k = this.tag === 'fight' ? 1 : 1.15; this.act('smash', '', '', [this.vox.code(h.w), r(h.s), r(h.z), h.side, h.w.door ? r(Math.min(.34, .22 + speed * .015)) : r(Math.min(.62, (.33 + speed * .022) * k)), h.w.door || speed > 5 ? 2 : 1]); this.g.buzz(this.g.hands[S === 'L' ? 0 : 1], 1, 130); },
  /* somebody was thrown against something hard. True: they went through it, or they are lying at its foot */
  crashed(id, f, was, n, hard) {
    const X = this.vox, d = was.clone().normalize(), r = q => Math.round(q * 1000) / 1000, g = this.g, h = X?.hit(f.p.clone().addScaledVector(d, -.15), f.p.clone().addScaledVector(d, .8)), door = h?.w.door; const v = [f.p.x, f.p.y, f.p.z, n.x, n.y, n.z].map(r);
    if (h && hard > (this.spares ? 6 : 8.5) && (f.thru || 0) < 2 && (door || !h.w.hard && (!X.can || X.can(h)))) { f.thru = (f.thru || 0) + 1; f.v.copy(was).multiplyScalar(.6); f.v.y = Math.max(f.v.y, .5); f.pass = .12 + .55 / Math.max(3, f.v.length()); f.down = 1.7; g.sound.crack(f.p); if (this.runs) { this.act('smash', '', '', [X.code(h.w), r(h.s), r(Math.max(.45, h.z - .12)), h.side, door ? .5 : .52, 2]); if (this.spares) this.act('wall', id, '', v); } return true; }
    if (!this.spares) return false; f.v.copy(n).multiplyScalar(.7); f.v.y = -.5; f.hit = f.t; f.down = 1.3; if (this.runs) { this.act('wall', id, '', v); if (h && !door) this.act('smash', '', '', [X.code(h.w), r(h.s), r(h.z), h.side, .34, 1]); } if (this.hunter) g.buzzAll(.8, 150); return true;
  },

  /* ---------- pieces of the building in the hands ---------- */
  takeWall(i, p) {
    const g = this.g, X = this.vox, b = g.raw[g.hands[i].side]?.buttons; if (!X || !g.vr || !(b?.[1]?.value > .5) || !this.brute && !(b?.[0]?.value > .5)) return false; const d = p.clone().sub(g.head).normalize(), rt = d.clone().cross(UP).normalize(); let h = null; for (const [x, y] of [[0, 0], [0, -.2], [.2, 0], [-.2, 0], [0, .2]]) if ((h = X.hit(g.head, p.clone().addScaledVector(d, .32 * g.k).addScaledVector(rt, x).add(V(0, y, 0))))) break; if (!h || h.w.door || h.p.distanceTo(p) > .42 * g.k || X.can && !X.can(h)) return false; const r = q => Math.round(q * 1000) / 1000, S = i ? 'R' : 'L';
    this.act('smash', '', '', [X.code(h.w), r(h.s), r(h.z), h.side, .24, 2]); this.act('pick', 'w', S, [h.p.x, h.p.y, h.p.z, 0, 0, 0].map(r)); this.junkMake('w', S, i); g.buzz(g.hands[i], 1, 200); return true;
  },
  /* off its hinges. S: into that hand, or nothing: it flies ahead of him */
  unhinge(d, S, dir) { if (d.gone > .7 || d.gone >= 1) return; this.burst_({ w: d, side: 0, s: .5, z: 1 }, .75); const id = 'd' + d.id, r = q => Math.round(q * 100) / 100; if (!d.off) this.vox.spare(d); this.g.sound.crack(d.c); if (S) { this.act('pick', id, S, [d.c.x, 1, d.c.z, 0, 0, 0].map(r)); this.junkMake(id, S, S === 'L' ? 0 : 1); } else { const v = dir.clone().multiplyScalar(6.5).setY(1.5), p = d.c.clone().setY(1.1); this.act('hurl', id, '', [p.x, p.y, p.z, v.x, v.y, v.z].map(r)); this.junkFly(id, p, v, true); } },
  junkMake(k, S, hand) {
    const g = this.g, L = this.junk ||= []; if (L.length > 9) this.junkDrop(L[0]); let o; if (k === 'w') { o = new T.Group(); const m = g.gorex?.getObjectByName('lump')?.clone(true); if (m) { m.position.set(0, 0, 0); m.scale.setScalar(1.15); o.add(m); } } else { const d = this.vox?.doors?.[+k.slice(1)]; if (!d) return null; if (!d.off) this.vox.spare(d); o = d.off.clone(true); } o.traverse(m => { if (m.isMesh) { m.renderOrder = 3; m.frustumCulled = false; if (k === 'w') { m.material = m.material.clone(); m.material.envMap = g.probe(g.head); m.material.envMapIntensity = .9; } } }); g.scene.add(o);
    const j = { k, o, S, hand, own: hand !== null, held: !!S, p: o.position.clone(), q: o.quaternion.clone(), v: V(), w: spin3().multiplyScalar(12), t: 14, r: k === 'w' ? .12 : .22 }; const h = S && this.handAt(S); if (h) { j.off = k === 'w' ? V((S === 'L' ? 1 : -1) * .10, -.13, 0) : V((S === 'L' ? 1 : -1) * .06, -.05, 0); j.rel = k === 'w' ? Q().setFromAxisAngle(UP, 1) : h.q.clone().invert().multiply(j.q); j.p.copy(h.p); } L.push(j); return j;
  },
  junkFly(k, p, v, own) { const j = (this.junk ||= []).find(q => q.held && q.k === k && !q.own) || this.junkMake(k, '', null); if (!j) return; j.held = false; j.hand = null; j.own = !!own; j.p.copy(p); j.v.copy(v); },
  junkDrop(j) { j.o.removeFromParent(); this.junk = this.junk.filter(q => q !== j); },
  /* true while this hand holds a piece of the building */
  junkIn(i) {
    const j = this.junk?.find(q => q.own && q.held && q.hand === i); if (!j) return false; const g = this.g, h = g.hands[i], q = this.sq[i]; q.used = true; if (squeezed(g.pad[h.side])) return true; const v = q.top.clone().multiplyScalar(1.45).clampLength(0, 17), r = x => Math.round(x * 100) / 100; j.held = false; j.hand = null; j.v.copy(v); j.w = spin3().multiplyScalar(4 + v.length()); this.act('hurl', j.k, j.S, [...j.p.toArray(), ...v.toArray()].map(r)); if (v.length() > 4) g.sound.thud(j.p, 2.5, 700, .25, 'bandpass'); return true;
  },
  junkTick(dt) {
    const g = this.g; for (const j of [...this.junk || []]) {
      if (j.held) { const h = this.handAt(j.S); if (!h) { this.junkDrop(j); continue; } const k = this.size_(); j.q.copy(h.q).multiply(j.rel); j.p.copy(j.off).multiplyScalar(k).applyQuaternion(h.q).add(h.p); }
      else {
        if ((j.t -= dt) <= 0) { this.junkDrop(j); continue; } if (!j.rest) { j.v.y -= FALL * dt; const was = j.v.clone(), n = g.gore.move(j, dt, j.r); if (j.own && !j.done && was.length() > 3) for (const [id, q] of this.prey()) { if (q.distanceTo(j.p) > 1.6) continue; if (this.shapes(id).some(s => this.near1(s, j.p).d < j.r + .12)) { j.done = true; const r = x => Math.round(x * 100) / 100, v = was.clone().multiplyScalar(.55).setY(Math.max(1.6, was.y * .3)).clampLength(0, 9); this.act('bash', id, '', [...j.p.toArray(), ...v.toArray()].map(r)); g.buzzAll(.8, 160); j.v.multiplyScalar(.3); break; } }
          if (n) { const hit = -was.dot(n); if (hit > 2) { g.sound.thud(j.p, Math.min(6, hit), j.k === 'w' ? 160 : 210, .25); this.vox?.puff(j.p.clone(), .4); for (let i = 0; i < 6; i++) this.vox?.toss(j.p.clone(), n.clone().multiplyScalar(1.5).add(spin3().multiplyScalar(3)), j.k === 'w' ? 0xb8ac96 : 0x5a3418, [.03, .03 + Math.random() * .05, .02]); if (j.k === 'w' && hit > 5) { j.t = Math.min(j.t, .02); } } j.v.addScaledVector(n, hit * 1.25).multiplyScalar(.6); j.w.multiplyScalar(.45); if (n.y > .5 && j.v.length() < .7) { j.rest = 1; const f = V(0, 0, 1).applyQuaternion(j.q), g_ = V(0, f.y < 0 ? -1 : 1, 0); if (j.k !== 'w') { j.q.premultiply(Q().setFromUnitVectors(f, g_)); j.p.y -= j.r - .03; } } }
          const l = j.w.length(); if (l > .05) j.q.premultiply(Q().setFromAxisAngle(j.w.clone().divideScalar(l), l * dt)); }
      } j.o.position.copy(j.p); j.o.quaternion.copy(j.q); j.o.scale.setScalar(Math.min(1, Math.max(.01, j.t * 3)));
    }
  },
  tidy() { this.rags?.clear(); [...this.junk || []].forEach(j => this.junkDrop(j)); this.mauls?.clear(); this.running = false; this.wind = 1; this.stun = 0; this.ram_ = null; if (this.tag !== 'fight') this.vox?.reset(); },
  maulTick(dt) {
    this.stun = Math.max(0, (this.stun || 0) - dt); if (this.hunter && this.s.phase === 'play' && !this.waking) { this.claws(dt); this.leap(dt); } this.swing_(dt); this.junkTick(dt); if (this.tag !== 'fight') this.vox?.tick(dt); if (this.ram_ && (this.ram_.t += dt) > .34) this.ram_ = null;
  }
});
