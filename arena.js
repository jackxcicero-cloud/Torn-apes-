/* Referee for Be the Monster: one monster, twenty runners, three minutes. The server runs one per room; solo players run their own. */
class Arena {
  constructor(tell, o = {}) { this.tell = tell; this.o = Object.assign({ wait: 6, seconds: 180, head: 10, end: 7, runners: 20, punches: 5, tired: 40, rest: 5 }, o); this.in = new Map(); this.phase = 'idle'; this.t = 0; this.gone = new Set(); this.bots = 0; this.broken = new Set(); this.parts = Arena.PARTS; }
  join(id, map, kind) { if (this.in.has(id)) return; if (!this.in.size) this.map = [0, 1, 2].includes(map) ? map : 0; this.in.set(id, { kind: kind === 'butcher' ? kind : '', out: this.phase === 'play' || this.phase === 'end' }); if (this.phase === 'idle') this.set('wait', this.o.wait); this.push(); }
  leave(id) { if (!this.in.delete(id)) return; if (this.held?.id === id) this.held = null; if (!this.in.size) { this.phase = 'idle'; this.monster = null; return; } if (this.phase === 'play' && id === this.monster) this.over('left'); else { this.push(); this.check(); } }
  set(phase, t) { this.phase = phase; this.t = t; }
  begin() {
    const ids = [...this.in.keys()], pick = ids.length > 1 ? ids.filter(i => i !== this.last) : ids; this.monster = this.last = this.in.has(this.boss) ? this.boss : pick[Math.floor(Math.random() * pick.length)];          // boss: the owner asked to always be it
    this.kind = this.in.get(this.monster).kind; this.in.forEach(m => { m.out = false; }); this.held = this.thrown = null; this.broken = new Set(); this.nets = new Map(); this.bleed = null; this.hits = new Map(); this.power = 100; this.rested = this.fist = 1e3; this.cuts = new Map(); this.safe = new Map(); this.gone = new Set(); this.bots = Math.max(0, this.o.runners - (ids.length - 1)); this.result = null; this.set('play', this.o.seconds + this.o.head); this.push();
  }
  get hunting() { return this.phase === 'play' && this.t <= this.o.seconds; }
  alive(id) { if (/^b\d+$/.test(id)) { const n = Number(id.slice(1)); return n < this.bots && !this.gone.has(n); } const m = this.in.get(id); return !!m && !m.out && id !== this.monster; }
  /* what the monster does with its hands: hold, rip, drop, throw, wall (the thrown one hit something hard), land */
  grab(by, what, id, part, v) {
    if (what === 'punch') return this.smash(by, id, v);
    if (!this.hunting || by !== this.monster || !this.alive(id)) return false; const h = this.held, say = () => this.tell({ t: 'grab', do: what, id, what: part, v }), age = o => o.t - this.t;
    if (what === 'hold') { if (this.never?.has(id) || (this.safe.get(id) ?? 1e9) - this.t < .3 || this.thrown?.id === id && age(this.thrown) < .3) return false; if (h) { if (h.id === id) return true; this.held = null; this.tell({ t: 'grab', do: 'drop', id: h.id }); }          // a new grab always counts, even if letting go of the last one got lost
      this.thrown = null; this.held = { id, t: this.t, last: this.t }; part = part === 'L' ? 'L' : 'R'; say(); return true; }
    if (what === 'wall') { if (this.thrown?.id !== id || age(this.thrown) > 4) return false; this.thrown = null; this.kill(id, 'wall'); return true; }
    if (what === 'land') { if (this.thrown?.id === id) this.thrown = null; this.safe.set(id, this.t); say(); return true; }
    if (h?.id !== id) return false;
    if (what === 'drop') { this.held = null; this.safe.set(id, this.t); say(); return true; }
    if (what === 'throw') { if (!v) return false; this.held = null; this.thrown = { id, t: this.t }; say(); return true; }
    if (what === 'scrape') { if (!v || h.sc - this.t < .1) return false; h.sc = this.t; say(); if ((h.rub = (h.rub || 0) + 1) >= 24) this.kill(id, 'wall'); return true; }          // dragged along something: that hurts, and too much of it kills
    if (what === 'saw') { if (!v || !this.parts.includes(part)) return false; say(); return true; }
    if (what !== 'rip' || !this.parts.includes(part) || !this.cuts.has(id) && !this.cuts.set(id, new Set()) || this.cuts.get(id).has(part) || h.last - this.t < .2 && h.n) return false;
    const c = this.cuts.get(id); c.add(part); h.last = this.t; h.n = 1; say(); if (part === 'head' || part === 'half') this.kill(id, part); else if (c.has('armL') && c.has('armR')) this.bleed = { id, t: this.t }; return true;          // no arms left: a few seconds to live
  }
  /* the monster breaks the building: foam takes five punches; every cord it snaps in a net costs a little energy */
  smash(by, id, v) {
    if (!this.hunting || by !== this.monster || !/^f\d{1,3}$/.test(id) || this.broken.has(id) || this.fist - this.t < .22) return false;
    this.fist = this.t; const n = (this.hits.get(id) || 0) + 1; this.hits.set(id, n); if (n >= this.o.punches) this.broken.add(id); this.tell({ t: 'grab', do: 'punch', id, what: n, v }); return true;
  }
  cut(by, id, e) {
    if (!this.hunting || by !== this.monster || !/^n\d{1,3}$/.test(id) || !Array.isArray(e) || !e.length || e.length > 40 || !e.every(i => Number.isInteger(i) && i >= 0 && i < 260)) return false;
    this.power = Math.min(100, this.power + (this.rested - this.t) * this.o.rest * 1.3); this.rested = this.t; const s = this.nets.get(id) || new Set(); e = e.filter(i => !s.has(i)); if (!e.length || this.power < e.length * .5) return false; this.power -= e.length * .8; e.forEach(i => s.add(i)); this.nets.set(id, s); this.tell({ t: 'grab', do: 'cut', id, e }); return true;
  }
  kill(id, how) { if (/^b\d+$/.test(id)) this.gone.add(Number(id.slice(1))); else this.in.get(id).out = true; if (this.held?.id === id) this.held = null; this.push(id, how); this.check(); }
  get left() { return this.bots - this.gone.size + [...this.in].filter(([id, m]) => id !== this.monster && !m.out).length; }
  check() { if (this.phase === 'play' && !this.left) this.over('monster'); }
  over(result) { this.result = result; this.took = Math.round(this.o.seconds - this.t); this.held = this.thrown = null; this.set('end', this.o.end); this.push(); }
  tick(dt) { if (this.phase === 'idle') return; this.t -= dt; const w = this.bleed; if (w && this.phase === 'play' && w.t - this.t > 7) { this.bleed = null; if (this.alive(w.id)) this.kill(w.id, 'arms'); } if (this.t > 0) return; if (this.phase === 'play') this.over('runners'); else if (this.phase === 'end') { this.set('wait', this.o.wait); this.push(); } else this.begin(); }
  push(hit, how) { this.tell({ t: 'arena', phase: this.phase, time: Math.round(this.t * 10) / 10, seconds: this.o.seconds, monster: this.monster || '', map: this.map || 0, kind: this.monster ? this.kind || '' : '', out: [...this.in].filter(([, m]) => m.out).map(([id]) => id), in: [...this.in.keys()], bots: this.bots, gone: [...this.gone], left: this.phase === 'play' ? this.left : 0, result: this.result || '', took: this.took || 0, broken: this.phase === 'play' || this.phase === 'end' ? [...this.broken] : [], nets: this.phase === 'play' || this.phase === 'end' ? [...this.nets || []].map(([k, s]) => [k, [...s]]) : [], hit: hit || '', how: how || '' }); }
}
Arena.PARTS = ['earL', 'earR', 'eyeL', 'eyeR', 'armL', 'armR', 'head', 'half'];
if (typeof module !== 'undefined') module.exports = Arena;
