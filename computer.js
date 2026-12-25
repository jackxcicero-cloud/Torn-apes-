/* The lobby computer: poke the keys with your fingers (or click them). */
const KEYS = ['1234567890', 'QWERTYUIOP', 'ASDFGHJKL ', 'ZXCVBNM   '], SIDE = [['DELETE', 'UP', 'DOWN', 'ENTER'], ['ROOM', 'NAME', 'COLOR', 'SETTINGS']];
class Computer {
  constructor(g, anchors, parent) {
    this.g = g; this.page = 'ROOM'; this.text = ''; this.sel = 0; this.keys = [];
    KEYS.forEach((r, y) => [...r].forEach((k, x) => { if (k !== ' ') this.keys.push({ k, x: -.93 + x * .105 + .0525, z: -(.175 - y * .115), w: .1 }); }));
    SIDE.forEach((c, i) => c.forEach((k, y) => this.keys.push({ k, x: i ? .7575 : .3725, z: -(.175 - y * .115), w: .345 })));
    this.board = new T.Group(); this.board.applyMatrix4(anchors.keys); parent.add(this.board);
    const lab = panel(1.98, .54, 2048); lab.mesh.rotation.x = -Math.PI / 2; lab.mesh.position.y = .0295; this.board.add(lab.mesh);
    lab.draw('x', (c, w, h) => { c.fillStyle = '#f4f1e6'; for (const k of this.keys) { c.font = `900 ${k.k.length > 1 ? 50 : 72}px "Courier New",monospace`; c.fillText(k.k, (k.x / 1.98 + .5) * w, (k.z / .54 + .5) * h); } });
    this.glow = new T.Mesh(new T.PlaneGeometry(1, .1), new T.MeshBasicMaterial({ color: 0x7dffb0, transparent: true, opacity: 0, depthWrite: false })); this.glow.rotation.x = -Math.PI / 2; this.glow.position.y = .031; this.board.add(this.glow);
    this.screen = panel(1.57, .81, 1024); this.screen.mesh.applyMatrix4(anchors.screen); parent.add(this.screen.mesh); this.down = new Map(); parent.updateMatrixWorld(true);
  }
  at(l) { return this.keys.find(k => Math.abs(l.x - k.x) < k.w / 2 && Math.abs(l.z - k.z) < .052); }
  touch(tips) {
    for (const { p, h } of tips) {
      const l = this.board.worldToLocal(p.clone()), over = Math.abs(l.x) < 1 && Math.abs(l.z) < .3 && l.y > -.09;
      if (over && l.y < .04) { if (!this.down.get(h)) { this.down.set(h, true); const k = this.at(l); if (k) { this.press(k); this.g.buzz(h, .5, 25); } } } else if (!over || l.y > .06) this.down.set(h, false);
    }
  }
  click(ray) { const inv = this.board.matrixWorld.clone().invert(), r = ray.clone().applyMatrix4(inv), t = (.03 - r.origin.y) / r.direction.y; if (!(t > 0 && t < 4)) return false; const k = this.at(r.at(t, V())); if (k) this.press(k); return !!k; }
  press(key) {
    const k = key.k, g = this.g, P = g.profile, S = g.settings; this.glow.position.x = key.x; this.glow.position.z = key.z; this.glow.scale.x = key.w; this.glow.material.opacity = .7; g.sound.start(); g.sound.click(wpos(this.board));
    if (SIDE[1].includes(k)) { this.page = k; this.text = k === 'NAME' ? P.name : ''; this.sel = 0; this.msg = ''; return; }
    const rows = this.page === 'COLOR' ? 3 : 5; if (k === 'UP' || k === 'DOWN') { this.sel = (this.sel + (k === 'UP' ? rows - 1 : 1)) % rows; return; }
    if (this.page === 'COLOR') { if (/^\d$/.test(k)) { P.color = P.color || [7, 4, 2]; P.color[this.sel] = +k; this.sel = (this.sel + 1) % 3; g.changed(); } else if (k === 'DELETE') { P.color = null; g.changed(); } return; }
    if (this.page === 'SETTINGS') {
      if (k === 'ENTER') { if (this.sel === 0) S.smooth = !S.smooth; if (this.sel === 3) S.stick = !S.stick; if (this.sel === 4) { const on = !g.sound.an; g.sound.mic(on).then(ok => { S.mic = ok; this.msg = on && !ok ? 'MIC WAS NOT ALLOWED' : ''; g.save(); }); } }
      else if (/^\d$/.test(k)) { if (this.sel === 1) S.turn = Math.max(1, +k); if (this.sel === 2) { S.volume = +k; g.sound.setVol(k / 9); } } g.save(); return;
    }
    if (k === 'DELETE') this.text = this.text.slice(0, -1); else if (k.length === 1) { if (this.text.length < 12) this.text += k; }
    else if (k === 'ENTER') { if (this.page === 'NAME') { if (this.text) { P.name = this.text; g.changed(); this.msg = 'SAVED'; } } else { this.msg = ''; if (!g.net.join(this.text || 'PUBLIC')) this.msg = 'NO SERVER CONNECTION'; this.text = ''; } }
  }
  tick(dt) {
    this.glow.material.opacity *= Math.exp(-7 * dt); const g = this.g, P = g.profile, S = g.settings, n = g.net, cur = Math.floor(performance.now() / 500) % 2 ? '_' : ' ', L = [];
    if (this.page === 'ROOM') { L.push(['CURRENT SERVER', '#7fb5a0'], [n.room || (n.state === 'OFFLINE' ? 'NOT CONNECTED' : n.state + '...'), n.room ? '#8dffb5' : '#ffb45c', 1], [n.room ? `PLAYERS ${n.count}/10: ` + [P.name, ...[...n.others.values()].map(o => o.name)].join(', ').slice(0, 30) : 'YOU CAN STILL PLAY ALONE', '#d8e8e0'], [''], ['CHANGE SERVER: ' + this.text + cur, '#ffffff'], ['TYPE ANY CODE AND PRESS ENTER.', '#7fb5a0'], ['FRIENDS TYPE THE SAME CODE TO JOIN YOU.', '#7fb5a0'], [this.msg || n.note || '', '#ffb45c']); }
    if (this.page === 'NAME') L.push(['YOUR NAME IS ' + P.name, '#7fb5a0'], [''], [this.text + cur, '#8dffb5', 1], [''], ['TYPE A NAME AND PRESS ENTER.', '#7fb5a0'], ['DO NOT USE YOUR REAL NAME.', '#ffb45c'], [this.msg || '', '#8dffb5']);
    if (this.page === 'COLOR') { const c = P.color || ['-', '-', '-']; L.push(['PRESS 0 TO 9 FOR EACH COLOR', '#7fb5a0'], ['']); ['RED', 'GREEN', 'BLUE'].forEach((q, i) => L.push([(this.sel === i ? '> ' : '  ') + q.padEnd(6) + c[i], ['#ff7a6a', '#7dff8c', '#7ab4ff'][i], 1])); L.push(['DELETE = NATURAL ORANGE', '#7fb5a0']); }
    if (this.page === 'SETTINGS') { [['TURNING', S.smooth ? 'SMOOTH' : 'SNAP'], ['TURN SPEED', S.turn], ['VOLUME', S.volume], ['STICK WALKING', S.stick ? 'ON' : 'OFF'], ['MICROPHONE', g.sound.an ? 'ON' : 'OFF']].forEach((r, i) => L.push([(this.sel === i ? '> ' : '  ') + r[0].padEnd(15) + r[1], this.sel === i ? '#8dffb5' : '#d8e8e0'])); L.push([''], [this.msg || (this.sel === 1 || this.sel === 2 ? 'PRESS 0 TO 9' : this.sel === 4 ? 'ONLY USED TO HEAR HOW LOUD YOU ARE' : 'PRESS ENTER TO SWITCH'), '#7fb5a0']); }
    this.screen.draw(JSON.stringify([this.page, L]), (c, w, h) => {
      c.fillStyle = '#07130f'; c.fillRect(0, 0, w, h); c.textAlign = 'left'; c.font = '700 30px "Courier New",monospace'; SIDE[1].forEach((p, i) => { c.fillStyle = p === this.page ? '#8dffb5' : '#1d3a30'; c.fillRect(28 + i * 244, 18, 232, 46); c.fillStyle = p === this.page ? '#07130f' : '#8fb8a8'; c.fillText(p, 44 + i * 244, 43); });
      let y = 104; for (const [t, col, big] of L) { c.fillStyle = col || '#fff'; c.font = `700 ${big ? 60 : 35}px "Courier New",monospace`; c.fillText(t, 36, y, w - 60); y += big ? 66 : 50; }
      if (this.page === 'COLOR' && P.color) { c.fillStyle = `rgb(${P.color.map(v => v * 28.3).join()})`; c.fillRect(w - 300, 180, 240, 200); }
      c.fillStyle = '#0003'; for (let i = 0; i < h; i += 5) c.fillRect(0, i, w, 2);
    });
  }
}
