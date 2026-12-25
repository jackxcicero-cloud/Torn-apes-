/* Referee for Be the Monster: one monster, twenty runners, three minutes. The server runs one per room; solo players run their own. */
class Arena {
  constructor(tell, o = {}) { this.tell = tell; this.o = Object.assign({ wait: 12, seconds: 180, head: 8, end: 7, runners: 20, chew: 2 }, o); this.in = new Map(); this.phase = 'idle'; this.t = 0; this.gone = new Set(); this.bots = 0; }
  join(id) { if (this.in.has(id)) return; this.in.set(id, { out: this.phase === 'play' || this.phase === 'end' }); if (this.phase === 'idle') this.set('wait', this.o.wait); this.push(); }
  leave(id) { if (!this.in.delete(id)) return; if (!this.in.size) { this.phase = 'idle'; this.monster = null; return; } if (this.phase === 'play' && id === this.monster) this.over('left'); else { this.push(); this.check(); } }
  set(phase, t) { this.phase = phase; this.t = t; }
  begin() {
    const ids = [...this.in.keys()], pick = ids.length > 1 ? ids.filter(i => i !== this.last) : ids; this.monster = this.last = pick[Math.floor(Math.random() * pick.length)];
    this.in.forEach(m => { m.out = false; }); this.ate = 0; this.gone = new Set(); this.bots = Math.max(0, this.o.runners - (ids.length - 1)); this.result = null; this.set('play', this.o.seconds + this.o.head); this.push();
  }
  get hunting() { return this.phase === 'play' && this.t <= this.o.seconds; }
  tag(by, id) {
    if (!this.hunting || by !== this.monster || id === by || (this.ate || 0) - this.t < this.o.chew && this.ate) return false;       // it has to swallow first
    if (/^b\d+$/.test(id)) { const n = Number(id.slice(1)); if (n >= this.bots || this.gone.has(n)) return false; this.gone.add(n); } else { const m = this.in.get(id); if (!m || m.out) return false; m.out = true; }
    this.ate = this.t; this.push(id); this.check(); return true;
  }
  get left() { return this.bots - this.gone.size + [...this.in].filter(([id, m]) => id !== this.monster && !m.out).length; }
  check() { if (this.phase === 'play' && !this.left) this.over('monster'); }
  over(result) { this.result = result; this.took = Math.round(this.o.seconds - this.t); this.set('end', this.o.end); this.push(); }
  tick(dt) { if (this.phase === 'idle') return; this.t -= dt; if (this.t > 0) return; if (this.phase === 'play') this.over('runners'); else if (this.phase === 'end') { this.set('wait', this.o.wait); this.push(); } else this.begin(); }
  push(hit) { this.tell({ t: 'arena', phase: this.phase, time: Math.round(this.t * 10) / 10, seconds: this.o.seconds, monster: this.monster || '', out: [...this.in].filter(([, m]) => m.out).map(([id]) => id), in: [...this.in.keys()], bots: this.bots, gone: [...this.gone], left: this.phase === 'play' ? this.left : 0, result: this.result || '', took: this.took || 0, hit: hit || '' }); }
}
if (typeof module !== 'undefined') module.exports = Arena;
