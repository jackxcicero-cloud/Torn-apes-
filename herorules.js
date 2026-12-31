/* Incursion: the heroes, both maps and the referee. The server and the game use this same file.
   A map is a list of pieces. Everybody builds the same list, so "piece 812 broke" means the same wall for everyone. */
const HERO = {          // hp, how hard one hit can be, and the four moves: grip, trigger, A, B
  webs: { name: 'WEBS', hp: 110, cap: 26, col: [2, 1, 2], hue: '#d8344a', gear: { head: 'h_webs', spine: 'b_webs' }, how: ['WEB SWING: HOLD GRIP. PALM ON A WALL: CLIMB', 'LITTLE WEBS', 'YANK SOMEBODY', 'WEB UP EVERYBODY'] },
  rocket: { name: 'ROCKET SUIT', hp: 120, cap: 26, col: [9, 4, 1], hue: '#f07a22', gear: { head: 'h_rocket', spine: 'c_rocket', back: 'b_rocket', hands: 'gaunt' }, how: ['ROCKET PUNCH', 'HAND BLASTS', 'FLY', 'CHEST LASER'] },
  thunder: { name: 'THUNDER', hp: 130, cap: 34, col: [3, 4, 8], hue: '#5a7cff', gear: { head: 'h_thunder', spine: 'cape_t', right: 'hammer' }, how: ['HAMMER SWING', 'THROW THE HAMMER', 'FLY WITH THE HAMMER', 'LIGHTNING STORM'] },
  titan: { name: 'TITAN', hp: 170, cap: 40, col: [2, 7, 5], hue: '#4fbf8f', gear: { head: 'h_titan', spine: 'c_titan' }, how: ['BIG SLAP', 'GROUND SMASH', 'SUPER JUMP', 'HUGE RAGE'] },
  shield: { name: 'SHIELD', hp: 140, cap: 30, col: [2, 3, 6], hue: '#c98a3c', gear: { head: 'h_shield', left: 'shield_' }, how: ['SHIELD BASH', 'BOUNCING SHIELD', 'BLOCK EVERYTHING', 'SHIELD HITS EVERYBODY'] },
  portals: { name: 'PORTALS', hp: 110, cap: 26, col: [6, 2, 7], hue: '#ffb52e', gear: { head: 'h_portals', spine: 'cape_p' }, how: ['SPARKS', 'MAGIC WHIP', 'OPEN A PORTAL', 'MIRROR WORLD'] },
  hex: { name: 'HEX', hp: 105, cap: 36, col: [8, 1, 3], hue: '#ff3a4a', gear: { head: 'h_hex', spine: 'cape_h' }, how: ['RED BOLT', 'THROW THINGS WITH YOUR MIND', 'LIFT SOMEBODY', 'CONTROL SOMEBODY'] },
  nova: { name: 'NOVA', hp: 125, cap: 30, col: [9, 7, 2], hue: '#ffd45a', gear: { head: 'h_nova', spine: 'c_nova' }, how: ['STAR PUNCH', 'STAR BEAMS', 'FLY REALLY FAST', 'GLOW: NOTHING HURTS YOU'] },
  speed: { name: 'SPEED', hp: 105, cap: 22, col: [2, 6, 9], hue: '#4aa3e8', gear: { head: 'h_speed' }, how: ['THREE QUICK PUNCHES', 'TWENTY PUNCHES', 'SUPER RUN', 'EVERYBODY ELSE IS SLOW'] },
  shrink: { name: 'SHRINK', hp: 105, cap: 34, col: [4, 8, 2], hue: '#79d334', gear: { head: 'h_shrink' }, how: ['STING', 'SHRINK SOMEBODY', 'GO TINY', 'GO GIANT'] },
  claws: { name: 'CLAWS', hp: 125, cap: 32, col: [2, 1, 4], hue: '#b06aff', gear: { head: 'h_claws', hands: 'claws_' }, how: ['SLASH', 'POUNCE', 'BLAST BACK THE DAMAGE YOU TOOK', 'WILD CLAWS'] },
  ghost: { name: 'GHOST', hp: 115, cap: 28, col: [6, 9, 8], hue: '#7fd6c0', gear: { head: 'h_ghost', spine: 'cape_g' }, how: ['COLD PUNCH', 'HEAD BEAM', 'WALK THROUGH WALLS', 'DIAMOND HARD'] },
  hippo: { name: 'HIPPO MAN', hp: 900, cap: 160, col: [6, 5, 7], hue: '#c060ff', mine: 1, gear: { head: 'h_hippo', spine: 'cape_o', chest: 'c_hippo' }, how: ['HIPPO FIST', 'HIPPO ROAR', 'MIND CONTROL', 'BELLY QUAKE'] }
};
const HEROES = Object.keys(HERO), HWAR = { wait: 10, fight: 90, fall: 100, saved: 12, crash: 17, shatter: 300, end: 14, hold: 30, down: 4, fill: 7, need: 5, shards: 14 };
const rnd_ = seed => () => { seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
/* how much room each piece takes: x, y, z from and to, around its own spot, before it is turned */
const WALLB = [-2, 2, 0, 3.6, -.3, 0], SOLID = { para: [-2, 2, 0, .9, -.28, 0], floor_: [-2, 2, -.24, 0, -2, 2], roof_: [-2, 2, -.24, 0, -2, 2], car: [-.9, .9, 0, 1.5, -2.2, 2.2], bus: [-1.25, 1.25, 0, 2.95, -5.2, 5.2], light_: [-.14, .14, 0, 4.9, -.14, .14], signal: [-.14, .14, 0, 4, -.14, .14], tree: [-.24, .24, 0, 2.6, -.24, .24], hydrant: [-.15, .15, 0, .75, -.15, .15], bench: [-.9, .9, 0, .5, -.25, .25], dump: [-1, 1, 0, 1.2, -.75, .75], tower: [-1.2, 1.2, 2.6, 5.7, -1.2, 1.2], bill: [-3, 3, 1.4, 4.4, -.12, .08], vent_: [-.7, .7, 0, .95, -.5, .5] };
const turned = ([a, b, c, d, e, f], r) => r === 1 ? [e, f, c, d, -b, -a] : r === 2 ? [-b, -a, c, d, -f, -e] : r === 3 ? [-f, -e, c, d, a, b] : [a, b, c, d, e, f];
const CITY = { pitch: 32, n: 5, edge: 83 };
/* A piece: k kind, x y z where, r quarter turns, b building, s storey. */
function cityMap() {
  const P = [], R = rnd_(77), pick = l => l[Math.floor(R() * l.length)], add = (k, x, y, z, r = 0, b = -1, s = 0, c) => { P.push({ i: P.length, k, x, y, z, r, b, s, c }); }; let B = 0; const H = 3.6;
  const house = (cx, cz, nx, nz, f, style) => {
    const b = B++, up = { brick: ['p_brick', 'p_brick', 'p_brickl', 'p_brick2'], conc: ['p_conc', 'p_conc', 'p_concl'], glass: ['p_glass', 'p_glass', 'p_glass', 'p_glassl'] }[style], low = style === 'glass' ? ['p_glass', 'p_glassl', 'p_shop'] : ['p_shop', 'p_shop', 'p_door', 'p_gar', up[0]];
    for (let s = 0; s < f; s++) for (let q = 0; q < 4; q++) { const n = q % 2 ? nz : nx, d = (q % 2 ? nx : nz) * 2; for (let i = 0; i < n; i++) { const u = -n * 2 + 2 + 4 * i, [x, z] = q === 0 ? [u, d] : q === 1 ? [d, -u] : q === 2 ? [-u, -d] : [-d, u]; add(s ? pick(up) : pick(low), cx + x, s * H, cz + z, q, b, s); if (s === f - 1) add('para', cx + x, f * H, cz + z, q, b, f); } }
    for (let s = 1; s <= f; s++) for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) add(s === f ? 'roof_' : 'floor_', cx - nx * 2 + 2 + 4 * i, s * H, cz - nz * 2 + 2 + 4 * j, 0, b, s);
    const t = R(); if (t < .35) add('tower', cx + (R() - .5) * (nx - 2) * 3, f * H, cz + (R() - .5) * (nz - 2) * 3, 0, b, f); else if (t < .6) add('bill', cx, f * H, cz + nz * 2 - 2, 0, b, f); add('vent_', cx - nx * 2 + 3, f * H, cz - nz * 2 + 3, Math.floor(R() * 4), b, f); if (nx * nz > 12) add('vent_', cx + nx * 2 - 3, f * H, cz - nz * 2 + 4, 1, b, f);
  };
  for (let a = -2; a <= 2; a++) for (let c = -2; c <= 2; c++) {
    const x = a * CITY.pitch, z = c * CITY.pitch; if (!a && !c) continue; const t = R(), f = 2 + Math.floor(R() * 5.4), st = pick(['brick', 'brick', 'conc', 'glass']);
    if ((a === -1 && c === 1) || (a === 2 && c === -1)) { for (let i = 0; i < 9; i++) add('tree', x + ((i % 3) - 1) * 7 + R() * 2, 0, z + (Math.floor(i / 3) - 1) * 7 + R() * 2); for (const s of [-1, 1]) { add('bench', x + s * 3.6, 0, z + 3.5, s > 0 ? 3 : 1); add('bench', x + s * 3.6, 0, z - 3.5, s > 0 ? 3 : 1); } }
    else if (t < .5) house(x, z, pick([4, 5]), pick([4, 5]), f, st); else if (t < .8) { house(x - 6, z, 2, 5, Math.max(2, f - 1), st); house(x + 6, z, 2, pick([4, 5]), Math.min(6, f + 1), pick(['brick', 'conc'])); add('dump', x, 0, z + (R() - .5) * 8, 1); } else { house(x, z - 6, 5, 2, f, st); house(x, z + 6, pick([3, 5]), 2, Math.max(2, f - 2), pick(['brick', 'conc'])); }
    add('hydrant', x + 11.2, 0, z + 11.2); add('light_', x - 11.4, 0, z + 11.6, 0); add('light_', x + 11.4, 0, z - 11.6, 2); if (R() < .6) add('tree', x + 11, 0, z + (R() - .5) * 12); if (R() < .6) add('tree', x - 11, 0, z + (R() - .5) * 12); if (R() < .4) add('bench', x + (R() - .5) * 12, 0, z + 11.3, 0);
    for (const [q, w] of [[0, .62], [1, .5]]) if (R() < w) { const u = (R() - .5) * 16; q ? add('car', x + u, 0, z + 13.6, 1, -1, 0, Math.floor(R() * 6)) : add('car', x + 13.6, 0, z + u, R() < .5 ? 0 : 2, -1, 0, Math.floor(R() * 6)); }
  }
  add('bus', 18, 0, -40, 0); add('bus', -46, 0, 18, 1); add('bus', 50, 0, 40, 2); for (const s of [-1, 1]) for (const q of [-1, 1]) { add('signal', s * 11.6, 0, q * 11.6, q > 0 ? 0 : 2); add('tree', s * 10.6, 0, q * 6); add('bench', s * 8, 0, q * 10.4, q > 0 ? 2 : 0); }
  return { P, B, box: p => { const q = turned(SOLID[p.k] || WALLB, p.r); return [q[0] + p.x, q[1] + p.x, q[2] + p.y, q[3] + p.y, q[4] + p.z, q[5] + p.z]; } };
}
/* The rule of falling down: when a storey has lost most of its walls, that storey and everything on it comes down. */
class Ruin {
  constructor(m) { this.m = m; this.gone = new Set(); this.walls = new Map(); this.left = new Map(); this.by = new Map(); for (const p of m.P) if (p.b >= 0) { const k = p.b * 100 + p.s; if (!this.by.has(p.b)) this.by.set(p.b, []); this.by.get(p.b).push(p); if (p.k.startsWith('p_')) this.walls.set(k, (this.walls.get(k) || 0) + 1); } for (const [k, n] of this.walls) this.left.set(k, n); }
  hit(ids) {          // gives back everything that is newly broken, and which buildings came down
    const out = [], down = []; const lose = p => { if (this.gone.has(p.i)) return; this.gone.add(p.i); out.push(p.i); if (p.b >= 0 && p.k.startsWith('p_')) { const k = p.b * 100 + p.s; this.left.set(k, this.left.get(k) - 1); } };
    const look = new Set(); for (const i of ids) { const p = this.m.P[i]; if (p && !this.gone.has(i)) { lose(p); if (p.b >= 0) look.add(p.b); } }
    for (const b of look) for (let s = 0; s < 9; s++) { const k = b * 100 + s, n = this.walls.get(k); if (!n) break; if (this.left.get(k) < n * .38) { const f = this.by.get(b).filter(p => p.s >= s && !this.gone.has(p.i)); if (f.length) { down.push([b, s]); f.forEach(lose); } break; } }
    return { out, down };
  }
}
/* ---------- Shatterworld: pieces of every world, thrown together. 460 metres from one end to the other. ---------- */
const SHAT = { R: 232, in: 36, mid: 118 }, LANDS = ['carnival', 'candy', 'school', 'trains', 'docks', 'toys', 'home', 'lab', 'city', 'dead', 'snow', 'candy', 'carnival', 'toys'];
const hash_ = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); }, ease_ = (a, b, v) => { const t = Math.max(0, Math.min(1, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
function region(x, z) {          // which piece of the world this is, and how far it is to the nearest crack
  const wob = 5 * Math.sin(x * .031 + z * .012) + 4 * Math.sin(z * .043 - x * .017), r = Math.hypot(x, z) + wob * Math.min(1, Math.hypot(x, z) / 60), a = (Math.atan2(z, x) + Math.PI * 2) % (Math.PI * 2);
  if (r < SHAT.in) return { id: -1, r, d: SHAT.in - r, mid: 0, next: Math.floor(a / (Math.PI / 3)), side: 0 }; const n = r < SHAT.mid ? 6 : 8, w = Math.PI * 2 / n, q = (a + (n === 8 ? .3 : 0)) % (Math.PI * 2), i = Math.floor(q / w), f = q / w - i, e = Math.min(f, 1 - f) * w * r, d1 = r < SHAT.mid ? Math.min(r - SHAT.in, SHAT.mid - r) : r - SHAT.mid;
  return { id: n === 6 ? i : 6 + i, r, d: Math.min(e, d1), e, f, i, n, d1, mid: Math.abs(f - .5) * w * r };
}
const tall_ = id => id < 0 ? 3 : 1.5 + hash_(id + 3) * 9;
function land(x, z) {
  const g = region(x, z); let h = tall_(g.id); const around = (a, b, d, w) => a + (b - a) * .5 * (1 - ease_(0, w, d));
  if (g.id >= 0) { h = around(h, tall_((g.n === 6 ? 0 : 6) + (g.i + (g.f < .5 ? g.n - 1 : 1)) % g.n), g.e, 9); if (g.r < SHAT.mid) { h = around(h, 3, g.r - SHAT.in, 10); if (SHAT.mid - g.r < 10) h = around(h, 5, SHAT.mid - g.r, 10); } else h = around(h, 5, g.r - SHAT.mid, 10); } else h = around(h, 5, g.d, 10);
  h += (Math.sin(x * .09 + z * .05) * Math.sin(z * .07 - x * .03)) * 1.3 * ease_(0, 30, g.r); const road = g.id < 0 ? 0 : 1 - ease_(3.5, 6.5, g.mid);          // in the middle of every piece the ground holds together, so there is always a way across
  return h - (h + 5.5) * (1 - ease_(1.6, 4.6, g.d)) * (g.id < 0 ? .25 : 1 - road);
}
function shatterMap() {
  const P = [], R = rnd_(4242), add = (k, x, z, s = 1, r = Math.floor(R() * 4), dy = 0, c) => { P.push({ i: P.length, k, x, z, y: land(x, z) - .15 * s + dy, r, w: s, b: -1, s: 0, c }); };
  const KIT = { carnival: [['tent', 1.3], ['ferris', 1.5]], candy: [['icecream', 1.3], ['cane_', 1.6], ['lolly_', 1.7], ['cane_', 1.2], ['lolly_', 1.2]], school: [['school_', 1.4], ['bus', 1], ['bus', 1]], trains: [['traincar', 1.15], ['traincar', 1.15], ['traincar', 1.15], ['arch', 1.4]], docks: [['boat', 1.5], ['lighth', 1.5], ['boat', 1]], toys: [['windup', 1.8], ['blocks', 1.7], ['blocks', 1.1]], home: [['hut', 1.2], ['hut', 1], ['car', 1.1]], lab: [['tank_', 1.7], ['tank_', 1.2], ['tank_', 1], ['crystal', 1.4]], city: [['car', 1], ['bus', 1], ['tower', 1.4], ['bill', 1.5]], dead: [['arch', 1.6], ['spike', 1.8], ['dtree', 1.6]], snow: [['hut', 1.1], ['snowp', 2.4], ['snowp', 1.8]] }, FILL = { carnival: ['lolly_', 'dtree', 'bench'], candy: ['cane_', 'lolly_'], school: ['tree', 'bench', 'light_'], trains: ['spike', 'light_', 'signal'], docks: ['spike', 'bench'], toys: ['blocks', 'cane_'], home: ['tree', 'tree', 'hydrant'], lab: ['crystal', 'crystal'], city: ['car', 'light_', 'hydrant', 'dump', 'pile'], dead: ['dtree', 'spike', 'dtree'], snow: ['snowp', 'snowp', 'crystal'] };
  const used = []; const free = (x, z, d) => { const g = region(x, z); return g.d > Math.min(d + 1, 12) && Math.hypot(x, z) < SHAT.R - 8 - d && used.every(([a, b, c]) => Math.hypot(a - x, b - z) > c + d); }, put = (id, d, tries = 60) => { const n = id < 6 ? 6 : 8, w = Math.PI * 2 / n; for (let t = 0; t < tries; t++) { const i = id < 6 ? id : id - 6, a = (i + .12 + R() * .76) * w - (n === 8 ? .3 : 0), r = id < 6 ? 46 + R() * 62 : 126 + R() * 92, x = Math.cos(a) * r, z = Math.sin(a) * r; if (region(x, z).id === id && free(x, z, d)) { used.push([x, z, d]); return [x, z]; } } return null; };
  add('gate', 0, 0, 1.5, 0); used.push([0, 0, 10]); add('hippo_', 0, -22, 1.6, 0); for (let i = 0; i < 6; i++) { const a = i / 6 * Math.PI * 2 + .5; add('crystal', Math.cos(a) * 27, Math.sin(a) * 27, .9); }
  const WIDE = { tent: 13, ferris: 13, school_: 12, traincar: 8, boat: 7, lighth: 5, windup: 7, blocks: 6, hut: 7, icecream: 5, arch: 8, bus: 6, bill: 4, tank_: 5, spike: 3, car: 3 };
  for (let id = 0; id < 14; id++) { const L = LANDS[id], big = id < 6 ? 1 : 1.25; for (const [k, s] of KIT[L]) { const at = put(id, (WIDE[k] || 3) * s * big * .8); if (at) add(k, at[0], at[1], s * big, undefined, 0, Math.floor(R() * 6)); } for (let n = 0; n < (id < 6 ? 9 : 15); n++) { const k = FILL[L][Math.floor(R() * FILL[L].length)], s = .7 + R() * .8, at = put(id, (WIDE[k] || 1.6) * s, 20); if (at) add(k, at[0], at[1], s, undefined, 0, Math.floor(R() * 6)); } }
  for (let i = 0; i < 46; i++) { const a = i / 46 * Math.PI * 2; add('spike', Math.cos(a) * (SHAT.R - 2), Math.sin(a) * (SHAT.R - 2), 2.2 + R() * 2.6); }
  const S = []; for (let id = 0; id < 14; id++) for (let n = 0; n < 3; n++) { const at = put(id, 2.2); if (at) S.push(at); }
  return { P, S, box: null };
}

/* ---------- the referee. One for every server, or one inside your own game when you play alone. ---------- */
/* st: in (playing), down (knocked out, back in a moment), dust (gave everything), boss (the giant), out (gone from Shatterworld) */
const STEP_ = new Set(['wait', 'fight', 'fall', 'saved', 'crash']);
class HeroParty {
  constructor(tell, one, o = {}) { this.tell = tell; this.one = one; this.o = Object.assign({}, HWAR, o); this.in = new Set(); this.p = new Map(); this.phase = 'idle'; this.t = 0; this.ev = []; this.map = cityMap(); this.ruin = new Ruin(this.map); this.dirty = false; this.hold = null; this.o.worlds?.add(this); this.close = 0; this.shard = new Map(); this.moved = new Map(); this.g = 'hero'; }
  bot(id) { return /^b\d$/.test(id); }
  get on() { return this.phase === 'fight' || this.phase === 'fall' || this.phase === 'shatter'; }
  who(id) { return this.o.who?.(id) || {}; }
  name(id) { return this.bot(id) ? BOTS_[+id.slice(1) % BOTS_.length] : this.who(id).name || 'SOMEBODY'; }
  fresh(id, hero, lvl = 1) { const H = HERO[hero], max = Math.round(H.hp * (1 + .03 * (lvl - 1))); return { hero, lvl, st: 'in', hp: max, max, ult: 0, kos: 0, n: 0, t: 0, bank: 130, fx: {} }; }
  join(id) { if (this.in.has(id)) return; this.in.add(id); if (this.phase === 'idle') { const L = this.lead, S = !L && this.others().find(q => q.phase === 'shatter'); if (S && this.o.goto?.(id, S)) return; this.reset(); this.phase = 'wait'; this.t = S ? S.t + S.o.end : this.o.wait; if (L) { this.phase = L.phase; this.t = L.t; this.saver = L.saver && [L.saver[0], L.saver[1], L.saver[2], 1]; } } if (!this.p.has(id)) this.p.set(id, this.fresh(id, HEROES[this.p.size % 12])); if (this.phase === 'shatter' && this.who(id).owner) { const a = this.p.get(id); a.st = 'boss'; a.hp = a.max = 9999; } this.crew(); this.push(); this.one(id, { t: 'hero', gone: [...this.ruin.gone], mv: [...this.moved.values()] }); }
  leave(id) { if (!this.in.delete(id)) return; if (this.hold?.id === id) this.hold = null; this.drop(id); this.p.delete(id); if (!this.in.size) { this.phase = 'idle'; this.p.clear(); return; } this.crew(); this.push(); }
  /* computer heroes fill the empty places */
  crew() { const real = [...this.in], want = Math.max(0, Math.min(this.o.fill, this.o.fill + 1 - real.length)); if (!real.includes(this.host)) this.host = real[0]; for (const id of [...this.p.keys()]) if (this.bot(id) && +id.slice(1) >= want) { this.drop(id); this.p.delete(id); } for (let i = 0; i < want; i++) if (!this.p.has('b' + i)) this.p.set('b' + i, this.fresh('b' + i, HEROES[(i * 5 + 2) % 12], 1 + i % 3)); }
  reset() { this.ruin = new Ruin(this.map); this.moved.clear(); this.shard.clear(); this.hold = null; this.close = 0; this.saver = null; this.won = ''; for (const a of this.p.values()) if (a.st !== 'dust') Object.assign(a, { st: 'in', hp: a.max, ult: 0, kos: 0, n: 0, fx: {} }); }
  /* Every server is on the same clock. The first one still in step leads, the others follow it: they all fight, fall and crash together */
  others() { return [...this.o.worlds || []].filter(q => q !== this && q.in.size); }
  get lead() { return [...this.o.worlds || []].find(q => q.in.size && STEP_.has(q.phase)); }
  all(fn) { for (const q of [this, ...this.others()]) if (q === this || STEP_.has(q.phase)) fn(q, q !== this); }
  go(phase, t) { this.phase = phase; this.t = t; this.o.news?.(this); this.push({ what: 'phase', phase }); }
  push(e) { this.dirty = true; if (e) this.ev.push(e); }
  tick(dt) {
    if (this.phase === 'idle') return; const L = STEP_.has(this.phase) && this.lead, F = L && L !== this && L.phase === this.phase; if (F) this.t = L.t; else this.t -= dt; if (this.on) this.step(dt, F && L); if (this.t <= 0 && !F) this.next();
    if ((this.wait_ = (this.wait_ || 0) - dt) < 0 && this.dirty) { this.wait_ = .09; this.dirty = false; const e = this.ev; this.ev = []; this.tell({ t: 'hero', phase: this.phase, time: Math.round(this.t * 10) / 10, host: this.host, p: [...this.p].map(([id, a]) => [id, a.hero, a.st, Math.round(a.hp), a.max, Math.round(a.ult), a.kos, a.lvl, a.n]), close: Math.round(this.close * 1000) / 1000, hold: this.hold ? [this.hold.id, Math.round(this.hold.t * 10) / 10] : null, far: this.far ? this.far() : '', shard: this.phase === 'shatter' ? [...this.shard.keys()] : null, saver: this.saver || null, won: this.won || '', ev: e }); }
  }
  far() { return this.others().length; }
  step(dt, L) {
    for (const [id, a] of this.p) { a.bank = Math.min(130, a.bank + 90 * dt); if (a.st === 'down' && (a.t -= dt) < 0) { a.st = 'in'; a.hp = a.max; a.fx = {}; this.push({ what: 'back', id }); } }
    if (this.phase === 'fall') {
      if (L) { L.pushed = Math.min(120, (L.pushed || 0) + (this.pushed || 0)); this.pushed = 0; this.close = L.close; } else { this.pushed = Math.max(0, (this.pushed || 0) - dt * 22); this.close = Math.min(1, this.close + dt / this.o.fall * (1 - .4 * Math.min(1, this.pushed / 90))); this.t = (1 - this.close) * this.o.fall; } if ((this.beat = (this.beat || 0) + dt) > 1) { this.beat = 0; this.dirty = true; }
      if (this.hold) { this.hold.t += dt; this.dirty = true; if (this.hold.t >= this.o.hold) this.save(this.hold.id); }
    }
    if (this.phase === 'shatter' && (this.glitch = (this.glitch ?? 30) - dt) < 0) { this.glitch = 42; const L = {}; for (const [id, a] of this.p) if (a.st !== 'boss' && a.hero !== 'hippo') L[id] = HEROES[Math.floor(Math.random() * 12)]; this.push({ what: 'glitch', to: L }); }
  }
  next() {
    if (this.phase === 'wait') this.all(q => { q.reset(); q.crew(); q.go('fight', q.o.fight); });
    else if (this.phase === 'fight') this.fall();
    else if (this.phase === 'fall') this.crash();
    else if (this.phase === 'crash') { const W = this.others().filter(q => STEP_.has(q.phase)); this.o.merge?.(this, W); this.world(); for (const q of W) if (q.in.size && q.phase === 'crash') q.world(); }
    else if (this.phase === 'shatter') { this.won = ''; this.go('end', this.o.end); this.lose(); }
    else { this.o.home?.(this); for (const [id, a] of [...this.p]) if (a.st === 'dust' || a.st === 'boss' || a.st === 'out') this.p.set(id, this.fresh(id, a.hero === 'hippo' || a.st === 'boss' ? HEROES[0] : a.hero)); this.reset(); this.crew(); const L = this.lead; if (L && L !== this) { this.close = L.close; this.go(L.phase, L.t); } else this.go('wait', this.o.wait); this.push({ what: 'fresh' }); }
  }
  /* The other worlds come down. All of them, on everybody, at the same moment */
  fall() { this.all(q => { if (q.phase !== 'fight' && q.phase !== 'wait') return; if (q.phase === 'wait') { q.reset(); q.crew(); } q.close = 0; q.pushed = 0; q.hold = null; q.go('fall', q.o.fall); }); }
  /* one person in one world is enough to save every world */
  save(id) { if (this.phase !== 'fall') return; const a = this.p.get(id), n = this.name(id), h = HERO[a.hero].name; a.st = 'dust'; this.o.carve?.(id, n, h); this.all((q, far) => { q.saver = [id, n, h, far ? 1 : 0]; q.hold = null; q.go('saved', q.o.saved); q.push({ what: 'saved', id, name: n, far }); }); }
  crash() { if (this.phase !== 'fall') return; const names = []; this.all(q => { for (const id of q.in) names.push(q.name(id)); }); this.all(q => { q.hold = null; q.names = names; q.o.wreck?.(names); q.go('crash', q.o.crash); q.push({ what: 'crash', names: names.slice(0, 40), order: [...q.p.keys()].sort(() => Math.random() - .5) }); }); }
  world() { this.shard.clear(); this.smap ||= shatterMap(); const L = this.smap.S.map((s, i) => i).sort(() => Math.random() - .5).slice(0, this.o.shards); L.forEach(i => this.shard.set(i, 1)); this.moved.clear(); this.glitch = 30; for (const [id, a] of this.p) { a.st = 'in'; a.hp = a.max; a.n = 0; a.fx = {}; if (this.who(id).owner && this.in.has(id)) { a.st = 'boss'; a.hp = a.max = 9999; } } this.go('shatter', this.o.shatter); }
  lose() { this.push({ what: 'lose', but: this.won }); }
  drop(id) { const a = this.p.get(id); if (!a?.n || this.phase !== 'shatter') return; const f = this.smap.S.map((s, i) => i).filter(i => !this.shard.has(i)).sort(() => Math.random() - .5); for (let k = 0; k < a.n && k < f.length; k++) this.shard.set(f[k], 1); a.n = 0; }
  num(v, m) { return Number.isFinite(v) ? Math.max(-m, Math.min(m, v)) : 0; }
  act(by, d) {
    const own = !!this.who(by).owner, me = by; if (typeof d.as === 'string' && this.bot(d.as) && by === this.host) by = d.as; const a = this.p.get(by); if (!a) return; const k = d.do, vec = (v, m) => Array.isArray(v) ? [0, 1, 2].map(i => this.num(v[i], m)) : [0, 0, 0];
    if (k === 'pick') { const h = HERO[d.hero]; if (!h || (h.mine && !own) || a.st === 'out' || a.st === 'dust' || a.st === 'boss') return; const n = this.fresh(by, d.hero, Math.max(1, Math.min(20, Math.floor(this.num(d.lvl, 20)) || 1))); n.kos = a.kos; n.n = a.n; n.fx = a.fx; if (a.st === 'in' && this.phase !== 'wait') n.hp = Math.max(1, Math.round(n.max * a.hp / a.max)); n.ult = this.phase === 'wait' ? 0 : Math.min(a.ult, 60); if (a.st === 'down') { n.st = 'down'; n.t = a.t; } this.p.set(by, n); return this.push({ what: 'pick', id: by }); }
    if (k === 'skip' && own) { if (d.v === 'fight' && this.phase === 'wait') return this.next(); if (d.v === 'fall') { return this.fall(); } if (d.v === 'crash') { if (this.phase === 'wait' || this.phase === 'fight') this.fall(); return this.crash(); } if (d.v === 'save' && this.phase === 'fall') { this.all((q, far) => { q.saver = [by, this.name(by), '', far ? 1 : 0]; q.hold = null; q.go('saved', q.o.saved); }); return; } if (d.v === 'end' && this.phase === 'shatter') { this.t = 0; } return; }
    if (k === 'fx') { if (typeof d.k !== 'string' || !Array.isArray(d.a) || d.a.length > 40 || !d.a.every(v => Number.isFinite(v) && Math.abs(v) < 1e4)) return; return this.tell({ t: 'hero', fx: d.k.slice(0, 10), a: d.a, z: String(d.z ?? '').slice(0, 24), by }, me); }
    if (k === 'bots') { if (me !== this.host || !Array.isArray(d.b) || d.b.length > 80 || !d.b.every(v => Number.isFinite(v) && Math.abs(v) < 600)) return; this.botAt = d.b; return this.tell({ t: 'hero', bots: d.b }, me); }
    if (k === 'word' && (a.st === 'boss' || own && a.hero === 'hippo' && /^p\d@/.test(d.v))) return this.tell({ t: 'hero', word: String(d.v).slice(0, 12), by });
    if (!this.on || a.st !== 'in' && a.st !== 'boss') return; const boss = a.st === 'boss', H = HERO[a.hero];
    if (k === 'hit') {
      const v = this.p.get(d.id); if (!v || v.st !== 'in' || d.id === by && !d.self) return; if (this.hold?.id === d.id) return; let n = Math.max(0, this.num(d.n, boss ? 400 : own && a.hero === 'hippo' ? 160 : Math.max(H.cap, 40) * (1 + .02 * a.lvl))); if (!boss && a.hero !== 'hippo') { n = Math.min(n, a.bank); a.bank -= n; }
      if (v.fx.hard > this.now()) n *= v.fx.hardk; if (v.fx.tiny > this.now()) n *= 1.35; if (a.fx.tiny > this.now()) n *= .5; if (v.fx.keep > this.now()) v.kept = (v.kept || 0) + n; v.hp -= n; if (n > 0) { a.ult = Math.min(100, a.ult + n * .8); v.ult = Math.min(100, v.ult + n * .35); } const dead = v.hp <= 0; if (dead) { v.hp = 0; v.st = 'down'; v.t = this.o.down + (this.phase === 'shatter' ? 3 : 0); a.kos++; this.drop(d.id); }
      return this.push({ what: 'hit', by, id: d.id, n: Math.round(n), k: vec(d.k, boss || a.hero === 'hippo' ? 60 : 26), s: String(d.s ?? '').slice(0, 8), dead });
    }
    if (k === 'st') {          // webbed up, frozen, lifted, small, slow. Some of them you do to yourself
      const v = this.p.get(d.id), s = String(d.s).slice(0, 6), t = Math.min(boss || own && a.hero === 'hippo' ? 60 : 12, Math.max(0, this.num(d.n, 60))); if (!v || v.st !== 'in' && !(boss && d.id === by)) return; if (['mind', 'puppet'].includes(s) && !(boss || own && a.hero === 'hippo')) return; if (['give', 'take', 'freeze'].includes(s) && !boss && !own) return; if (this.hold?.id === d.id && d.id !== by) return; if (d.id !== by && v.fx.hard > this.now() && v.fx.hardk < .2 && !boss) return;
      if (s === 'hard') { v.fx.hard = this.now() + t; v.fx.hardk = d.id === by ? Math.max(0, Math.min(1, this.num(d.v, 1))) : .5; } else if (s === 'keep') { v.fx.keep = this.now() + t; v.kept = 0; } else { if (s === 'lift') { if (v.fx.lift > this.now() && v.fx.liftby !== by && !boss) return; v.fx.liftby = by; } v.fx[s] = this.now() + t; } if (s === 'give') v.ult = 100; if (s === 'take') v.ult = 0; if (s === 'fight' && !boss) return; return this.push({ what: 'st', by, id: d.id, s, n: t, v: typeof d.v === 'string' ? d.v.slice(0, 12) : this.num(d.v, 99) });
    }
    if (k === 'drag') { const v = this.p.get(d.id); if (!v || !(v.fx.lift > this.now()) || v.fx.liftby !== by) return; return this.tell({ t: 'hero', drag: [d.id, ...vec(d.a, 500)], by }); }
    if (k === 'pup') { if (!(boss || own && a.hero === 'hippo') || !Array.isArray(d.h) || d.h.length !== 14 || !Array.isArray(d.m) || d.m.length !== 4 || ![...d.h, ...d.m].every(q => Number.isFinite(q) && Math.abs(q) < 20)) return; for (const id of (Array.isArray(d.ids) ? d.ids : [d.id]).slice(0, 24)) { const v = this.p.get(id); if (v && Math.max(v.fx.mind || 0, v.fx.puppet || 0) > this.now()) this.tell({ t: 'hero', pup: id, h: d.h, m: d.m }); } return; }
    if (k === 'kept') { const n = Math.min(60, a.kept || 0); a.kept = 0; a.bank += n; return; }
    if (k === 'ult') { if (a.ult < 100 && a.hero !== 'hippo') return; a.ult = 0; a.bank = 400; return this.push({ what: 'ult', id: by }); }
    if (k === 'br') { if (this.phase === 'shatter' || !Array.isArray(d.l)) return; const r = this.ruin.hit(d.l.slice(0, 60).filter(Number.isInteger)); if (r.out.length) this.tell({ t: 'hero', br: r.out, down: r.down, by }); return; }
    if (k === 'mv') { const i = d.i, m = this.phase === 'shatter' ? this.smap : this.map; if (!m || !Number.isInteger(i) || !m.P[i] || !Array.isArray(d.a) || d.a.length !== 4 || !d.a.every(v => Number.isFinite(v) && Math.abs(v) < 500)) return; const row = [i, ...d.a, d.end ? 1 : 0]; this.moved.set(i, row); return this.tell({ t: 'hero', mv: [row], by }, me); }
    if (k === 'push' && this.phase === 'fall') { this.pushed = Math.min(120, (this.pushed || 0) + Math.min(14, Math.abs(this.num(d.n, 14)))); a.ult = Math.min(100, a.ult + 1); return; }
    if (k === 'hold' && this.phase === 'fall' && by === me) { if (d.on) { if (this.hold) return; const q = this.who(me).p; if (q && Math.hypot(q[0], q[2]) > 7) return; this.hold = { id: me, t: 0 }; this.push({ what: 'hold', id: me }); } else if (this.hold?.id === me) { this.hold = null; this.push({ what: 'letgo', id: me }); } return; }
    if (k === 'shard' && this.phase === 'shatter' && !boss && this.shard.has(d.i)) { const q = this.who(me).p, s = this.smap.S[d.i]; if (by === me && q && Math.hypot(q[0] - s[0], q[2] - s[1]) > 7) return; this.shard.delete(d.i); a.n++; return this.push({ what: 'shard', id: by, n: a.n }); }
    if (k === 'gate' && this.phase === 'shatter' && a.n >= this.o.need) { this.won = by; this.go('end', this.o.end); this.push({ what: 'won', id: by, name: this.name(by), hero: H.name }); return this.lose(); }
    if (k === 'bring' && boss) { const v = this.p.get(d.id); if (!v || v.st === 'in' || v.st === 'boss') return; v.st = 'in'; v.hp = v.max; v.fx = {}; return this.push({ what: 'back', id: d.id }); }
  }
  now() { return this.clock_ ? this.clock_() : Date.now() / 1000; }
}
const BOTS_ = ['CAPTAIN CRUMB', 'BIG KEVIN', 'NOODLE', 'MISTER TOAST', 'PICKLE', 'THE DENTIST', 'UNCLE LARRY', 'WAFFLES'];
if (typeof module !== 'undefined') module.exports = { HeroParty, HERO, HEROES, HWAR, cityMap, shatterMap, Ruin, land, region, SHAT };
