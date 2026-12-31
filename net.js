/* Multiplayer. Works by itself when the game is opened from server.js.
   If the game is hosted somewhere else, put your server's address here, e.g. 'https://my-apes.onrender.com' */
const SERVER = '';
const kindOf = m => m instanceof YourTurnDead ? 'dead' : m instanceof Sleepover ? 'sleep' : m instanceof Grubbies ? 'grub' : m instanceof ToyFactory ? 'toy' : m instanceof FishingDock ? 'fish' : m instanceof NightTrain ? 'train' : m instanceof StitchFight ? 'ring' : m instanceof ParasiteLab ? 'bio' : m instanceof MonsterHub ? 'hub' : m instanceof NpcMode ? 'npc' : m instanceof HeroWar ? 'hero' : 'thing';
class Net {
  constructor(g) { this.g = g; this.others = new Map(); this.state = 'OFFLINE'; this.room = ''; this.sent = 0; this.find(); }
  async find() {
    const at = (SERVER || location.origin).replace(/\/$/, '');
    try { const r = await fetch(at + '/health'); if ((await r.json()).game !== 'torn-apes') throw 0; this.url = at.replace(/^http/, 'ws'); } catch (e) { this.state = 'OFFLINE'; if (!location.host.endsWith('github.io')) setTimeout(() => this.find(), 5000); return; }          // the server may still be waking up: keep trying
    this.want = 'PUBLIC'; this.open();
  }
  open() {
    this.state = 'CONNECTING'; const ws = this.ws = new WebSocket(this.url); ws.binaryType = 'arraybuffer';
    ws.onopen = () => this.say({ t: 'login', key: this.key(), pass: this.pass(), ...this.g.profile }); ws.onmessage = e => { try { if (typeof e.data !== 'string') return this.g.voice.got(e.data); this.got(JSON.parse(e.data)); } catch (x) { console.error(x); } };
    ws.onclose = () => { this.role = undefined; this.drop(); if (this.g.mode?.lost) this.g.mode.lost(); else if (this.g.mode?.heard || this.g.mode?.party && kindOf(this.g.mode) && !this.g.mode.solo) this.g.finish('LOST CONNECTION', 'TRY AGAIN'); this.state = 'RECONNECTING'; this.want = this.room || 'PUBLIC'; this.room = ''; setTimeout(() => this.open(), 4000); };
  }
  get on() { return this.ws && this.ws.readyState === 1; }
  get count() { return this.room ? this.others.size + 1 : 0; }
  say(d) { if (this.on) this.ws.send(JSON.stringify(d)); }
  /* Your account: a long random key this headset made up and keeps. The game logs in with it by itself. */
  key() { let k; try { k = localStorage.grubbyKey; } catch (e) { /* private browsing */ } if (!/^[0-9a-f]{64}$/.test(k || '')) { k = this.mine || [...crypto.getRandomValues(new Uint8Array(32))].map(b => b.toString(16).padStart(2, '0')).join(''); try { localStorage.grubbyKey = k; } catch (e) { /* only for this visit */ } } return this.mine = k; }
  /* the owner's pass: handed out by the server after the owner code was typed once, shown again at every login */
  pass(p) { try { if (p) localStorage.grubbyPass = p; else if (p === '') delete localStorage.grubbyPass; return localStorage.grubbyPass || ''; } catch (e) { return ''; } }
  account(d) {
    if (!d.guest && typeof d.pass === 'string') this.pass(d.pass); if (d.role === 'owner' && !this.hi) { this.hi = 1; setTimeout(() => this.g.say(this.g.vr ? 'YOU ARE THE OWNER. X ON YOUR LEFT HAND OPENS YOUR MENU' : 'YOU ARE THE OWNER. M OPENS YOUR MENU', 5), 1500); }
    const g = this.g, S = g.store, was = this.ban; this.role = d.role; this.guest = d.guest; this.quiet = d.quiet; this.ban = d.ban; const v = d.save, had = this.gifts; this.gifts = d.gifts || [];
    if (v && (d.linked || v.at > (S.at || 0))) { if (d.linked) for (const k of Object.keys(S)) if (/^(tvall|escaped|found|night|ch|best_.*)$/.test(k)) delete S[k]; const old = { ...S }; Object.assign(S, v.n); if (!d.linked) for (const k of ['tvall', 'escaped', 'night']) if (old[k] > (S[k] || 0)) S[k] = old[k]; g.profile.color = v.color; g.profile.hats = v.hats; }          // you played somewhere else since: bring it here
    const got = had && this.gifts.find(s => !had.includes(s)); if (got && this.role !== 'owner') { g.profile.hats.skin = got; g.say('YOU GOT A SECRET SKIN! YOU ARE WEARING IT', 6); } else if (PRIZES[g.profile.hats.skin]?.gift && !this.gifts.includes(g.profile.hats.skin)) g.profile.hats.skin = '';
    this.name(d.name); g.changed(!got); for (const s of this.gifts) if (!PRIZES[s]?.mine) g.body_(s); g.save(); if (d.ban) { this.drop(); this.room = ''; this.state = 'BANNED'; this.note = ''; if (!was) g.say('YOU ARE BANNED ' + this.until(), 6); } else if (!this.room || d.linked) { if (d.linked) { this.drop(); this.room = ''; } this.join(this.want || 'PUBLIC'); }
  }
  until() { const u = this.ban?.until; return u ? 'FOR ' + Math.max(1, Math.ceil((u - Date.now()) / 36e5)) + ' MORE HOURS' : 'FOREVER'; }
  send() { const S = this.g.store, s = { at: S.at || 0, color: this.g.profile.color, hats: this.g.profile.hats }; for (const k in S) if (/^(tvall|escaped|found|night|ch|best_.*)$/.test(k) && Number.isFinite(+S[k])) s[k] = +S[k]; this.say({ t: 'save', s }); }
  join(room) { this.want = room; if (!this.on || this.ban) return false; this.note = 'JOINING...'; this.say({ t: 'join', room, ...this.g.profile }); return true; }
  update() { this.say({ t: 'profile', ...this.g.profile }); }
  drop() { for (const id of [...this.others.keys()]) this.left(id); }
  left(id) { const o = this.others.get(id); if (o) { this.g.voice.drop(o); o.giant?.root.removeFromParent(); o.ape.root.removeFromParent(); o.tag.mesh.removeFromParent(); o.ape.mats.forEach(m => m.dispose()); o.tag.mesh.material.map.dispose(); o.badge?.mesh.material.map.dispose(); this.others.delete(id); } }
  got(d) {
    if (d.t === 'welcome') { this.drop(); this.lead = null; this.id = d.id; this.room = d.room; this.state = 'ONLINE'; this.note = ''; this.name(d.name); d.players.forEach(p => this.player(p)); this.g.voice.hear(); this.g.mode?.again?.(d.id); }
    else if (d.t === 'hero') this.g.mode?.hero?.(d); else if (d.t === 'wall') { this.wallNews = d; this.g.wall?.news(d); } else if (d.t === 'inc') { this.incNews = { ...d, end: performance.now() + d.left * 1000 }; if (this.g.wall) this.g.wall.inc = this.incNews; }
    else if (d.t === 'fun') this.g.mods.party(d); else if (d.t === 'gun') this.g.marshal?.heard(d);
    else if (d.t === 'account') this.account(d); else if (d.t === 'did' || d.t === 'list') this.g.mods.got(d); else if (d.t === 'code') this.g.computer.msg = d.text; else if (d.t === 'link') this.link = d.code; else if (d.t === 'role') { this.role = d.role; this.g.say(d.role ? 'YOU ARE A MOD NOW! PRESS X ON YOUR LEFT HAND' : 'YOU ARE NOT A MOD ANYMORE', 5); }
    else if (d.t === 'hush') { this.quiet = d.on; this.g.say(d.on ? 'A MOD MUTED YOU' : 'YOU CAN TALK AGAIN', 4); } else if (d.t === 'shut') this.note = 'YOU WERE KICKED FROM ' + d.room;
    else if (d.t === 'out') { this.drop(); this.room = ''; if (this.g.mode?.heard) this.g.finish(d.why === 'ban' ? 'YOU WERE BANNED' : 'YOU WERE KICKED', ''); if (d.why === 'ban') { this.ban = { until: d.until }; this.role = ''; this.state = 'BANNED'; this.g.say('YOU ARE BANNED ' + this.until(), 6); } else { this.note = 'YOU WERE KICKED. PICK ANOTHER SERVER'; this.g.say('YOU WERE KICKED', 5); } }
    else if (d.t === 'full') this.note = d.room + ' IS FULL'; else if (d.t === 'player') this.player(d); else if (d.t === 'left') this.left(d.id); else if (d.t === 'name') { this.name(d.name); if (d.bad) this.g.computer.msg = d.bad; } else if (d.t === 'party') { if (this.g.mode?.party && d.g === kindOf(this.g.mode)) this.g.mode.party(d); } else if (d.t === 'pups') { if (this.g.mode?.pups && d.g === kindOf(this.g.mode)) this.g.mode.pups(d.b); }
    else if (d.t === 'lead') { this.lead = d; this.g.heardLead = performance.now(); if (d.p === this.g.place_()) this.g.mode?.seats?.(d.seats); } else if (d.t === 'team') { if (d.k === 'NB') this.g.woods?.man.start(d.id); else { if (d.id === this.lead?.id) this.g.heardLead = performance.now(); this.g.mode?.team?.(d.k, d.v, d.id); } }
    else if (d.t === 'sew') this.g.mode?.sewn?.(d); else if (d.t === 'sewpos') this.g.mode?.sewpos?.(d); else if (d.t === 'arena' || d.t === 'bots' || d.t === 'grab') { if ((d.g || '') === (this.g.mode?.tag || '')) this.g.mode?.heard?.(d); }
    else if (d.t === 'pose') { const o = this.others.get(d.id); if (o) { o.to = d.p; o.f = d.f; o.area = d.a; if (!o.now) o.now = d.p.slice(); } }
  }
  name(n) { if (n && n !== this.g.profile.name) { this.g.profile.name = n; this.g.save(); } }
  player(p) {
    let o = this.others.get(p.id);
    if (!o) { o = { ape: new Ape(this.g.tpl.ape), tag: panel(.7, .16, 512) }; o.ape.friend(this.g.tpl.lite); o.ape.order(3); o.ape.root.visible = o.tag.mesh.visible = false; this.g.scene.add(o.ape.root, o.tag.mesh); this.others.set(p.id, o); }
    o.pro = p; o.name = p.name; o.role = p.role; o.quiet = p.quiet; o.hide = p.hide; roleSign(o, p); this.g.dress(o.ape, p); o.tag.draw(p.name + p.role, (c, w, h) => { c.font = '900 84px "Courier New",monospace'; c.lineWidth = 14; c.strokeStyle = '#000a'; c.strokeText(p.name, w / 2, h / 2); c.fillStyle = p.role === 'owner' ? '#ffd24a' : p.role === 'mod' ? '#8dffb5' : '#fff'; c.fillText(p.name, w / 2, h / 2); });
  }
  tick(dt) {
    const g = this.g; this.sent += dt; if (this.wait > 0 && (this.wait -= dt) <= 0) { if (this.on && this.role !== undefined && !this.ban) this.send(); }
    if (this.room && this.sent > .08) { this.sent = 0; const r = v => Math.round(v * 1000) / 1000, a = [], add = (p, q) => a.push(r(p.x), r(p.y), r(p.z), r(q.x), r(q.y), r(q.z), r(q.w)); add(g.head, g.cam.getWorldQuaternion(Q())); g.handPose.forEach(h => add(h.p, h.q)); this.say({ t: 'pose', p: g.mode?.fake?.() || a, a: g.place_(), f: g.fing?.length === 2 ? g.fing.flat().map(v => Math.round(Math.max(0, Math.min(1, v)) * 100) / 100) : undefined }); }
    for (const [id, o] of this.others) {                    // you see friends who are in the same place as you
      const him = g.mode?.monster === id && !!g.mode.brute, show = !!o.now && o.area === g.place_() && o.area !== 'AWAY' && !o.hide && (him || !g.mode?.hides?.(id)); o.ape.root.visible = show && !him; o.tag.mesh.visible = show && !him && !g.mode?.same; const big = !him && g.mode?.monster === id && !!o.now && o.area === g.place_(); if (o.giant) o.giant.root.visible = big; if (!show && !big) continue;
      if (big && !o.giant) { o.giant = new Ape(g.tpl.monster, TUNE.monsterSize); o.giant.order(3); g.glowEyes(o.giant); g.scene.add(o.giant.root); } const A = big ? o.giant : o.ape;
      const k = 1 - Math.exp(-14 * dt), P = i => { for (let j = 0; j < 3; j++) o.now[i + j] += (o.to[i + j] - o.now[i + j]) * k; const q = new T.Quaternion(...o.now.slice(i + 3, i + 7)).normalize().slerp(new T.Quaternion(...o.to.slice(i + 3, i + 7)).normalize(), k); o.now.splice(i + 3, 4, q.x, q.y, q.z, q.w); return { p: V(o.now[i], o.now[i + 1], o.now[i + 2]), q }; };
      const h = P(0), L = P(7), R = P(14); if (big || him) o.hp = [L, R]; else g.mode?.pin?.(id, h, L, R); o.p = h.p; A.stand(h.p, V(0, 0, -1).applyQuaternion(h.q), S => S === 'L' ? L : R); { const F = o.fing ||= [.1, .15, 0, .1, .15, 0]; for (let j = 0; j < 6; j++) F[j] += ((o.f?.[j] ?? F[j]) - F[j]) * k; A.curl('L', F[0], F[1], F[2]); A.curl('R', F[3], F[4], F[5]); } if (!big) g.mode?.ragged?.(id, A, h.p, dt); A.env(g.probe(h.p)); if (big) continue; if (A.b.head) A.b.head.scale.setScalar(g.mods.fun.big ? 1.9 : 1);
      o.tag.mesh.position.copy(h.p).y += .42; o.tag.mesh.lookAt(g.head);
    }
  }
}
