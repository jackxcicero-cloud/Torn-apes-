/* Serves the game files and the multiplayer rooms from one address. Run: npm install && npm start */
const http = require('http'), fs = require('fs'), path = require('path'), crypto = require('crypto'), { WebSocketServer } = require('ws'), Arena = require('./arena.js'), Sewing = require('./sewing.js'), { DeadParty, ThingParty, SleepParty, GrubParty, ToyParty, FishParty, TrainParty, RingParty, BioParty, HubParty, NpcParty } = require('./party.js'), { HeroParty } = require('./herorules.js'), { FightArena } = require('./fightrules.js'), { Accounts, code: longCode, DAY, GIFTS } = require('./accounts.js'), bank = new Accounts();
const PORT = Number(process.env.PORT || 2567), MAX = 21, ROOT = __dirname, rooms = new Map();
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.jpg': 'image/jpeg', '.glb': 'model/gltf-binary', '.mp3': 'audio/mpeg' };
const PUBLIC = /^\/(index\.html|(engine|arena|net|voice|computer|modes|story|school|carnival|sim|channels|mods|gore|rip|maul|rubble|hoard|prowl|echo|maps|play|sewing|stitched|party|dead|steve|sleep|grub|toy|dock|train|ring|town|woods|bugs|bio|cells|hub|brute|npc|tricks|marshal|herorules|herokit|heroes|heropow|giant|herofx|handsigns|ragdoll|herolobby|voxel|fightrules|fight|learn|game)\.js|assets\/((tex|voice)\/)?[a-z0-9_]+\.(jpg|glb|json|mp3))$/;
const BAD = /FUCK|SHIT|NIGG|FAGG|CUNT|BITCH|RAPE|NAZI|HITLER|PORN|PENIS|DICK|SLUT|WHORE/;
const code = (v, n) => String(v ?? '').toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, n);
const cleanName = v => { const name = code(v, 12); const plain = name.replace(/1/g, 'I').replace(/0/g, 'O').replace(/3/g, 'E').replace(/4/g, 'A').replace(/5/g, 'S'); return BAD.test(name) || BAD.test(plain) ? '' : name; };
const looks = d => ({ color: Array.isArray(d.color) && d.color.length === 3 ? d.color.map(v => Math.max(0, Math.min(9, Math.round(Number(v) || 0)))) : null, hats: Object.fromEntries(['skin', 'body', 'hat', 'face', 'neck', 'chest', 'back', 'belt', 'pet'].map(k => [k, typeof d.hats?.[k] === 'string' ? d.hats[k].replace(/[^a-z]/g, '').slice(0, 12) : ''])) });
const wears = (ws, d) => { const l = looks(d); if (!bank.has(ws.acc, l.hats.skin)) l.hats.skin = ''; return l; };          // a body you were not given stays off, whatever your copy of the game says
const card = ws => ({ id: ws.id, name: ws.acc.name, role: bank.role(ws.acc), quiet: bank.quiet(ws.acc), hide: !!ws.fun?.hide && bank.role(ws.acc) === 'owner', ...ws.me });
const pose = p => Array.isArray(p) && p.length === 21 && p.every(v => Number.isFinite(v) && Math.abs(v) < 500) ? p : null;

/* every picture and model gets the fingerprint of what is in it, so nobody plays new code with old models from their headset's memory */
const PRINTS = {}; { const walk = d => { for (const e of fs.readdirSync(path.join(ROOT, d), { withFileTypes: true })) { const f = d + '/' + e.name; if (e.isDirectory()) walk(f); else PRINTS[f] = crypto.createHash('md5').update(fs.readFileSync(path.join(ROOT, f))).digest('hex').slice(0, 8); } }; walk('assets'); }
const PAGE = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8').replace('<head>', () => `<head><script>window.PRINTS=${JSON.stringify(PRINTS)}</script>`);

const server = http.createServer((req, res) => {
  const url = decodeURI(new URL(req.url, 'http://x').pathname.replace(/%(?![0-9a-f]{2})/gi, ''));
  if (url === '/health') { res.writeHead(200, { 'content-type': 'application/json', 'access-control-allow-origin': '*' }); return res.end(JSON.stringify({ game: 'torn-apes', players: [...rooms.values()].reduce((n, r) => n + r.size, 0) })); }
  const file = url === '/' ? '/index.html' : url; if (!PUBLIC.test(file)) { res.writeHead(404); return res.end('Not found'); }
  if (file === '/index.html') { res.writeHead(200, { 'content-type': 'text/html', 'cache-control': 'no-cache' }); return res.end(PAGE); }
  const f = fs.createReadStream(path.join(ROOT, file)); f.on('error', () => { res.writeHead(404); res.end('Not found'); });
  f.on('open', () => { res.writeHead(200, { 'content-type': TYPES[path.extname(file)], 'content-length': fs.statSync(path.join(ROOT, file)).size, 'cache-control': !file.startsWith('/assets') ? 'no-cache' : req.url.includes('?v=') ? 'public, max-age=31536000, immutable' : 'public, max-age=3600' }); f.pipe(res); res.on('close', () => f.destroy()); });
});
const wss = new WebSocketServer({ server, maxPayload: 4096 });
const send = (ws, d) => ws.readyState === 1 && ws.send(JSON.stringify(d)), all = (r, d, not) => { for (const c of rooms.get(r) || []) if (c !== not) send(c, d); };
/* Friends in the same mode share it. Whoever got there first runs the monster; everyone gets a different seat. */
function lead(r, place) { if (!place || place === 'AWAY' || place === 'LOBBY') return; const m = [...r].filter(c => c.place === place).sort((a, b) => a.since - b.since); for (const c of m) send(c, { t: 'lead', p: place, id: m[0].id, seats: m.map(q => [q.id, q.seat]) }); }
let came = 0; function arrive(ws, place) { const r = rooms.get(ws.room), was = ws.place; if (was === place) return; ws.place = place; ws.since = ++came; const used = new Set([...r].filter(c => c !== ws && c.place === place).map(c => c.seat)); ws.seat = 0; while (used.has(ws.seat)) ws.seat++; lead(r, was); lead(r, place); }
function leave(ws) { const r = rooms.get(ws.room); if (r) { const at = ws.place; r.delete(ws); ws.place = ''; lead(r, at); r.dead.leave(ws.id); r.thing.leave(ws.id); r.sleep.leave(ws.id); r.grub.leave(ws.id); r.toy.leave(ws.id); r.fish.leave(ws.id); r.train.leave(ws.id); r.ring.leave(ws.id); r.bio.leave(ws.id); r.hub.leave(ws.id); r.npc.leave(ws.id); r.hero.leave(ws.id); r.arena.leave(ws.id); r.arena.never.delete(ws.id); r.fight.leave(ws.id); if (r.fight.boss === ws.id) r.fight.boss = null; if (r.arena.boss === ws.id) r.arena.boss = null; r.sew.leave(ws.id); all(ws.room, { t: 'left', id: ws.id }); if (!r.size) rooms.delete(ws.room); } ws.room = null; }
/* Be the Monster: how many people of a room are playing it, and which round is going on that you can still get into */
const family = r => new Set([r.hub, r.arena, r.fight, r.thing, r.npc, r.sew].flatMap(q => [...q.in.keys()])).size;
const going = r => { const a = r.arena; return a.in.size && a.phase === 'play' && a.seat() >= 0 ? { id: a.rule === 'escape' ? 5 : a.rule === 'dark' ? 6 : 0, map: a.map, n: a.in.size } : null; };
/* Puts somebody into a room, and makes the room if it is not there yet */
function putIn(ws, room) {
  leave(ws); ws.hear = false; ws.place = ''; if (!rooms.has(room)) { const r = new Set(); r.fun = { big: false, moon: false }; r.arena = new Arena(m => all(room, m)); r.arena.never = new Set(); r.arena.one = (id, m) => { for (const c of r) if (c.id === id) send(c, m); }; r.fight = new FightArena(m => all(room, m), (id, m) => { for (const c of r) if (c.id === id) send(c, m); }, id => [...r].find(c => c.id === id)?.p); r.fight.never = r.arena.never; r.sew = new Sewing(m => all(room, m)); const one = (id, m) => { for (const c of r) if (c.id === id) send(c, m); }; r.dead = new DeadParty(m => all(room, m), one); r.thing = new ThingParty(m => all(room, m), one); r.sleep = new SleepParty(m => all(room, m), one); r.grub = new GrubParty(m => all(room, m), one); r.toy = new ToyParty(m => all(room, m), one); r.fish = new FishParty(m => all(room, m), one); r.train = new TrainParty(m => all(room, m), one); r.ring = new RingParty(m => all(room, m), one, { pos: id => /^c\d$/.test(id) ? r.ring.bots_?.[id] : [...r].find(c => c.id === id)?.p }); r.bio = new BioParty(m => all(room, m), one); r.hub = new HubParty(m => all(room, m), one, { live: () => going(r) }); r.npc = new NpcParty(m => all(room, m), one); r.hero = new HeroParty((m, not) => { for (const c of r) if (c.id !== not && r.hero.in.has(c.id)) send(c, m); }, one, heroHooks(room, r)); rooms.set(room, r); }
  send(ws, { t: 'welcome', id: ws.id, room, name: ws.acc.name, players: [...rooms.get(room)].map(card) }); send(ws, { t: 'fun', ...rooms.get(room).fun }); rooms.get(room).add(ws); ws.room = room; rules(ws, rooms.get(room)); all(room, { t: 'player', ...card(ws) }, ws);
  wallNews(ws);
}
/* Incursion. When another room is fighting at the same time, it is the world that comes down on yours. */
const wallNews = to => { const r = rooms.get(to.room), w = r?.wreck; send(to, { t: 'wall', list: bank.wall.slice(-60), n: bank.wall.length, wreck: w && w.until > Date.now() ? { left: w.until - Date.now(), names: w.names } : null }); send(to, incNow()); };
const FAST = process.env.HERO_FAST ? JSON.parse(process.env.HERO_FAST) : {};
const worlds = new Set(), roomOf = P => [...rooms.entries()].find(([, q]) => q.hero === P); let incT = 0;
/* the sign over the door in every lobby says what is happening */
const incNow = () => { const L = [...worlds].filter(q => q.in.size), P = L.find(q => q.phase !== 'shatter' && q.phase !== 'end') || L[0]; return { t: 'inc', phase: P ? P.phase : '', left: P ? Math.round(P.t) : 0, n: L.reduce((n, q) => n + q.in.size, 0), worlds: L.length }; };
const incNews = () => { for (const P of [...worlds]) if (!roomOf(P)) worlds.delete(P); const m = incNow(); for (const c of wss.clients) if (c.room) send(c, m); };
function heroHooks(room, r) {
  const find = id => { for (const c of r) if (c.id === id) return c; };
  return { ...FAST,
    who: id => { const c = find(id); return c ? { name: c.acc.name, p: c.p, owner: bank.role(c.acc) === 'owner' } : {}; },
    worlds,
    news: () => { clearTimeout(incT); incT = setTimeout(incNews, 60); },
    goto: (id, P) => { const c = find(id), o = roomOf(P); if (!c || !o || o[1].size >= MAX * 2) return false; const back = room; setImmediate(() => { if (c.room !== back || c.readyState !== 1) return; putIn(c, o[0]); c.home = back; }); r.hero.in.delete(id); return true; },
    carve: (id, n, h) => { bank.carve(n, h); for (const c of wss.clients) if (c.room) wallNews(c); },
    wreck: names => { r.wreck = { until: Date.now() + 36e5, names: names.slice(0, 16) }; for (const c of r) wallNews(c); },
    /* all the worlds become one: everybody from every other room comes here. If it is too full, the rest get a Shatterworld of their own, at the same time */
    merge: (P, W) => { for (const L of W) { const o = roomOf(L); if (!o) continue; for (const c of [...o[1]]) { if (!L.in.has(c.id) || r.size >= MAX * 2) continue; const a = L.p.get(c.id), back = c.home || o[0]; putIn(c, room); c.home = back; P.in.add(c.id); P.p.set(c.id, a); } } P.crew(); },
    home: () => { for (const c of [...r]) if (c.home) { const h = c.home; c.home = ''; if ((rooms.get(h)?.size || 0) < MAX) putIn(c, h); } }
  };
}
/* Voice: passed straight on, never kept. Only to people in the same room and place, and only between players who both have voices switched on for that room. */
function talk(ws, raw) { if (!ws.room || !ws.hear || bank.quiet(ws.acc) || !ws.place || ws.place === 'AWAY' || raw.length < 1 || raw.length > 1000) return; const m = Buffer.concat([Buffer.from(ws.id), raw]); for (const c of rooms.get(ws.room) || []) if (c !== ws && c.hear && c.place === ws.place && c.readyState === 1 && c.bufferedAmount < 64000) c.send(m); }
const same = a => [...wss.clients].filter(c => c.acc === a), show = a => { for (const c of same(a)) if (c.room) all(c.room, { t: 'player', ...card(c) }, c); };
const hello = (ws, more) => { const a = ws.acc, b = bank.banned(a); send(ws, { t: 'account', name: a.name, role: bank.role(a), guest: !!a.guest, save: a.save || null, ban: b ? { until: b.until } : null, quiet: bank.quiet(a), gifts: bank.gifts(a), pass: bank.role(a) === 'owner' ? bank.pass(ws.key) : '', ...more }); };
/* The owner's toys. Some are only for the owner (always the monster, cannot be grabbed, invisible), some happen to the whole server. */
function toys(ws, d) {
  const r = rooms.get(ws.room); if (!r) return; const on = d.on === true, k = d.k, tell = m => all(ws.room, { t: 'fun', ...r.fun, ...m });
  if (['boss', 'safe', 'hide'].includes(k)) { (ws.fun ||= {})[k] = on; rules(ws, r); if (k === 'hide') all(ws.room, { t: 'player', ...card(ws) }, ws); }
  else if (['big', 'moon'].includes(k)) { r.fun[k] = on; tell(); }
  else if (k === 'confetti') tell({ confetti: 1 });
  else if (k === 'gather' && ws.p) for (const c of r) if (c !== ws && c.place === ws.place && ws.place === 'LOBBY') send(c, { t: 'fun', ...r.fun, gather: ws.p.slice(0, 3) });
}
function rules(ws, r) { const f = bank.role(ws.acc) === 'owner' && ws.fun || {}; if (f.boss) r.arena.boss = r.fight.boss = ws.id; else if (r.arena.boss === ws.id) r.arena.boss = r.fight.boss = null; r.arena.never[f.safe || f.hide ? 'add' : 'delete'](ws.id); }
/* The mod menu. Every button is checked here, so a changed copy of the game gets nothing extra. */
function mod(ws, d) {
  const a = ws.acc, me = bank.role(a), own = me === 'owner', say = text => send(ws, { t: 'did', text }); if (!me) return;
  if (d.do === 'list') { if (!own) return; const A = [...bank.all.values()], rows = d.what === 'bans' ? A.filter(b => bank.banned(b)).map(b => ({ acc: b.id, name: b.name, info: `${b.ban.until ? Math.ceil((b.ban.until - Date.now()) / 36e5) + 'H LEFT' : 'FOREVER'} BY ${b.ban.by}` })) : d.what === 'mods' ? A.filter(b => bank.role(b) === 'mod').map(b => ({ acc: b.id, name: b.name, info: 'MOD' })) : d.what === 'log' ? bank.log.map(l => ({ name: `${l.by} ${l.what} ${l.who}`, ago: Date.now() - l.t })) : []; return send(ws, { t: 'list', what: d.what, rows: rows.slice(0, 100) }); }
  if (d.do === 'ticket') { if (!own) return say('ONLY THE OWNER CAN DO THAT'); if (a.guest) return say('ACCOUNTS ARE DOWN'); return GIFTS.includes(d.skin) && send(ws, { t: 'did', text: 'WRITE IT DOWN! IT WORKS FOR ONE PERSON', ticket: { skin: d.skin, code: bank.ticket(d.skin) } }); }
  if (d.do === 'fun') return own ? toys(ws, d) : say('ONLY THE OWNER CAN DO THAT');
  const far = !d.id, seat = far ? null : [...rooms.get(ws.room) || []].find(c => c.id === d.id), b = far ? bank.all.get(String(d.acc)) : seat?.acc; if (!b) return say('THEY ALREADY LEFT');
  if (!bank.can(a, b)) return say(bank.role(b) === 'owner' ? 'YOU CANNOT DO THAT TO THE OWNER' : 'ONLY THE OWNER CAN DO THAT'); if (!own && (far || !['mute', 'kick', 'ban'].includes(d.do))) return say('ONLY THE OWNER CAN DO THAT');
  const n = b.name, done = (what, text) => { bank.touch(b); bank.note(a, what, b); say(text); }, out = (why, until) => { for (const c of why === 'ban' ? same(b) : [seat]) { leave(c); send(c, { t: 'out', why, until }); } };
  if (far && d.do !== 'unban' && d.do !== 'unmod') return; if (d.do === 'mute') { const on = !bank.quiet(b); b.mute = on ? Date.now() + DAY : 0; for (const c of same(b)) send(c, { t: 'hush', on }); show(b); done(on ? 'MUTED' : 'UNMUTED', `${n} IS ${on ? 'MUTED FOR A DAY' : 'NOT MUTED NOW'}`); }
  else if (d.do === 'kick') { b.guest ? 0 : kicked.set(b.id, { room: ws.room, t: Date.now() + 6e5 }); out('kick'); done('KICKED', n + ' WAS KICKED'); }
  else if (b.guest) say('ACCOUNTS ARE DOWN. YOU CAN STILL KICK');
  else if (d.do === 'ban' || d.do === 'forever') { b.ban = { until: d.do === 'ban' ? Date.now() + DAY : 0, by: a.name }; if (b.role === 'mod') b.role = ''; out('ban', b.ban.until); done(d.do === 'ban' ? 'BANNED' : 'BANNED FOREVER', `${n} IS BANNED ${d.do === 'ban' ? 'FOR A DAY' : 'FOREVER'}`); }
  else if (d.do === 'unban') { b.ban = null; for (const c of same(b)) hello(c); done('UNBANNED', n + ' CAN PLAY AGAIN'); }
  else if (d.do === 'gift') { if (!own || !GIFTS.includes(d.skin)) return; const on = !b.gifts?.includes(d.skin); bank.give(b, d.skin, on); for (const c of same(b)) { if (c.me) c.me = wears(c, c.me); hello(c); } show(b); done(on ? 'GAVE A SKIN TO' : 'TOOK A SKIN FROM', `${n} ${on ? 'HAS IT NOW' : 'DOES NOT HAVE IT ANYMORE'}`); }
  else if (d.do === 'mod' || d.do === 'unmod') { b.role = d.do === 'mod' ? 'mod' : ''; for (const c of same(b)) send(c, { t: 'role', role: b.role }); show(b); done(b.role ? 'MADE A MOD:' : 'REMOVED MOD:', `${n} IS ${b.role ? 'A MOD NOW' : 'NOT A MOD ANYMORE'}`); }
}
/* One box for every code: the owner code, or the code that brings your account over from another headset. */
function enter(ws, d) {
  const c = longCode(d.code), a = ws.acc, no = text => send(ws, { t: 'code', text }); if (a.guest) return no('ACCOUNTS ARE DOWN. TRY LATER'); if (ws.wrong >= 5 || wrong >= 200) return no('TOO MANY TRIES. TRY LATER');
  if (bank.owner(a, c)) { bank.note(a, 'USED THE OWNER CODE:', a); hello(ws); show(a); return no('YOU ARE THE OWNER'); } if (bank.banned(a)) { ws.wrong++; wrong++; return no('WRONG CODE'); }
  const s = bank.redeem(a, c); if (s) { hello(ws); return no('YOU GOT A SECRET SKIN! LOOK BY THE BOOKSHELF'); }
  const b = bank.join(a, ws.key, c); if (!b) { ws.wrong++; wrong++; return no('WRONG CODE'); } leave(ws); ws.acc = b; ws.me = wears(ws, { ...b.save }); hello(ws, { linked: true }); no('THIS IS NOW ' + b.name);
}
const kicked = new Map(); let wrong = 0; setInterval(() => { wrong = 0; for (const [k, v] of kicked) if (v.t < Date.now()) kicked.delete(k); }, 36e5);
wss.on('connection', ws => {
  ws.id = crypto.randomUUID().slice(0, 8); ws.alive = true; ws.budget = 150; ws.wrong = 0; ws.hear = false; ws.on('pong', () => { ws.alive = true; }); ws.on('error', () => {}); ws.on('close', () => leave(ws));
  ws.on('message', (raw, bin) => {
    if (--ws.budget < 0) return; if (bin) return talk(ws, raw); let d; try { d = JSON.parse(raw); } catch { return; } if (!d || typeof d !== 'object') return;
    if (d.t === 'login') { if (ws.key !== undefined) return; ws.key = String(d.key); Promise.race([bank.ready, new Promise(r => setTimeout(r, 6000))]).then(() => { ws.acc = bank.login(ws.key, cleanName(d.name)); bank.show(ws.acc, ws.key, d.pass); ws.me = wears(ws, d); hello(ws); }); return; }
    if (!ws.acc) return; const out = !!bank.banned(ws.acc);
    if (d.t === 'code') return enter(ws, d); if (d.t === 'link') { if (!ws.acc.guest && !out) send(ws, { t: 'link', code: bank.link(ws.acc) }); return; } if (out) return; if (d.t === 'save') return bank.keep(ws.acc, d.s, wears(ws, d.s || {})); if (d.t === 'mod') return mod(ws, d);
    if (d.t === 'join') {
      const k = kicked.get(ws.acc.id), shut = r => k && k.t > Date.now() && k.room === r;
      let room = code(d.room, 12); if (!room || room === 'PUBLIC') { const open = [...rooms].filter(([n, r]) => /^PUBLIC\d+$/.test(n) && r.size < MAX && !shut(n)).sort((a, b) => b[1].size - a[1].size)[0]; let i = 1; while (rooms.has('PUBLIC' + i) || shut('PUBLIC' + i)) i++; room = open ? open[0] : 'PUBLIC' + i; /* always the fullest one with space */ }
      if (room === ws.room) return; if (shut(room)) return send(ws, { t: 'shut', room }); if ((rooms.get(room)?.size || 0) >= MAX) return send(ws, { t: 'full', room });
      ws.me = wears(ws, d); putIn(ws, room);
    } else if (d.t === 'gather') {          // the Be the Monster door: from a public room you go to the one where most people are playing it. A private code stays private
      if (!/^PUBLIC\d+$/.test(ws.room || '') || Date.now() - (ws.moved || 0) < 4000) return; ws.moved = Date.now(); const k = kicked.get(ws.acc.id), me = family(rooms.get(ws.room)), to = [...rooms].filter(([n, r]) => n !== ws.room && /^PUBLIC\d+$/.test(n) && r.size < MAX && !(k && k.t > Date.now() && k.room === n)).map(([n, r]) => [n, family(r)]).sort((a, b) => b[1] - a[1])[0];
      if (to && to[1] > me) putIn(ws, to[0]);
    } else if (d.t === 'profile') { ws.me = wears(ws, d); const want = cleanName(d.name), ok = bank.rename(ws.acc, want); if (ws.room) all(ws.room, { t: 'player', ...card(ws) }, ws); send(ws, { t: 'name', name: ws.acc.name, bad: !want ? 'PICK A DIFFERENT NAME' : ok ? '' : 'THAT NAME IS TAKEN' }); }
    else if (!ws.room) return;
    else if (d.t === 'hear') ws.hear = d.on === true;
    else if (d.t === 'pose') { const p = pose(d.p); if (p) { ws.p = p; arrive(ws, code(d.a, 12)); const r = rooms.get(ws.room); if (r?.size > 24 && (ws.odd = !ws.odd)) return; all(ws.room, { t: 'pose', id: ws.id, p, a: ws.place, f: Array.isArray(d.f) && d.f.length === 6 && d.f.every(v => v >= 0 && v <= 1) ? d.f : undefined }, ws); } }
    else {
      const r = rooms.get(ws.room), A = d.g === 'fight' ? r.fight : r.arena;
      if (d.t === 'gun') {          // only somebody who really has the Marshal on can shoot
        const now = Date.now(); if (d.k === 'down') { if (now - (ws.fell || 0) < 2000) return; ws.fell = now; return all(ws.room, { t: 'gun', k: 'down', by: ws.id }, ws); } if (ws.me?.hats.skin !== 'marshal' || !bank.has(ws.acc, 'marshal')) return; if (d.k === 'out') return all(ws.room, { t: 'gun', k: 'out', on: d.on ? 1 : 0, by: ws.id }, ws);
        if (d.k !== 'shot' || now - (ws.shot || 0) < 110 || !Array.isArray(d.a) || d.a.length !== 6 || !d.a.every(v => Number.isFinite(v) && Math.abs(v) < 600) || ws.p && Math.hypot(d.a[0] - ws.p[0], d.a[1] - ws.p[1], d.a[2] - ws.p[2]) > 3) return; ws.shot = now; return all(ws.room, { t: 'gun', k: 'shot', a: d.a, id: String(d.id ?? '').slice(0, 12), h: d.h ? 1 : 0, w: d.w ? 1 : 0, by: ws.id }, ws);
      }
      if (d.t === 'arena') d.on ? A.join(ws.id, d.map, d.kind, d.rule) : A.leave(ws.id);
      else if (d.t === 'grab') {                         // the monster picks somebody up, pulls parts off, throws
        if (d.do === 'cut') { A.cut(ws.id, String(d.id ?? '').slice(0, 12), d.e); return; }
        const id = String(d.id ?? '').slice(0, 12), v = [...r].find(c => c.id === id); if (d.do === 'hold' && v && (!v.p || !ws.p || Math.hypot(v.p[0] - ws.p[0], v.p[2] - ws.p[2]) > 6)) return send(ws, { t: 'grab', g: A === r.fight ? 'fight' : undefined, do: 'no', id });
        if (!A.grab(ws.id, String(d.do), id, String(d.what ?? '').slice(0, 6), Array.isArray(d.v) && (d.v.length === 6 || d.do === 'door' && d.v.length === 1 || d.do === 'hold' && d.v.length === 11) && d.v.every(q => Number.isFinite(q) && Math.abs(q) < (d.do === 'smash' ? 300 : 60)) ? d.v : null, Number(d.n) || 0) && ws.id === A.monster && ['hold', 'rip', 'throw'].includes(d.do) && A.held?.id !== id) send(ws, { t: 'grab', g: A === r.fight ? 'fight' : undefined, do: 'no', id });
      }
      else if (d.t === 'hero') { if (typeof d.do === 'string') r.hero.act(ws.id, d); }
      else if (d.t === 'team') { if (ws.place && ws.place !== 'AWAY') for (const c of r) if (c !== ws && c.place === ws.place) send(c, { t: 'team', k: code(d.k, 8), v: d.v, id: ws.id }); }
      else if (d.t === 'party' || d.t === 'do' || d.t === 'pups') {
        const P = d.g === 'dead' ? r.dead : d.g === 'thing' ? r.thing : d.g === 'sleep' ? r.sleep : d.g === 'grub' ? r.grub : d.g === 'toy' ? r.toy : d.g === 'fish' ? r.fish : d.g === 'train' ? r.train : d.g === 'ring' ? r.ring : d.g === 'bio' ? r.bio : d.g === 'hub' ? r.hub : d.g === 'npc' ? r.npc : d.g === 'hero' ? r.hero : null; if (!P) return; if (d.t === 'party') return d.on ? P.join(ws.id, d.map) : P.leave(ws.id);
        if (d.t === 'pups') { if (ws.id === P.host && Array.isArray(d.b) && d.b.length <= 200 && d.b.every(v => Number.isFinite(v) && Math.abs(v) < 500)) { if (P === r.ring) { P.bots_ = {}; for (let i = 0; i + 8 < d.b.length; i += 9) P.bots_['c' + d.b[i]] = [d.b[i + 1], d.b[i + 2], d.b[i + 3]]; } P.beat = Date.now(); all(ws.room, { t: 'pups', g: d.g, b: d.b }, ws); } return; }
        if (d.do === 'gore') { const id = String(d.id ?? '').slice(0, 12), v = d.v; if (P !== r.npc || ws.id !== P.monster || !(P.p.get(id)?.st === 'dead' || /^c\d{1,2}$/.test(id) && P.gone_.has(+id.slice(1)) || ['smash', 'pick', 'hurl'].includes(d.k)) || !['hold', 'rip', 'throw', 'drop', 'maul', 'slash', 'sock', 'knock', 'smash', 'pick', 'hurl', 'die'].includes(d.k) || v && !(Array.isArray(v) && (v.length === 6 || v.length === 11) && v.every(q => Number.isFinite(q) && Math.abs(q) < 300))) return; return all(ws.room, { t: 'pups', g: 'npc', b: { id, k: d.k, what: String(d.what ?? '').slice(0, 6), v: v || null, n: Math.max(0, Math.min(9, Number(d.n) || 0)) } }, ws); }
        if (d.do === 'out' && !(d.g === 'fish' ? ws.p?.[0] < -6.9 && ws.p[1] > .2 : d.g === 'toy' ? ws.p?.[2] > 7.8 : ws.p?.[2] < -18.5)) return; P.act(ws.id, String(d.do), String(d.id ?? '').slice(0, 12));
      } else if (d.t === 'sew') d.on ? r.sew.join(ws.id) : r.sew.leave(ws.id);
      else if (d.t === 'sewdo') {                       // the host speaks for the computer grubs, everyone else only for themselves
        const by = /^b\d+$/.test(d.as) && ws.id === r.sew.host ? d.as : ws.id, id = d.do === 'take' ? Number(d.id) : String(d.id ?? '').slice(0, 12), v = [...r].find(c => c.id === id);
        if ((d.do === 'caught' || d.do === 'tag') && v?.p && ws.p && Math.hypot(v.p[0] - ws.p[0], v.p[2] - ws.p[2]) > 3.5) return; if (d.do === 'out' && by === ws.id && !(ws.p?.[2] < -12)) return; r.sew.act(by, d.do, id);
      } else if (d.t === 'sewpos' && ws.id === r.sew.host && Array.isArray(d.b) && d.b.length <= 126 && d.b.every(v => Number.isFinite(v) && Math.abs(v) < 500)) all(ws.room, { t: 'sewpos', b: d.b }, ws);
      else if (d.t === 'bots' && ws.id === A.monster && Array.isArray(d.b) && d.b.length <= 126 && d.b.every(v => Number.isFinite(v) && Math.abs(v) < 500)) all(ws.room, { t: 'bots', g: d.g === 'fight' ? 'fight' : undefined, b: d.b }, ws);
    }
  });
});
setInterval(() => { for (const c of wss.clients) c.budget = 150; }, 1000);
setInterval(() => { for (const r of rooms.values()) { r.arena.tick(.25); r.fight.tick(.25); r.sew.tick(.25); r.dead.tick(.25); r.thing.tick(.25); r.sleep.tick(.25); r.grub.tick(.25); r.toy.tick(.25); r.fish.tick(.25); r.train.tick(.25); r.hub.tick(.25); r.npc.tick(.25); r.bio.tick(.25); } }, 250);
setInterval(() => { for (const r of [...rooms.values()]) { r.ring.tick(.05); r.hero.tick(.05); } }, 50);          // fists are quicker than everything else
/* who is walking around in the world above you */
setInterval(() => { for (const r of rooms.values()) { const h = r.hero; if (h.phase !== 'fall') continue; let R_ = h.others().map(roomOf).filter(Boolean).map(q => q[1]); if (!R_.length) R_ = [...rooms.values()].filter(q => q !== r && q.size); const G_ = R_.map(o => [...o].filter(c => c.p && c.place !== 'AWAY' && !(c.fun?.hide))), pick = []; for (let i = 0; pick.length < 8 && i < 8; i++) for (const g of G_) if (g[i] && pick.length < 8) pick.push(g[i]); const L = pick.map(c => [c.id, c.acc.name, Math.max(-80, Math.min(80, c.p[0])), Math.max(0, c.p[1]), Math.max(-80, Math.min(80, c.p[2])), Math.atan2(2 * (c.p[4] * c.p[6]), 1 - 2 * c.p[4] * c.p[4])]); if (L.length) h.tell({ t: 'hero', far_: L }); } }, 250);
setInterval(() => { for (const c of wss.clients) { if (!c.alive) { c.terminate(); continue; } c.alive = false; c.ping(); } }, 20000);
server.listen(PORT, () => console.log('Grubby VR running on port ' + PORT));
for (const s of ['SIGTERM', 'SIGINT']) process.on(s, async () => { bank.busy = false; await bank.flush(); process.exit(0); });          // a new version is starting: write everything down first
