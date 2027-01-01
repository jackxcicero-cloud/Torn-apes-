/* Shared machinery: solid world, posable apes, walking, sound. */
const T = AFRAME.THREE, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), UP = V(0, 1, 0), Q = () => new T.Quaternion();
const wpos = o => o.getWorldPosition(V());

/* ---------- tweak these ---------- */
const TUNE = {
  brightness: { warehouse: 2.4, lobby: 1.3, play: 1.6, house: 2.6, candy: 1.05, basement: 2.2, school: 2.6, carnival: 3, den: 2.6, sitcom: 1.5, street: 2.6, bedroom: 2.4, station: 2.2, plant: 2.2, forest: 3.6, morgue: 1.7, steve: 2.2, attic: 2.4, grub: 2.6, toy: 2.0, dock: 2.8, train: 2.2, ring: 2.4, biolab: 2.2, labwing: 2.2, hub: 2.7, backrooms: 2.0, mansion: 2.6 },
  jump: 1.9, keep: 1.2, maxJump: 8.5, hop: 1, gravity: 9.8,        // how hard a push throws you, the top speed, extra lift off the ground
  arm: 1.5, unstick: 1, memory: .1, drag: 5, stickSpeed: 3.2,
  handRoll: 0.9,                                        // how far palms turn inward, in radians
  monsterSize: 1.75,
  stitched: { seconds: 180, head: 12, big: 1.4, butcher: 2.7, reach: .55, rest: 3, chase: 2.0, more: .5, walk: 1.3, pull: 1.5, together: 1.25, alone: .85, bleeding: .7 },      // big: how much larger the Butcher's reach is
  beMonster: { runners: 20, seconds: 180, head: 10, apeSpeed: 3.0, reach: .8, wall: 4.5, punches: 5, rip: 2.6, tired: 40, rest: 5 },
  freeCandy: { van: 4.5, sprint: 1.2, walk: 1.9, rush: 2.5, town: 2.5, door: 6 },
  nightSchool: { seconds: 420, walk: .85, check: 2.4, fooled: 6, notice: .8 },
  carnival: { gate: 11, chase: 2.2, top: 2.9 },
  missing: { chase: 2.5, top: 3.2, walk: 1.5 }, bedtime: { length: 66, lamp: 19, closet: .13 }, cameras: { battery: 15, walk: .95, run: 2.5 }, dead: { pull: .34, tug: .36, back: .08, twin: 1.9 },      // channels 2 to 6
  sim: { order: 7.5, still: 6, rush: 3.4, walk: .8, chase: 2.6, top: 3.2, arm: 6, pry: 13 },      // seconds for the first order, holding still, his speeds, seconds to rip your arm off or pry his fingers
  lockDoors: { prep: 25, hour: 25, pick: 7, inside: 26, roam: 1.25, chase: 2.9 }
};
const BODY = [[0, .15], [-.30, .17], [-.57, .17]];      // body as balls hanging from the eyes: [offset, radius]
const HAND_R = .05;

/* ---------- solid world ---------- */
const World = {
  boxes: [], ceiling: 9,
  /* big maps: only look at the boxes in the same square */
  at(x, z) { const B = this.boxes; if (B.length < 500) return B; if (!B.grid) { B.grid = new Map(); for (const o of B) for (let i = Math.floor((o.a.x - .9) / 3); i <= Math.floor((o.b.x + .9) / 3); i++) for (let j = Math.floor((o.a.z - .9) / 3); j <= Math.floor((o.b.z + .9) / 3); j++) { const k = i * 1000 + j; let l = B.grid.get(k); if (!l) B.grid.set(k, l = []); l.push(o); } } return B.grid.get(Math.floor(x / 3) * 1000 + Math.floor(z / 3)) || []; },
  line(p, q, pad) { const B = this.boxes; if (B.length < 500 || pad > .8) return B; const out = new Set(), n = Math.ceil(Math.hypot(q.x - p.x, q.z - p.z) / .8) || 1; for (let i = 0; i <= n; i++) for (const o of this.at(p.x + (q.x - p.x) * i / n, p.z + (q.z - p.z) * i / n)) out.add(o); return out; },
  deep: null,                                           // a place with a lake: how high the ground is at p, which can be far below 0
  pushOut(p, r, walk) {                                       // moves p out of anything solid; true if it touched
    let hit = false;
    const f = this.deep ? this.deep(p) : 0; if (p.y < f + r) { p.y = f + r; hit = true; }
    if (p.y > this.ceiling - r) { p.y = this.ceiling - r; hit = true; }
    for (const { a, b, step } of this.at(p.x, p.z)) {
      if ((walk && step) || p.x < a.x - r || p.x > b.x + r || p.y < a.y - r || p.y > b.y + r || p.z < a.z - r || p.z > b.z + r) continue;
      const c = p.clone().clamp(a, b), d = p.clone().sub(c), l = d.length();
      if (l >= r) continue;
      hit = true;
      if (l > 1e-5) { p.copy(c).addScaledVector(d, r / l); continue; }
      const out = [[p.x - a.x, 'x', a.x - r], [b.x - p.x, 'x', b.x + r], [p.y - a.y, 'y', a.y - r], [b.y - p.y, 'y', b.y + r], [p.z - a.z, 'z', a.z - r], [b.z - p.z, 'z', b.z + r]]
        .filter(o => o[2] > (this.deep ? this.deep(p) : 0) || o[1] !== 'y').sort((m, n) => m[0] - n[0])[0];
      p[out[1]] = out[2];
    }
    return hit;
  },
  floor(p, up = .45) { let y = 0; for (const { a, b, step } of this.at(p.x, p.z)) if (step && b.y > y && b.y <= p.y + up && p.x > a.x && p.x < b.x && p.z > a.z && p.z < b.z) y = b.y; return y; },          // how high the ground is under p
  see(p, q, pad = 0, eyes) {                                  // is there a straight line through the air from p to q?
    for (const { a, b, net } of this.line(p, q, pad)) { if (eyes && net) continue; let t0 = 0, t1 = 1; for (const k of ['x', 'y', 'z']) { const d = q[k] - p[k], w = k === 'y' ? 0 : pad, lo = a[k] - w, hi = b[k] + w; if (Math.abs(d) < 1e-6) { if (p[k] < lo || p[k] > hi) t1 = -1; continue; } const m = (lo - p[k]) / d, n = (hi - p[k]) / d; t0 = Math.max(t0, Math.min(m, n)); t1 = Math.min(t1, Math.max(m, n)); if (t0 > t1) break; } if (t0 <= t1) return false; }
    return true;
  },
  sweep(from, to, r) {                                  // slide a small ball so it can't skip through walls
    const p = from.clone(), n = Math.max(1, Math.ceil(from.distanceTo(to) / (r * .7))), step = to.clone().sub(from).divideScalar(n);
    let hit = false, end = false;                       // end: still touching when the move is over
    for (let i = 0; i < n; i++) { p.add(step); end = this.pushOut(p, r); if (end) hit = true; }
    return { p, hit, end };
  },
  clear(p, q, pad = 0, y = 1) {                         // is the straight line free of anything at height y?
    for (const { a, b } of this.line(p, q, pad)) {
      if (a.y > y || b.y < y) continue;
      let t0 = 0, t1 = 1, ok = true;
      for (const k of ['x', 'z']) {
        const d = q[k] - p[k], lo = a[k] - pad, hi = b[k] + pad;
        if (Math.abs(d) < 1e-6) { if (p[k] < lo || p[k] > hi) { ok = false; break; } continue; }
        const m = (lo - p[k]) / d, n = (hi - p[k]) / d;
        t0 = Math.max(t0, Math.min(m, n)); t1 = Math.min(t1, Math.max(m, n));
      }
      if (ok && t0 <= t1) return false;
    }
    return true;
  }
};

/* ---------- walking routes ---------- */
const fileURL = u => { const p = window.PRINTS?.[u]; return p ? u + '?v=' + p : u; }; THREE.DefaultLoadingManager.setURLModifier(fileURL);
/* Downloads a few files at a time. One that stops coming for 7 seconds is dropped and asked for again, so a bad moment in the wifi never leaves the game stuck */
const LINE = { busy: 0, wait: [] };
async function grab(u, as) {
  if (LINE.busy >= 6) await new Promise(r => LINE.wait.push(r)); else LINE.busy++;
  try {
    for (let i = 0; ; i++) {
      const stop = new AbortController(); let dog; const feed = () => { clearTimeout(dog); dog = setTimeout(() => stop.abort(), 7000 + i * 6000); };
      try { feed(); const r = await fetch(fileURL(u), { signal: stop.signal }); if (!r.ok) throw Error(u + ' ' + r.status); const L = [], R = r.body.getReader(); for (;;) { const { done, value } = await R.read(); if (done) break; L.push(value); feed(); } const b = new Blob(L, { type: r.headers.get('content-type') || '' }); return as === 'blob' ? b : as === 'json' ? JSON.parse(await b.text()) : await b.arrayBuffer(); }
      catch (e) { if (i > 7) throw Error('could not download ' + u); await new Promise(r => setTimeout(r, Math.min(8000, 500 * 2 ** i))); } finally { clearTimeout(dog); }
    }
  } finally { const next = LINE.wait.shift(); if (next) next(); else LINE.busy--; }
}
class Nav {
  constructor(nodes, edges) { this.n = nodes.map(a => V(a[0], a[2] || 0, a[1])); this.e = edges; this.tall = nodes.some(a => a[2]); this.near_ = nodes.map(() => []); edges.forEach(([a, b]) => { this.near_[a].push(b); this.near_[b].push(a); }); }
  /* keeps somebody on one route until they get there, or until the goal moves. Turning around halfway up the stairs gets nobody anywhere */
  plan(who, to, dt, open) {
    const goal = this.nearest(to); who.since = who.path.length === who.was ? (who.since || 0) + dt : 0; if (who.since > 5) { who.path = []; who.since = 0; }
    if (!who.path.length || who.goal !== goal) { who.path = this.route(who.path.length ? who.path[0] : this.nearest(who.p), goal); who.goal = goal; } while (who.path.length > 1 && open(this.n[who.path[1]])) who.path.shift(); who.was = who.path.length;
  }
  nearest(p) { if (this.tall) { const f = V(p.x, p.y, p.z), up = v => v.clone().add(V(0, .45, 0)); f.y = World.floor(f, .3); const o = this.n.map((n, i) => [n.distanceTo(f) + Math.abs(n.y - f.y) * 3, i]).sort((a, b) => a[0] - b[0]).slice(0, 8); return (o.find(([, i]) => World.see(up(f), up(this.n[i]), .08)) || o[0])[1]; }
    const f = V(p.x, 0, p.z); let best = 0, bd = 1e9; this.n.forEach((n, i) => { const d = n.distanceTo(f) + (World.clear(f, n, .1) ? 0 : 50); if (d < bd) { bd = d; best = i; } }); return best; }
  next(i) { return this.near_[i]; }
  route(a, b) {
    const dist = this.n.map(() => 1e9), prev = [], left = new Set(this.n.keys()); dist[a] = 0;
    while (left.size) {
      let u = -1; for (const i of left) if (u < 0 || dist[i] < dist[u]) u = i; left.delete(u); if (u === b || dist[u] > 1e8) break;
      for (const v of this.next(u)) { const d = dist[u] + this.n[u].distanceTo(this.n[v]) + (this.slow?.has(u < v ? u * 1000 + v : v * 1000 + u) ? 8 : 0); if (d < dist[v]) { dist[v] = d; prev[v] = u; } }
    }
    const out = [b]; while (out[0] !== a && prev[out[0]] !== undefined) out.unshift(prev[out[0]]); return out;
  }
}
const NAV = {
  house: new Nav([[-2.6, .8], [.3, 1.2], [3, .4], [4.1, .4], [4.85, .4], [5.1, -1.4], [6.65, -2.2], [6.65, -3.6], [6.65, -4.9], [2.1, -5.95], [4.2, -5.4], [.6, -5.95], [-1.3, -5.2], [-1.55, -3.6], [-1.6, -2.3], [8.3, -1.5], [7.6, -5.9]],
    [[0, 1], [1, 2], [2, 3], [3, 4], [4, 5], [5, 6], [6, 7], [7, 8], [8, 10], [10, 9], [9, 11], [11, 12], [12, 13], [13, 14], [14, 0], [14, 1], [6, 15], [8, 16]]),
  basement: new Nav([[0, -3.9], [0, -1], [0, 2.6], [0, 4.15], [0, 5.6], [0, 8], [0, 9.6], [0, 11.6], [-2.4, 0], [2.4, 0], [-2.4, -3.2], [2, -3.2]], [[0, 1], [1, 2], [2, 3], [3, 4], [4, 5], [5, 6], [6, 7], [1, 8], [1, 9], [8, 10], [9, 11], [0, 10], [0, 11], [2, 8], [2, 9]]),
  carnival: new Nav([0, 1, 2, 3, 4, 5, 6, 7].map(i => [3.6 * Math.sin(i * Math.PI / 4), 3.6 * Math.cos(i * Math.PI / 4)]).concat([[0, 6.6], [2.4, 6.2], [-5.4, 0], [5.4, 0], [0, -5]]), [[0, 1], [1, 2], [2, 3], [3, 4], [4, 5], [5, 6], [6, 7], [7, 0], [0, 8], [0, 9], [1, 9], [8, 9], [6, 10], [2, 11], [4, 12]]),
  lobby: new Nav([[24.2, 29.2], [24.2, 22], [10, 21.8], [-.6, 21.6], [-.6, 17.4], [-.6, 14.4], [-.6, 11], [-.6, 7.6], [0, 3], [-20, 21.8], [36, 21.8]], [[0, 1], [1, 2], [2, 3], [3, 4], [4, 5], [5, 6], [6, 7], [7, 8], [3, 9], [1, 10]])
};

/* ---------- a posable ape (player, friends, mirror, monster) ---------- */
function cloneRig(src) {
  const c = src.clone(true), map = new Map(), pair = (a, b) => { map.set(a, b); a.children.forEach((k, i) => pair(k, b.children[i])); }; pair(src, c);
  src.traverse(o => { if (o.isSkinnedMesh) { const m = map.get(o); m.skeleton = new T.Skeleton(o.skeleton.bones.map(b => map.get(b)), o.skeleton.boneInverses); m.bind(m.skeleton, o.bindMatrix); } });
  return c;
}
const JELLY = '\nfloat jy = clamp(-(transformed.y + .08) / .6, 0., 1.3), ja = 1. - smoothstep(.17, .32, abs(transformed.x)); transformed.x += uJel.x * jy * jy * ja; transformed.z += uJel.y * jy * jy * ja; transformed.y += uJel.z * jy * ja * .8; transformed.xz *= 1. + uJel.z * jy * ja * 1.1; transformed += objectNormal * sin(position.y * 26.) * uJel.w * ja * min(1., jy * 3.);\n';          // the slime's body lags behind its head
/* a beaten face: first purple and swollen, then split and red. uHurt goes from 0 to 1 */
const BATTER = `\nif (uHurt > 0.) { vec3 q = vBody * 38.; float a = sin(q.x + 1.7 * sin(q.y * .7)) * sin(q.y * 1.1 + 1.3 * sin(q.z * .8)) * .5 + .5, b = sin(q.x * 2.3 + 2.) * sin(q.y * 2.9 + sin(q.x * 1.7) * 1.4) * .5 + .5, f = smoothstep(-.19, -.13, vBody.y) * smoothstep(-.03, .07, vBody.z);
  float p = f * smoothstep(1.02 - uHurt * 1.15, 1.25 - uHurt * 1.05, a), r = f * smoothstep(1.32 - uHurt * 1.05, 1.44 - uHurt * 1.05, b * .75 + a * .25); diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * vec3(.40, .13, .26) + vec3(.012, .0, .012), min(.92, p * 1.1)); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.20, .006, .006) * (.55 + b), r * .95); }\n`;
class Ape {
  static dim = 1;          // how dark the game is right now, for bodies
  constructor(template, scale = 1) {
    this.jelly = { value: new T.Vector4(0, 0, 0, 0) };
    this.root = cloneRig(template); this.scale = scale; this.b = {}; this.rest = {}; this.mats = []; this.worn = {}; this.tint = { value: new T.Color(1, 1, 1) }; this.tintOn = { value: 0 }; this.cut = { value: new T.Vector4(0, 0, 0, 0) }; this.hurt = { value: 0 };
    this.root.position.set(0, 0, 0); this.root.quaternion.identity(); this.root.scale.setScalar(1); this.root.updateMatrixWorld(true);
    const L = {};
    this.root.traverse(o => {
      if (o.isBone) { this.b[o.name] = o; this.rest[o.name] = { q: o.quaternion.clone(), p: o.position.clone(), m: o.getWorldQuaternion(Q()), pm: o.parent.getWorldQuaternion(Q()), inv: o.matrixWorld.clone().invert() }; }
      if (o.isMesh) { o.frustumCulled = false; if (!L[o.material.uuid]) { L[o.material.uuid] = o.material.clone(); if (L[o.material.uuid].transparent) L[o.material.uuid].forceSinglePass = true; this.mats.push(L[o.material.uuid]); this.dye(L[o.material.uuid], true); } o.material = L[o.material.uuid]; }
    });
    this.flesh = []; this.root.traverse(o => { if (o.isSkinnedMesh) this.flesh.push(o); }); this.born = this.flesh.map(o => [o, o.geometry, o.material]); this.kind = '';
    this.root.scale.setScalar(scale); this.root.updateMatrixWorld(true);
    this.L1 = wpos(this.b.upperL).distanceTo(wpos(this.b.foreL)); this.L2 = wpos(this.b.foreL).distanceTo(wpos(this.b.handL));
  }
  /* another body on the same bones: K is one of game.bodies_, or nothing for the plain grub */
  reskin(kind, K) {
    if (this.kind === kind) return; this.kind = kind; this.K = K || null; const old = new Set(this.flesh.map(o => o.material)), home = this.born[0][0].parent || this.home; this.home = home; for (const o of this.flesh) o.removeFromParent(); this.mats = this.mats.filter(m => !old.has(m)); if (this.flesh[0] !== this.born[0][0]) old.forEach(m => m.dispose());
    if (!K) { this.flesh = this.born.map(b => b[0]); for (const o of this.flesh) { home.add(o); if (!this.mats.includes(o.material)) this.mats.push(o.material); } }
    else { const L = {}; this.flesh = []; K.tpl.traverse(q => { if (!q.isSkinnedMesh) return; const id = q.material.uuid; if (!L[id]) { L[id] = q.material.clone(); this.mats.push(L[id]); this.dye(L[id], true); } const o = new T.SkinnedMesh(q.geometry, L[id]); o.position.copy(q.position); o.quaternion.copy(q.quaternion); o.scale.copy(q.scale); o.frustumCulled = false; o.renderOrder = this.ord || 0; home.add(o); o.updateMatrixWorld(true); o.bind(new T.Skeleton(q.skeleton.bones.map(b => this.b[b.name]), q.skeleton.boneInverses), q.bindMatrix); this.flesh.push(o); }); }
    this.simple = this.near = this.close = undefined; if (this.lite_) this.friend(K ? K.lite : this.lite_); else if (this.culls) this.cull();
  }
  /* Only a head and two hands, floating. Everything between them is left out and the open ends are closed with a round cap */
  float(on) {
    if (!!on === !!this.floats) return; this.floats = !!on; const names = o => o.skeleton.bones.map(b => { for (let q = b; q?.isBone; q = q.parent) if (/^(head|hand[LR])$/.test(q.name)) return 1; return 0; }), f = (o, g) => on ? Ape.part(g, names(o)) : g.userData.whole || g;
    for (const o of this.flesh) o.geometry = f(o, o.geometry); for (const q of this.swap || []) { q.full = f(q.o, q.full); q.low = f(q.o, q.low); }
  }
  static part(g, keep) {
    if (g.userData.whole) return g; const C = Ape.parts ||= new Map(); if (C.has(g)) return C.get(g); const A = g.attributes, P = A.position, n = P.count, I = g.index ? g.index.array : [...Array(n).keys()], w = new Uint8Array(n), id = new Int32Array(n), seen = new Map();
    for (let i = 0; i < n; i++) { let s = 0; for (let j = 0; j < 4; j++) s += keep[A.skinIndex.getComponent(i, j)] ? A.skinWeight.getComponent(i, j) : 0; w[i] = s > .5; const k = [P.getX(i), P.getY(i), P.getZ(i)].map(v => Math.round(v * 2e4)).join(); if (!seen.has(k)) seen.set(k, i); id[i] = seen.get(k); }
    const out = [], gone = new Set(), edges = []; for (let t = 0; t < I.length; t += 3) { const v = [I[t], I[t + 1], I[t + 2]], ok = w[v[0]] + w[v[1]] + w[v[2]] === 3; if (ok) out.push(...v); for (let j = 0; j < 3; j++) { const a = v[j], b = v[(j + 1) % 3]; if (ok) edges.push([a, b]); else gone.add(id[b] + '_' + id[a]); } }
    const rim = edges.filter(([a, b]) => gone.has(id[a] + '_' + id[b])), up = new Map(), root = a => { while (up.has(a) && up.get(a) !== a) a = up.get(a); return a; }; for (const [a, b] of rim) up.set(root(id[a]), root(id[b])); const loops = new Map(); for (const e of rim) { const r = root(id[e[0]]); if (!loops.has(r)) loops.set(r, []); loops.get(r).push(e); }
    const big = [...loops.values()].filter(l => l.length > 4), h = new T.BufferGeometry(), N = n + big.reduce((s, l) => s + 1 + l.length * 2, 0); let at = n; for (const k in A) { const a = A[k], arr = new a.array.constructor(N * a.itemSize), b = new T.BufferAttribute(arr, a.itemSize, a.normalized); for (let i = 0; i < n; i++) for (let j = 0; j < a.itemSize; j++) b.setComponent(i, j, a.getComponent(i, j)); h.setAttribute(k, b); }
    const inner = V(), p = V(); big.forEach(l => { const c = V(), m = at; at += 1 + l.length * 2; for (const [a] of l) c.add(p.fromBufferAttribute(P, a)); c.divideScalar(l.length); const N_ = V(); for (const [a, b] of l) N_.add(V().fromBufferAttribute(P, b).sub(c).cross(V().fromBufferAttribute(P, a).sub(c))); N_.normalize(); let r = 0; for (const [a] of l) r += p.fromBufferAttribute(P, a).distanceTo(c) / l.length; inner.copy(c).addScaledVector(N_, -r * .9); let best = l[0][0], bd = 9; for (let i = 0; i < n; i++) { if (!w[i]) continue; const d = p.fromBufferAttribute(P, i).sub(inner), y = d.dot(N_), e = Math.abs(y) + Math.abs(Math.sqrt(Math.max(0, d.lengthSq() - y * y)) - r); if (e < bd) { bd = e; best = i; } }
      const copy = (to, from) => { for (const k in A) for (let j = 0; j < A[k].itemSize; j++) h.attributes[k].setComponent(to, j, A[k].getComponent(/^uv|color/.test(k) ? best : from, j)); }; copy(m, l[0][0]); l.forEach((e, i) => { copy(m + 1 + i * 2, e[0]); copy(m + 2 + i * 2, e[1]); });          // the cap has the colour of the skin next to it
      inner.copy(c).addScaledVector(N_, r * .45); h.attributes.position.setXYZ(m, inner.x, inner.y, inner.z); h.attributes.normal?.setXYZ(m, N_.x, N_.y, N_.z); l.forEach((e, i) => out.push(m + 2 + i * 2, m + 1 + i * 2, m)); });
    h.setIndex(out); h.userData = { whole: g }; h.boundingSphere = g.boundingSphere?.clone() || null; C.set(g, h); return h;
  }
  dye(m, skin) {                                        // recolours only the orange fur, not the face, hands or patch. skin: ears and eyes of the body itself can be missing
    const lid = m.name === 'lid', fur = m.name === 'ape' || lid, K = skin && this.K, eye = skin && (K ? K.eyes : ['eye', 'pupil', 'claw']).includes(m.name), jel = skin && K?.jelly; if (jel && !fur && !eye) { m.customProgramCacheKey = () => 'jelly'; m.onBeforeCompile = s => { s.uniforms.uJel = this.jelly; s.vertexShader = 'uniform vec4 uJel;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>' + JELLY); }; } if (!fur && !eye) return; if (this.K && !skin) { const k = 'dye' + this.K.key; m.customProgramCacheKey = () => k; } if (skin) m.customProgramCacheKey = () => (lid ? 'lidCut' : fur ? 'furCut' : 'eyeCut') + (K ? K.key : ''); m.onBeforeCompile = s => { s.uniforms.uTint = this.tint; s.uniforms.uOn = this.tintOn; let f = '';
      if (skin) { s.uniforms.uCut = this.cut; s.uniforms.uHurt = this.hurt; s.vertexShader = 'varying vec3 vBody;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvBody = position;' + (jel ? JELLY : '')); if (jel) { s.uniforms.uJel = this.jelly; s.vertexShader = 'uniform vec4 uJel;\n' + s.vertexShader; } f = 'uniform vec4 uCut; uniform float uHurt; varying vec3 vBody;\n'; const c = fur && !lid ? 'if (vBody.y > -.11 && vBody.y < .125 && ((uCut.x > .5 && vBody.x > .142) || (uCut.y > .5 && vBody.x < -.142))) discard;'.replace(/\.142/g, K ? K.ear : '.142').replace('> -.11', '> ' + (K?.earY?.[0] || '-.11')).replace('< .125', '< ' + (K?.earY?.[1] || '.125')) : (K ? `if (vBody.y > ${K.eyeY?.[0] || '.006'} && vBody.y < ${K.eyeY?.[1] || '.165'} && (` + '((uCut.z > .5' + (K.stalk ? ' || uCut.x > .5' : '') + ') && vBody.x > .004) || ((uCut.w > .5' + (K.stalk ? ' || uCut.y > .5' : '') + ') && vBody.x < -.004))) discard;' : 'if ((uCut.z > .5 && vBody.x > 0.) || (uCut.w > .5 && vBody.x < 0.)) discard;'); s.fragmentShader = s.fragmentShader.replace('#include <map_fragment>', c + '\n#include <map_fragment>'); }
      s.fragmentShader = f + 'uniform vec3 uTint; uniform float uOn;\n' + (fur ? s.fragmentShader.replace('#include <map_fragment>', '#include <map_fragment>\n{ vec3 g=sqrt(diffuseColor.rgb); float k=' + (this.K?.tone || 'smoothstep(.19,.25,(g.g-g.b)/max(g.r,.01))') + '*uOn; float l=dot(diffuseColor.rgb,vec3(.3,.6,.1))/' + (this.K ? this.K.lum : '.20') + '; diffuseColor.rgb=mix(diffuseColor.rgb,uTint*l+vec3(.012)*l,k); }' + (skin && !lid ? BATTER : '')) : s.fragmentShader); };
  }
  color(c) { if (!c) { this.tintOn.value = 0; return; } this.tintOn.value = 1; this.tint.value.setRGB(...c.map(v => .03 + .97 * v / 9), T.SRGBColorSpace); }
  cull() { this.root.traverse(o => { if (o.isSkinnedMesh) { o.frustumCulled = true; o.boundingSphere = new T.Sphere(this.root.position.clone(), 1.4); o.computeBoundingSphere = () => {}; this.culls = true; } }); }
  order(n) { this.ord = n; this.root.traverse(o => { if (o.isMesh) o.renderOrder = n; }); }
  /* Friends and students further away are drawn simpler: small parts nobody can see from there are left out */
  lod() {
    if (this.own || !Ape.eye) return; const d = this.root.position.distanceToSquared(Ape.eye), near = d < (this.near ? 18 : 14), close = d < (this.close ? 8 : 6); if (near !== this.near) { this.near = near; for (const m of this.mats) if (m.name === 'claw' || m.name === 'thread' || m.name === 'tooth' || m.name === 'scarf2' || m.name === 'tongue') m.visible = near; }
    if (this.swap && close !== this.close) { this.close = close; for (const q of this.swap) q.o.geometry = close ? q.full : q.low; }
  }
  friend(lite) { this.lite_ ||= lite; const L = {}; lite.traverse(o => { if (o.isSkinnedMesh) L[o.material.name] = o.geometry; }); this.swap = []; this.root.traverse(o => { if (o.isSkinnedMesh && L[o.material.name]) this.swap.push({ o, full: o.geometry, low: L[o.material.name] }); }); this.cull(); this.swap.forEach(q => { q.o.boundingSphere.radius = 2; }); }
  env(at, k = .8) { k *= Ape.dim; if (this.simple ??= this.mats.some(m => m.name === 'ape')) this.lod(); for (const m of this.mats) { const tex = at; m.envMapIntensity = m.userData.wet ? k * 1.1 : k; if (m.envMap !== tex) { const had = !!m.envMap; m.envMap = tex; if (!had) m.needsUpdate = true; } } }
  wear(slot, src) {
    if (this.worn[slot]) { this.worn[slot].removeFromParent(); this.mats = this.mats.filter(m => !this.worn[slot].mats.includes(m)); delete this.worn[slot]; }
    const shell = slot === 'body', worn = this.worn.body && !shell; if (shell && !this.own) this.b.head.scale.setScalar(src ? .001 : 1);      // inside a carton there is no head to see
    if (!src) return; const bone = shell || !['hat', 'face'].includes(slot) || (worn && !this.own) ? 'spine' : 'head', o = src.clone(true); o.mats = []; if (worn) o.position.set(0, slot === 'hat' ? .17 : 0, slot === 'hat' ? 0 : .065); else o.position.set(0, 0, 0); o.quaternion.identity();
    if (this.K && !shell) { const f = this.K.fit[slot]; if (f) o.position.add(V(...f)); }
    o.traverse(q => { if (q.isMesh) { q.material = q.material.clone(); if (q.material.userData.wet) rubber(q.material); o.mats.push(q.material); q.renderOrder = this.ord || 0; } }); this.mats.push(...o.mats);
    if (src.userData.move) { const w = o.children[0], y = w.position.y, k = src.userData.move; let first = 0; w.traverse(q => { if (q.isMesh && !first) { first = 1; q.onBeforeRender = () => { const t = performance.now() / 1000; if (k === 1) w.rotation.z = t * 1.6; else { w.position.y = y + .035 * Math.sin(t * 1.7); w.rotation.y = .5 * Math.sin(t * .8); } }; } }); }
    const g = new T.Group(); this.rest[bone].inv.decompose(g.position, g.quaternion, g.scale); g.add(o); g.mats = o.mats; this.b[bone].add(g); this.worn[slot] = g;
  }
  turn(name, axis, ang) {                               // rotate a joint, axis given in the ape's own space
    const r = this.rest[name], d = Q().setFromAxisAngle(axis, ang); this.b[name].quaternion.copy(r.pm).invert().multiply(d).multiply(r.pm).multiply(r.q);
  }
  look(pitch, yaw, roll = 0) { const a = this.rest.head, l = Q().setFromEuler(new T.Euler(-pitch, yaw, roll, 'YXZ')); this.b.head.quaternion.copy(a.pm).invert().multiply(l).multiply(a.pm).multiply(a.q); }
  setWorld(bone, q) { bone.quaternion.copy(bone.parent.getWorldQuaternion(Q()).invert().multiply(q)); }
  reach(S, target, handQ, pole) {                       // two-bone arm: shoulder -> elbow -> wrist
    const up = this.b['upper' + S], fo = this.b['fore' + S], ha = this.b['hand' + S], s = S === 'L' ? 1 : -1;
    const base = this.root.getWorldQuaternion(Q()), sh = wpos(up);
    const d = target.clone().sub(sh), full = this.L1 + this.L2, len = Math.max(d.length(), full * .25), k = Math.max(1, len / (full * .995));
    fo.position.copy(this.rest['fore' + S].p).multiplyScalar(k); ha.position.copy(this.rest['hand' + S].p).multiplyScalar(k);
    const a = this.L1 * k, b = this.L2 * k, dir = d.normalize(), c = T.MathUtils.clamp((a * a + len * len - b * b) / (2 * a * len), -1, 1);
    const side = pole.clone().addScaledVector(dir, -pole.dot(dir)).normalize(), el = sh.clone().addScaledVector(dir, a * c).addScaledVector(side, a * Math.sqrt(1 - c * c));
    const aim = (bone, name, from, to) => { const q = Q().setFromUnitVectors(V(s, 0, 0).applyQuaternion(base), to.clone().sub(from).normalize()); this.setWorld(bone, q.multiply(base).multiply(this.rest[name].m)); bone.updateMatrixWorld(true); };
    aim(up, 'upper' + S, sh, el); aim(fo, 'fore' + S, el, sh.clone().addScaledVector(dir, len));
    this.setWorld(ha, handQ.clone().multiply(this.rest['hand' + S].m)); ha.updateMatrixWorld(true);
  }
  curl(S, point, grip, thumb) {
    const s = S === 'L' ? -1 : 1, Z = V(0, 0, 1);
    [point, grip, grip].forEach((g, i) => { this.turn(`f${i}a${S}`, Z, s * (.12 + g * 1.1)); this.turn(`f${i}b${S}`, Z, s * (.15 + g * 1.3)); });
    this.turn('f3a' + S, UP, s * thumb * .6); this.turn('f3b' + S, UP, s * thumb * .5);
  }
  /* Puts the body under a head, with both hands at given places. head: eye position; dir: look direction. */
  stand(head, dir, hands, hold) {
    const yaw = Math.atan2(dir.x, dir.z), pitch = Math.atan2(dir.y, Math.hypot(dir.x, dir.z)); let d = yaw - (this.yaw ?? yaw); d = Math.atan2(Math.sin(d), Math.cos(d)); this.yaw = (this.yaw ?? yaw) + d * .25;
    this.root.position.copy(head); this.root.rotation.set(0, this.yaw, 0); this.root.translateZ(-.09 * this.scale); this.root.updateMatrixWorld(true); this.look(pitch, d * .75);
    const F = V(0, 0, 1).applyQuaternion(this.root.quaternion), Lf = V(1, 0, 0).applyQuaternion(this.root.quaternion);
    ['L', 'R'].forEach((S, i) => { const s = i ? -1 : 1, h = hands(S, s, F, Lf); this.reach(S, h.p, h.q, V(0, -1, 0).addScaledVector(Lf, s * .7).addScaledVector(F, -.5)); });
  }
  idleHand(head, S, s, F, Lf, phase, k) {               // arms swing like an ape walking on its knuckles
    const on = phase ? 1 : 0, a = phase + (s < 0 ? Math.PI : 0);
    return { p: head.clone().addScaledVector(Lf, s * .27 * k).addScaledVector(F, (.33 + Math.sin(a) * .2 * on) * k).add(V(0, (-.40 + Math.max(0, Math.cos(a)) * .12 * on) * k, 0)), q: handQuat(S, F.clone().addScaledVector(UP, -.35).addScaledVector(Lf, -s * .15).normalize(), UP.clone().addScaledVector(Lf, s * .3)) };
  }
}
/* what the real fingers do: [pointing finger, the others, thumb] from 0 open to 1 closed. A mode can stop them where something is in the hand */
const fingersOf = (g, i) => { const S = i ? 'R' : 'L', b = g.vr ? g.raw[g.hands[i].side]?.buttons : null, v = b ? [b[0]?.value || 0, b[1]?.value || 0, b.slice(3, 6).some(q => q.touched) ? 1 : 0] : [.15, .2, 0]; return g.mode?.clasp?.(S, v) || v; };
const handQuat = (S, fingers, back) => {                // orientation from finger direction + back-of-hand direction
  const x = fingers.clone().multiplyScalar(S === 'L' ? 1 : -1).normalize(), z = x.clone().cross(back).normalize(), y = z.clone().cross(x);
  return Q().setFromRotationMatrix(new T.Matrix4().makeBasis(x, y, z));
};

/* ---------- a computer-controlled ape that walks on its hands ---------- */
class Walker {
  constructor(ape, sound) { this.ape = ape; this.k = ape.scale; this.sound = sound; this.p = V(); this.yaw = 0; this.step = 0; this.stride = 0; this.path = []; this.put(0, 0, 0); }
  get f() { return V(Math.sin(this.yaw), 0, Math.cos(this.yaw)); }
  spot(i, ahead) { const f = this.f; return this.p.clone().addScaledVector(V(f.z, 0, -f.x), (i ? -1 : 1) * .354 * this.k).addScaledVector(f, ahead); }
  put(x, z, yaw, y = 0) { this.p.set(x, y, z); this.yaw = yaw; this.feet = [0, 1].map(i => this.spot(i, .354 * this.k)); this.from = this.feet.map(v => v.clone()); this.path = []; }
  go(target, speed, dt, solid = true) {
    const to = target.clone().sub(this.p).setY(0), d = to.length(); this.speed = speed;
    if (d > .03) { let a = Math.atan2(to.x, to.z) - this.yaw; a = Math.atan2(Math.sin(a), Math.cos(a)); this.yaw += T.MathUtils.clamp(a, -4 * dt, 4 * dt); this.p.addScaledVector(to.normalize(), Math.min(speed * dt, d)); }
    if (solid) { const b = this.p.clone(); b.y += .34 * this.k; World.pushOut(b, .24 * this.k, true); this.p.set(b.x, this.p.y, b.z); }
    const y = World.floor(this.p); if (y !== this.p.y) this.p.y += T.MathUtils.clamp(y - this.p.y, -5 * dt, 3 * dt); return d;
  }
  /* o: look (point), jaw, reachFor (point), asleep, pitch, lift */
  pose(dt, o = {}) {
    const k = this.k, A = this.ape, t = performance.now() / 1000, v = this.speed || 0, rate = v ? (v * 1.05 + .5) * Math.min(1.6, 1.75 / k) : 0;
    if (rate) {
      this.stride += dt * rate; if (this.stride >= 1) { this.stride = 0; if (this.sound) this.sound.thud(this.feet[this.step], k > 1.2 ? 1.6 : .25, k > 1.2 ? 170 : 420); this.step ^= 1; this.from = this.feet.map(q => q.clone()); }
      const i = this.step, e = this.stride * this.stride * (3 - 2 * this.stride); this.feet[i].lerpVectors(this.from[i], this.spot(i, .354 * k + v * .16), e); this.feet[i].y += Math.sin(Math.PI * e) * .18 * k;
    }
    this.speed = 0; const sw = rate ? Math.sin(this.stride * Math.PI) : 0, z = o.asleep;
    A.root.position.set(this.p.x, this.p.y + k * (z ? .79 + Math.sin(t * 1.2) * .012 : .811 + sw * .057) + (o.lift || 0), this.p.z); A.root.rotation.set((z ? .25 : .2 + sw * .06) + (o.pitch || 0), this.yaw, (this.step ? 1 : -1) * sw * .07, 'YXZ'); A.root.updateMatrixWorld(true);
    let py = -.1, yw = 0; if (o.look) { const d = o.look.clone().sub(A.root.position); py = T.MathUtils.clamp(Math.atan2(d.y, Math.hypot(d.x, d.z)), -.7, .6) + .2; yw = Math.atan2(d.x, d.z) - this.yaw; yw = T.MathUtils.clamp(Math.atan2(Math.sin(yw), Math.cos(yw)), -1, 1); }
    A.look(z ? -.5 : py, z ? 0 : yw); A.turn('jaw', V(1, 0, 0), o.jaw || 0);
    const F = this.f, Lf = V(F.z, 0, -F.x);
    ['L', 'R'].forEach((S, i) => { const s = i ? -1 : 1, r = o.reachFor, g = r ? r.clone().addScaledVector(Lf, s * (o.spread ?? .16) * k).addScaledVector(F, -.09 * k) : this.feet[i].clone().add(V(0, .0914 * k, 0)).addScaledVector(F, -.114 * k);
      A.reach(S, g, handQuat(S, F.clone().addScaledVector(UP, r ? 0 : -.35).addScaledVector(Lf, r ? -s * .5 : 0).normalize(), UP), V(0, .2, 0).addScaledVector(Lf, s).addScaledVector(F, -.6)); A.curl(S, o.grip || .12, o.grip || .12, o.grip || 0); });
  }
  /* Heads for a point through doorways. Returns true on arrival. */
  travel(nav, to, speed, dt) {
    const up = v => v.clone().add(V(0, .45, 0)), clear = (a, b, w) => nav.tall ? Math.abs(a.y - b.y) < .3 && World.see(up(a), up(b), w) : World.clear(a, b, w, .4);
    if (clear(this.p, to, .24 * this.k * .7)) { this.path = []; return this.go(to, speed, dt) < .35; }
    this.think = (this.think || 0) - dt;
    if (nav.tall) { if (!this.path.length || this.think < 0) { this.think = .3; nav.plan(this, to, .3, q => clear(this.p, q, .3)); } }
    else if (!this.path.length || this.think < 0) { this.think = .8; this.path = nav.route(nav.nearest(this.p), nav.nearest(to)); if (this.path.length > 1 && clear(this.p, nav.n[this.path[1]], .3)) this.path.shift(); }
    const n = nav.n[this.path[0]], last = this.path.length === 1 && flat(this.p).distanceTo(flat(n)) < .6; if (last) this.squeeze = 2.5;
    if ((this.squeeze = (this.squeeze || 0) - dt) > 0) { this.think = 1; return this.go(to, speed, dt) < .35; }
    if (this.go(n, speed, dt) < .35) this.path.shift(); return false;
  }
}

/* ---------- sound, all synthesised ---------- */
class Sound {
  constructor() { this.vol = .8; }
  start() {
    if (this.c) { if (this.c.state !== 'running') this.c.resume(); return; }
    const c = this.c = new (window.AudioContext || window.webkitAudioContext)(), n = this.noise = c.createBuffer(1, c.sampleRate * 2, c.sampleRate), d = n.getChannelData(0);
    for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    this.out = c.createGain(); this.out.gain.value = this.vol; this.ear = c.createBiquadFilter(); this.ear.type = 'lowpass'; this.ear.frequency.value = 20000; this.hearing = c.createGain(); this.out.connect(this.ear).connect(this.hearing).connect(c.destination); this.deaf(this.lost || 0); this.hum = c.createGain(); this.hum.gain.value = this.humVol || 0; this.hum.connect(this.out);
    for (const [f, g] of [[50, .05], [100.4, .03], [37, .07]]) { const o = c.createOscillator(), k = c.createGain(); o.frequency.value = f; k.gain.value = g; o.connect(k).connect(this.hum); o.start(); }
    const w = c.createBufferSource(), lp = c.createBiquadFilter(), g = c.createGain(); w.buffer = n; w.loop = true; lp.type = 'lowpass'; lp.frequency.value = 180; g.gain.value = .12; w.connect(lp).connect(g).connect(this.hum); w.start(); for (const k in this.raw || {}) this.decode(k);
  }
  /* Recorded lines. Returns a handle: dur (seconds), level() for moving a mouth, at(point) to follow a speaker, stop(). */
  async voices() { this.lines = await grab('assets/voice/list.json', 'json'); this.raw = {}; this.clips = {}; await Promise.all(Object.keys(this.lines).map(async n => { this.raw[n] = await grab(`assets/voice/${n}.mp3`, 'arrayBuffer'); if (this.c) await this.decode(n); })); }
  async decode(n) { if (this.clips[n] || !this.raw?.[n]) return; const raw = this.raw[n]; this.raw[n] = null; try { const b = await this.c.decodeAudioData(raw), d = b.getChannelData(0), k = Math.floor(b.sampleRate / 30), env = []; for (let i = 0; i < d.length; i += k) { let s = 0; for (let j = i; j < Math.min(i + k, d.length); j++) s += d[j] * d[j]; env.push(Math.min(1, Math.sqrt(s / k) * 5)); } this.clips[n] = { b, env }; } catch (e) { /* this browser can't play it: the game goes on without the line */ } }
  voice(n, p, vol = 2) {
    const dur = this.lines?.[n] || 1.5, clip = this.clips?.[n], t0 = performance.now(), age = () => (performance.now() - t0) / 1000; let src, pan;
    if (this.c && clip) { src = this.c.createBufferSource(); src.buffer = clip.b; const g = this.c.createGain(); g.gain.value = p ? vol : Math.min(1, vol * .5); pan = this.panner(p); if (p) { pan.refDistance = 1.6; pan.rolloffFactor = .8; } src.connect(g).connect(pan); src.start(); }
    return { dur, get busy() { return age() < dur; }, level: () => { const a = age(); return a >= dur ? 0 : clip ? clip.env[Math.floor(a * 30)] || 0 : Math.abs(Math.sin(a * 11)) * .6; }, at: q => { if (pan?.positionX) { pan.positionX.value = q.x; pan.positionY.value = q.y; pan.positionZ.value = q.z; } }, stop: () => { try { src?.stop(); } catch (e) { /* already over */ } } };
  }
  setVol(v) { this.vol = v; if (this.out) this.out.gain.value = v; }
  deaf(n) { this.lost = n; if (!this.c) return; const t = this.c.currentTime; this.ear.frequency.cancelScheduledValues(t); this.ear.frequency.setTargetAtTime([20000, 750, 160][n], t, n ? .5 : .05); this.hearing.gain.setTargetAtTime([1, .55, .035][n], t, n ? .5 : .05); }          // ears gone: 1 is muffled, 2 is nearly nothing
  setHum(v) { this.humVol = v; if (this.hum) this.hum.gain.setTargetAtTime(v, this.c.currentTime, .5); }
  panner(p) { if (!p) return this.out; const q = this.c.createPanner(); q.panningModel = 'HRTF'; q.refDistance = 1.2; q.rolloffFactor = 1.3; q.positionX.value = p.x; q.positionY.value = p.y; q.positionZ.value = p.z; q.connect(this.out); return q; }
  thud(p, vol, freq = 300, len = .16, type = 'lowpass', at = 0) {
    if (!this.c) return; const c = this.c, t = c.currentTime + at, s = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain();
    s.buffer = this.noise; f.type = type; f.frequency.value = freq; g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(.001, t + len); s.connect(f).connect(g).connect(this.panner(p)); s.start(t, Math.random()); s.stop(t + len + .05);
  }
  tone(p, f, vol, len = .3, type = 'sine', at = 0, to = f) {
    if (!this.c) return; const c = this.c, t = c.currentTime + at, o = c.createOscillator(), g = c.createGain(); o.type = type; o.frequency.setValueAtTime(f, t); o.frequency.exponentialRampToValueAtTime(to, t + len); g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(.001, t + len); o.connect(g).connect(this.panner(p)); o.start(t); o.stop(t + len);
  }
  click(p) { this.thud(p, .6, 2400, .04, 'bandpass'); this.tone(p, 720, .08, .05, 'square'); }
  lock(p) { this.thud(p, 1.6, 1500, .06, 'bandpass'); this.thud(p, 1.6, 700, .1, 'bandpass', .09); }
  rattle(p) { for (let i = 0; i < 4; i++) this.thud(p, 1.2, 1100 + Math.random() * 1500, .05, 'bandpass', i * .07 + Math.random() * .03); }
  crack(p) { for (let i = 0; i < 6; i++) this.thud(p, 3, 900 + Math.random() * 2200, .05, 'bandpass', i * .045 + Math.random() * .02); this.thud(p, 3, 220, .2); }
  splat(p) { this.thud(p, 4, 500, .35); this.thud(p, 2, 1800, .2, 'bandpass', .04); this.tone(p, 160, .8, .3, 'sine', 0, 40); }
  chime(up = true) { (up ? [523, 659, 784, 1047] : [392, 330, 262]).forEach((f, i) => this.tone(null, f, .12, .5, 'triangle', i * .12)); }
  growl(p, vol, len = 1.3, base = 48) {
    if (!this.c) return; const c = this.c, t = c.currentTime, g = c.createGain(), f = c.createBiquadFilter(), pan = this.panner(p); f.type = 'bandpass'; f.frequency.setValueAtTime(260, t); f.frequency.linearRampToValueAtTime(620, t + len * .4); f.frequency.linearRampToValueAtTime(200, t + len); f.Q.value = 1.4;
    g.gain.setValueAtTime(.001, t); g.gain.linearRampToValueAtTime(vol, t + .15); g.gain.exponentialRampToValueAtTime(.001, t + len);
    for (const m of [1, 1.03, 2.02]) { const o = c.createOscillator(), l = c.createOscillator(), lg = c.createGain(); o.type = 'sawtooth'; o.frequency.setValueAtTime(base * m * 1.3, t); o.frequency.linearRampToValueAtTime(base * m * .8, t + len); l.frequency.value = 23; lg.gain.value = 14; l.connect(lg).connect(o.frequency); o.connect(f); o.start(t); l.start(t); o.stop(t + len); l.stop(t + len); }
    f.connect(g).connect(pan);
  }
  listener(p, f) { if (!this.c) return; const l = this.c.listener; if (l.positionX) { l.positionX.value = p.x; l.positionY.value = p.y; l.positionZ.value = p.z; l.forwardX.value = f.x; l.forwardY.value = f.y; l.forwardZ.value = f.z; } else { l.setPosition(p.x, p.y, p.z); l.setOrientation(f.x, f.y, f.z, 0, 1, 0); } }
  /* Microphone: its loudness moves your mouth and lets monsters hear you. Voice chat (voice.js) sends it only when switched on. */
  async mic(on) {
    if (!on) { this.micStream?.getTracks().forEach(t => t.stop()); this.micStream = this.an = null; return false; }
    if (this.an) return true; this.start();
    try { this.micStream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true } }); this.an = this.c.createAnalyser(); this.an.fftSize = 1024; this.buf = new Float32Array(1024); this.c.createMediaStreamSource(this.micStream).connect(this.an); this.floor = .02; return true; } catch (e) { return false; }
  }
  talking() {                                           // 0 = quiet, 1 = normal speech or louder
    if (!this.an) return 0; this.an.getFloatTimeDomainData(this.buf); let s = 0; for (const v of this.buf) s += v * v; const r = Math.sqrt(s / this.buf.length);
    this.floor += (r - this.floor) * (r < this.floor ? .1 : .0015); return T.MathUtils.clamp((r - this.floor * 1.8 - .008) / .04, 0, 1);
  }
}

/* ---------- flat text panels ---------- */
function panel(w, h, px = 512) {
  const c = document.createElement('canvas'); c.width = px; c.height = Math.round(px * h / w); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4;
  const mesh = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ map: t, transparent: true })); let was = null;
  return { mesh, c, draw(key, fn) { if (key === was) return; was = key; const g = c.getContext('2d'); g.clearRect(0, 0, c.width, c.height); g.textAlign = 'center'; g.textBaseline = 'middle'; fn(g, c.width, c.height); t.needsUpdate = true; } };
}
/* fire: the modelled flames get a hot heart, a red tip that fades out, and never hold still */
/* Wet rubber: a bright window, a strip light and a shiny rim mirrored in it, as strong as the light where you stand */
const rubber = m => {
  m.customProgramCacheKey = () => 'rubber'; m.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', `{ vec3 vd=normalize(vViewPosition), r=inverseTransformDirection(reflect(-vd,normal),viewMatrix); float a=atan(r.x,r.z), lit=dot(reflectedLight.indirectDiffuse+reflectedLight.directDiffuse,vec3(.45,.45,.1))*2.2+.02;
    #define PANE(c,w,y0,y1) smoothstep(w,w*.72,abs(mod(a-(c)+3.1416,6.2832)-3.1416))*smoothstep(y0,y0+.10,r.y)*smoothstep(y1,y1-.10,r.y)
    float g=PANE(.8,.20,.42,.86)*1.5+PANE(-1.1,.07,.05,.92)*1.1+PANE(2.7,.20,.38,.80)*1.3+PANE(-2.4,.07,.10,.9); outgoingLight=outgoingLight*.95+lit*g*vec3(1.,.98,.92)*(.55+.45*pow(1.-max(dot(vd,normal),0.),3.))+lit*.12*pow(1.-max(dot(vd,normal),0.),4.); }
    #include <opaque_fragment>`); }; m.needsUpdate = true; return m;
};
const FIRE = { value: 0 }; setInterval(() => { FIRE.value = performance.now() / 1000 % 1000; }, 33);
const fiery = (m, high = .6) => {
  m.userData.fire = true; m.transparent = true; m.forceSinglePass = true; m.depthWrite = false; m.side = T.DoubleSide; m.blending = T.AdditiveBlending; m.color.setHex(0xffffff); m.customProgramCacheKey = () => 'fire' + high;
  m.onBeforeCompile = s => { s.uniforms.uT = FIRE; s.vertexShader = 'uniform float uT; varying float vH; varying vec3 vN2; varying vec3 vE2;\n' + s.vertexShader.replace('#include <begin_vertex>', `vec3 transformed = position; vH = clamp(position.y / ${high.toFixed(2)}, 0., 1.); float w = vH * vH; transformed.x += w * (.055 * sin(uT * 9. + position.x * 21. + position.y * 7.) + .03 * sin(uT * 17. + position.z * 30.)); transformed.z += w * .05 * sin(uT * 11. + position.x * 17. + 2.); transformed.y *= 1. + .16 * sin(uT * 13. + position.x * 26. + position.z * 19.); vN2 = normalize(normalMatrix * normal); vE2 = normalize(-(modelViewMatrix * vec4(position, 1.)).xyz);`);
    s.fragmentShader = 'varying float vH; varying vec3 vN2; varying vec3 vE2;\n' + s.fragmentShader.replace('#include <opaque_fragment>', 'float rim = pow(abs(dot(normalize(vN2), normalize(vE2))), 1.4); vec3 fc = mix(vec3(1., .78, .34), vec3(1., .30, .05), smoothstep(.05, .5, vH)); fc = mix(fc, vec3(.62, .05, .01), smoothstep(.5, 1., vH)); gl_FragColor = vec4(fc, (1. - smoothstep(.45, 1., vH)) * rim * .85 * smoothstep(-.02, .06, vH));'); };
  m.needsUpdate = true; return m;
};
