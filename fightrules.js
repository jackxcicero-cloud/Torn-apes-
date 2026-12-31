/* Referee for Fight Back: Be the Monster where the runners have legs, doors and guns, and the monster has limbs that can be shot off.
   It keeps what lies around, who holds what, how much each limb can still take, and every hit on the walls in order. */
const Arena_ = typeof Arena === 'undefined' ? require('./arena.js') : Arena;
const FIGHT = {
  loot: 112, walls: 92, doors: 39,                      // how many places, walls and doors the mansion has
  guns: { p: { mag: 8, hurt: 15, wait: .2, load: 1.3, far: 40 }, s: { mag: 2, hurt: 11, wait: .32, load: 1.7, far: 26 } },          // hurt: per bullet; the shotgun fires eight
  box: { a: 12, b: 6 }, limb: { armL: 95, armR: 95, legL: 125, legR: 125 }, back: { arm: 20, leg: 26 }, heal: 6, calm: 4
};
class FightArena extends Arena_ {
  /* one: tell a single person. pos: where somebody is */
  constructor(tell, one, pos, o = {}) {
    super(m => tell({ ...m, g: 'fight', ...(m.t === 'arena' ? this.extra() : {}) }), Object.assign({ wait: 6, seconds: 240, head: 12, end: 9, runners: 8 }, o)); this.one = (id, m) => one?.(id, { ...m, g: 'fight' }); this.pos = pos || (() => null); this.parts = [...Arena_.PARTS, 'legL', 'legR']; this.soft = true; this.fresh();
  }
  fresh() { this.log = []; this.items = []; this.pocket = new Map(); this.limbs = {}; this.off = {}; this.sore = 1e3; this.last_ = new Map(); this.open = new Map(); }
  extra() { return { kind: this.monster ? 'tenant' : '', items: this.items.map(i => [i.k, i.at, i.by || '', i.n, i.side || 'R']), off: Object.keys(this.off), open: [...this.open] }; }
  join(id, map, kind) { const late = this.phase === 'play' || this.phase === 'end'; super.join(id, 0, ''); void late; }
  leave(id) { this.let(id); super.leave(id); }
  begin() {
    this.fresh(); const spots = [...Array(FIGHT.loot).keys()].sort(() => Math.random() - .5), n = this.in.size, put = (k, c, m) => { while (c-- > 0) this.items.push({ k, at: spots.pop(), by: null, n: m }); };
    put('p', 5 + Math.floor(n / 3), 8); put('s', 3 + Math.floor(n / 4), 2); put('a', 10 + n, FIGHT.box.a); put('b', 8 + n, FIGHT.box.b); for (const k in FIGHT.limb) this.limbs[k] = FIGHT.limb[k];
    if (this.npc) { this.turn = !this.turn; if (this.turn) { this.in.set('npc', { kind: '', out: false }); this.boss = 'npc'; } else { this.in.delete('npc'); this.boss = null; } } super.begin(); if (this.turn && this.npc) this.in.delete('npc');
  }
  gun(by) { return this.items.find(i => i.by === by && FIGHT.guns[i.k]); }
  armed(id) { return /^b[0-3]$/.test(id) && this.alive(id); }          // four of the computer grubs find a pistol sooner or later
  let(id) { const i = this.gun(id), p = i && this.pos(id); if (!i) return; i.by = null; i.at = Array.isArray(p) ? [p[0], Math.max(.05, p[1] - 1), p[2]].map(v => Math.round(v * 100) / 100) : Math.floor(Math.random() * FIGHT.loot); this.push(); }
  kill(id, how) { this.let(id); super.kill(id, how); }
  wall(w) { return w >= 200 ? w - 200 < FIGHT.doors : w >= 0 && w < FIGHT.walls; }
  grab(by, what, id, part, v, n) {
    if (['door', 'take', 'load', 'shot', 'put'].includes(what)) { if (this.phase !== 'play') return false; return this[what + '_'](by, id, part, v, n); }
    if (what === 'hold' && this.off['arm' + (part === 'L' ? 'L' : 'R')]) return false;
    const ok = super.grab(by, what, id, part, v); if (ok && what === 'hold') this.arm = part === 'L' ? 'L' : 'R'; return ok;
  }
  door_(by, id, part, v) { const i = Number(id), a = v && Math.max(-1.75, Math.min(1.75, v[0])); if (!Number.isInteger(i) || i < 0 || i >= FIGHT.doors || a === null || a === undefined || by !== this.monster && !this.alive(by) || !this.quick('door', i, .1)) return false; this.open.set(i, a); this.tell({ t: 'grab', do: 'door', id: i, v: [a] }); return true; }
  take_(by, id, side) {
    const i = this.items[Number(id)]; if (!i || i.by || i.at === null || !this.alive(by) || by[0] === 'b' && this.in.get(by) === undefined) return false; const P = this.pocket.get(by) || { a: 0, b: 0 }; this.pocket.set(by, P);
    if (FIGHT.box[i.k]) { if (P[i.k] >= 48) return false; P[i.k] += i.n; i.at = null; this.tell({ t: 'grab', do: 'ammo', id: by, what: i.k, v: [P.a, P.b] }); } else { this.let(by); i.by = by; i.side = side === 'L' ? 'L' : 'R'; i.at = null; this.last_.delete(by + 'shot'); } this.push(); return true;
  }
  put_(by) { if (!this.gun(by)) return false; this.let(by); return true; }
  load_(by) {
    const i = this.gun(by), P = this.pocket.get(by); if (!i || !P) return false; const G = FIGHT.guns[i.k], k = i.k === 'p' ? 'a' : 'b', need = Math.min(G.mag - i.n, P[k]); if (need <= 0 || !this.quick(by, 'load', G.load * .8)) return false; P[k] -= need; i.n += need; this.tell({ t: 'grab', do: 'load', id: by, what: i.k, v: [i.n, P.a, P.b] }); return true;
  }
  /* v: from where to where. part: the limb that was hit, n: with how many bullets */
  shot_(by, id, part, v, n) {
    const bot = this.armed(id) && by === (this.npc ? 'me' : this.monster), who = bot ? id : by, i = bot ? { k: 'p', n: 9 } : this.gun(by); if (!v || !i || i.n < 1 || !bot && !this.alive(by) || !this.quick(who, 'shot', bot ? .5 : FIGHT.guns[i.k].wait)) return false;
    const G = FIGHT.guns[i.k]; i.n--; this.tell({ t: 'grab', do: 'shot', id: who, what: part, v, n: i.n, k: i.k }); const far = Math.hypot(v[0] - v[3], v[1] - v[4], v[2] - v[5]); if (!this.hunting || !part || far > G.far || !(part in this.limbs) || this.off[part]) return true;
    const b = i.k === 's' ? Math.max(1, Math.min(8, Math.round(n || 1))) : 1, d = b * (bot ? 7 : G.hurt) * (i.k === 's' ? Math.max(.25, 1 - far / 16) : 1); this.sore = this.t; this.limbs[part] -= d; if (this.limbs[part] > 0) return true;
    this.limbs[part] = 0; this.off[part] = this.t - FIGHT.back[part.slice(0, 3)]; this.tell({ t: 'grab', do: 'limb', id: part, what: 'off', v }); if (this.held && part === 'arm' + this.arm) super.grab(this.monster, 'drop', this.held.id); this.push(); return true;
  }
  tick(dt) {
    super.tick(dt); if (this.phase !== 'play') return; for (const k in this.off) if (this.t < this.off[k]) { delete this.off[k]; this.limbs[k] = FIGHT.limb[k]; this.tell({ t: 'grab', do: 'limb', id: k, what: 'on' }); this.push(); }
    if (this.sore - this.t > FIGHT.calm) for (const k in this.limbs) if (!this.off[k]) this.limbs[k] = Math.min(FIGHT.limb[k], this.limbs[k] + FIGHT.heal * dt);
  }
}
if (typeof module !== 'undefined') module.exports = { FightArena, FIGHT };
