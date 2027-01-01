/* Referee for Be the Monster: one monster, twenty runners, three minutes. The server runs one per room; solo players run their own. */
class Arena {
  constructor(tell, o = {}) { this.tell = tell; this.o = Object.assign({ wait: 6, seconds: 180, head: 10, end: 7, runners: 20, punches: 5, tired: 40, rest: 5, stuffed: 45, stitches: 6, bell: 22 }, o); this.in = new Map(); this.phase = 'idle'; this.t = 0; this.gone = new Set(); this.bots = 0; this.broken = new Set(); this.parts = Arena.PARTS; this.log = []; this.last_ = new Map(); this.maul = new Map(); this.stuffed = new Map(); }
  join(id, map, kind, rule) { if (this.in.has(id)) return; if (!this.in.size) { this.map = [0, 1, 2].includes(map) ? map : 0; this.rule = Arena.RULES.includes(rule) ? rule : ''; } const n = this.seat(); this.in.set(id, { kind: Arena.KINDS.includes(kind) ? kind : '', out: n < 0 && (this.phase === 'play' || this.phase === 'end') }); if (n >= 0) { this.gone.add(n); this.slip.push(n); this.safe.set(id, this.t - 2); } if (this.phase === 'idle') this.set('wait', this.o.wait); this.push(); if (this.one && this.log.length && this.phase !== 'wait') this.one(id, { t: 'grab', do: 'log', v: this.log }); }
  /* somebody came in the middle of a round: they take the place of a computer grub */
  seat() { if (this.soft || this.phase !== 'play' || this.t < 25) return -1; for (let n = this.bots - 1; n >= 0; n--) { const id = 'b' + n; if (!this.gone.has(n) && this.held?.id !== id && this.thrown?.id !== id && !this.stuffed.has(id) && !this.esc?.carry.has(id)) return n; } return -1; }
  get neat() { return ['taxi', 'butler', 'drown'].includes(this.kind); }          // they do not tear anybody apart
  get long() { return this.o.seconds + (this.rule === 'escape' ? 60 : 0); }
  leave(id) { if (!this.in.delete(id)) return; this.esc?.carry.has(id) && this.lose_(id); this.stuffed.delete(id); if (this.held?.id === id) this.held = null; if (!this.in.size) { this.phase = 'idle'; this.monster = null; return; } if (this.phase === 'play' && id === this.monster) this.over('left'); else { this.push(); this.check(); } }
  set(phase, t) { this.phase = phase; this.t = t; }
  begin() {
    const ids = [...this.in.keys()], pick = ids.length > 1 ? ids.filter(i => i !== this.last) : ids; this.monster = this.last = this.in.has(this.boss) ? this.boss : pick[Math.floor(Math.random() * pick.length)];          // boss: the owner asked to always be it
    this.kind = this.in.get(this.monster).kind; this.in.forEach(m => { m.out = false; }); this.held = this.thrown = null; this.stuffed = new Map(); this.rang = 1e4; this.log = []; this.last_ = new Map(); this.maul = new Map(); this.nicks = new Map(); this.hurled = null; this.broken = new Set(); this.nets = new Map(); this.bleed = null; this.hits = new Map(); this.power = 100; this.rested = this.fist = 1e3; this.cuts = new Map(); this.safe = new Map(); this.gone = new Set(); this.slip = []; this.shine = 1e4; this.seed = 1 + Math.floor(Math.random() * 9999); this.bots = Math.max(0, this.o.runners - (ids.length - 1)); this.total = this.bots + ids.length - 1; this.esc = { need: 5, in: 0, taken: new Set(), carry: new Map(), fled: [] }; this.result = null; this.set('play', this.long + this.o.head); this.push();
  }
  get hunting() { return this.phase === 'play' && this.t <= this.long; }
  alive(id) { if (/^b\d+$/.test(id)) { const n = Number(id.slice(1)); return n < this.bots && !this.gone.has(n); } const m = this.in.get(id); return !!m && !m.out && id !== this.monster; }
  /* what the monster does with its hands: hold, rip, drop, throw, wall (the thrown one hit something hard), land */
  grab(by, what, id, part, v) {
    if (['snip', 'clatter', 'bell', 'dazzle', 'fuse', 'plug', 'flee'].includes(what)) return this.guest_(by, what, id, part, v);
    if (what === 'punch') return this.smash(by, id, v); if (what === 'smash') return this.smash_(by, id, part, v); if (what === 'pick' || what === 'hurl') return this.junk_(by, what, id, part, v);
    if (!this.hunting || by !== this.monster || !this.alive(id) || this.stuffed.has(id)) return false; const h = this.held, say = () => this.tell({ t: 'grab', do: what, id, what: part, v }), age = o => o.t - this.t;
    if (what === 'hold') { if (this.rule === 'dark' && this.shine - this.t < 2) return false; if (this.never?.has(id) || (this.safe.get(id) ?? 1e9) - this.t < .3 || this.thrown?.id === id && age(this.thrown) < .3) return false; if (h) { if (h.id === id) return true; this.held = null; this.tell({ t: 'grab', do: 'drop', id: h.id }); }          // a new grab always counts, even if letting go of the last one got lost
      this.thrown = null; this.held = { id, t: this.t, last: this.t }; part = part === 'L' ? 'L' : 'R'; say(); if (this.lose_(id)) this.push(); return true; }
    if (what === 'wall') { if (this.thrown?.id !== id || age(this.thrown) > 4) return false; if (this.soft) return !!v && this.hurt(id, 1, v, 'throw', 6); this.thrown = null; this.kill(id, 'wall'); return true; }
    if (what === 'slash' && this.neat) return false; if (what === 'slash' || what === 'sock') return this.cut_(what, id, part, v);
    if (what === 'bash') { if (!v || !this.hurled || age(this.hurled) > 4) return false; const big = this.hurled.k === 'd'; this.hurled = null; this.thrown = { id, t: this.t }; if (this.held?.id === id) this.held = null; this.tell({ t: 'grab', do: 'knock', id, v }); return this.hurt(id, big ? 2 : 1.5, v, 'bash'); }
    if (what === 'pounce') { if (this.kind !== 'stray' || !v || !this.quick(by, 'pounce', 3)) return false; if (this.held?.id === id) this.held = null; this.thrown = { id, t: this.t }; if (this.lose_(id)) this.push(); this.tell({ t: 'grab', do: 'knock', id, v }); return this.hurt(id, 2.5, v, 'bash'); }          // the Stray lands on somebody
    if (what === 'land') { if (this.thrown?.id === id) this.thrown = null; this.safe.set(id, this.t); say(); return true; }
    if (h?.id !== id) return false;
    if (what === 'drop') { this.held = null; this.safe.set(id, this.t); say(); return true; }
    if (what === 'throw') { if (!v) return false; this.held = null; this.thrown = { id, t: this.t }; say(); return true; }
    if (what === 'stuff') { if (this.kind !== 'taxi' || !v || h.t - this.t < 1) return false; this.held = null; this.stuffed.set(id, { t: this.t, v, n: 0 }); say(); this.push(); this.check(); return true; }
    if (what === 'sink') { if (this.kind !== 'drown' || h.t - this.t < .5) return false; this.held = null; this.kill(id, 'drown'); return true; }          // pulled through the floor
    if (what === 'serve') { if (this.kind !== 'butler' || h.t - this.t < .8) return false; this.held = null; this.kill(id, 'dinner'); return true; }
    if (what === 'rip' && this.neat) return false;          // one collects, the other one serves. Neither tears
    if (what === 'scrape') { if (!v || h.sc - this.t < .1) return false; h.sc = this.t; say(); return this.hurt(id, .25, v, 'scrape'); }          // dragged along something: that hurts, and too much of it kills
    if (what === 'slam') { if (!v || h.sl - this.t < .18) return false; h.sl = this.t; return this.hurt(id, 1, v, 'slam'); }          // smashed against a wall: seven good ones kill
    if (what === 'saw') { if (!v || !this.parts.includes(part)) return false; say(); return true; }
    if (what !== 'rip' || !this.parts.includes(part) || !this.cuts.has(id) && !this.cuts.set(id, new Set()) || this.cuts.get(id).has(part) || h.last - this.t < .2 && h.n) return false;
    const c = this.cuts.get(id); c.add(part); h.last = this.t; h.n = 1; say(); if (part === 'head' || part === 'half') this.kill(id, part); else if (c.has('armL') && c.has('armR')) this.bleed = { id, t: this.t }; return true;          // no arms left: a few seconds to live
  }
  /* a friend pulls the stitches out (by: a runner, or the monster's screen for a computer grub), a plate breaks, the Butler rings */
  guest_(by, what, id, part, v) {
    if (!this.hunting) return false; const tell = o => this.tell({ t: 'grab', do: what, id, what: part, v, ...o }), free = q => this.alive(q) && !this.stuffed.has(q) && this.held?.id !== q;
    if (what === 'dazzle') { const who = by === this.monster ? /^b\d+$/.test(part) ? part : '' : by; if (this.rule !== 'dark' || !who || !free(who) || this.shine - this.t < 7.5) return false; this.shine = this.t; const h = this.held; this.tell({ t: 'grab', do: 'dazzle', id: who }); if (h) { this.held = null; this.safe.set(h.id, this.t); this.tell({ t: 'grab', do: 'drop', id: h.id }); } return true; }
    if (what === 'fuse' || what === 'plug' || what === 'flee') return this.esc_(by === this.monster ? /^b\d+$/.test(part) ? part : '' : by, what, id, free);
    if (what === 'bell') { if (by !== this.monster || this.kind !== 'butler' || this.rang - this.t < this.o.bell) return false; this.rang = this.t; tell(); return true; }
    if (what === 'snip') { const who = by === this.monster ? /^b\d+$/.test(part) ? part : '' : by, s = this.stuffed.get(id); if (!s || !who || !free(who) || !this.quick(who, 'snip', .3) || !this.quick(id, 'snap', .3)) return false; s.n++; tell({ n: s.n }); if (s.n >= this.o.stitches) { this.stuffed.delete(id); this.safe.set(id, this.t - 1.5); this.tell({ t: 'grab', do: 'free', id, what: who }); this.push(); } return true; }
    if (this.kind !== 'butler' || !/^p\d{1,2}$/.test(id) || !v || !free(by) || !this.quick(by, what, .35)) return false; tell(); const h = this.held; if (part === 'hit' && h) { this.held = null; this.safe.set(h.id, this.t); this.tell({ t: 'grab', do: 'drop', id: h.id }); } return true;          // right on his head: he lets go
  }
  /* Escape: eight fuses lie around, five fix the door. Whoever is caught loses the fuse, and it goes back to where it was */
  esc_(who, what, id, free) {
    const E = this.esc; if (this.rule !== 'escape' || !who || !free(who)) return false; if (what === 'fuse') { const n = /^f[0-7]$/.test(id) ? +id[1] : -1; if (n < 0 || E.in >= E.need || E.taken.has(n) || E.carry.has(who)) return false; E.taken.add(n); E.carry.set(who, n); }
    else if (what === 'plug') { if (!E.carry.delete(who)) return false; E.in++; } else { if (E.in < E.need) return false; E.fled.push(who); if (/^b/.test(who)) this.gone.add(+who.slice(1)); else this.in.get(who).out = true; } this.push(); this.check(); return true;
  }
  lose_(id) { const E = this.esc; if (!E?.carry.has(id)) return false; E.taken.delete(E.carry.get(id)); return E.carry.delete(id); }
  /* how badly somebody is beaten up: 4 pops an eye out, 5.5 the other one, 7 is the end */
  hurt(id, k, v, how, most = 99) {
    if (this.neat) most = Math.min(most, 6);          // they want you whole, more or less
    const was = this.maul.get(id) || 0, n = Math.max(was, Math.min(most, was + k)); this.maul.set(id, n); if (!this.cuts.has(id)) this.cuts.set(id, new Set()); const c = this.cuts.get(id); if (n >= 4) c.add('eyeR'); if (n >= 5.5) c.add('eyeL');
    this.tell({ t: 'grab', do: 'maul', id, what: how, v, n: Math.round(n * 100) / 100 }); if (n >= 7) this.kill(id, 'smash'); return true;
  }
  /* claws leave a gash, and the second one on the same arm or leg takes it off. A fist breaks the bone */
  cut_(what, id, part, v) {
    if (!v || !(['head', 'body'].includes(part) || this.parts.includes(part) && /^(arm|leg)/.test(part)) || !this.quick('claw', what, .22) || !this.quick('claw', id + part, .5)) return false; if (!this.cuts.has(id)) this.cuts.set(id, new Set()); const c = this.cuts.get(id); if (c.has(part)) return false; const k = id + part, leg = part.startsWith('leg');
    if (what === 'sock' && leg) { if (this.nicks.get(k + 's')) return false; this.nicks.set(k + 's', 1); this.tell({ t: 'grab', do: 'snap', id, what: part, v }); return true; }
    this.tell({ t: 'grab', do: what, id, what: part, v }); if (what === 'slash' && /^(arm|leg)/.test(part)) { const n = (this.nicks.get(k) || 0) + 1; this.nicks.set(k, n); if (n > 1) { c.add(part); this.tell({ t: 'grab', do: 'lose', id, what: part, v }); if (c.has('armL') && c.has('armR')) this.bleed = { id, t: this.t }; } return true; }
    return this.hurt(id, what === 'sock' ? 1 : .7, v, what);
  }
  quick(by, what, t) { const k = by + what, n = performance.now() / 1000, l = this.last_.get(k) ?? -1e4; if (n - l < t * .8) return false; this.last_.set(k, n); return true; }
  wall(w) { return w >= 0 && w < 3000; }
  /* v: [which wall or door, along, height, side, how wide, how deep]. Deep: 0 scratches, 1 one layer, 2 all the way, 3 a hole as tall as the monster, 4 a whole door off its hinges */
  smash_(by, id, part, v) {
    if (!this.hunting || by !== this.monster || !v || this.log.length > 1400) return false; const w = Math.round(v[0]), d = Math.max(0, Math.min(4, Math.round(v[5]))); if (!this.wall(w) || d === 4 && !(w >= 200 && this.soft) || Math.abs(v[1]) > 60 || v[2] < -.2 || v[2] > 3.2 || !(v[4] > 0) || v[4] > .8) return false;
    if (!this.quick(by, d > 2 ? 'charge' : d > 1 ? 'burst' : 'smash', d > 2 ? .25 : d > 1 ? .12 : .09)) return false; const q = [w, v[1], v[2], v[3] ? 1 : 0, v[4], d]; this.log.push(q); this.tell({ t: 'grab', do: 'smash', id: by, v: q }); return true;
  }
  /* lumps of wall and whole doors: picked up, thrown */
  junk_(by, what, id, side, v) { if (!this.hunting || by !== this.monster || !/^(w|d\d{1,2})$/.test(id) || !v || !this.quick(by, what, .15)) return false; if (what === 'hurl') this.hurled = { k: id[0], t: this.t }; this.tell({ t: 'grab', do: what, id, what: side === 'L' ? 'L' : 'R', v }); return true; }
  /* the monster breaks the building: foam takes five punches; every cord it snaps in a net costs a little energy */
  smash(by, id, v) {
    if (!this.hunting || by !== this.monster || !/^f\d{1,3}$/.test(id) || this.broken.has(id) || this.fist - this.t < .22) return false;
    this.fist = this.t; const n = (this.hits.get(id) || 0) + 1; this.hits.set(id, n); if (n >= this.o.punches) this.broken.add(id); this.tell({ t: 'grab', do: 'punch', id, what: n, v }); return true;
  }
  cut(by, id, e) {
    if (!this.hunting || by !== this.monster || !/^n\d{1,3}$/.test(id) || !Array.isArray(e) || !e.length || e.length > 40 || !e.every(i => Number.isInteger(i) && i >= 0 && i < 260)) return false;
    this.power = Math.min(100, this.power + (this.rested - this.t) * this.o.rest * 1.3); this.rested = this.t; const s = this.nets.get(id) || new Set(); e = e.filter(i => !s.has(i)); if (!e.length || this.power < e.length * .5) return false; this.power -= e.length * .8; e.forEach(i => s.add(i)); this.nets.set(id, s); this.tell({ t: 'grab', do: 'cut', id, e }); return true;
  }
  kill(id, how) { if (/^b\d+$/.test(id)) this.gone.add(Number(id.slice(1))); else this.in.get(id).out = true; this.stuffed.delete(id); this.lose_(id); if (this.held?.id === id) this.held = null; this.push(id, how); this.check(); }
  get left() { return this.bots - this.gone.size + [...this.in].filter(([id, m]) => id !== this.monster && !m.out).length; }
  check() { if (this.phase === 'play' && this.left <= this.stuffed.size) this.over('monster'); }
  over(result) { if (this.rule === 'escape' && result !== 'left') result = this.esc.fled.length * 2 >= this.total ? 'runners' : 'monster'; this.result = result; this.took = Math.round(this.long - this.t); this.held = this.thrown = null; this.set('end', this.o.end); this.push(); }
  tick(dt) { if (this.phase === 'idle') return; this.t -= dt; const w = this.bleed; if (w && this.phase === 'play' && w.t - this.t > 7) { this.bleed = null; if (this.alive(w.id)) this.kill(w.id, 'arms'); } if (this.phase === 'play') for (const [id, s] of this.stuffed) if (s.t - this.t > this.o.stuffed) { this.kill(id, 'stuffed'); if (this.phase !== 'play') return; } if (this.t > 0) return; if (this.phase === 'play') this.over('runners'); else if (this.phase === 'end') { this.set('wait', this.o.wait); this.push(); } else this.begin(); }
  push(hit, how) { this.tell({ t: 'arena', phase: this.phase, time: Math.round(this.t * 10) / 10, seconds: this.long, monster: this.monster || '', map: this.map || 0, kind: this.monster ? this.kind || '' : '', out: [...this.in].filter(([, m]) => m.out).map(([id]) => id), in: [...this.in.keys()], bots: this.bots, gone: [...this.gone], left: this.phase === 'play' ? this.left : 0, result: this.result || '', took: this.took || 0, broken: this.phase === 'play' || this.phase === 'end' ? [...this.broken] : [], nets: this.phase === 'play' || this.phase === 'end' ? [...this.nets || []].map(([k, s]) => [k, [...s]]) : [], stuffed: [...this.stuffed].map(([id, s]) => [id, Math.round((this.o.stuffed - s.t + this.t) * 10) / 10, ...s.v.slice(0, 4)]), hit: hit || '', how: how || '', rule: this.rule || '', seed: this.seed || 1, slip: this.slip || [], esc: this.rule === 'escape' && this.esc ? { need: this.esc.need, in: this.esc.in, taken: [...this.esc.taken], carry: [...this.esc.carry], fled: this.esc.fled } : undefined }); }
}
Arena.KINDS = ['butcher', 'taxi', 'butler', 'stray', 'drown'];
Arena.RULES = ['escape', 'dark'];
Arena.PARTS = ['earL', 'earR', 'eyeL', 'eyeR', 'armL', 'armR', 'head', 'half'];
if (typeof module !== 'undefined') module.exports = Arena;
