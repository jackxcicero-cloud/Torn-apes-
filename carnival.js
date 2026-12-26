/* Broken Carnival: win three tickets to get out. Every time you lose, the clown keeps a piece of you. */
class Clown extends Man {
  constructor(g) { super(g, g.tpl.clown, 'clown'); this.skin.map = g.clownTex.paint; this.skin.normalMap = g.clownTex.normal; this.grip = .2; for (const m of this.mats) if (m.name === 'pupil') { m.emissive.set(0xff2a08); m.emissiveIntensity = .5; } }
  outfit() { this.happy = true; }
  speak(n) { return super.speak('clown_' + n); }
}
/* A piece of the ape model cut loose: test(v) picks the corners to keep. */
function apePiece(g, name, test, centre) {
  g.cuts ||= {}; if (!g.cuts[name]) { let src; g.tpl.ape.traverse(o => { if (o.isMesh && o.material.name === 'ape') src = o; }); const G = src.geometry, P = G.attributes.position, U = G.attributes.uv, N = G.attributes.normal, I = G.index, pos = [], uv = [], nor = [], n = I ? I.count : P.count;
    for (let i = 0; i < n; i += 3) { const t = [0, 1, 2].map(k => I ? I.getX(i + k) : i + k), v = t.map(k => V().fromBufferAttribute(P, k)); if (!v.every(test)) continue; t.forEach((k, j) => { pos.push(v[j].x - centre.x, v[j].y - centre.y, v[j].z - centre.z); uv.push(U.getX(k), U.getY(k)); nor.push(N.getX(k), N.getY(k), N.getZ(k)); }); }
    const o = g.cuts[name] = new T.BufferGeometry(); o.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); o.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); o.setAttribute('normal', new T.Float32BufferAttribute(nor, 3)); }
  const m0 = g.bodies.ape.mats.find(m => m.name === 'ape'), m = m0.clone(); m.onBeforeCompile = m0.onBeforeCompile; m.side = T.DoubleSide; const o = new T.Group(); o.add(new T.Mesh(g.cuts[name], m)); return o;
}
/* the raw end of a piece that came off */
const rawEnd = (g, o, arm) => { const s = g.gore.part(arm ? 'stump' : 'meat3', null, g.probe(g.head)); if (arm) { s.position.set(-.205, .02, 0); s.rotation.y = Math.PI; g.bodies.ape.dye([...(s.isMesh ? [s] : s.children)][0].material); } else { s.position.set(-.012, 0, 0); s.scale.set(.7, 1.1, 1.1); } o.add(s); if (arm) { g.gore.string(s, V(.02, -.02, .01), 6, .6); g.gore.string(s, V(.02, .015, -.02), 4, .5); } };
const BOOTHS = [{ name: 'KNOCK EM DOWN', say: 'toss', how: 'THROW THE BALLS. KNOCK DOWN ALL 6' }, { name: 'BOP THE CLOWNS', say: 'whack', how: 'BOP 12 CLOWNS. DO NOT BOP THE GRUBS' }, { name: 'FIND THE EYE', say: 'cups', how: 'WATCH THE CUP WITH THE EYE' }];
const WALTZ = [440, 0, 523, 659, 0, 523, 415, 0, 494, 659, 0, 494, 440, 0, 523, 659, 0, 880, 831, 784, 740, 698, 0, 659], OOM = [110, 165, 165, 104, 165, 165];

class Carnival extends Thrower {
  constructor(g) { super(); this.g = g; this.toys = []; this.place = 'CARNIVAL'; }
  /* playing together: split up. Everybody's tickets count, and the gate opens for everybody. */
  seats(l) { if (this.won.some(Boolean)) this.won.forEach((w, i) => { if (w) this.g.share('WON', i); }); }
  team(k, v, id) { const n = this.g.net.others.get(id)?.name || 'A FRIEND'; if (k === 'WON' && this.won[v] === false) { if (this.now === v && this.state === 'play') return this.win(true); this.won[v] = true; this.tickets++; this.g.sound.chime(); this.g.say(`${n} WON TICKET ${this.tickets} OF 3!`, 4); this.draw(); } if (k === 'GATE' && !['flee', 'taking', 'shelf'].includes(this.state)) { this.tickets = 3; this.pay(true); } }
  at(n, x, y, z) { return V(x, z, -y).applyMatrix4(this.B[n]); }                      // a spot in a booth: right, back, up
  start() {
    const g = this.g, A = this.A = g.areas.carnival; this.root = new T.Group(); g.scene.add(this.root); this.free = []; this.B = [0, 1, 2].map(i => A.anchors['booth' + i]); g.enter('carnival', V(0, .8, 6), 0); g.sound.setHum(.5); this.t = 0; this.tickets = 0; this.lost = 0; this.won = [false, false, false]; this.state = 'intro'; this.st = 0; this.did = {}; this.beat = 0; this.note = 0; g.speed = 1.15;
    this.f = new Clown(g); g.scene.add(this.f.root); this.f.put(.5, 3.4, 0); this.f.speak('step');
    this.signs = BOOTHS.map((b, i) => { const p = panel(3.1, .62, 1024); p.mesh.applyMatrix4(A.anchors['sign' + i]); this.root.add(p.mesh); return p; }); this.exit = panel(2.9, .72, 1024); this.exit.mesh.applyMatrix4(A.anchors.exit); this.root.add(this.exit.mesh);
    this.buttons = BOOTHS.map((b, i) => { const m = new T.Mesh(new T.CylinderGeometry(.075, .085, .05, 24), new T.MeshStandardMaterial({ color: 0xd01818, roughness: .25, emissive: 0xff1010, emissiveIntensity: .5, envMap: A.probes[i + 1].t, envMapIntensity: 1.5 })), l = panel(.34, .10, 256), p = this.at(i, 1.45, -.83, .525); m.position.copy(p); l.draw('x', (c, w, h) => { c.fillStyle = '#ffe2a0'; c.fillRect(0, 0, w, h); c.fillStyle = '#7c0a0c'; c.font = '900 54px "Arial Black",sans-serif'; c.fillText('PLAY', w / 2, h / 2, w - 10); }); l.mesh.position.copy(this.at(i, 1.45, -1.075, .39)); l.mesh.quaternion.setFromRotationMatrix(this.B[i]); this.root.add(m, l.mesh); this.free.push(g.interact({ p: p.clone().add(V(0, .03, 0)), r: .10, fn: () => this.play(i) })); return m; });
    this.leaves = ['gateL', 'gateR'].map((k, i) => { const h = new T.Group(); h.applyMatrix4(A.anchors[k]); const o = this.part('gateleaf', 1); if (i) o.rotation.y = Math.PI; h.add(o); h.userData.y = h.rotation.y; this.root.add(h); return h; }); this.bar = { a: V(-1.4, 0, 7.95), b: V(1.4, 4, 8.25) }; A.boxes.push(this.bar);
    this.slot = V().setFromMatrixPosition(A.anchors.slot); this.free.push(g.interact({ p: this.slot, r: .17, fn: () => this.pay() })); this.draw();
  }
  part(n, k = 2) { const o = this.g.parts[n].clone(true); o.position.set(0, 0, 0); o.traverse(m => { if (m.isMesh) { m.material = m.material.clone(); m.material.envMap = this.A.probes[0].t; m.material.envMapIntensity = k; } }); return o; }
  draw() {
    this.signs.forEach((p, i) => p.draw([this.won[i], this.now === i].join(), (c, w, h) => { c.font = '900 118px Impact,"Arial Black",sans-serif'; c.fillStyle = this.won[i] ? '#6a6258' : '#ffd24a'; c.fillText(BOOTHS[i].name, w / 2, h * .40, w - 60); c.font = '700 46px "Courier New",monospace'; c.fillStyle = this.won[i] ? '#8dffb5' : '#fff'; c.fillText(this.won[i] ? 'YOU WON. PICK ANOTHER GAME' : this.now === i ? 'GOOD LUCK' : 'PRESS THE RED BUTTON', w / 2, h * .82, w - 60); })); this.buttons.forEach((b, i) => { b.material.emissiveIntensity = this.won[i] ? 0 : .5; b.material.color.setHex(this.won[i] ? 0x3a2420 : 0xd01818); });
    this.exit.draw(this.tickets + this.state, (c, w, h) => { c.font = '900 130px Impact,"Arial Black",sans-serif'; c.fillStyle = '#ff5a48'; c.fillText('WAY OUT', w / 2, h * .36, w - 60); c.font = '900 62px "Courier New",monospace'; c.fillStyle = '#ffe2a0'; c.fillText(this.state === 'flee' ? 'OPENING...' : `TICKETS ${this.tickets} OF 3`, w / 2, h * .80, w - 60); });
  }
  once(k, at, fn) { if (this.st >= at && !this.did[k]) { this.did[k] = true; fn(); } }
  go(s) { this.state = s; this.st = 0; this.did = {}; }
  poof(p) { this.g.burst(p.clone().setY(1.2), [0xd6303c, 0xffd24a, 0x2f7fd0, 0xfff6ec, 0x2aa06a], 90, 2.6); this.g.sound.thud(p, 4, 900, .25); this.g.sound.tone(p, 300, .5, .3, 'sine', 0, 1400); }
  stand(n) { const [x, y] = [[1.5, .1], [0, .38], [0, -.22]][n], p = this.at(n, x, y, 0), q = this.at(n, x * .3, -2, 0); this.poof(this.f.p); this.f.put(p.x, p.z, face(p, q)); this.poof(p); }
  calm() { return this.now !== undefined; }                 // playing at a booth
  soft(p) { if (this.now === undefined || p.y < .3) return false; const q = p.clone().applyMatrix4(this.B[this.now].clone().invert()); return Math.abs(q.x) < 2.2 && q.z > -.1 && q.z < 1.2; }
  play(i) {
    const g = this.g; if (this.state !== 'roam' && this.state !== 'intro') return; if (this.won[i]) return g.say('YOU ALREADY WON THIS ONE', 2); this.now = i; this.stand(i); this.f.speak(BOOTHS[i].say); g.say(BOOTHS[i].how, 4); g.sound.click(this.buttons[i].position); this.go('play'); this.draw(); this[['setToss', 'setWhack', 'setCups'][i]]();
  }
  clear() { this.toys.forEach(t => t.o.removeFromParent()); this.toys = []; (this.props || []).forEach(o => o.removeFromParent()); this.props = []; this.cupFree?.forEach(f => f()); this.cupFree = null; this.dolls = this.heads = this.cups = null; }
  click(ray) { if (this.state !== 'play') return; if (this.now === 0) super.click(ray); if (this.now === 1) { let b = null, bd = .13; for (const h of this.heads) { const d = ray.distanceToPoint(h.o.position); if (h.up > .45 && d < bd) { bd = d; b = h; } } if (b) this.bop(b); } }
  /* ---- 1: knock them down ---- */
  setToss() {
    this.clear(); const base = V().setFromMatrixPosition(this.A.anchors.dolls), q = Q().setFromRotationMatrix(this.B[0]), add = (x, y, rests) => { const o = this.part('doll'); o.position.copy(base).add(V(x, y, 0).applyQuaternion(q)); o.quaternion.copy(q); this.root.add(o); this.props.push(o); return { o, home: o.position.clone(), v: V(), w: V(), rests }; };
    this.dolls = [-.25, 0, .25].map(x => add(x, .13)); this.dolls.push(add(-.125, .42, [0, 1]), add(.125, .42, [1, 2])); this.dolls.push(add(0, .71, [3, 4]));
    this.toys = [0, 1, 2, 3, 4].map(i => { const o = this.part('ball'), home = this.at(0, -.95 + i * .2, -.83, .555); o.position.copy(home); this.root.add(o); return { o, home, v: V(), idle: true, t: 0, life: 2.6 }; });
  }
  knock(d, v) { if (d.fall) return; d.fall = true; d.v.copy(v).add(V((Math.random() - .5) * .6, .7, 0)); d.w.set(Math.random() * 9 - 4, Math.random() * 4, Math.random() * 9 - 4); this.g.sound.thud(d.o.position, 3, 1300, .07, 'bandpass'); this.g.sound.thud(d.o.position, 2, 420, .12); for (const e of this.dolls) { const s = e.home.clone().sub(d.home); if (!e.fall && Math.abs(s.y) < .1 && s.length() < .3 && Math.random() < (s.normalize().dot(v.clone().normalize()) > .3 ? .5 : .15)) this.knock(e, v.clone().multiplyScalar(.55)); } }
  fly(t) { if (!this.dolls) return; for (const d of this.dolls) if (!d.fall && t.o.position.distanceTo(d.o.position.clone().add(V(0, .02, 0))) < .155) { this.knock(d, t.v.clone().multiplyScalar(.55)); t.v.multiplyScalar(.6); this.g.buzzAll(.4, 60); } }
  spent(t) { t.used = true; t.idle = false; t.o.visible = false; t.held = 'gone'; return true; }
  toss_(dt) {
    this.things(dt); for (const d of this.dolls) { if (!d.fall) { if (d.rests?.some(i => this.dolls[i].fall && this.dolls[i].ft > .08)) this.knock(d, V(0, -.7, 0)); continue; } d.ft = (d.ft || 0) + dt; d.v.y -= 9 * dt; const p = d.o.position; p.addScaledVector(d.v, dt); const q = p.clone(); if (World.pushOut(q, .08)) { const n = q.clone().sub(p).normalize(), into = d.v.dot(n); p.copy(q); if (into < 0) { d.v.addScaledVector(n, -1.3 * into).multiplyScalar(.6); d.w.multiplyScalar(.6); if (into < -1.2) this.g.sound.thud(p, 1.2, 700, .08); } } d.o.rotation.x += d.w.x * dt; d.o.rotation.z += d.w.z * dt; }
    const up = this.dolls.filter(d => !d.fall).length, left = this.toys.filter(t => t.idle || (t.held && t.held !== 'gone')).length, air = this.toys.some(t => !t.idle && !t.held); this.g.hud(`DOLLS LEFT ${up}   BALLS ${left}`); if (!up) return this.win(); if (!left && !air) this.lose();
  }
  /* ---- 2: bop the clowns ---- */
  setWhack() { this.clear(); this.score = 0; this.clock = 30; this.next = 2.2; this.heads = Array.from({ length: 9 }, (_, i) => { const at = V().setFromMatrixPosition(this.A.anchors['hole' + i]), q = Q().setFromRotationMatrix(this.B[1]), mk = n => { const o = this.part(n); o.quaternion.copy(q); o.visible = false; this.root.add(o); this.props.push(o); return o; }, h = { at, clown: mk('bopclown'), ape: mk('bopape'), up: 0, s: 'down' }; h.o = h.clown; return h; }); }
  bop(h) { if (h.s !== 'up' || this.state !== 'play') return; const g = this.g, p = h.o.position; h.s = 'hit'; h.t = 0; g.buzzAll(.7, 70); g.sound.thud(p, 4, 500, .12); if (h.o === h.ape) { this.score = Math.max(0, this.score - 2); g.sound.tone(p, 900, 1.2, .35, 'sawtooth', 0, 380); g.say('NOT THE GRUBS!  -2', 1.2); } else { this.score++; g.sound.tone(p, 340, 1.4, .16, 'square', 0, 980); g.sound.tone(p, 980, .8, .12, 'square', .13, 300); g.burst(p, [0xffd24a, 0xd6303c, 0xffffff], 14, 1.4); if (this.score === 5) this.f.speak('ouch'); } }
  whack_(dt) {
    const g = this.g, hard = 1 - this.clock / 30; if (this.st > 2) this.clock -= dt; if ((this.next -= dt) < 0) { this.next = .72 - hard * .26; const free = this.heads.filter(h => h.s === 'down' && !(h.rest > this.st)); if (free.length) { const h = free[Math.floor(Math.random() * free.length)]; h.clown.visible = h.ape.visible = false; h.o = Math.random() < .24 ? h.ape : h.clown; h.o.visible = true; h.s = 'up'; h.t = 0; h.stay = 1.45 - hard * .5; g.sound.tone(h.at, 260, .5, .12, 'sine', 0, 620); } }
    for (const h of this.heads) { if (h.s === 'down') continue; h.t += dt; if (h.s === 'up') { h.up = Math.min(1, h.t / .13) * Math.min(1, Math.max(0, (h.stay - h.t) / .13)); if (h.t > h.stay) h.s = 'down'; } else { h.up = Math.max(0, 1 - h.t / .16); if (h.t > .16) h.s = 'down'; } if (h.s === 'down') { h.o.visible = false; h.rest = this.st + .5; } h.o.position.copy(h.at).add(V(0, -.17 + .29 * h.up, 0)); const sq = h.s === 'hit' ? .62 : 1; h.o.scale.set(1 + (1 - sq) * .5, sq, 1 + (1 - sq) * .5);
      if (h.s === 'up' && h.up > .5 && g.vr) for (const k of g.hands) if (g.pad[k.side] && k.pos.distanceTo(h.o.position) < .165 && (k.speed || 0) > .55) { this.bop(h); break; } }
    g.hud(`BOPPED ${this.score}/12   ${Math.ceil(Math.max(0, this.clock))}s`, this.clock < 8 ? '#ff5a48' : '#fff'); if (this.score >= 12) return this.win(); if (this.clock <= 0) this.lose();
  }
  /* ---- 3: find the eye ---- */
  setCups() {
    this.clear(); this.right = this.wrong = this.round = 0; const q = Q().setFromRotationMatrix(this.B[2]); this.cups = [0, 1, 2].map(i => { const o = this.part('cup'); o.quaternion.copy(q); this.root.add(o); this.props.push(o); return { o, s: i, x: 0, y: 0, lift: 0, p: V() }; }); this.eye = eyeball(); this.eye.scale.setScalar(1.25); this.root.add(this.eye); this.props.push(this.eye); this.eye.traverse(m => { if (m.isMesh) { m.material.envMap = this.A.probes[3].t; m.material.envMapIntensity = 2; } });
    this.cupFree = this.cups.map(c => this.g.interact({ p: c.p, r: .13, fn: () => this.choose(c) })); this.deal();
  }
  deal() { this.cp = 'show'; this.ct = 0; this.hid = this.cups[Math.floor(Math.random() * 3)]; this.swaps = 5 + this.round * 2; this.dur = [.62, .48, .38][this.round]; this.sw = null; this.pick = null; }
  choose(c) { if (this.cp !== 'pick') return; this.pick = c; this.cp = 'open'; this.ct = 0; this.g.sound.thud(c.p, 1, 900, .08); }
  cups_(dt) {
    const g = this.g; this.ct += dt; const X = s => (s - 1) * .42;
    if (this.cp === 'show') { const k = smooth(this.ct / .4) * (1 - smooth((this.ct - 2) / .35)); this.cups.forEach(c => { c.lift = c === this.hid ? k : 0; }); if (this.ct > 2.5) { this.cp = 'mix'; this.ct = 0; } }
    else if (this.cp === 'mix') { if (!this.sw) { const [a, b] = [...this.cups].sort(() => Math.random() - .5); this.sw = { a, b, t: 0, s: Math.random() < .5 ? 1 : -1 }; g.sound.thud(a.p, 1.6, 1500, .12, 'bandpass'); } const w = this.sw; w.t += dt / this.dur; const e = smooth(w.t); w.a.x = (X(w.b.s) - X(w.a.s)) * e; w.b.x = -w.a.x; w.a.y = Math.sin(Math.PI * e) * .15 * w.s; w.b.y = -w.a.y; if (w.t >= 1) { [w.a.s, w.b.s] = [w.b.s, w.a.s]; for (const c of [w.a, w.b]) c.x = c.y = 0; this.sw = null; if (--this.swaps <= 0) { this.cp = 'pick'; this.ct = 0; this.f.speak('pick'); g.say('WHERE IS THE EYE?', 3); } } }
    else if (this.cp === 'open') { const ok = this.pick === this.hid; this.pick.lift = smooth(this.ct / .3); if (!ok && this.ct > .7) this.hid.lift = smooth((this.ct - .7) / .3); this.onceC('r', .35, () => { if (ok) { this.right++; g.sound.chime(); } else { this.wrong++; g.sound.tone(this.pick.p, 300, 1, .6, 'sawtooth', 0, 90); } }); if (this.ct > 2) { this.cups.forEach(c => { c.lift = 0; }); this.did.r = false; if (this.right >= 2) return this.win(); if (this.wrong >= 2) return this.lose(); this.round++; this.deal(); } }
    for (const c of this.cups) { c.o.position.copy(this.at(2, X(c.s) + c.x, -.82 + c.y, .508 + c.lift * .24)); c.p.copy(c.o.position).y += .10; } const h = this.hid; this.eye.visible = h.lift > .02; this.eye.position.copy(this.at(2, X(h.s) + h.x, -.82 + h.y, .556)); this.eye.lookAt(g.head);
    g.hud(`FOUND ${this.right}/2   MISSED ${this.wrong}/2`);
  }
  onceC(k, at, fn) { if (this.ct >= at && !this.did[k]) { this.did[k] = true; fn(); } }
  /* ---- results ---- */
  win(theirs) { const g = this.g, n = this.now; if (!theirs) g.share('WON', n); this.won[n] = true; this.tickets++; g.sound.chime(); this.poof(this.at(n, 0, -.6, 1)); this.f.speak(['win', 'win2', 'win3'][this.tickets - 1]); g.say(this.tickets < 3 ? `TICKET ${this.tickets} OF 3!` : 'PUT YOUR TICKETS IN THE BOX BY THE WAY OUT', 5); this.go('after'); this.draw(); }
  lose() { this.f.speak('lose'); this.g.say('YOU LOSE', 2); this.go('lost'); }
  grab(k) {                                             // he leans over the counter: 0 ear, 1 arm, 2 head
    const g = this.g; if (this.state === 'taking') return; this.k = k; this.go('taking'); g.hud(''); g.sayT = 0; g.black(1); this.clear(); const n = this.now;
    if (n !== undefined) { const p = this.at(n, 0, -1.5, .82), c = this.at(n, 0, -.32, 0); g.spawn = { at: p, yaw: Math.atan2(p.x - c.x, p.z - c.z) }; g.place(); this.f.put(c.x, c.z, face(c, p)); } else { const c = this.f.p, d = flat(g.head).sub(c).normalize(), p = flat(g.head); g.spawn = { at: p.clone().setY(.85), yaw: Math.atan2(d.x, d.z) }; g.place(); const q = p.clone().addScaledVector(d, -1.18); this.f.put(q.x, q.z, face(q, p)); }
    g.freeze = true; this.me = g.head.clone(); this.ahead = this.f.p.clone().sub(flat(this.me)).normalize(); this.left = V().crossVectors(UP, this.ahead); this.rip = Math.max(2.1, this.f.speak(['ear', 'arm', 'head'][k]) + .5);
    this.piece = k === 0 ? apePiece(g, 'ear', v => v.x > .128 && v.y > -.09 && v.y < .13, V(.15, .02, .01)) : k === 1 ? apePiece(g, 'arm', v => v.x > .225, V(.45, -.27, .02)) : null; if (this.piece) { rawEnd(g, this.piece, k === 1); this.piece.visible = false; this.piece.traverse(m => { if (m.isMesh) { m.material.envMap = g.probe(this.me); m.material.envMapIntensity = 1.4; } }); this.root.add(this.piece); }
  }
  taking(dt) {
    const g = this.g, f = this.f, t = this.st, k = this.k, S = g.sound, me = this.me, F = this.ahead, L = this.left, rip = this.rip, low = (this.now === undefined ? -.5 : -.78) * smooth(t / .8); g.black(t < .5 ? 1 - smooth(t / .5) : 0);
    const spot = k === 1 ? me.clone().addScaledVector(L, .30).addScaledVector(F, .26).add(V(0, -.28, 0)) : me.clone().addScaledVector(L, .25).addScaledVector(F, .22).add(V(0, -.03, 0)), other = me.clone().addScaledVector(L, -.25).addScaledVector(F, .22).add(V(0, -.03, 0)), k1 = smooth((t - .5) / .9), pull = t > rip - .6 && t < rip ? Math.sin(t * 55) * .014 : 0; let right, left = null, jaw = .05 + f.mouth * .5;
    if (t < rip) { right = wpos(f.b.upperR).lerp(spot, k1).addScaledVector(F, pull); if (k === 2) left = wpos(f.b.upperL).lerp(other, k1).addScaledVector(F, pull); } else if (k < 2) { const h = smooth((t - rip) / .8); right = spot.clone().lerp(me.clone().addScaledVector(F, .62).addScaledVector(L, .20).add(V(0, .10, 0)), h); }
    this.once('tear', rip - .6, () => { for (let i = 0; i < 9; i++) S.thud(me, 2 + i * .3, 1300 + Math.random() * 1500, .07, 'bandpass', i * .06); g.buzzAll(1, 600); });
    this.once('rip', rip, () => { S.splat(me); S.crack(me); S.thud(me, 6, 1000, .3, 'bandpass'); g.burst(me.clone().addScaledVector(F, .22).addScaledVector(L, k === 2 ? 0 : .2), [0x8c1010, 0xc42020, 0x5a0606], 46, 2); this.lost = Math.max(this.lost, k + 1); if (k === 0) { this.vol0 = S.vol; S.setVol(S.vol * .5); S.tone(null, 3100, .10, 4, 'sine'); } if (k === 1) this.noArm(true); });
    if (k === 2) { if (t > rip) g.black(1); if (t > rip + .9) { this.go('shelf'); this.shelf(); } f.pose(dt, { look: me, up: low, stoop: smooth(t / .8), right, left, jaw }); return; }
    if (t > rip) g.black(t < rip + .14 ? 1 : .2 * (1 - smooth((t - rip - 1.5) / 1.4)), t < rip + .14 ? 0 : 0x6a0000); this.once('laugh', rip + .6, () => f.speak('laugh')); f.pose(dt, { up: low * (1 - .35 * smooth((t - rip) / .8)), look: t > rip + .3 && t < rip + 1.2 ? this.piece.position : me, stoop: smooth(t / .8) * (1 - .35 * smooth((t - rip) / .8)), right, jaw });
    if (t > rip && this.piece) { this.piece.visible = true; this.piece.position.copy(right).add(V(0, k ? -.10 : .05, 0)); this.piece.rotation.set(Math.sin(t * 3) * .15, Math.atan2(-F.x, -F.z) + Math.sin(t * 2) * .3, k ? -.9 + Math.sin(t * 7) * .12 : .2); }
    if (t > rip + 3.6) { g.freeze = false; g.black(0); const a = V().setFromMatrixPosition(this.A.anchors['prize' + k]); this.piece.position.copy(a).y += k ? .07 : .06; this.piece.rotation.set(k ? 0 : -.2, k ? .2 : .4, 0); this.now = undefined; f.speak(k ? 'next' : 'rule'); g.say(k ? 'HE KEPT YOUR ARM. LOSE AGAIN AND HE TAKES YOUR HEAD' : 'HE KEPT YOUR EAR. TRY AGAIN', 5); this.poof(f.p); f.put(0, 3.9, 0); this.roamTo = null; this.go('roam'); this.draw(); }
  }
  noArm(on) {
    const g = this.g; g.lostArm = on; for (const b of [g.bodies.ape, g.twins.ape]) { b.b.upperL.scale.setScalar(on ? .001 : 1); b.stump?.drop(); b.stump = null; if (on) { b.stump = g.gore.stump(b, 'upperL'); } }
  }
  shelf() {                                             // your head on the prize shelf, watching the rest of you
    const g = this.g, f = this.f, look = this.at(1, -.1, -1.9, .75), c = V().setFromMatrixPosition(this.A.anchors.prize2).add(V(0, .19, 0)); g.spawn = { at: c, yaw: Math.atan2(c.x - look.x, c.z - look.z) }; g.place(); g.me.root.visible = false; g.ghost = true; const b = this.at(1, -.35, -1.75, 0), D = this.doll = new Ape(g.tpl.ape); D.order(3); g.dress(D, { ...g.profile, hats: {} }); this.root.add(D.root); this.dw = new Walker(D, null); this.dw.put(b.x, b.z, face(b, c)); D.b.head.scale.setScalar(.001); if (this.lost > 1) D.b.upperL.scale.setScalar(.001); D.env(g.probe(b), 1.3);
    g.gore.stump(D, 'head'); if (this.lost > 1) g.gore.stump(D, 'upperL'); D.env(g.probe(b), 1.3); const p = this.at(1, .75, -1.95, 0); f.put(p.x, p.z, face(p, c)); this.last = 0;
  }
  shelved(dt) { const g = this.g, f = this.f, t = this.st; g.black(t < .8 ? 1 - smooth(t / .8) : t > 5.6 ? smooth((t - 5.6) / .6) : 0); this.once('n', 1, () => f.speak('next')); this.once('l', 3, () => f.speak('laugh')); this.dw.pose(dt, { pitch: Math.sin(t * 2) * .08 }); f.pose(dt, { look: t < 2.2 ? wpos(this.doll.b.spine) : g.head, wave: t > 1.4, jaw: .05 + f.mouth * .5 }); if ((this.last -= dt) < 0 && t < 5) { this.last = .7; g.burst(wpos(this.doll.b.spine).add(V(0, .16, 0)), [0x8c1010, 0xc42020], 12, 1.2); g.sound.thud(this.doll.root.position, 1.2, 600, .12); } if (t > 6.3) g.finish('YOU LOST YOUR HEAD', `YOU WON ${this.tickets} OF 3 TICKETS`); }
  /* ---- the way out ---- */
  pay(theirs) {
    const g = this.g; if (this.state === 'flee' || this.state === 'taking') return; if (this.tickets < 3) { g.sound.rattle(this.slot); return g.say(`YOU NEED 3 TICKETS. YOU HAVE ${this.tickets}`, 3); }
    if (!theirs) g.share('GATE', 1); this.clear(); this.now = undefined; this.go('flee'); g.sound.chime(); g.sound.setHum(1.8); this.poof(this.f.p); this.f.put(0, -4.4, 0); this.f.grip = .6; this.f.happy = false; this.f.speak('leave'); g.say('THE GATE IS SLOW. RUN!', 4); g.boost = .55; for (const m of this.A.lit) m.color.setHex(0xff8a78); g.speed = 1.3; this.draw();
  }
  flee(dt) {
    const g = this.g, f = this.f, t = this.st, C = TUNE.carnival, k = Math.min(1, t / C.gate), me = flat(g.head); this.leaves.forEach((h, i) => { h.rotation.y = h.userData.y + (i ? 1 : -1) * 1.45 * smooth(k); }); if ((this.creak = (this.creak || 0) - dt) < 0 && k < 1) { this.creak = .5; g.sound.tone(V(0, 1.5, 8), 90 + Math.random() * 60, 1.4, .4, 'sawtooth', 0, 70); }
    this.once('open', C.gate * .86, () => { this.A.boxes.splice(this.A.boxes.indexOf(this.bar), 1); g.sound.thud(V(0, 1, 8), 5, 300, .4); g.say('IT IS OPEN! GET OUT!', 3); }); if (t > 1.2) f.hunt(NAV.carnival, me, Math.min(C.top, C.chase + t * .04), dt); if (t > 4 && !f.vo?.busy && Math.random() < dt * .35) f.speak(['wait', 'laugh', 'arm'][Math.floor(Math.random() * 3)]); const d = f.p.distanceTo(me);
    f.pose(dt, { look: g.head, jaw: .10 + f.mouth * .5, up: 0, right: null }); g.flicker = T.MathUtils.clamp(1 - d / 5, 0, .8); g.hud(k < .86 ? `GATE ${Math.floor(k / .86 * 100)}%   CLOWN ${d.toFixed(0)}m` : 'GO!  GO!  GO!', k < .86 ? '#ffb04a' : '#8dffb5');
    if (g.head.z > 8.7) { const s = Math.round(this.t); g.sound.chime(); g.finish('YOU ESCAPED THE CARNIVAL', `${['IN ONE PIECE', 'MISSING AN EAR', 'MISSING AN EAR AND AN ARM'][this.lost]}   ${clock(s)}   BEST ${clock(g.best('carnival', s, true))}`); return; } if (d < .95 && t > 1.2) this.grab(2);
  }
  tick(dt) {
    const g = this.g, f = this.f; this.t += dt; this.st += dt; f.env(g.probe(f.p), 2.2); f.vo?.at(f.root.position.clone()); this.music(dt); const s = this.state;
    if (s === 'taking') return this.taking(dt); if (s === 'shelf') return this.shelved(dt); if (s === 'flee') return this.flee(dt); const me = flat(g.head), jaw = .05 + f.mouth * .5;
    if (s === 'intro') { f.pose(dt, { look: g.head, jaw, wave: this.st < 5 }); this.once('rule', f.vo.dur + .4, () => { f.speak('rule'); g.say('WIN 3 GAMES TO OPEN THE GATE', 5); this.go('roam'); }); g.hud(''); return; }
    if (s === 'roam') { if (!this.roamTo || this.st > 14) { this.roamTo = NAV.carnival.n[Math.floor(Math.random() * 8)].clone(); this.st = 0; this.did = {}; } if (this.st > 3 && f.p.distanceTo(this.roamTo) > .4) f.hunt(NAV.carnival, this.roamTo, 1.0, dt); else f.face += Math.atan2(Math.sin(face(f.p, me) - f.face), Math.cos(face(f.p, me) - f.face)) * Math.min(1, dt * 2); this.once('say', 7, () => { if (!f.vo?.busy) f.speak(Math.random() < .6 ? 'game' : 'laugh'); }); f.pose(dt, { look: g.head, jaw }); g.hud(this.tickets < 3 ? `TICKETS ${this.tickets}/3   PICK A GAME` : 'PUT THE TICKETS IN THE BOX AT THE GATE', '#ffe2a0'); return; }
    if (s === 'after') { f.pose(dt, { look: g.head, jaw, wave: true }); if (this.dolls) this.things(dt); if (this.st > 3.2) { this.clear(); this.now = undefined; this.poof(f.p); f.put(0, this.tickets < 3 ? 3.9 : -4.2, 0); this.roamTo = null; this.go('roam'); this.draw(); } return; }
    if (s === 'lost') { f.pose(dt, { look: g.head, jaw, stoop: smooth(this.st / 1.5) * .3 }); if (this.st > 1.7) this.grab(this.lost); return; }
    const n = this.now, o = { look: n === 2 && this.cp === 'mix' ? this.at(2, 0, -.8, .5) : g.head, jaw }; if (n === 2 && this.cups) { o.stoop = .35; const by = i => this.cups.find(c => c.s === i), w = this.sw, top = c => c.o.position.clone().add(V(0, .24, 0)); if (this.cp === 'mix' && w) { const [l, r] = [w.a, w.b].sort((a, b) => (b.s + b.x / .42) - (a.s + a.x / .42)); o.left = top(l); o.right = top(r); } else if (this.cp === 'show') o.right = top(this.hid); }
    f.pose(dt, o); if (me.distanceTo(flat(this.at(n, 0, -1.5, 0))) > 4.5) { g.say('COME BACK AND FINISH THE GAME', 2); this.f.speak('lose'); this.go('lost'); return; } this[['toss_', 'whack_', 'cups_'][n]](dt);
  }
  music(dt) { if ((this.beat -= dt) > 0) return; const flee = this.state === 'flee', S = this.g.sound, p = V(0, 2.2, 0), i = this.note++, w = Math.sin(this.t * .7) * .02 + 1; this.beat = flee ? .17 : .31 + Math.sin(this.t * .4) * .03; if (this.state === 'taking' || this.state === 'shelf') return; const a = WALTZ[i % 24], b = OOM[i % 6] * (Math.floor(i / 12) % 2 ? .943 : 1); if (a) { S.tone(p, a * w, .55, .30, 'square'); S.tone(p, a * w * 1.007, .5, .34, 'triangle'); } S.tone(p, b * w * (i % 3 ? 2 : 1), i % 3 ? .35 : .9, .16, 'triangle'); }
  stop() {
    const g = this.g; this.clear(); this.free.forEach(q => q()); this.root.removeFromParent(); this.f.drop(); const i = this.A.boxes.indexOf(this.bar); if (i >= 0) this.A.boxes.splice(i, 1); if (this.vol0 !== undefined) g.sound.setVol(this.vol0); this.noArm(false); g.ghost = false; g.boost = 1; for (const m of this.A.lit) m.color.setHex(0xffffff);
  }
}
