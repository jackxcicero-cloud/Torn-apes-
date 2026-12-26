/* Referee for Stitched. One player is the Butcher (a computer is, if you are alone); everyone else is sewn to someone by the arm.
   What a grub can be: sewn, cut (set free properly), torn (ripped free and ran), left (the one they ran from), hunter (left behind, caught, now the Butcher's), dead, out. */
class Sewing {
  constructor(tell, o = {}) { this.tell = tell; this.o = Object.assign({ wait: 15, seconds: 240, head: 12, end: 9, pairs: 4, spots: 14, rest: 3 }, o); this.in = new Set(); this.phase = 'idle'; this.t = 0; this.p = new Map(); this.sc = []; }
  join(id) { if (this.in.has(id)) return; this.in.add(id); if (this.phase === 'idle') { this.phase = 'wait'; this.t = this.o.wait; } this.push(); }
  leave(id) {
    if (!this.in.delete(id)) return; if (!this.in.size) { this.phase = 'idle'; this.butcher = null; return; } if (this.phase !== 'play') return this.push(); if (id === this.butcher) return this.over('left');
    const a = this.p.get(id), m = this.p.get(a?.mate); this.p.delete(id); this.drop(id); if (a?.st === 'sewn' && m) m.st = 'cut'; if (this.host === id) this.host = [...this.in][0]; this.push(); this.check();
  }
  begin() {
    const ids = [...this.in].sort(() => Math.random() - .5), pick = ids.filter(i => i !== this.last); this.butcher = ids.length > 1 ? this.last = pick[0] : 'cpu'; this.host = this.butcher === 'cpu' ? ids[0] : this.butcher; const all = ids.filter(i => i !== this.butcher); let b = 0;
    while (all.length % 2 || all.length < this.o.pairs * 2) all.push('b' + b++); this.p = new Map(); for (let i = 0; i < all.length; i += 2) { this.p.set(all[i], { mate: all[i + 1], side: 'R', st: 'sewn', n: i / 2 }); this.p.set(all[i + 1], { mate: all[i], side: 'L', st: 'sewn', n: i / 2 }); }
    const spots = [...Array(this.o.spots).keys()].sort(() => Math.random() - .5); this.sc = spots.slice(0, Math.max(3, Math.ceil(all.length / 4))).map(at => ({ at, by: '' })); this.full = 1e9; this.result = ''; this.phase = 'play'; this.t = this.o.seconds + this.o.head; this.push();
  }
  get hunting() { return this.phase === 'play' && this.t <= this.o.seconds; }
  drop(id) { for (const s of this.sc) if (s.by === id) { s.by = ''; const free = [...Array(this.o.spots).keys()].filter(i => !this.sc.some(q => q !== s && !q.by && q.at === i) && i !== s.at); s.at = free[Math.floor(Math.random() * free.length)]; } }
  /* by: who is asking. what: take, cut, rip, out, caught, tag. id: scissors or person. Returns true when it is allowed. */
  act(by, what, id) {
    const a = this.p.get(by), m = this.p.get(a?.mate); if (!this.hunting) return false; let who = by;
    if (what === 'caught') { const v = this.p.get(id); if (by !== this.butcher || !v || !['sewn', 'cut', 'torn', 'left'].includes(v.st) || this.full - this.t < this.o.rest) return false; this.full = this.t; this.drop(id); who = id; if (v.st === 'sewn') { this.drop(v.mate); v.st = this.p.get(v.mate).st = 'dead'; } else v.st = v.st === 'left' && !/^b/.test(id) ? 'hunter' : 'dead'; }
    else if (!a) return false;
    else if (what === 'take') { const s = this.sc[id]; if (!s || s.by || a.st !== 'sewn' || this.sc.some(q => q.by === by || q.by === a.mate)) return false; s.by = by; }
    else if (what === 'cut') { if (a.st !== 'sewn' || !this.sc.some(q => q.by === by)) return false; a.st = m.st = 'cut'; this.drop(by); }
    else if (what === 'rip') { if (a.st !== 'sewn' || this.sc.some(q => q.by === by)) return false; this.drop(a.mate); a.st = 'torn'; m.st = 'left'; }
    else if (what === 'out') { if (!['cut', 'torn', 'left'].includes(a.st)) return false; a.st = 'out'; }
    else if (what === 'tag') { if (a.st !== 'hunter' || id !== a.mate || m?.st !== 'torn') return false; m.st = 'dead'; who = id; }
    else return false;
    this.push({ what, by, id: who }); this.check(); return true;
  }
  check() { if (this.phase !== 'play') return; for (const [id, a] of this.p) if (!/^b\d/.test(id) && (['sewn', 'cut', 'torn', 'left'].includes(a.st) || (a.st === 'hunter' && this.p.get(a.mate)?.st === 'torn'))) return; this.over('done'); }
  over(r) { this.result = r; this.phase = 'end'; this.t = this.o.end; this.push(); }
  tick(dt) { if (this.phase === 'idle') return; this.t -= dt; if (this.t > 0) return; if (this.phase === 'play') this.over('time'); else if (this.phase === 'end') { this.phase = 'wait'; this.t = this.o.wait; this.push(); } else this.begin(); }
  push(hit) { const on = this.phase === 'play' || this.phase === 'end'; this.tell({ t: 'sew', phase: this.phase, time: Math.round(this.t * 10) / 10, seconds: this.o.seconds, in: this.in.size, butcher: on ? this.butcher : '', host: on ? this.host : '', p: on ? [...this.p].map(([id, a]) => [id, a.mate, a.side, a.st, a.n]) : [], sc: on ? this.sc.map(s => [s.at, s.by]) : [], hit: hit || null, result: this.result || '' }); }
}
if (typeof module !== 'undefined') module.exports = Sewing;
