/* Accounts, made by themselves. Each headset or browser makes up a long random key and keeps it; only a scrambled copy of that key is stored here.
   Nothing about the real person is kept: no email, no password, no address. Bans, mods and the log live here too.
   Saved in a file, or in an Upstash Redis database when UPSTASH_REDIS_REST_URL and UPSTASH_REDIS_REST_TOKEN are set. */
const fs = require('fs'), path = require('path'), crypto = require('crypto');
const DAY = 864e5, DIR = process.env.DATA_DIR || path.join(__dirname, 'data'), FILE = path.join(DIR, 'accounts.json'), URL_ = process.env.UPSTASH_REDIS_REST_URL, TOKEN = process.env.UPSTASH_REDIS_REST_TOKEN, HASH = 'grubby';
const hash = s => crypto.createHash('sha256').update(String(s)).digest('hex'), code = v => String(v ?? '').toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 24);
const OWNER = code(process.env.OWNER_CODE), PROOF = OWNER.length >= 8 ? hash('owner:' + OWNER) : '';
if (OWNER && !PROOF) console.log('OWNER_CODE is too short: use at least 8 letters and numbers');

/* bodies nobody can win: hippo is for whoever made the game, bolt for content creators. The owner hands them out with codes that work for one person */
const GIFTS = ['hippo', 'bolt', 'marshal'], MINE = ['pygmy', 'bones', 'gloop', 'tank'];          // MINE: only the owner, no codes, cannot be given away
class Accounts {
  constructor() { this.all = new Map(); this.keys = new Map(); this.names = new Map(); this.links = new Map(); this.tickets = {}; this.log = []; this.wall = []; this.dirty = new Set(); this.ok = false; this.made = 0; this.ready = this.load(); setInterval(() => { this.flush(); }, 4000).unref(); setInterval(() => { this.made = 0; }, 60000).unref(); }
  async db(...cmd) { const r = await fetch(URL_, { method: 'POST', headers: { authorization: 'Bearer ' + TOKEN, 'content-type': 'application/json' }, body: JSON.stringify(cmd), signal: AbortSignal.timeout(8000) }); const d = await r.json(); if (!r.ok || d.error) throw Error(d.error || 'database ' + r.status); return d.result; }
  async load() {                                        // until this works everyone plays as a guest, so nobody's account is ever written over
    try {
      let rows = {}; if (URL_ && TOKEN) { const l = await this.db('HGETALL', HASH) || []; for (let i = 0; i < l.length; i += 2) rows[l[i]] = JSON.parse(l[i + 1]); } else if (fs.existsSync(FILE)) rows = JSON.parse(fs.readFileSync(FILE, 'utf8'));
      for (const k in rows) if (k === 'log') this.log = rows[k]; else if (k === 'tickets') this.tickets = rows[k]; else if (k === 'wall') this.wall = Array.isArray(rows[k]) ? rows[k] : []; else this.add(rows[k]); this.ok = true; console.log(`${this.all.size} accounts loaded from ${URL_ && TOKEN ? 'the database' : 'a file'}`);
    } catch (e) { console.log('Accounts could not be loaded, trying again soon:', e.message); setTimeout(() => this.load(), 20000).unref(); }
  }
  add(a) { this.all.set(a.id, a); a.keys.forEach(k => this.keys.set(k, a)); this.names.set(a.name, a.id); return a; }
  /* The names of everybody who gave up their hero to save the others. They stay */
  carve(n, h) { this.wall.push([n, h, Date.now()]); if (this.wall.length > 2000) this.wall.shift(); this.dirty.add('wall'); }
  touch(a) { if (!a.guest) this.dirty.add(a.id); }
  async flush() {
    if (!this.ok || this.busy || !this.dirty.size) return; this.busy = true; const now = [...this.dirty]; this.dirty.clear();
    try {
      const of = k => k === 'log' ? this.log : k === 'tickets' ? this.tickets : k === 'wall' ? this.wall : this.all.get(k); if (URL_ && TOKEN) for (let i = 0; i < now.length; i += 200) await this.db('HSET', HASH, ...now.slice(i, i + 200).flatMap(k => [k, JSON.stringify(of(k))]));
      else { fs.mkdirSync(DIR, { recursive: true }); fs.writeFileSync(FILE + '.new', JSON.stringify({ log: this.log, wall: this.wall, tickets: this.tickets, ...Object.fromEntries(this.all) })); fs.renameSync(FILE + '.new', FILE); }
    } catch (e) { now.forEach(k => this.dirty.add(k)); console.log('Could not save accounts, will try again:', e.message); } this.busy = false;
  }
  free() { for (let n = 1e4; ; n = Math.min(n * 2, 1e8)) { const s = 'GRUB' + String(crypto.randomInt(n / 10, n)); if (!this.names.has(s)) return s; } }
  /* The key is who you are. A key nobody has seen before gets a new account. */
  login(key, want) {
    if (!this.ok || !/^[0-9a-f]{64}$/.test(key) || (!this.keys.has(hash(key)) && ++this.made > 120)) return { guest: true, id: '', name: want || 'GRUB' + crypto.randomInt(1000, 9999), role: '' };
    const h = hash(key), old = this.keys.get(h); if (old) return old; const a = this.add({ id: crypto.randomUUID(), keys: [h], name: want && !this.names.has(want) ? want : this.free(), role: '', made: Date.now() }); this.touch(a); return a;
  }
  rename(a, n) { if (!n || n === a.name) return true; if (a.guest) { a.name = n; return true; } if (this.names.has(n)) return false; this.names.delete(a.name); a.name = n; this.names.set(n, a.id); this.touch(a); return true; }
  role(a) { return a.role === 'owner' ? (PROOF && a.proof === PROOF ? 'owner' : '') : a.role; }          // change the owner code and every old owner stops being one
  owner(a, c) { if (!PROOF || a.guest || !crypto.timingSafeEqual(Buffer.from(hash('owner:' + c)), Buffer.from(PROOF))) return false; a.role = 'owner'; a.proof = PROOF; a.ban = null; a.mute = 0; this.touch(a); return true; }
  /* The owner's headset keeps this pass, so it stays the owner even when the saved accounts are wiped. It only fits that one headset's key, and changing the owner code ends it */
  pass(key) { return PROOF ? crypto.createHmac('sha256', PROOF).update('pass:' + hash(key)).digest('hex') : ''; }
  show(a, key, p) { if (!PROOF || a.guest || this.role(a) === 'owner' || !/^[0-9a-f]{64}$/.test(key) || typeof p !== 'string' || !/^[0-9a-f]{64}$/.test(p) || !crypto.timingSafeEqual(Buffer.from(p), Buffer.from(this.pass(key)))) return; a.role = 'owner'; a.proof = PROOF; a.ban = null; a.mute = 0; this.touch(a); }
  has(a, s) { if (MINE.includes(s)) return this.role(a) === 'owner'; return !GIFTS.includes(s) || this.role(a) === 'owner' || !!a.gifts?.includes(s); }
  gifts(a) { return [...GIFTS, ...MINE].filter(s => this.has(a, s)); }
  give(a, s, on = true) { a.gifts = (a.gifts || []).filter(q => q !== s); if (on) a.gifts.push(s); this.touch(a); }
  ticket(s) { const old = Object.keys(this.tickets); if (old.length >= 100) delete this.tickets[old[0]]; const L = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789', c = Array.from({ length: 10 }, () => L[crypto.randomInt(L.length)]).join(''); this.tickets[c] = s; this.dirty.add('tickets'); return c; }
  redeem(a, c) { const s = Object.hasOwn(this.tickets, c) && this.tickets[c]; if (!s || a.guest || a.gifts?.includes(s)) return null; delete this.tickets[c]; this.dirty.add('tickets'); this.give(a, s); return s; }
  /* A short code that moves your account to another headset. Works once, for ten minutes. */
  link(a) { for (const [k, l] of this.links) if (l.a === a || l.t < Date.now()) this.links.delete(k); const L = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789', c = Array.from({ length: 8 }, () => L[crypto.randomInt(L.length)]).join(''); this.links.set(c, { a, t: Date.now() + 6e5 }); return c; }
  join(a, key, c) { const l = this.links.get(c), h = hash(key); if (!l || l.t < Date.now() || l.a === a || a.guest) return null; this.links.delete(c); a.keys = a.keys.filter(k => k !== h); l.a.keys = [...l.a.keys, h].slice(-6); this.keys.set(h, l.a); this.touch(a); this.touch(l.a); return l.a; }
  banned(a) { return a.ban && (!a.ban.until || a.ban.until > Date.now()) ? a.ban : null; }
  quiet(a) { return (a.mute || 0) > Date.now(); }
  can(a, b) { const x = this.role(a), y = this.role(b); return a !== b && (x === 'owner' ? y !== 'owner' : x === 'mod' && y === ''); }          // nobody touches the owner, and mods cannot touch each other
  note(a, what, b) { this.log.unshift({ t: Date.now(), by: a.name, what, who: b.name }); this.log.length = Math.min(this.log.length, 100); this.dirty.add('log'); }
  /* What the game remembers for you. Only known things, only numbers. */
  keep(a, s, looks) { if (a.guest || !s || typeof s !== 'object') return; const n = {}; for (const k of Object.keys(s).slice(0, 40)) if (/^(tvall|escaped|found|night|ch|best_[a-zA-Z0-9_]{1,24})$/.test(k) && Number.isFinite(s[k])) n[k] = s[k]; a.save = { at: Number.isFinite(s.at) ? Math.min(s.at, Date.now() + 6e4) : 0, color: looks.color, hats: looks.hats, n }; this.touch(a); }
}
module.exports = { Accounts, code, DAY, GIFTS };
