/* Multiplayer. Works by itself when the game is opened from server.js.
   If the game is hosted somewhere else, put your server's address here, e.g. 'https://my-apes.onrender.com' */
const SERVER = '';
class Net {
  constructor(g) { this.g = g; this.others = new Map(); this.state = 'OFFLINE'; this.room = ''; this.sent = 0; this.find(); }
  async find() {
    const at = (SERVER || location.origin).replace(/\/$/, '');
    try { const r = await fetch(at + '/health'); if ((await r.json()).game !== 'torn-apes') throw 0; this.url = at.replace(/^http/, 'ws'); } catch (e) { this.state = 'OFFLINE'; return; }
    this.want = 'PUBLIC'; this.open();
  }
  open() {
    this.state = 'CONNECTING'; const ws = this.ws = new WebSocket(this.url); ws.binaryType = 'arraybuffer';
    ws.onopen = () => this.join(this.want); ws.onmessage = e => { try { if (typeof e.data !== 'string') return this.g.voice.got(e.data); this.got(JSON.parse(e.data)); } catch (x) { console.error(x); } };
    ws.onclose = () => { this.drop(); if (this.g.mode?.heard) this.g.finish('LOST CONNECTION', 'TRY AGAIN'); this.state = 'RECONNECTING'; this.want = this.room || 'PUBLIC'; this.room = ''; setTimeout(() => this.open(), 4000); };
  }
  get on() { return this.ws && this.ws.readyState === 1; }
  get count() { return this.room ? this.others.size + 1 : 0; }
  say(d) { if (this.on) this.ws.send(JSON.stringify(d)); }
  join(room) { this.want = room; if (!this.on) return false; this.note = 'JOINING...'; this.say({ t: 'join', room, ...this.g.profile }); return true; }
  update() { this.say({ t: 'profile', ...this.g.profile }); }
  drop() { for (const id of [...this.others.keys()]) this.left(id); }
  left(id) { const o = this.others.get(id); if (o) { this.g.voice.drop(o); o.giant?.root.removeFromParent(); o.ape.root.removeFromParent(); o.tag.mesh.removeFromParent(); o.ape.mats.forEach(m => m.dispose()); o.tag.mesh.material.map.dispose(); this.others.delete(id); } }
  got(d) {
    if (d.t === 'welcome') { this.drop(); this.id = d.id; this.room = d.room; this.state = 'ONLINE'; this.note = ''; this.name(d.name); d.players.forEach(p => this.player(p)); this.g.voice.hear(); }
    else if (d.t === 'full') this.note = d.room + ' IS FULL'; else if (d.t === 'player') this.player(d); else if (d.t === 'left') this.left(d.id); else if (d.t === 'name') this.name(d.name); else if (d.t === 'arena' || d.t === 'bots') this.g.mode?.heard?.(d);
    else if (d.t === 'pose') { const o = this.others.get(d.id); if (o) { o.to = d.p; o.area = d.a; if (!o.now) o.now = d.p.slice(); } }
  }
  name(n) { if (n && n !== this.g.profile.name) { this.g.profile.name = n; this.g.save(); } }
  player(p) {
    let o = this.others.get(p.id);
    if (!o) { o = { ape: new Ape(this.g.tpl.ape), tag: panel(.7, .16, 512) }; o.ape.order(3); o.ape.root.visible = o.tag.mesh.visible = false; this.g.scene.add(o.ape.root, o.tag.mesh); this.others.set(p.id, o); }
    o.name = p.name; this.g.dress(o.ape, p); o.tag.draw(p.name, (c, w, h) => { c.font = '900 84px "Courier New",monospace'; c.lineWidth = 14; c.strokeStyle = '#000a'; c.strokeText(p.name, w / 2, h / 2); c.fillStyle = '#fff'; c.fillText(p.name, w / 2, h / 2); });
  }
  tick(dt) {
    const g = this.g; this.sent += dt;
    if (this.room && this.sent > .08) { this.sent = 0; const r = v => Math.round(v * 1000) / 1000, a = [], add = (p, q) => a.push(r(p.x), r(p.y), r(p.z), r(q.x), r(q.y), r(q.z), r(q.w)); add(g.head, g.cam.getWorldQuaternion(Q())); g.handPose.forEach(h => add(h.p, h.q)); this.say({ t: 'pose', p: a, a: g.place_() }); }
    for (const [id, o] of this.others) {                    // you see friends who are in the same place as you
      const show = o.ape.root.visible = o.tag.mesh.visible = !!o.now && o.area === g.place_() && o.area !== 'AWAY' && !g.mode?.hides?.(id); const big = g.mode?.monster === id && !!o.now && o.area === g.place_(); if (o.giant) o.giant.root.visible = big; if (!show && !big) continue;
      if (big && !o.giant) { o.giant = new Ape(g.tpl.monster, TUNE.monsterSize); o.giant.order(3); g.glowEyes(o.giant); g.scene.add(o.giant.root); } const A = big ? o.giant : o.ape;
      const k = 1 - Math.exp(-14 * dt), P = i => { for (let j = 0; j < 3; j++) o.now[i + j] += (o.to[i + j] - o.now[i + j]) * k; const q = new T.Quaternion(...o.now.slice(i + 3, i + 7)).normalize().slerp(new T.Quaternion(...o.to.slice(i + 3, i + 7)).normalize(), k); o.now.splice(i + 3, 4, q.x, q.y, q.z, q.w); return { p: V(o.now[i], o.now[i + 1], o.now[i + 2]), q }; };
      const h = P(0), L = P(7), R = P(14); o.p = h.p; A.stand(h.p, V(0, 0, -1).applyQuaternion(h.q), S => S === 'L' ? L : R); A.curl('L', .1, .15, 0); A.curl('R', .1, .15, 0); A.env(g.probe(h.p)); if (big) continue;
      o.tag.mesh.position.copy(h.p).y += .42; o.tag.mesh.lookAt(g.head);
    }
  }
}
