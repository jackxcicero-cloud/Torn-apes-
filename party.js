/* Referees for Your Turn To Be Dead and The Thing Wearing Steve. The server runs one per room; playing alone, your own game runs it.
   tell: everybody. one: a private message to a single player. */
class Party {
  constructor(tell, one, o) { this.tell = tell; this.one = one; this.o = o; this.in = new Set(); this.phase = 'idle'; this.t = 0; this.p = new Map(); this.result = ''; }
  bot(id) { return /^[bc]\d+$/.test(id); }
  is(id, st = 'in') { return this.p.get(id)?.st === st; }
  join(id) { if (this.in.has(id)) return; this.in.add(id); if (this.phase === 'idle') { this.phase = 'wait'; this.t = this.o.wait; } this.push(); }
  leave(id) { if (!this.in.delete(id)) return; if (!this.in.size) { this.phase = 'idle'; return; } if (this.host === id) this.host = [...this.in][0]; if (this.phase === 'play') { this.gone(id); this.p.delete(id); this.push(); this.check(); } else this.push(); }
  gone() {}
  begin() { const ids = [...this.in].sort(() => Math.random() - .5); this.host = ids[0]; this.p = new Map(); this.result = ''; this.phase = 'play'; this.t = this.o.seconds + this.o.head; this.setup(ids); this.push(); }
  get on() { return this.phase === 'play' && this.t <= this.o.seconds; }
  over(r) { if (this.phase !== 'play') return; this.result = r; this.phase = 'end'; this.t = this.o.end; this.push(); }
  tick(dt) { if (this.phase === 'idle') return; this.t -= dt; if (this.phase === 'play') this.step(dt); if (this.t > 0) return; if (this.phase === 'play') this.time(); else if (this.phase === 'end') { this.phase = 'wait'; this.t = this.o.wait; this.push(); } else this.begin(); }
  push(hit) { const on = this.phase === 'play' || this.phase === 'end'; this.tell({ t: 'party', g: this.g, phase: this.phase, time: Math.round(this.t * 10) / 10, seconds: this.o.seconds, in: this.in.size, host: on ? this.host : '', p: on ? [...this.p].map(([id, a]) => [id, a.st, a.n]) : [], hit: hit || null, result: this.result, ...(on || this.g === 'sleep' ? this.more() : {}) }); }
}
/* Everyone lies in a morgue among real bodies while the nurse checks them. in, held (she has them), out (got away), dead. c0..c15 are bodies that were never alive. */
class DeadParty extends Party {
  constructor(tell, one, o = {}) { super(tell, one, Object.assign({ wait: 12, seconds: 240, head: 7, end: 8, slabs: 16 }, o)); this.g = 'dead'; }
  setup(ids) { const s = [...Array(this.o.slabs).keys()].sort(() => Math.random() - .5); ids.forEach((id, i) => this.p.set(id, { st: 'in', n: i < s.length ? s[i] : 100 + i })); s.slice(ids.length).forEach(n => this.p.set('c' + n, { st: 'body', n })); }
  more() { return {}; } step(dt) { for (const [id, v] of this.p) if (v.st === 'held' && (v.t -= dt) < 0) { v.st = 'dead'; this.push({ what: 'eat', id }); this.check(); return; } } time() { for (const a of this.p.values()) if (a.st === 'in' || a.st === 'held') a.st = 'dead'; this.over('time'); }
  act(by, what, id) {
    if (!this.on) return false; const a = this.p.get(by); if (what === 'hold') { const v = this.p.get(id); if (by !== this.host || !v || !['in', 'body'].includes(v.st)) return false; v.st = 'held'; v.t = 7; this.push({ what, id }); return true; }
    if (what === 'eat') { const v = this.p.get(id); if (by !== this.host || v?.st !== 'held') return false; v.st = 'dead'; this.push({ what, id }); this.check(); return true; }
    if (a?.st !== 'in') return false; if (what === 'out') { a.st = 'out'; this.push({ what, id: by }); this.check(); return true; } if (what === 'moved') { this.push({ what, id: by }); return true; }
    if (what === 'shove') { if (id === by || !['in', 'body'].includes(this.p.get(id)?.st)) return false; this.push({ what, id, by }); return true; } return false;
  }
  check() { if (this.phase === 'play' && ![...this.p].some(([id, a]) => (a.st === 'in' || a.st === 'held') && !this.bot(id))) this.over('done'); }
}
/* One person in the house is killed and worn. Only that person is told. in (or so it seems), husk (it was wearing them and moved on), burned. */
class ThingParty extends Party {
  constructor(tell, one, o = {}) { super(tell, one, Object.assign({ wait: 15, seconds: 180, head: 0, end: 10, fill: 7, first: 18, fresh: 55, wear: 105, rest: 12 }, o)); this.g = 'thing'; }
  setup(ids) { this.wearer = null; this.worn = 0; this.first = this.o.first; this.votes = new Map(); this.rot = 0; this.quiet = 0; this.think = 5; ids.forEach((id, n) => this.p.set(id, { st: 'in', n })); for (let n = ids.length; n < this.o.fill; n++) this.p.set('b' + n, { st: 'in', n }); }
  more() { const c = {}; for (const v of this.votes.values()) c[v] = (c[v] || 0) + 1; return { votes: Object.entries(c), need: Math.floor(this.alive.length / 2) + 1, rot: this.rot }; }
  get alive() { return [...this.p.keys()].filter(id => this.is(id)); }
  take() {                                              // the lights go out and it is somebody else
    const old = this.wearer; let can = this.alive.filter(id => id !== old); if (!old && this.in.size >= 3) can = can.filter(id => !this.bot(id)); if (this.in.size === 1 && !old) can = can.filter(id => this.bot(id)); if (this.in.size === 1 && can.some(id => this.bot(id))) can = can.filter(id => this.bot(id));
    if (old && this.p.get(old)) this.p.get(old).st = 'husk'; this.wearer = can[Math.floor(Math.random() * can.length)]; this.worn = 0; this.rot = 0; this.votes.clear(); this.quiet = 8; this.push({ what: 'dark', id: old || '' }); const w = this.wearer; if (w) this.one(this.bot(w) ? this.in.size === 1 ? this.host : '' : w, { t: 'party', g: this.g, you: w }); this.check();
  }
  step(dt) {
    if (!this.wearer) { if ((this.first -= dt) < 0) this.take(); return; } this.worn += dt; this.quiet -= dt; const n = Math.max(0, Math.min(6, Math.floor((this.worn - this.o.fresh) / (this.o.wear - this.o.fresh) * 7))); if (n > this.rot) { this.rot = n; this.push({ what: 'rot', id: this.wearer, n }); } if (this.worn > this.o.wear) return this.take();
    if ((this.think -= dt) < 0) { this.think = 3; const c = this.more().votes.sort((a, b) => b[1] - a[1]), up = this.alive.filter(id => (this.bot(id) || id === this.wearer) && !this.votes.has(id)), v = up[Math.floor(Math.random() * up.length)]; if (v && c.length && c[0][0] !== v && Math.random() < .55) this.vote(v, c[0][0]); else if (v && v !== this.wearer && this.rot >= 3 && Math.random() < .3) this.vote(v, this.wearer); }
  }
  vote(by, id) { if (this.quiet > 0 || !this.wearer || !this.is(by) || !this.is(id) || by === id) return false; if (this.votes.get(by) === id) this.votes.delete(by); else this.votes.set(by, id); const m = this.more(), top = m.votes.find(v => v[1] >= m.need); if (top) this.burn(top[0]); else this.push({ what: 'vote', id }); return true; }
  burn(id) { this.p.get(id).st = 'burned'; this.votes.clear(); this.quiet = this.o.rest; const it = id === this.wearer; this.push({ what: 'burn', id, it }); if (it) this.over('won'); else this.check(); }
  act(by, what, id) { return what === 'vote' && this.on && by !== this.wearer ? this.vote(by, id) : false; }
  gone(id) { this.votes.delete(id); for (const [k, v] of this.votes) if (v === id) this.votes.delete(k); if (id === this.wearer) { this.wearer = null; this.first = 4; } }
  time() { this.over('time'); }
  check() { if (this.phase !== 'play') return; const l = this.alive.filter(id => id !== this.wearer); if (!l.length || !l.some(id => !this.bot(id))) this.over('lost'); }
}
/* The Sleepover. Somebody touches the board, everybody wakes up in the fort, and Tucker comes when the head start is over. in, held (he is tucking them in), dead.
   n is how many pillows somebody carries. walls: corridors stuffed shut. cuts: blankets he has sliced open. hp: darts he still takes before he runs. */
class SleepParty extends Party {
  constructor(tell, one, o = {}) { super(tell, one, Object.assign({ wait: 6, seconds: 180, head: 30, end: 9, tuck: 4.5 }, o)); this.g = 'sleep'; this.level = 1; this.clean(); }
  clean() { this.walls = new Set(); this.cuts = new Set(); this.seen = new Set(); this.armed = false; this.hp = this.max = 1; }
  more() { return { level: this.level, armed: this.armed, walls: [...this.walls], cuts: [...this.cuts], hp: this.hp, max: this.max }; }
  add(id) { this.seen.add(id); this.p.set(id, { st: 'in', n: 3, c: 0 }); }
  join(id) { if (this.in.has(id)) return; if (this.phase === 'play' && !this.seen.has(id)) this.add(id); super.join(id); }
  tick(dt) { if (this.phase === 'wait' && !this.armed) return; const was = this.phase; super.tick(dt); if (was === 'end' && this.phase === 'wait') { this.clean(); this.p.clear(); this.push(); } }
  leave(id) { super.leave(id); if (!this.in.size) { this.clean(); this.p.clear(); } }
  setup(ids) { this.walls.clear(); this.cuts.clear(); this.seen.clear(); ids.forEach(id => this.add(id)); this.hp = this.max = 4 + 3 * Math.min(5, ids.length) + 2 * this.level; }
  step(dt) { for (const [id, a] of this.p) { if (a.st === 'held' && (a.t -= dt) < 0) { a.st = 'dead'; this.push({ what: 'dead', id }); this.check(); return; } if (a.st === 'in' && a.n < 3 && (a.c += dt) > 15) { a.c = 0; a.n++; this.push(); } } }
  act(by, what, id) {
    if (what === 'summon') { const l = +id; if (this.phase !== 'wait' || this.armed || !this.in.has(by) || ![1, 2, 3].includes(l)) return false; this.level = l; this.armed = true; this.t = this.o.wait; this.push({ what, id: by }); return true; }
    if (this.phase !== 'play') return false; const a = this.p.get(by), slot = /^\d{1,3}$/.test(id) ? +id : -1;
    if (by === this.host && what === 'tear') { if (!this.walls.delete(slot)) return false; this.push({ what, id }); return true; }
    if (by === this.host && what === 'slash') { if (this.level < 3 || !/^[nf]\d{1,3}$/.test(id) || this.cuts.has(id)) return false; this.cuts.add(id); this.push({ what, id }); return true; }
    if (by === this.host && what === 'catch') { const v = this.p.get(id); if (!this.on || v?.st !== 'in' || [...this.p.values()].some(q => q.st === 'held')) return false; v.st = 'held'; v.t = this.o.tuck; this.hp = Math.min(this.hp, 3); /* three darts save a friend */ this.push({ what, id }); return true; }
    if (a?.st !== 'in' && !(what === 'hit' && a?.st === 'held' && this.in.size === 1)) return false;          // alone, you can shoot yourself free
    if (what === 'block') { if (slot < 0 || a.n < 1 || this.walls.has(slot) || this.walls.size >= 40) return false; a.n--; this.walls.add(slot); this.push({ what, id }); return true; }
    if (what === 'pull') { if (!this.walls.delete(slot)) return false; a.n = Math.min(3, a.n + 1); this.push({ what, id }); return true; }
    if (what === 'hit') { if (!this.on) return false; if (--this.hp > 0) this.push({ what, id: by }); else { this.hp = this.max; for (const v of this.p.values()) if (v.st === 'held') v.st = 'in'; this.push({ what: 'flee', id: by }); } return true; } return false;
  }
  time() { this.over('dawn'); }
  check() { if (this.phase === 'play' && ![...this.p.values()].some(a => a.st === 'in' || a.st === 'held')) this.over('lost'); }
}
/* What happens to everybody at once, and when in the shift */
const SHIFT = [[.20, 'rush'], [.34, 'inspect'], [.5, 'red'], [.64, 'inspect'], [.76, 'rush'], [.9, 'inspect']], EVENTS = { rush: 45, inspect: 16, red: 40 };
/* Grubbies. The night shift at a drive-thru, from midnight to six. in, held (somebody has you), dead. n: what you carry (1 burger, 2 fries, 3 shake, 4 a burger that breathes, 5 the fire extinguisher).
   c is the customer: grub, fake (not one of us) or ghost (a voice with no car). an: what is wrong inside right now, each with its own clock. Three mistakes and the Manager comes out. */
const WRONGS = { freezer: 18, oil: 15, extra: 30, mascot: 38, meat: 24, lights: 26, sink: 22, phone: 20, knock: 20, fire: 24 }, COOKS = [6, 6, 5, 3];
class GrubParty extends Party {
  constructor(tell, one, o = {}) { super(tell, one, Object.assign({ wait: 8, seconds: 600, head: 6, end: 10, tuck: 5 }, o)); this.g = 'grub'; this.clean(); }
  clean() { this.seen = new Set(); this.cook = [0, 0, 0, 0]; this.ct = [0, 0, 0, 0]; this.bag = 0; this.bad = false; this.c = null; this.an = new Map(); this.mad = 0; this.hunt = null; this.served = 0; this.ring = 0; this.next = 2; this.nextA = 20; this.seq = 0; this.last = ''; this.beat = 0; this.ev = null; this.did = 0; this.h = 0; }
  more() { const c = this.c, r = v => Math.round(v * 100) / 100; return { cook: [...this.cook], bag: this.bag, c: c ? [c.n, c.k, c.tell, c.want, c.st, r(c.t), c.col] : null, an: [...this.an].map(([k, a]) => [k, r(a.t), r(a.m)]), mad: this.mad, hunt: this.hunt ? this.hunt.who : '', served: this.served, bell: this.ring > 0, ev: this.ev ? [this.ev.k, r(this.ev.t)] : null }; }
  get hour() { return Math.max(0, Math.min(5, Math.floor((this.o.seconds - this.t) / this.o.seconds * 6))); }
  add(id) { this.seen.add(id); this.p.set(id, { st: 'in', n: 0 }); }
  join(id) { if (this.in.has(id)) return; if (this.phase === 'play' && !this.seen.has(id)) this.add(id); super.join(id); }
  setup(ids) { this.clean(); ids.forEach(id => this.add(id)); }
  gone(id) { if (this.is(id, 'held')) this.hunt = null; }
  strike(why) { this.mad = Math.min(3, this.mad + 1); this.push({ what: 'strike', id: why }); }
  send(who, at = '') { if (this.hunt) return; this.hunt = { who, t: who === 'boss' ? 24 : 18 }; this.push({ what: 'out', id: who, at }); }
  empty() { for (const a of this.p.values()) if (a.n === 5) a.n = 0; }
  drop(k) { this.an.delete(k); if (k === 'fire') this.empty(); this.push({ what: 'fixed', id: k }); return true; }
  step(dt) {
    if (!this.on) return; const n = Math.max(1, this.in.size), H = this.hour; this.ring -= dt;
    const held = [...this.p].find(([, a]) => a.st === 'held'); if (held && (held[1].t -= dt) < 0) { held[1].st = 'dead'; this.hunt = null; this.push({ what: 'dead', id: held[0] }); return this.check(); }
    if (this.hunt && !held && (this.hunt.t -= dt) < 0) { this.hunt = null; this.push({ what: 'gone' }); } if (!this.hunt && this.mad >= 3) { this.mad = 0; this.send('boss'); }
    this.cook.forEach((s, i) => { if (!s || s === 3) return; this.ct[i] += dt; if (s === 1 && this.ct[i] > COOKS[i]) { this.cook[i] = 2; this.ct[i] = 0; this.push({ what: 'ding', id: String(i) }); } else if (s === 2 && i < 3 && this.ct[i] > 22) { this.cook[i] = 3; this.push({ what: 'burnt', id: String(i) }); } });
    if (H > this.h) { this.h = H; for (const id of this.in) if (!this.p.has(id) || this.is(id, 'dead')) { this.add(id); this.push({ what: 'hired', id }); } }          // a new hour, and new people to do the work
    this.events(dt); if (this.ev?.k === 'inspect') return; this.window(dt, n, H); this.wrongs(dt, n, H);
  }
  events(dt) {
    if (this.ev) { if ((this.ev.t -= dt) < 0) { const k = this.ev.k; this.ev = null; this.push({ what: 'evend', id: k }); } return; } const e = SHIFT[this.did]; if (!e || 1 - this.t / this.o.seconds < e[0] || this.hunt) return;
    this.did++; this.ev = { k: e[1], t: EVENTS[e[1]] }; if (e[1] === 'red') this.nextA = 1; if (e[1] === 'rush' && !this.c) this.next = 0; this.push({ what: 'event', id: e[1] });
  }
  window(dt, n, H) {
    const c = this.c, R = Math.random, rush = this.ev?.k === 'rush'; if (!c) { if ((this.next -= dt) > 0) return; const q = R(), k = this.seq < 1 ? 'grub' : this.seq === 1 ? 'fake' : q < .34 ? 'fake' : q < .52 && !rush ? 'ghost' : 'grub', many = 1 + (R() < .25 + H * .12) + (R() < H * .1), l = [1, 2, 4].sort(() => R() - .5).slice(0, many); this.c = { n: ++this.seq, k, tell: Math.floor(R() * (H > 0 ? 4 : 3)), want: l.reduce((a, b) => a + b, 0), st: 'call', t: k === 'ghost' ? 14 : 26, col: Math.floor(R() * 900) }; return this.push({ what: 'call' }); }
    if ((c.t -= dt) > 0) return;
    if (c.st === 'call') { this.c = null; this.next = 4; if (c.k === 'ghost') this.push(); else this.strike('missed'); }
    else if (c.st === 'drive') { c.st = 'wait'; c.t = n === 1 ? 62 : 48; this.push({ what: 'here' }); }
    else if (c.st === 'wait') { if (c.k === 'fake') { c.st = 'in'; c.t = 9; this.send('guest', 'window'); } else { c.st = 'go'; c.t = 4; this.strike('slow'); } }
    else if (c.st === 'in') { c.st = 'go'; c.t = 4; this.push(); } else { this.c = null; this.next = rush ? .5 : Math.max(1.5, 5 - H * .6); this.push(); }
  }
  wrongs(dt, n, H) {
    for (const [k, a] of this.an) {
      a.t -= dt; if (k === 'mascot') { a.seen -= dt; if (a.seen <= 0) { a.m += dt / 15; if ((this.beat += dt) > .45) { this.beat = 0; this.push(); } } if (a.m >= 1) { this.an.delete(k); this.strike(k); return; } if (a.t < 0) { this.an.delete(k); this.push(); } continue; }
      if (a.t > 0) continue; if (k === 'lights') a.t = WRONGS.lights; else this.an.delete(k); if (k === 'fire') this.empty(); this.strike(k); if (['freezer', 'extra', 'knock'].includes(k)) this.send('guest', k); if (k === 'phone') this.send('boss'); return;
    }
    if ((this.nextA -= dt) > 0) return; const red = this.ev?.k === 'red'; this.nextA = (red ? 9 : 15 - 1.2 * H) / (.8 + .2 * Math.min(5, n)) * (.8 + Math.random() * .4); const max = Math.min(6, 1 + Math.floor(H / 2) + Math.min(3, n - 1) + (red ? 1 : 0)), can = Object.keys(WRONGS).filter(k => !this.an.has(k) && k !== this.last); if (this.an.size >= max || !can.length) return;
    const k = can[Math.floor(Math.random() * can.length)]; this.last = k; if (red && !this.an.size) this.nextA = 1.5; if (k === 'fire') this.cook[0] = this.cook[1] = 0; this.an.set(k, { t: WRONGS[k] + (n === 1 ? 5 : 0), m: k === 'mascot' ? 0 : Math.floor(Math.random() * 90), seen: 1.5 }); this.push({ what: 'wrong', id: k });
  }
  act(by, what, id) {
    const a = this.p.get(by); if (!this.on || !a) return false;
    if (what === 'catch') { const v = this.p.get(id); if (by !== this.host || !this.hunt || v?.st !== 'in' || [...this.p.values()].some(q => q.st === 'held')) return false; v.st = 'held'; v.t = this.o.tuck; v.n = 0; this.push({ what, id }); return true; }
    if (what === 'free') { if (a.st !== 'held' || this.in.size > 1 || a.f) return false; a.f = true; a.st = 'in'; this.hunt = null; this.push({ what: 'free', id: by }); return true; }      // alone you can shake yourself loose, once
    if (a.st !== 'in') return false; if (what === 'moved') { if (this.ev?.k !== 'inspect' || this.ev.t > 11.5 || this.ev.t < 1) return false; this.ev = null; this.strike('moved'); this.send('boss', 'here'); return true; } if (what === 'look') { const m = this.an.get('mascot'); if (m) m.seen = .9; return !!m; } return what === 'use' ? this.use(by, a, id) : false;
  }
  use(by, a, id) {
    const c = this.c, ok = (w, i = by) => { this.push({ what: w, id: i }); return true; }, i = ['grill0', 'grill1', 'fry', 'shake'].indexOf(id);
    if (id === 'ext') { if (a.n === 5) a.n = 0; else if (a.n || !this.an.has('fire') || [...this.p.values()].some(q => q.n === 5)) return false; else a.n = 5; return ok('take'); } if (i === 0 || i === 1) if (this.an.has('fire')) return a.n === 5 ? this.drop('fire') : false;
    if (i >= 0) { if (this.cook[i] === 0) { this.cook[i] = 1; this.ct[i] = 0; return ok('cook', id); } if (this.cook[i] === 3) { this.cook[i] = 0; return ok('scrape', id); } if (this.cook[i] === 2 && !a.n) { this.cook[i] = 0; a.n = [1, 1, 2, 3][i]; return ok('take'); } return false; }
    if (id === 'sill') { const b = [0, 1, 2, 4, 1][a.n]; if (!b || this.bag & b) return false; this.bag |= b; if (a.n === 4) this.bad = true; a.n = 0; return ok('put'); }
    if (id === 'trash') { if (a.n) a.n = 0; else if (this.bag) { this.bag = 0; this.bad = false; } else return false; return ok('trash'); }
    if (id === 'answer') { if (c?.st !== 'call') return false; if (c.k === 'ghost') { this.c = null; this.next = 5; this.strike('ghost'); return true; } c.st = 'drive'; c.t = 4.5; return ok('answer'); }
    if (id === 'hangup') { if (c?.st !== 'call') return false; this.c = null; this.next = 3; if (c.k === 'ghost') return ok('good'); this.strike('rude'); return true; }
    if (id === 'serve') { if (c?.st !== 'wait') return false; if (this.bag !== c.want) return ok('no'); this.bag = 0; const bad = this.bad; this.bad = false; if (c.k === 'fake') { c.st = 'in'; c.t = 9; this.strike('fed'); this.send('guest', 'window'); return true; } c.st = 'go'; c.t = 4; if (bad) this.strike('sick'); else { this.served++; ok('served'); } return true; }
    if (id === 'shut') { if (c?.st !== 'wait') return false; c.st = 'go'; c.t = 4; if (c.k === 'fake') { this.served++; ok('shut'); } else this.strike('rude'); return true; }
    if (id === 'bell') { if (this.ring > 0) return false; this.ring = 11; const x = this.an.delete('extra'), h = this.hunt; this.hunt = null; for (const v of this.p.values()) if (v.st === 'held') v.st = 'in'; return ok(x || h ? 'rang' : 'ring'); }
    if (id === 'meat') { if (a.n || !this.an.has('meat')) return false; a.n = 4; return this.drop('meat'); }
    const k = id === 'breaker' ? 'lights' : id; return ['freezer', 'oil', 'mascot', 'lights', 'sink', 'phone', 'knock'].includes(k) && this.an.has(k) ? this.drop(k) : false;
  }
  time() { this.over('six'); }
  check() { if (this.phase === 'play' && ![...this.p.values()].some(a => a.st === 'in' || a.st === 'held')) this.over('lost'); }
}
/* The Toy Factory. Four machines on one long belt. in, held (he has you), toy (you are finished: you only move while somebody has wound you up), out. n: toy parts stuck to you, three and you are a toy.
   Every machine is locked. The keys are inside the toys on the belt (toys: seconds until each one is replaced), so you open them. need: how many keys each lever still wants. k: you are carrying one.
   m: how long each machine has been off, -1 while it runs. When all four are off the loading door opens. He may only touch what is not on the belt, until then. */
const MACH = ['stamp', 'fit', 'paint', 'oven'], TOYEV = [[.12, 'fast'], [.3, 'back'], [.48, 'dark'], [.64, 'fast'], [.8, 'back']], TOYLEN = { fast: 22, back: 20, dark: 24 };
class ToyParty extends Party {
  constructor(tell, one, o = {}) { super(tell, one, Object.assign({ wait: 8, seconds: 540, head: 5, end: 10, tuck: 6, open: 50 }, o)); this.g = 'toy'; this.clean(); }
  clean() { this.m = MACH.map(() => -1); this.seen = new Set(); this.run = false; this.ev = null; this.did = 0; this.still = 0; this.key = 0; this.toys = Array(10).fill(0); this.dry = 0; this.need = MACH.map(() => this.keys); }
  get keys() { return Math.min(4, 1 + Math.ceil(this.in.size / 2)); }
  more() { const r = v => Math.round(v * 10) / 10; return { m: this.m.map(r), run: this.run, ev: this.ev ? [this.ev.k, r(this.ev.t)] : null, still: r(Math.max(0, this.still)), key: this.key > 0, jam: this.jam, need: [...this.need], toys: this.toys.map(r), k: [...this.p].filter(([, a]) => a.k).map(([id]) => id), w: [...this.p].filter(([, a]) => a.st === 'toy').map(([id, a]) => [id, r(a.w)]) }; }
  get jam() { return Math.max(80, 210 - 35 * (Math.max(1, this.in.size) - 1)); }          // how long a machine stays broken before he can start it again
  add(id) { this.seen.add(id); this.p.set(id, { st: 'in', n: 0, w: 0, hurt: 0, k: 0 }); }
  join(id) { if (this.in.has(id)) return; if (this.phase === 'play' && !this.run && !this.seen.has(id)) this.add(id); super.join(id); }
  setup(ids) { this.clean(); ids.forEach(id => this.add(id)); }
  gone(id) { if (this.is(id, 'held')) this.still = 2; }
  toy(id) { const a = this.p.get(id); a.st = 'toy'; a.n = 3; a.w = 0; a.k = 0; this.push({ what: 'toy', id }); this.check(); }
  step(dt) {
    if (!this.on) return; this.still = Math.max(0, this.still - dt); this.key = Math.max(0, this.key - dt); this.m = this.m.map(v => v < 0 ? v : v + dt); this.toys = this.toys.map(v => Math.max(0, v - dt));
    for (const [id, a] of this.p) { a.hurt = Math.max(0, a.hurt - dt); if (a.st === 'held' && !this.still && (a.t -= dt) < 0) return this.toy(id); if (a.st === 'toy' && a.w > 0 && (a.w -= dt) <= 0) { a.w = 0; this.push({ what: 'down', id }); } }
    if (this.ev) { if ((this.ev.t -= dt) < 0) { this.ev = null; this.push({ what: 'evend' }); } return; } const e = TOYEV[this.did]; if (e && !this.run && 1 - this.t / this.o.seconds > e[0]) { this.did++; this.ev = { k: e[1], t: TOYLEN[e[1]] }; this.push({ what: 'event', id: e[1] }); }
  }
  act(by, what, id) {
    const a = this.p.get(by), k = MACH.indexOf(id), held = [...this.p.values()].some(q => q.st === 'held'); if (!this.on || !a) return false;
    if (what === 'catch') { const v = this.p.get(id); if (by !== this.host || this.still || held || v?.st !== 'in') return false; v.st = 'held'; v.t = this.o.tuck; this.push({ what, id }); return true; }
    if (what === 'fix') { if (by !== this.host || k < 0 || this.run || this.still || this.m[k] < this.jam) return false; this.m[k] = -1; this.need[k] = 1; this.push({ what, id }); return true; }
    if (what === 'free') { if (a.st !== 'held' || this.in.size > 1 || a.f > 2) return false; a.f = (a.f || 0) + 1; a.st = 'in'; this.still = 5; this.push({ what: 'free', id: by }); return true; }
    if (what === 'out') { if (!this.run || !(a.st === 'in' || a.st === 'toy' && a.w > 0)) return false; a.st = 'out'; this.push({ what, id: by }); this.check(); return true; }
    if (!(a.st === 'in' || a.st === 'toy' && a.w > 0)) return false;
    if (what === 'pull') { if (k < 0 || this.m[k] >= 0) return false; if (this.need[k] > 0) { if (!a.k) return false; a.k = 0; this.need[k]--; this.push({ what: 'lock', id }); return true; } this.m[k] = 0; if (this.m.every(v => v >= 0)) { this.run = true; this.ev = null; this.t = Math.min(this.o.seconds, this.o.open); this.push({ what: 'gate', id }); } else this.push({ what, id }); return true; }
    if (what === 'open') { const i = Number(id); if (!Number.isInteger(i) || !(this.toys[i] === 0) || a.k || this.run) return false; this.toys[i] = 14; const got = Math.random() < .3 + .25 * this.dry; this.dry = got ? 0 : this.dry + 1; if (got) a.k = 1; this.push({ what: got ? 'found' : 'empty', id: by, i }); return true; }
    if (what === 'key') { if (this.key) return false; this.key = 26; this.still = 7; let v = ''; for (const [i, q] of this.p) if (q.st === 'held') { q.st = 'in'; v = i; } this.push({ what, id: by, v }); return true; }
    if (what === 'wind') { const v = this.p.get(id); if (id === by || v?.st !== 'toy' || v.w > 20) return false; v.w = Math.min(30, v.w + 10); this.push({ what, id }); return true; }
    if (a.st !== 'in') return false; if (what === 'rip') { if (!a.n) return false; a.n--; this.push({ what, id: by }); return true; }
    if (what === 'hit') { if (k < 0 || k === 2 || this.m[k] >= 0 || a.hurt) return false; a.hurt = 1.6; a.n += k ? 1 : 2; if (a.n >= 3) this.toy(by); else this.push({ what, id: by, k: id }); return true; } return false;
  }
  time() { this.over([...this.p.values()].some(a => a.st === 'out') ? 'out' : this.run ? 'shut' : 'time'); }
  check() { if (this.phase === 'play' && ![...this.p.values()].some(a => a.st === 'in' || a.st === 'held' || a.st === 'toy' && a.w > 0 && this.run)) this.over([...this.p.values()].some(a => a.st === 'out') ? 'out' : 'lost'); }
}
/* The Fishing Dock. Ten hand reels along a pier. Fill the board, and the last thing on the line is the key to the boat.
   The Angler hangs his light beside whoever is fishing, or climbs up and walks. Whoever he drags under can be fished back out. */
const REELS = 10, FISHEV = [[.18, 'frenzy'], [.38, 'dark'], [.58, 'frenzy'], [.78, 'dark']], FISHLEN = { frenzy: 18, dark: 26 }, TURNS = { fish: 5, can: 4, boot: 5, cap: 5, doll: 6, tape: 6, hand: 7, friend: 9, key: 13 };
class FishParty extends Party {
  constructor(tell, one, o = {}) { super(tell, one, Object.assign({ wait: 8, seconds: 480, head: 6, end: 10, tuck: 7, rise: 4.6, up: 26, open: 70, boat: 14 }, o)); this.g = 'fish'; this.clean(); }
  clean() { this.r = Array.from({ length: REELS }, () => this.slack()); this.got = 0; this.bag = []; this.ang = null; this.next = 30; this.still = 0; this.ev = null; this.did = 0; this.run = false; this.cord = 0; this.boat = 0; this.cordT = 0; this.seen = new Set(); this.ups = 0; this.sunk = 0; }
  slack() { return { s: 0, by: '', t: 0, p: 0, it: '', run: false, rt: 0, st: 0, idle: 0 }; }          // s: 0 empty, 1 in the water, 2 a bite, 3 being reeled in
  get need() { return Math.min(24, 6 + 2 * Math.max(1, this.crew || this.in.size)); }
  get wet() { return [...this.p.values()].filter(a => a.wet && a.st === 'in'); }
  get pulls() { return 3 + Math.min(3, Math.floor(this.in.size / 3)); }
  more() { const r = v => Math.round(v * 100) / 100; return { r: this.r.map(q => q.s ? [q.s, q.by, q.it, r(q.p), q.run ? 1 : 0] : 0), got: this.got, need: this.need, bag: this.bag.slice(-14), ang: this.ang ? { k: this.ang.k, i: this.ang.i, t: r(this.ang.t) } : null, still: r(this.still), ev: this.ev ? [this.ev.k, r(this.ev.t)] : null, run: this.run, cord: this.cord, pulls: this.pulls, boat: r(this.boat), sunk: this.sunk }; }
  add(id) { this.seen.add(id); this.p.set(id, { st: 'in', n: 0 }); }
  join(id) { if (this.in.has(id)) return; if (this.phase === 'play' && !this.run && !this.seen.has(id)) this.add(id); super.join(id); }
  setup(ids) { this.crew = ids.length; this.clean(); ids.forEach(id => this.add(id)); for (let n = Math.min(6, 3 + Math.floor(ids.length / 2)); n;) { const b = 1 << Math.floor(Math.random() * 6); if (!(this.sunk & b)) { this.sunk |= b; n--; } } }          // things lying on the bottom of the lake
  gone(id) { if (this.is(id, 'held')) this.away(16); for (const q of this.r) if (q.by === id) Object.assign(q, this.slack()); }
  get far() { return this.got / this.need; }
  away(t) { this.ang = null; this.next = t; }
  pick() {
    if (this.got >= this.need - 1 && !this.r.some(q => q.it === 'key')) return 'key'; const down = [...this.p.values()].filter(a => a.st === 'under').length - this.r.filter(q => q.it === 'friend').length; if (down > 0 && Math.random() < .75) return 'friend';
    const f = this.far, L = f < .28 ? ['fish', 'fish', 'fish', 'can'] : f < .5 ? ['fish', 'can', 'boot', 'boot'] : f < .75 ? ['boot', 'cap', 'cap', 'tape', 'doll'] : ['cap', 'doll', 'hand', 'hand', 'tape']; return L[Math.floor(Math.random() * L.length)];
  }
  under(id) { this.p.get(id).st = 'under'; for (const q of this.r) if (q.by === id && q.s < 3) Object.assign(q, this.slack()); this.away(this.run ? 4 : 18); this.push({ what: 'under', id }); this.check(); }
  step(dt) {
    if (!this.on) return; this.still = Math.max(0, this.still - dt); this.cordT = Math.max(0, this.cordT - dt);
    for (const [id, a] of this.p) if (a.st === 'held' && !this.still && (a.t -= dt) < 0) return this.under(id);
    this.r.forEach((q, i) => {
      if (!q.s) return; q.t -= dt; if (this.run) return Object.assign(q, this.slack());
      if (q.s === 1 && q.t <= 0) { q.s = 2; q.t = 3.6; q.it = this.pick(); return this.push({ what: 'bite', i, id: q.by }); } if (q.s === 2 && q.t <= 0) { Object.assign(q, this.slack()); return this.push({ what: 'gone', i }); } if (q.s < 3) return;
      q.st = Math.max(0, q.st - dt * .25); if ((q.idle += dt) > 7) { Object.assign(q, this.slack()); return this.push({ what: 'gone', i }); }
      if ((q.rt -= dt) <= 0) { q.run = !q.run; q.for = 0; q.rt = q.run ? 1.3 + Math.random() * (q.it === 'key' ? 1.3 : .8) : 2.4 + Math.random() * 2; if (!q.run) q.st = 0; this.push({ what: q.run ? 'fight' : 'tired', i }); } else if (q.run) { q.for += dt; q.p = Math.max(0, q.p - dt * .025); }
    });
    if (this.run && this.boat > 0 && (this.boat -= dt) <= 0) return this.over([...this.p.values()].some(a => a.st === 'out') ? 'out' : 'left');
    if (this.ev) { if ((this.ev.t -= dt) < 0) { this.ev = null; this.push({ what: 'evend' }); } } else { const e = FISHEV[this.did]; if (e && !this.run && 1 - this.t / this.o.seconds > e[0]) { this.did++; this.ev = { k: e[1], t: FISHLEN[e[1]] }; if (e[1] === 'frenzy') for (const q of this.r) if (q.s === 1) q.t = Math.min(q.t, .3 + Math.random() * 2); this.push({ what: 'event', id: e[1] }); } }
    if ([...this.p.values()].some(a => a.st === 'held')) return; if (this.ang) { if (this.ang.k === 'up' && this.run) return; if (this.ang.k === 'swim' && !this.wet.length) this.ang.t = Math.min(this.ang.t, 2.5); if ((this.ang.t -= dt) > 0) return; if (this.ang.k === 'rise') { this.ang.k = 'lunge'; this.ang.t = 1.1; return this.push({ what: 'lunge', i: this.ang.i }); } const k = this.ang.k; this.away(Math.max(13, 30 - 14 * this.far - 1.2 * this.in.size) + Math.random() * 8); return this.push({ what: k === 'up' || k === 'swim' ? 'down' : 'miss' }); }
    const wet = this.wet.length; if (!wet) this.wade = 0; else if ((this.wade = (this.wade || 0) + dt) > 7 && !this.run) this.next = Math.min(this.next, 2);
    if ((this.next -= dt) > 0) return; if (wet && !this.run) { this.wade = 0; this.ang = { k: 'swim', i: 0, t: 24 }; return this.push({ what: 'swim' }); } if (this.run) { this.ang = { k: 'up', i: 0, t: 999 }; return this.push({ what: 'up' }); }
    if (this.far >= .4 && this.ups < 1 || this.far > .5 && Math.random() < .35) { this.ups++; this.ang = { k: 'up', i: 0, t: this.o.up }; return this.push({ what: 'up' }); }
    const busy = this.r.map((q, i) => q.s ? i : -1).filter(i => i >= 0), i = busy.length ? busy[Math.floor(Math.random() * busy.length)] : Math.floor(Math.random() * REELS); this.ang = { k: 'rise', i, t: this.o.rise }; this.push({ what: 'rise', i });
  }
  act(by, what, id) {
    const a = this.p.get(by), held = [...this.p.values()].some(q => q.st === 'held'); if (!this.on || !a) return false;
    if (what === 'catch') { const v = this.p.get(id); if (by !== this.host || this.still || held || !this.ang || this.ang.k === 'rise' || v?.st !== 'in') return false; v.st = 'held'; v.t = this.o.tuck; if (this.ang.k === 'swim') this.ang.t = 1; else if (this.ang.k !== 'up') this.ang = { k: 'lunge', i: this.ang.i, t: 1 }; this.push({ what, id }); return true; }
    if (what === 'free') { if (a.st !== 'held' || this.in.size > 1 || a.f > 2) return false; a.f = (a.f || 0) + 1; a.st = 'in'; this.still = 5; if (!this.run) this.away(20); this.push({ what: 'free', id: by }); return true; }
    if (what === 'out') { if (!this.run || !(this.boat > 0) || a.st !== 'in') return false; a.st = 'out'; this.push({ what, id: by }); this.check(); return true; }
    if (what === 'wade') { a.wet = id === '1'; return true; }
    if (a.st !== 'in') return false;
    if (what === 'dive') { const b = 1 << Number(id); if (!a.wet || this.run || !(this.sunk & b) || !/^[0-5]$/.test(id)) return false; this.sunk &= ~b; const it = ['tape', 'doll', 'hand', 'cap'][Math.floor(Math.random() * 4)]; if (this.got < this.need - 1) { this.got++; this.bag.push(it); a.n++; } this.push({ what, id: by, it, n: Number(id) }); return true; }
    if (what === 'slap') { if (!this.ang || this.still) return false; let v = ''; for (const [i, q] of this.p) if (q.st === 'held') { q.st = 'in'; v = i; } if (this.run) this.still = 6; else this.away(20); this.push({ what, id: by, v }); return true; }
    if (what === 'cord') { if (!this.run || this.boat > 0 || this.cordT) return false; this.cordT = .7; if (++this.cord >= this.pulls) { this.boat = this.o.boat; this.push({ what: 'engine', id: by }); } else this.push({ what, id: by }); return true; }
    const [n, x] = String(id).split(':'), i = Number(n), q = this.r[i]; if (!Number.isInteger(i) || !q || this.run) return false;
    if (what === 'cast') { if (q.s) return false; for (const o of this.r) if (o.by === by && o.s < 3) Object.assign(o, this.slack()); Object.assign(q, this.slack(), { s: 1, by, t: this.ev?.k === 'frenzy' ? .8 + Math.random() * 1.6 : 2.6 + Math.random() * 4.4 }); this.push({ what, i, id: by }); return true; }
    if (what === 'hook') { if (q.s !== 2) return false; Object.assign(q, { s: 3, by, p: 0, run: false, rt: 1.8 + Math.random() * 1.6, st: 0, idle: 0 }); this.push({ what, i, id: by }); return true; }
    if (what === 'crank') {
      const v = Math.min(.75, Math.max(0, Number(x) || 0)); if (q.s !== 3 || !v) return false; q.idle = 0; if (q.run) { if (q.for > .55 && (q.st += v) > .9) { Object.assign(q, this.slack()); this.push({ what: 'snap', i, id: by }); } return true; } q.p += v / (TURNS[q.it] || 5); if (q.p < 1) return true;
      const it = q.it; Object.assign(q, this.slack()); if (it === 'friend') { const v = [...this.p].find(([, b]) => b.st === 'under'); if (v) { v[1].st = 'in'; this.push({ what: 'saved', i, id: v[0], by }); } return true; } this.got = Math.min(this.need, this.got + 1); this.bag.push(it); a.n++;
      if (it === 'key') { this.run = true; this.ev = null; this.t = Math.min(this.o.seconds, this.o.open); if (this.ang?.k !== 'up') this.ang = null; else this.ang.t = 999; this.next = 5; this.push({ what: 'boatkey', i, id: by }); } else this.push({ what: 'land', i, id: by, it }); return true;
    } return false;
  }
  time() { this.over([...this.p.values()].some(a => a.st === 'out') ? 'out' : this.run ? 'left' : 'time'); }
  check() { if (this.phase === 'play' && ![...this.p.values()].some(a => a.st === 'in' || a.st === 'held')) this.over([...this.p.values()].some(a => a.st === 'out') ? 'out' : 'lost'); }
}
/* The Night Train. Four locked doors and an engine, and the Conductor walking up and down in between. in, held (he is about to punch a hole in them), off (thrown out, back when the next door opens), out (it stopped in time).
   n is how many holes somebody has. car: doors opened so far. w: things to hit him with, [0 at home 1 in somebody's hand 2 gone, who, uses left, hand]. con: where the Conductor is in his evening. */
const TRAINW = ['case', 'ext', 'case', 'case', 'ext', 'bottle', 'pan', 'bottle', 'case', 'pan', 'ext', 'shovel', 'shovel'], WUSE = { case: 6, ext: 9, pan: 10, bottle: 1, shovel: 16 }, WDMG = { case: 2, ext: 3, pan: 2, bottle: 2, shovel: 3 };
/* The Conductor's moves: how long he winds up, how long he is wide open afterwards, and what it costs you */
const CWIND = { quick: .48, jab: .72, slam: 1.15, grab: .95, dash: .85 }, COPEN = { quick: .1, jab: .75, slam: 1.8, grab: 1.2, dash: 1.4 }, CHURT = { quick: 1, jab: 1, slam: 2, dash: 1 }, HEALTH = 4;
class TrainParty extends Party {
  constructor(tell, one, o = {}) { super(tell, one, Object.assign({ wait: 8, seconds: 780, head: 5, end: 11, tuck: 4.6, down: 24, lever: 14, first: 24 }, o)); this.g = 'train'; this.clean(); }
  clean() { this.car = 0; this.key = ''; this.tk = new Set(); this.pk = new Set(); this.w = TRAINW.map(k => ({ s: 0, by: '', u: WUSE[k], t: 0, h: 1 })); this.con = { st: 'away', t: this.o.first, hp: 60, max: 60, mad: 0, open: 0, atk: null, calm: 0 }; this.chain = this.links = 5; this.lev = [0, 0]; this.fire = this.burnt = false; this.beds = []; this.open = 0; this.did = 0; this.ev = null; this.still = 0; this.tapeT = 0; this.seen = new Set(); }
  more() { const r = v => Math.round(v * 10) / 10, c = this.con; return { car: this.car, key: this.key, tk: [...this.tk], w: this.w.map(q => q.s ? [q.s, q.by, q.u, q.h] : 0), con: [c.st, r(c.t), c.hp, c.max, c.mad, r(c.open), c.atk ? c.atk.k : '', c.atk ? c.atk.id : ''], hp: [...this.p].map(([id, a]) => [id, a.hp]), chain: this.chain, links: this.links, lev: this.lev.map(r), fire: this.fire, burnt: this.burnt, open: this.open, snore: this.beds.map((b, i) => b === 'him' && !(this.open & 1 << i) ? i : -1).filter(i => i >= 0), ev: this.ev ? [this.ev.k, r(this.ev.t)] : null, still: r(this.still) }; }
  add(id) { this.seen.add(id); this.p.set(id, { st: 'in', n: 0, hp: HEALTH }); }
  join(id) { if (this.in.has(id)) return; if (this.phase === 'play' && this.car < 4 && !this.seen.has(id)) this.add(id); super.join(id); }
  setup(ids) { this.clean(); ids.forEach(id => this.add(id)); this.beds = ['key', 'ticket', 'ticket', 'him', 'him', 'none', 'none', 'none'].sort(() => Math.random() - .5); this.links = this.chain = 5 + Math.min(6, ids.length); this.tough(); }
  tough() { const c = this.con; c.max = 60 + 28 * Math.min(7, this.in.size - 1) + 10 * Math.min(3, c.mad); c.hp = Math.ceil(c.max * (this.car === 4 && c.fell ? .35 : 1)); c.open = 0; c.atk = null; c.calm = 0; }
  freed(id, safe = 3) { const v = this.p.get(id); v.st = 'in'; v.hp = HEALTH; v.safe = safe; }
  /* he has hold of somebody: a ticket gets punched instead of you, once */
  /* and he sews a piece of you onto himself, which mends him a little */
  seize(id) { const v = this.p.get(id), c = this.con; c.atk = null; if (this.tk.delete(id)) { v.hp = HEALTH; v.safe = 3; c.open = 1.6; this.push({ what: 'paid', id }); return; } v.st = 'held'; v.t = this.o.tuck; c.open = 0; c.hp = Math.min(c.max, c.hp + Math.ceil(c.max * .12)); this.push({ what: 'catch', id }); }
  lose(id) { this.w.forEach(q => { if (q.s === 1 && q.by === id) Object.assign(q, { s: 2, by: '', t: 4 }); }); if (this.key === id) this.key = 'floor'; }
  gone(id) { if (this.is(id, 'held')) this.away(12); this.lose(id); this.tk.delete(id); }
  away(t) { Object.assign(this.con, { st: 'away', t }); }
  unlock(by) { this.car++; this.key = ''; this.lev = [0, 0]; const back = []; if (this.con.st !== 'here') this.away(this.con.st === 'down' ? 9 : 5); for (const a of this.p.values()) a.hp = HEALTH; for (const [id, a] of this.p) if (a.st === 'off') { a.st = 'in'; a.n = 1; a.hp = HEALTH; a.safe = 6; back.push(id); } this.push({ what: 'open', i: this.car - 1, id: by, back }); return true; }
  step(dt) {
    if (!this.on) return; const c = this.con; this.still = Math.max(0, this.still - dt); this.tapeT = Math.max(0, this.tapeT - dt);
    for (const [id, a] of this.p) {
      a.safe = Math.max(0, (a.safe || 0) - dt); a.hit = Math.max(0, (a.hit || 0) - dt); if (a.st !== 'held' || (a.t -= dt) > 0) continue; a.n++; a.hp = HEALTH; a.safe = 4; this.still = 1.6; c.open = 0; if (a.n >= 3) { a.st = 'off'; this.lose(id); this.push({ what: 'off', id }); this.check(); } else { a.st = 'in'; this.push({ what: 'hole', id, n: a.n }); } return;
    }
    c.open = Math.max(0, c.open - dt); if (c.atk) { c.atk.t -= dt; if (c.atk.t < 0 && !c.atk.over) { c.atk.over = true; c.open = Math.max(c.open, c.atk.got ? .05 : COPEN[c.atk.k] * (c.mad > 1 ? .8 : 1)); c.run = 0; c.wide = c.atk.k === 'slam' || c.atk.k === 'dash' || c.atk.k === 'grab'; this.push({ what: 'spent', k: c.atk.k, got: !!c.atk.got }); } if (c.atk.t < -.7) c.atk = null; }
    if (c.st === 'here' && c.hp < c.max && (c.calm += dt) > 9) { c.calm = 8; c.hp += 2; if (c.hp > c.max) c.hp = c.max; this.push({ what: 'mend' }); }          // leave him alone and he sews himself up again
    for (const q of this.w) if (q.s === 2 && (q.t -= dt) <= 0) { Object.assign(q, { s: 0, by: '' }); if (q.u <= 0) q.u = WUSE[TRAINW[this.w.indexOf(q)]]; this.push(); }
    this.lev.forEach((t, i) => { if (t > 0 && (this.lev[i] = Math.max(0, t - dt)) === 0) this.push({ what: 'spring', i }); });
    if (this.ev) { if ((this.ev.t -= dt) < 0) { this.ev = null; this.push({ what: 'light' }); } } else if (this.did < 4 && 1 - this.t / this.o.seconds > [.17, .4, .62, .82][this.did]) { this.did++; this.ev = { k: 'dark', t: 15 }; this.push({ what: 'tunnel' }); }
    if (c.st === 'gone' || c.st === 'here') return; if ((c.t -= dt) > 0) return; const down = c.st === 'down'; c.st = 'here'; if (down) c.mad++; this.tough(); this.push({ what: down ? 'up' : 'comes' });
  }
  act(by, what, id) {
    const a = this.p.get(by), c = this.con; if (!this.on || !a) return false;
    if (what === 'wind') { const [k0, to] = String(id).split('|'), k = Object.keys(CWIND).find(q => q[0] === k0?.[0]), v = this.p.get(to); if (by !== this.host || !CWIND[k] || c.st !== 'here' || this.still || c.atk && c.atk.t > -.1 || c.open > 0 || v?.st !== 'in' || [...this.p.values()].some(q => q.st === 'held')) return false; c.atk = { k, id: to, t: CWIND[k] * (c.mad > 1 ? .86 : 1), done: new Set() }; this.push({ what, k, id: to, t: c.atk.t }); return true; }
    if (what === 'ouch' || what === 'block' || what === 'parry') { const A = c.atk; if (!A || A.t > .25 || A.done.has(by) || a.st !== 'in') return false; A.done.add(by); if (a.safe > 0) return false;
      if (what === 'parry' && A.k !== 'slam' && A.k !== 'grab') { c.open = 2.5; c.run = 0; c.wide = true; A.over = true; this.push({ what, id: by, k: A.k }); return true; }
      if (what !== 'ouch' && A.k !== 'grab') { const q = this.w.find(q => q.s === 1 && q.by === by); if (!q) return false; q.u -= A.k === 'slam' ? 2 : 1; const i = this.w.indexOf(q), end = q.u <= 0; if (end) Object.assign(q, { s: 2, t: 26 }); if (A.k === 'slam') a.hp--; this.push({ what: 'block', i, id: by, k: A.k, end }); if (a.hp <= 0) this.seize(by); return true; }
      if (A.k === 'grab') { if (A.over && A.cut || [...this.p.values()].some(q => q.st === 'held')) return false; this.seize(by); return true; } a.hp -= CHURT[A.k]; a.safe = .5; A.got = true; if (A.over) c.open = 0;          // he got you, so there is no opening for anybody
      this.push({ what: 'ouch', id: by, k: A.k }); if (a.hp <= 0 && ![...this.p.values()].some(q => q.st === 'held')) this.seize(by); else if (a.hp <= 0) a.hp = 1; return true; }
    if (what === 'free') { if (a.st !== 'held' || this.in.size > 1 || a.f > 2) return false; a.f = (a.f || 0) + 1; this.freed(by); this.still = 1.4; c.open = .8; c.wide = false; c.run = 1; this.push({ what, id: by }); return true; }
    if (what === 'tape') { if (this.car < 3 || this.tapeT) return false; this.tapeT = 14; this.push({ what, id: by }); return true; }
    if (a.st !== 'in') return false; const [n, x] = String(id).split(':'), i = Number(n), q = this.w[i];
    if (what === 'pocket') { if (this.pk.has(by)) return false; this.pk.add(by); this.tk.add(by); this.push({ what, id: by }); return true; }
    if (what === 'curtain') { if (!/^[0-7]$/.test(id) || this.open & 1 << i) return false; this.open |= 1 << i; const it = this.beds[i]; if (it === 'key') this.key = by; else if (it === 'ticket') { if (this.tk.has(by)) for (const o of this.in) { if (this.is(o) && !this.tk.has(o)) { this.tk.add(o); break; } } else this.tk.add(by); } else if (it === 'him' && c.st === 'away') c.t = Math.min(c.t, 2.5); this.push({ what, i, id: by, it }); return true; }
    if (what === 'keyup') { if (this.key && this.key !== 'floor' || !(this.key === 'floor' || this.car === 1 && c.st === 'down')) return false; this.key = by; this.push({ what, id: by }); return true; }
    if (what === 'door') { if (this.car > 1 || i !== this.car || this.key !== by) return false; return this.unlock(by); }
    if (what === 'lever') { if (this.car !== 3 || c.st === 'here' || !/^[01]$/.test(id) || this.lev[i]) return false; this.lev[i] = this.o.lever; if (this.lev[1 - i]) return this.unlock(by); this.push({ what, i, id: by }); return true; }
    if (what === 'fire') { if (this.car < 4 || this.fire) return false; this.fire = true; this.push({ what, id: by }); return true; }
    if (what === 'brake') { if (this.car < 4 || !this.burnt) return false; for (const v of this.p.values()) if (v.st === 'in') v.st = 'out'; this.push({ what, id: by }); this.over('stopped'); return true; }
    if (!Number.isInteger(i) || !q) return false;
    if (what === 'take') { if (q.s || this.w.filter(o => o.s === 1 && o.by === by).length > 1) return false; Object.assign(q, { s: 1, by, h: x === 'L' ? 0 : 1 }); this.push({ what, i, id: by }); return true; }
    if (what === 'drop') { if (q.s !== 1 || q.by !== by) return false; Object.assign(q, { s: 2, t: 9, thrown: 2.5 }); this.push({ what, i, id: by }); return true; }
    if (what !== 'hit' && what !== 'bash') return false; if (q.by !== by || !q.s || q.u <= 0 || a.hit > 0) return false; let d = WDMG[TRAINW[i]]; const F = String(x || '');
    if (what === 'hit' && c.st !== 'here' || what === 'bash' && (this.car !== 2 || this.chain <= 0 || c.st === 'here')) return false; a.hit = .42; const busy = [...this.p.values()].some(q => q.st === 'held'), big = F.includes('h') && !(a.big && a.big - this.t < 1.1), wind = c.atk && c.atk.t > 0, lands = what === 'bash' || busy || c.open > 0 || wind && c.atk.k !== 'quick' && c.atk.k !== 'jab' || F.includes('b') || big;
    if (big) a.big = this.t; if (!lands) { c.calm = 0; this.push({ what: 'guard', i, id: by }); return true; } if (--q.u <= 0) Object.assign(q, { s: 2, t: 26 }); const end = q.u <= 0;
    if (what === 'bash') { this.chain = Math.max(0, this.chain - d); if (c.st === 'away') c.t = Math.min(c.t, 6); this.push({ what, i, id: by, end }); return this.chain ? true : this.unlock(by); }
    if (wind && !c.open && c.atk.k !== 'grab') d = 1; if (c.open > 0 && c.wide) d *= 2; if (big) d++; if (c.open > 0 && !busy && ++c.run >= 3 + Math.floor(this.in.size / 2)) { c.open = 0; c.run = 0; }          // three good ones, then his guard is back up
    c.calm = 0; const cut = wind && (c.atk.k === 'grab' || big); if (cut) { c.atk.over = c.atk.cut = true; c.atk.t = -.5; c.open = 1.3; c.run = 0; c.wide = false; } let v = ''; for (const [o, b] of this.p) if (b.st === 'held') { this.freed(o); v = o; c.open = Math.max(c.open, 1.2); c.wide = false; c.run = 0; } c.hp = Math.max(0, c.hp - d); if (c.hp > 0) { this.push({ what, i, id: by, v, end, d, big, cut }); return true; } c.atk = null; c.open = 0;
    if (F.includes('f') && this.fire && this.car === 4) { c.st = 'gone'; this.burnt = true; this.push({ what: 'burn', i, id: by, v, end }); return true; } if (this.fire && this.car === 4) c.fell = true; Object.assign(c, { st: 'down', t: Math.max(13, this.o.down - 3 * c.mad) }); this.push({ what: 'down', i, id: by, v, end }); return true;
  }
  time() { this.over('late'); }
  check() { if (this.phase === 'play' && ![...this.p.values()].some(a => a.st === 'in' || a.st === 'held')) this.over('lost'); }
}
/* The Stitch Fight. Everybody against everybody. Arms come off, lie around, and can be sewn back on to anyone. The referee has four levers.
   A hit is one short word: where (b body, l, r an arm), with what (a letter for a thing on the list, - for a fist, ! for a head), how (_ normal, h hard, b from behind, x both, t thrown), and who. */
const RINGW = ['mallet', 'bat', 'wrench', 'bat', 'mallet', 'wrench'], RINGAT = [[-3.9, 3.9], [3.9, -3.9], [0, 5.0], [0, -5.0], [4.2, 2.2], [-4.2, -2.2]], RDMG = { mallet: 3, bat: 2, wrench: 2, arm: 2 }, RUSE = { mallet: 9, bat: 12, wrench: 12, arm: 7 }, RINGHP = 26, ARMHP = 4, TRAPS = { saw: 9, pit: 6.5, dark: 8, glove: 9 }, RTRAP = { saw: 3, pit: 4, glove: 2 };
const RHAND = { L: 0, R: 1 };
class RingParty extends Party {
  constructor(tell, one, o = {}) { super(tell, one, Object.assign({ wait: 12, seconds: 200, head: 6, end: 12, first: 5, gap: 3, reach: 3.2, bots: 4 }, o)); this.g = 'ring'; this.champ = ''; this.clean(); }
  clean() { this.items = RINGW.map((k, i) => ({ k, s: 0, by: '', h: 0, u: RUSE[k], x: RINGAT[i][0], z: RINGAT[i][1], t: 0, own: '' })); this.trap = { k: '', st: 'rest', t: this.o.first }; this.bag = []; this.rank = 0; this.win = ''; this.now = 0; }
  more() { const r = v => Math.round(v * 10) / 10; return { f: [...this.p].map(([id, a]) => [id, a.hp, a.arm[0], a.arm[1], a.up ? 1 : 0, a.dz > 0 ? r(a.dz) : 0]), w: this.items.map(q => q.s < 0 ? 0 : [q.k, q.s, q.by, q.h, q.u, r(q.x), r(q.z), q.own]), trap: [this.trap.k, this.trap.st, r(this.trap.t)], win: this.win, champ: this.champ }; }
  add(id) { this.p.set(id, { st: 'in', n: 0, hp: RINGHP, arm: [id, id], ah: [ARMHP, ARMHP], up: 0, dz: 0, cd: 0, safe: 0, big: 0, trap: 0, foot: 0 }); }
  setup(ids) { this.clean(); ids.forEach(id => this.add(id)); for (let i = 1; this.p.size < this.o.bots; i++) this.add('c' + i); }
  spot(id) { const q = this.o.pos?.(id); return q ? [Math.max(-5.5, Math.min(5.5, q[0])), Math.max(-5.5, Math.min(5.5, q[2])), q[1]] : null; }
  let_(id, h) { this.items.forEach(q => { if (q.s === 1 && q.by === id && (h === undefined || q.h === h)) { const p = this.spot(id) || [0, 3]; Object.assign(q, { s: 0, by: '', x: p[0], z: p[1] }); } }); }
  gone(id) { this.let_(id); }
  get alive() { return [...this.p].filter(([, a]) => a.st === 'in'); }
  step(dt) {
    if (!this.on) return; this.now += dt; for (const a of this.p.values()) for (const k of ['dz', 'cd', 'safe', 'big', 'trap', 'foot']) a[k] = Math.max(0, a[k] - dt);
    let news = null; for (const q of this.items) { if (q.s === 2 && (q.t -= dt) <= 0) { q.s = 0; q.by = ''; news = {}; } if (q.s === 3 && (q.t -= dt) <= 0) { const i = this.items.indexOf(q); Object.assign(q, { s: 0, by: '', u: RUSE[q.k], x: RINGAT[i][0], z: RINGAT[i][1] }); news = {}; } } if (news) this.push();
    const T = this.trap; if ((T.t -= dt) > 0) return; const late = this.t < 60;
    if (T.st === 'rest') { if (!this.bag.length) this.bag = Object.keys(TRAPS).sort(() => Math.random() - .5); if (this.bag[0] === T.k) this.bag.push(this.bag.shift()); this.trap = { k: this.bag.shift(), st: 'reach', t: this.o.reach }; this.push({ what: 'reach', k: this.trap.k }); }
    else if (T.st === 'reach') { this.trap = { k: T.k, st: 'on', t: TRAPS[T.k] }; this.push({ what: 'trap', k: T.k }); } else { this.trap = { k: T.k, st: 'rest', t: late ? 1.6 : this.o.gap }; this.push({ what: 'calm', k: T.k }); }
  }
  pop(id, h) { const v = this.p.get(id), own = v.arm[h]; if (!own) return; v.arm[h] = ''; this.let_(id, h); const p = this.spot(id) || [0, 0], a = Math.random() * 6.28, x = Math.max(-5.2, Math.min(5.2, p[0] + Math.sin(a) * 1.3)), z = Math.max(-5.2, Math.min(5.2, p[1] + Math.cos(a) * 1.3)), q = { k: 'arm', s: 2, by: '', h: 0, u: RUSE.arm, x, z, t: .9, own }; let i = this.items.findIndex(o => o.s < 0); if (i < 0) i = this.items.length; if (i > 25) return; this.items[i] = q; return i; }
  hurt(id, d, by) { const v = this.p.get(id); v.hp = Math.max(0, v.hp - d); if (v.hp > 0) return false; v.st = 'hand'; v.n = this.alive.length + 1; v.up = 0; this.pop(id, Math.random() < .5 ? 0 : 1); this.let_(id); const a = this.p.get(by); if (a) a.ko = (a.ko || 0) + 1; this.push({ what: 'out', id, by: by || '', left: this.alive.length }); this.check(); return true; }
  act(from, what, id) {
    if (!this.on) return false; let by = from; if (what.includes('>')) { const [b, w] = what.split('>'); if (from !== this.host || !/^c\d$/.test(b)) return false; by = b; what = w; }
    const a = this.p.get(by); if (!a) return false;
    if (a.st === 'hand') { if (what !== 'foot') return false; const v = this.p.get(id); if (v?.st !== 'in' || a.cd > 0 || v.foot > 0) return false; const p = this.spot(by), q = this.spot(id); if (p && q && Math.hypot(p[0] - q[0], p[1] - q[1]) > 2.2) return false; a.cd = 7; v.foot = 6; this.push({ what: 'foot', id, by }); return true; }
    if (a.st !== 'in') return false; const i = parseInt(id, 36), q = this.items[i];
    if (what === 'up') { const on = id === '1'; if (on === !!a.up) return false; a.up = on ? this.now + .001 : 0; this.push(); return true; }
    if (what === 'take') { const h = String(id)[1] === 'L' ? 0 : 1, o = this.items[parseInt(String(id)[0], 36)]; if (!o || o.s !== 0 || !a.arm[h] || this.items.some(e => e.s === 1 && e.by === by && e.h === h)) return false; Object.assign(o, { s: 1, by, h }); this.push({ what, i: this.items.indexOf(o), id: by }); return true; }
    if (what === 'drop') { if (!q || q.s !== 1 || q.by !== by) return false; Object.assign(q, { s: 2, t: 3.2 }); this.push({ what, i, id: by }); return true; }
    if (what === 'lay') { const [n, x, z] = String(id).split(':'), o = this.items[parseInt(n, 36)]; if (!o || o.s !== 2 || o.by !== by || !Number.isFinite(+x) || !Number.isFinite(+z)) return false; Object.assign(o, { s: 0, by: '', x: Math.max(-5.6, Math.min(5.6, x / 10)), z: Math.max(-5.6, Math.min(5.6, z / 10)) }); this.push(); return true; }
    if (what === 'stick') { const h = String(id)[1] === 'L' ? 0 : 1, o = this.items[parseInt(String(id)[0], 36)]; if (!o || o.k !== 'arm' || a.arm[h] || !(o.s === 1 && o.by === by || o.s === 0)) return false; if (o.s === 0) { const p = this.spot(by); if (p && Math.hypot(p[0] - o.x, p[1] - o.z) > 2.4) return false; } a.arm[h] = o.own; a.ah[h] = 3; a.hp = Math.min(RINGHP, a.hp + 1); o.s = -1; o.by = ''; this.push({ what, id: by, h, own: o.own }); return true; }
    if (what === 'trap') { const T = this.trap, d = RTRAP[id]; if (!d || T.k !== id || T.st !== 'on' && !(T.st === 'rest' && T.t > this.o.gap - 1.5) || a.trap > 0) return false; a.trap = 1.3; a.up = 0; const h = id === 'saw' ? [0, 1].find(n => a.arm[n]) : undefined; if (h !== undefined) this.pop(by, h); if (!this.hurt(by, d, '')) this.push({ what: 'burnt', k: id, id: by, h }); return true; }
    if (what !== 'hit') return false; const w = String(id), zone = w[0], tool = w[1], how = w[2], to = w.slice(3), v = this.p.get(to); if (!v || v.st !== 'in' || to === by || !'blr'.includes(zone) || !'_hbxt'.includes(how) || a.cd > 0 || a.dz > 0) return false;
    const o = tool === '-' || tool === '!' ? null : this.items[parseInt(tool, 36)], thrown = how === 't'; if (tool !== '-' && tool !== '!' && !(o && o.by === by && (thrown ? o.s === 2 : o.s === 1))) return false; if (tool === '-' && !a.arm[0] && !a.arm[1]) return false; if (thrown && !o) return false;
    const p = this.spot(by), r = this.spot(to); if (p && r && Math.hypot(p[0] - r[0], p[1] - r[1]) > (thrown ? 14 : 3.4)) return false; let big = (how === 'h' || how === 'x') && a.big <= 0, back = how === 'b' || how === 'x'; a.cd = .3; if (big) a.big = 1.0; if (thrown) o.by = '';
    if (v.safe > 0) return false; let d = (o ? RDMG[o.k] : 1) + (big ? 1 : 0) + (v.dz > 0 ? 1 : 0), what_ = 'hit';
    if (v.up && !back) { const fresh = this.now - v.up < .4; if (fresh && !thrown) { a.dz = 1.5; a.up = 0; this.push({ what: 'parry', id: to, by }); return true; } if (!big) { if (o) this.wear(o); this.push({ what: 'guard', id: to, by }); return true; } what_ = 'break'; v.up = 0; v.dz = .9; d = Math.max(1, d - 2); }
    v.safe = .4; if (o) this.wear(o); const h = zone === 'l' ? 0 : zone === 'r' ? 1 : -1; let off; if (h >= 0 && v.arm[h]) { v.ah[h] -= d; d = Math.ceil(d / 2); if (v.ah[h] <= 0) { this.pop(to, h); off = h; } } if (!this.hurt(to, d, by)) this.push({ what: what_, id: to, by, d, big, off, tool: o ? o.k : tool }); else if (off !== undefined) this.push({ what: 'off', id: to, off }); return true;
  }
  wear(o) { if (--o.u > 0) return; if (o.k === 'arm') Object.assign(o, { s: -1, by: '' }); else Object.assign(o, { s: 3, by: '', t: 14 }); }
  time() { this.finish_(); }
  finish_() { const L = this.alive.sort((x, y) => y[1].hp - x[1].hp); if (L[0]) { this.win = L[0][0]; L[0][1].n = 1; if (!this.bot(this.win)) this.champ = this.win; } this.over('won'); }
  check() { if (this.phase !== 'play') return; const L = this.alive; if (L.length < 2 || !L.some(([id]) => !this.bot(id))) this.finish_(); }
}
/* The parasite lab is not a match: it runs for as long as somebody is in it. The server only passes on what people press, the host works out what happens. */
const BIODO = new Set('ta tb tn mv grub let rope claw fire volt ice gas rad heal end ser door gun shot sym unsym down up inf bite pull eat eatb env fast dna cell rip hold drop jab'.split(' '));
class BioParty extends Party {
  constructor(tell, one, o = {}) { super(tell, one, Object.assign({ wait: 0, seconds: 3600, head: 0, end: 0 }, o)); this.g = 'bio'; this.beat = Date.now(); }
  more() { return {}; }
  /* the headset that runs the lab went to sleep: somebody who is awake takes over */
  tick() { if (this.in.size < 2) { this.beat = Date.now(); return; } if (Date.now() - this.beat < 4000) return; const L = [...this.in]; this.host = L[(L.indexOf(this.host) + 1) % L.length]; this.beat = Date.now(); this.push(); }
  join(id) { if (this.in.has(id)) return; this.in.add(id); if (!this.host || !this.in.has(this.host)) this.host = id; this.phase = 'play'; this.push(); }
  leave(id) { if (!this.in.delete(id)) return; if (!this.in.size) { this.phase = 'idle'; this.host = ''; return; } if (this.host === id) { this.host = [...this.in][0]; this.beat = Date.now(); } this.push({ what: 'unsym', id: '', by: id }); }
  act(by, what, id) { if (!this.in.has(by) || !BIODO.has(what) || !/^[\w.:\- ]{0,12}$/.test(id)) return false; if (what === 'inf' && by !== this.host) return false; this.push({ what, id, by }); return true; }
}
/* NPC: one monster with ten guesses, a crowd that all looks the same, and the players hiding in it. in, dead. c0.. never were anybody; b0.. are computer players */
class NpcParty extends Party {
  constructor(tell, one, o = {}) { super(tell, one, Object.assign({ wait: 6, seconds: 180, head: 8, end: 8, crowd: 30, fill: 4, guesses: 10 }, o)); this.g = 'npc'; this.gone_ = new Set(); }
  join(id, map) { if (!this.in.size) this.map = [0, 1, 2].includes(map) ? map : 2; super.join(id); }
  push(hit) { const say = this.tell; this.tell = d => say({ ...d, map: this.map }); super.push(hit); this.tell = say; }
  setup(ids) { const L = ids.filter(i => i !== this.last); this.monster = this.last = (L.length ? L : ids)[0]; this.guesses = this.o.guesses; this.gone_ = new Set(); for (const id of ids) if (id !== this.monster) this.p.set(id, { st: 'in', n: 0 }); this.bots = Math.max(0, this.o.fill - this.p.size); for (let i = 0; i < this.bots; i++) this.p.set('b' + i, { st: 'in', n: 0 }); this.p.set(this.monster, { st: 'boss', n: 0 }); this.cool = 0; this.order = 14; }
  more() { return { monster: this.monster, guesses: this.guesses, n: this.o.crowd, bots: this.bots, gone: [...this.gone_] }; }
  gone(id) { if (id === this.monster) this.over('left'); }
  check() { if (this.phase === 'play' && ![...this.p.values()].some(a => a.st === 'in')) this.over('monster'); }
  time() { this.over('time'); }
  step(dt) { this.cool -= dt; if (this.on && (this.order -= dt) < 0) { this.order = 17 + Math.random() * 14; this.push({ what: 'order', n: Math.floor(Math.random() * 3) }); } }
  act(by, what, id) {
    if (what !== 'guess' || !this.on || by !== this.monster || this.cool > 0) return false; const a = this.p.get(id), c = /^c(\d{1,2})$/.exec(id); if (a?.st === 'in') { a.st = 'dead'; this.guesses += 2; this.cool = .8; this.push({ what: 'right', id }); this.check(); return true; }
    if (!c || +c[1] >= this.o.crowd || this.gone_.has(+c[1])) return false; this.gone_.add(+c[1]); this.guesses--; this.cool = .8; this.push({ what: 'wrong', id }); if (this.guesses <= 0) this.over('guesses'); return true;
  }
}
/* Voting for what to play in Be the Monster */
class HubParty extends Party {
  constructor(tell, one, o = {}) { super(tell, one, Object.assign({ wait: 15, seconds: 0, head: 0, end: 0, games: 7 }, o)); this.g = 'hub'; this.v = {}; this.m = {}; }
  push(hit) { this.tell({ t: 'party', g: 'hub', phase: this.phase, time: Math.round(this.t * 10) / 10, in: this.in.size, who: [...this.in], live: this.o.live?.() || null, v: { ...this.v }, m: { ...this.m }, hit: hit || null }); }
  leave(id) { delete this.v[id]; delete this.m[id]; super.leave(id); }
  act(by, what, id) { const n = +id; if (what === 'map' && this.in.has(by) && [0, 1, 2].includes(n)) { this.m[by] = n; this.push(); return true; } if (what !== 'vote' || !this.in.has(by) || !Number.isInteger(n) || n < 0 || n >= this.o.games) return false; this.v[by] = n; this.push(); return true; }
  most(v) { const c = {}; for (const n of Object.values(v)) c[n] = (c[n] || 0) + 1; const top = Math.max(0, ...Object.values(c)), L = Object.keys(c).filter(n => c[n] === top); return L.length ? +L[Math.floor(Math.random() * L.length)] : -1; }
  /* somebody new: everybody waits a little longer for them, but not forever */
  join(id) { const n = this.in.size; super.join(id); if (n && this.in.size > n && this.phase === 'wait' && this.t < 9 && (this.held_ = (this.held_ || 0) + 1) < 4) { this.t = 9; this.push(); } }
  begin() { let go = this.most(this.v); const map = this.most(this.m), L = this.o.live?.(); this.held_ = 0; if (L && (go < 0 || [0, 5, 6].includes(go) || go === L.id)) go = L.id; if (go < 0) go = map < 0 ? Math.floor(Math.random() * this.o.games) : [0, 3, 5, 6][Math.floor(Math.random() * 4)]; this.v = {}; this.m = {}; this.phase = 'wait'; this.t = this.o.wait; this.push({ what: 'go', id: go, map }); }
}
if (typeof module !== 'undefined') module.exports = { NpcParty, HubParty, BioParty, DeadParty, ThingParty, SleepParty, GrubParty, ToyParty, FishParty, TrainParty, RingParty };
