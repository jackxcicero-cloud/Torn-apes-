/* The mod menu: a tablet in your left hand. X on the left controller opens it (M on a computer). It only opens for mods and the owner,
   and it only asks: the server decides, so opening it some other way does nothing. */
class ModMenu {
  constructor(g) {
    this.g = g; this.p = panel(.44, .36, 1100); this.root = new T.Group(); this.root.add(this.p.mesh); const back = new T.Mesh(new T.BoxGeometry(.47, .39, .014), new T.MeshStandardMaterial({ color: 0x3a2a4a, roughness: .5, envMap: g.areas.lobby.probes[0].t, envMapIntensity: .8 })); back.position.z = -.009; this.root.add(back); for (const m of [back, this.p.mesh]) m.renderOrder = 4; this.root.visible = false; g.scene.add(this.root); this.items = []; this.page = 'people'; this.top = 0;
    addEventListener('keydown', e => { if (e.code === 'KeyM' && !e.repeat) this.flip(); });
  }
  get role() { return this.g.net.role || ''; }
  flip() { if (!this.role) return; this.open = !this.open; this.page = 'people'; this.top = 0; this.text = ''; this.sure = null; this.g.sound.click(this.g.head); }
  go(page) { this.page = page; this.top = 0; this.sure = null; this.text = ''; if (['bans', 'mods', 'log'].includes(page)) { this.rows = null; this.g.net.say({ t: 'mod', do: 'list', what: page }); } }
  ask(d, label) { if (label && this.sure !== label) { this.sure = label; return; } this.sure = null; this.text = '...'; this.g.net.say({ t: 'mod', ...d }); if (d.do === 'kick' || d.do === 'ban' || d.do === 'forever') this.page = 'people'; if (d.acc) this.g.net.say({ t: 'mod', do: 'list', what: this.page }); }
  got(d) { if (d.t === 'did') this.text = d.text; else if (d.what === this.page) this.rows = d.rows; }
  build() {
    const I = this.items = [], own = this.role === 'owner', W = 1100, add = (x, y, w, h, t, col, fn, o) => I.push({ x, y, w, h, t, col, fn, ...o }), head = t => add(30, 20, W - 160, 80, t, null, null, { big: 1 }); add(W - 110, 20, 80, 80, 'X', '#8a2a2a', () => { this.open = false; });
    const list = (rows, row) => { const n = 6, max = Math.max(0, rows.length - n); this.top = Math.min(this.top, max); rows.slice(this.top, this.top + n).forEach((r, i) => row(r, 210 + i * 88)); if (this.top > 0) add(W - 110, 210, 80, 200, '▲', '#4a3a66', () => { this.top = Math.max(0, this.top - n); }); if (this.top < max) add(W - 110, 440, 80, 200, '▼', '#4a3a66', () => { this.top = Math.min(max, this.top + n); }); if (!rows.length) add(30, 300, W - 60, 80, 'NOBODY HERE', null, null); };
    if (this.page === 'person') {
      const o = this.g.net.others.get(this.who); if (!o) { this.page = 'people'; this.text = 'THEY LEFT'; return this.build(); } head(o.name); add(30, 110, 700, 70, o.role === 'owner' ? 'THE OWNER' : o.role === 'mod' ? 'A MOD' : 'PLAYER', null, null, { left: 1 }); const no = o.role === 'owner' || (o.role && !own), B = (x, y, t, col, d, sure) => add(x, y, 505, 120, this.sure === t ? 'SURE?' : t, this.sure === t ? '#e0a020' : col, () => this.ask({ id: this.who, ...d }, sure && t));
      if (no) add(30, 330, W - 60, 90, 'YOU CANNOT DO ANYTHING TO THEM', null, null); else { B(30, 210, o.quiet ? 'UNMUTE' : 'MUTE', '#3a5a8a', { do: 'mute' }); B(565, 210, 'KICK', '#8a5a20', { do: 'kick' }); B(30, 350, 'BAN FOR A DAY', '#8a2a2a', { do: 'ban' }, true); if (own) { B(565, 350, 'BAN FOREVER', '#5a0f0f', { do: 'forever' }, true); B(30, 490, o.role === 'mod' ? 'REMOVE MOD' : 'MAKE MOD', '#2f7a45', { do: o.role === 'mod' ? 'unmod' : 'mod' }, true); } } add(30, 760, 300, 90, '< BACK', '#4a3a66', () => this.go('people'));
    } else {
      head(this.page === 'people' ? (own ? 'OWNER MENU' : 'MOD MENU') : { bans: 'BANNED PLAYERS', mods: 'YOUR MODS', log: 'WHO DID WHAT' }[this.page]); if (own) [['people', 'PLAYERS'], ['bans', 'BANS'], ['mods', 'MODS'], ['log', 'LOG']].forEach(([k, t], i) => add(30 + i * 262, 112, 250, 80, t, this.page === k ? '#7a5ab0' : '#3a2f52', () => this.go(k)));
      if (this.page === 'people') list([...this.g.net.others], ([id, o], y) => add(30, y, 940, 78, `${o.name}${o.role ? '  (' + o.role.toUpperCase() + ')' : ''}${o.quiet ? '  MUTED' : ''}`, '#2a2438', () => { this.who = id; this.go('person'); }, { left: 1 }));
      else if (!this.rows) add(30, 300, W - 60, 80, 'LOADING...', null, null); else list(this.rows, (r, y) => { if (this.page === 'log') { const m = Math.floor(r.ago / 6e4); return add(30, y, 940, 78, `${m < 60 ? m + 'M' : m < 1440 ? Math.floor(m / 60) + 'H' : Math.floor(m / 1440) + 'D'} AGO  ${r.name}`, '#2a2438', null, { left: 1 }); } add(30, y, 640, 78, `${r.name}  ${this.page === 'bans' ? r.info : ''}`, '#2a2438', null, { left: 1 }); const k = r.acc; add(690, y, 280, 78, this.sure === k ? 'SURE?' : this.page === 'bans' ? 'UNBAN' : 'REMOVE', this.sure === k ? '#e0a020' : '#2f7a45', () => this.ask({ do: this.page === 'bans' ? 'unban' : 'unmod', acc: r.acc }, k)); });
    }
    add(350, 765, 720, 80, this.text || '', null, null, { note: 1 });
  }
  draw() { this.build(); this.p.draw(JSON.stringify(this.items), (c, w, h) => { c.fillStyle = '#140f1e'; c.fillRect(0, 0, w, h); for (const i of this.items) { if (i.col) { c.fillStyle = i.col; c.beginPath(); c.roundRect(i.x, i.y, i.w, i.h, 14); c.fill(); } c.fillStyle = i.note ? '#ffd27a' : '#fff'; c.font = `900 ${i.big ? 62 : 42}px "Courier New",monospace`; const l = i.left || i.big; c.textAlign = l ? 'left' : 'center'; c.fillText(i.t, l ? i.x + 20 : i.x + i.w / 2, i.y + i.h / 2 + 3, i.w - 36); } }); }
  hit(l) { const x = (l.x / .44 + .5) * 1100, y = (.5 - l.y / .36) * 900; return this.items.find(i => i.fn && x > i.x && x < i.x + i.w && y > i.y && y < i.y + i.h); }
  press(l) { const i = this.hit(l); if (!i) return false; this.g.sound.click(this.root.position); i.fn(); this.draw(); return true; }
  click(ray) { if (!this.open) return false; const q = new T.Raycaster(ray.origin, ray.direction).intersectObject(this.p.mesh)[0]; if (!q) return false; this.press(this.p.mesh.worldToLocal(q.point.clone())); return true; }
  touch(tips) { if (!this.open) return; const t = tips.find(t => t.h.side === 'right'); if (!t) return; const l = this.root.worldToLocal(t.p.clone()), on = Math.abs(l.x) < .23 && Math.abs(l.y) < .19; if (on && l.z < .012 && l.z > -.07) { if (!this.down) { this.down = true; if (this.press(l)) this.g.buzz(t.h, .6, 30); } } else if (!on || l.z > .03) this.down = false; }
  tick() {
    const g = this.g, x = !!g.raw?.left?.buttons[4]?.pressed; if (x && !this.was) this.flip(); this.was = x; if (!this.role || !g.net.room) this.open = false; this.root.visible = !!this.open; if (!this.open) return; this.draw(); const h = g.head;
    if (g.vr && g.pad.left) this.root.position.copy(g.hands[0].pos).add(V(0, .25, 0)); else { const f = g.ahead_(); this.root.position.copy(h).addScaledVector(f, .46); } this.root.lookAt(h); this.root.updateMatrixWorld(true);
  }
}
