/* Serves the game files and the multiplayer rooms from one address. Run: npm install && npm start */
const http = require('http'), fs = require('fs'), path = require('path'), crypto = require('crypto'), { WebSocketServer } = require('ws'), Arena = require('./arena.js');
const PORT = Number(process.env.PORT || 2567), MAX = 21, ROOT = __dirname, rooms = new Map();
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.jpg': 'image/jpeg', '.glb': 'model/gltf-binary', '.mp3': 'audio/mpeg' };
const PUBLIC = /^\/(index\.html|(engine|arena|net|voice|computer|modes|story|school|carnival|sim|channels|game)\.js|assets\/((tex|voice)\/)?[a-z0-9_]+\.(jpg|glb|json|mp3))$/;
const BAD = /FUCK|SHIT|NIGG|FAGG|CUNT|BITCH|RAPE|NAZI|HITLER|PORN|PENIS|DICK|SLUT|WHORE/;
const code = (v, n) => String(v ?? '').toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, n);
const profile = d => { let name = code(d.name, 12); const plain = name.replace(/1/g, 'I').replace(/0/g, 'O').replace(/3/g, 'E').replace(/4/g, 'A').replace(/5/g, 'S'); if (!name || BAD.test(name) || BAD.test(plain)) name = 'GRUB';
  return { name, color: Array.isArray(d.color) && d.color.length === 3 ? d.color.map(v => Math.max(0, Math.min(9, Math.round(Number(v) || 0)))) : null, hats: Object.fromEntries(['body', 'hat', 'face', 'neck'].map(k => [k, typeof d.hats?.[k] === 'string' ? d.hats[k].replace(/[^a-z]/g, '').slice(0, 12) : ''])) }; };
const pose = p => Array.isArray(p) && p.length === 21 && p.every(v => Number.isFinite(v) && Math.abs(v) < 500) ? p : null;

const server = http.createServer((req, res) => {
  const url = decodeURI(new URL(req.url, 'http://x').pathname.replace(/%(?![0-9a-f]{2})/gi, ''));
  if (url === '/health') { res.writeHead(200, { 'content-type': 'application/json', 'access-control-allow-origin': '*' }); return res.end(JSON.stringify({ game: 'torn-apes', players: [...rooms.values()].reduce((n, r) => n + r.size, 0) })); }
  const file = url === '/' ? '/index.html' : url; if (!PUBLIC.test(file)) { res.writeHead(404); return res.end('Not found'); }
  const f = fs.createReadStream(path.join(ROOT, file)); f.on('error', () => { res.writeHead(404); res.end('Not found'); });
  f.on('open', () => { res.writeHead(200, { 'content-type': TYPES[path.extname(file)], 'cache-control': file.startsWith('/assets') ? 'public, max-age=3600' : 'no-cache' }); f.pipe(res); });
});
const wss = new WebSocketServer({ server, maxPayload: 4096 });
const send = (ws, d) => ws.readyState === 1 && ws.send(JSON.stringify(d)), all = (r, d, not) => { for (const c of rooms.get(r) || []) if (c !== not) send(c, d); };
function leave(ws) { const r = rooms.get(ws.room); if (r) { r.delete(ws); r.arena.leave(ws.id); all(ws.room, { t: 'left', id: ws.id }); if (!r.size) rooms.delete(ws.room); } ws.room = null; }
/* Voice: passed straight on, never kept. Only to people in the same room and place, and only between players who both have voices switched on for that room. */
function talk(ws, raw) { if (!ws.room || !ws.hear || !ws.place || ws.place === 'AWAY' || raw.length < 1 || raw.length > 1000) return; const m = Buffer.concat([Buffer.from(ws.id), raw]); for (const c of rooms.get(ws.room) || []) if (c !== ws && c.hear && c.place === ws.place && c.readyState === 1 && c.bufferedAmount < 64000) c.send(m); }
wss.on('connection', ws => {
  ws.id = crypto.randomUUID().slice(0, 8); ws.alive = true; ws.budget = 60; ws.hear = false; ws.on('pong', () => { ws.alive = true; }); ws.on('error', () => {}); ws.on('close', () => leave(ws));
  ws.on('message', (raw, bin) => {
    if (--ws.budget < 0) return; if (bin) return talk(ws, raw); let d; try { d = JSON.parse(raw); } catch { return; } if (!d || typeof d !== 'object') return;
    if (d.t === 'join') {
      let room = code(d.room, 12); if (!room || room === 'PUBLIC') { let i = 1; while ((rooms.get('PUBLIC' + i)?.size || 0) >= MAX) i++; room = 'PUBLIC' + i; }
      if (room === ws.room) return; if ((rooms.get(room)?.size || 0) >= MAX) return send(ws, { t: 'full', room });
      leave(ws); ws.hear = false; ws.place = ''; ws.me = profile(d); if (!rooms.has(room)) { const r = new Set(); r.arena = new Arena(m => all(room, m)); rooms.set(room, r); }
      send(ws, { t: 'welcome', id: ws.id, room, name: ws.me.name, players: [...rooms.get(room)].map(c => ({ id: c.id, ...c.me })) }); rooms.get(room).add(ws); ws.room = room; all(room, { t: 'player', id: ws.id, ...ws.me }, ws);
    } else if (!ws.room) return;
    else if (d.t === 'profile') { ws.me = profile(d); all(ws.room, { t: 'player', id: ws.id, ...ws.me }, ws); send(ws, { t: 'name', name: ws.me.name }); }
    else if (d.t === 'hear') ws.hear = d.on === true;
    else if (d.t === 'pose') { const p = pose(d.p); if (p) { ws.p = p; ws.place = code(d.a, 12); all(ws.room, { t: 'pose', id: ws.id, p, a: ws.place }, ws); } }
    else {
      const r = rooms.get(ws.room), A = r.arena;
      if (d.t === 'arena') d.on ? A.join(ws.id) : A.leave(ws.id);
      else if (d.t === 'tag' && typeof d.id === 'string') { const v = [...r].find(c => c.id === d.id); if (v && (!v.p || !ws.p || Math.hypot(v.p[0] - ws.p[0], v.p[2] - ws.p[2]) > 3.5)) return; A.tag(ws.id, d.id.slice(0, 12)); }
      else if (d.t === 'bots' && ws.id === A.monster && Array.isArray(d.b) && d.b.length <= 100 && d.b.every(v => Number.isFinite(v) && Math.abs(v) < 500)) all(ws.room, { t: 'bots', b: d.b }, ws);
    }
  });
});
setInterval(() => { for (const c of wss.clients) c.budget = 60; }, 1000);
setInterval(() => { for (const r of rooms.values()) r.arena.tick(.25); }, 250);
setInterval(() => { for (const c of wss.clients) { if (!c.alive) { c.terminate(); continue; } c.alive = false; c.ping(); } }, 20000);
server.listen(PORT, () => console.log('Grubby VR running on port ' + PORT));
