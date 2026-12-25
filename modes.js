/* The game modes behind the three portals. Each has start(), tick(dt) and stop(). */
const flat = p => V(p.x, 0, p.z), clock = s => Math.floor(Math.max(0, s) / 60) + ':' + String(Math.floor(Math.max(0, s) % 60)).padStart(2, '0');
const JAWX = V(1, 0, 0);

/* A monster that roams, spots you and chases. Used by Survive. */
class Hunter {
  constructor(g, area, cfg) { this.g = g; this.nav = NAV[area]; this.cfg = cfg; this.w = new Walker(new Ape(g.tpl.monster, TUNE.monsterSize), g.sound); this.w.ape.order(3); g.glowEyes(this.w.ape); g.scene.add(this.w.ape.root); this.state = 'roam'; this.voice = 3; this.lost = 0; }
  sees(max) { const w = this.w, me = this.g.head, d = w.p.distanceTo(flat(me)), to = flat(me).sub(w.p).normalize(); return d < max && World.clear(w.p, flat(me), 0, Math.max(.4, me.y)) && (w.f.dot(to) > -.1 || d < 2.5); }
  grumble(dt) { if ((this.voice -= dt) < 0) { this.voice = 3 + Math.random() * 5; this.g.sound.growl(this.w.p, this.state === 'chase' ? 3 : 1.4, 1.2, this.state === 'chase' ? 60 : 44); } }
  hunt(dt) {                                            // returns true when it reaches you
    const w = this.w, me = this.g.head, c = this.cfg;
    if (this.sees(c.sees)) { if (this.state !== 'chase') { this.state = 'chase'; this.g.sound.growl(w.p, 4, 1.6, 62); } this.lost = 0; } else if (this.state === 'chase' && (this.lost += dt) > 6) { this.state = 'roam'; this.goal = null; }
    if (this.state === 'chase') w.travel(this.nav, flat(me), c.chase, dt);
    else { if (!this.goal || w.travel(this.nav, this.goal, c.roam, dt)) this.goal = this.nav.n[Math.floor(Math.random() * this.nav.n.length)]; }
    return w.p.distanceTo(flat(me)) < .95 && World.clear(w.p, flat(me), 0, Math.max(.4, me.y));
  }
  stop() { this.w.ape.root.removeFromParent(); this.w.ape.mats.forEach(m => m.dispose()); }
}

class Survive {
  constructor(g) { this.g = g; }
  start() { const g = this.g; g.enter('warehouse', V(-1.5, .8, 1.5), 0); this.t = 0; this.h = new Hunter(g, 'warehouse', TUNE.survive); this.h.w.put(10.9, 1, 0); g.say('HIDE. IT WAKES UP SOON.', 5); }
  tick(dt) {
    const g = this.g, h = this.h, awake = this.t > TUNE.survive.wakes, was = awake; this.t += dt;
    if (this.dead) { this.dead -= dt; h.w.yaw = Math.atan2(g.head.x - h.w.p.x, g.head.z - h.w.p.z); h.w.pose(dt, { look: g.head, jaw: .4 + Math.sin(this.t * 30) * .25, reachFor: g.head.clone().add(V(0, -.1, 0)) }); g.black(T.MathUtils.clamp((.7 - this.dead) * 2, 0, 1)); if (this.dead <= 0) { const s = Math.round(this.t - TUNE.survive.wakes), b = g.best('survive', s); g.finish('CAUGHT', `YOU LASTED ${s}s   BEST ${b}s`); } return; }
    if (!was && this.t > TUNE.survive.wakes) { g.sound.growl(h.w.p, 3, 2.2, 40); g.say("IT'S AWAKE. RUN.", 3); }
    if (awake) { h.grumble(dt); if (h.hunt(dt)) { this.dead = 1.6; g.freeze = true; g.sound.growl(g.head, 5, 1.5, 85); g.buzzAll(1, 600); } }
    const d = h.w.p.distanceTo(flat(g.head)); h.w.pose(dt, { look: g.head, asleep: !awake, jaw: h.state === 'chase' ? .25 + Math.sin(this.t * 9) * .1 : .06 }); h.w.ape.env(g.probe(h.w.p), .9);
    g.flicker = h.state === 'chase' ? T.MathUtils.clamp(1 - d / 8, 0, 1) : 0;
  }
  stop() { this.h.stop(); }
}

class BeMonster {
  constructor(g) { this.g = g; }
  start() {
    const g = this.g, c = TUNE.beMonster, nav = NAV.warehouse; g.enter('warehouse', V(0, 1.4, 4.6), 0, true); this.t = c.seconds; this.apes = []; this.bits = []; const spots = [2, 3, 5, 6, 9, 10, 4, 7].sort(() => Math.random() - .5);
    for (let i = 0; i < c.apes; i++) { const a = new Ape(g.tpl.ape); a.order(3); a.color([[9, 2, 2], [2, 5, 9], [3, 8, 3], [9, 8, 2], [7, 3, 9], [9, 5, 8]][i % 6]); const hats = Object.keys(g.hats).filter(h => g.slot(h) === 'hat'); a.wear('hat', g.hats[hats[(i * 2 + Math.floor(Math.random() * 2)) % hats.length]]); g.scene.add(a.root); const w = new Walker(a, g.sound), n = nav.n[spots[i % spots.length]]; w.put(n.x, n.z, Math.random() * 6); this.apes.push({ w, at: spots[i % spots.length], rest: Math.random() * 2, panic: 0 }); }
    g.say('YOU ARE THE MONSTER. GRAB THEM ALL.', 4); g.sound.growl(g.head, 2, 1.6, 44);
  }
  tick(dt) {
    const g = this.g, c = TUNE.beMonster, nav = NAV.warehouse; if (this.end) { if ((this.end -= dt) < 0) return g.finish(...this.result); } else this.t -= dt;
    const left = this.apes.filter(a => !a.gone);
    for (const a of left) {
      const w = a.w, d = w.p.distanceTo(flat(g.head)), scared = d < 6.5 && World.clear(w.p, flat(g.head), 0, .7); if (scared) { if (a.panic <= 0) g.sound.tone(w.p, 700 + Math.random() * 300, .5, .25, 'triangle', 0, 1300); a.panic = 2.2; } a.panic -= dt; const run = a.panic > 0;
      if (a.to === undefined && (run || (a.rest -= dt) < 0)) {   // pick the next doorway: away from you when scared
        const opts = nav.next(a.at), score = n => { const p = nav.n[n], away = p.distanceTo(flat(g.head)), dir = p.clone().sub(w.p).normalize().dot(flat(g.head).sub(w.p).normalize()); return away - dir * 6 + nav.next(n).length * .5 + (n === a.prev ? -1 : 0) + Math.random(); };
        a.to = run ? opts.sort((m, n) => score(n) - score(m))[0] : opts[Math.floor(Math.random() * opts.length)]; a.rest = 1 + Math.random() * 3;
      }
      if (a.to !== undefined) { const n = nav.n[a.to]; a.stuck = (a.stuck || 0) + dt; if (w.go(n, run ? c.apeSpeed : 1.1, dt) < .5 || a.stuck > 7) { a.prev = a.at; a.at = a.to; a.to = undefined; a.stuck = 0; } else if (scared && d < 3 && a.to !== a.at && n.clone().sub(w.p).normalize().dot(flat(g.head).sub(w.p).normalize()) > .5) { const o = a.to; a.to = a.at; a.at = o; a.stuck = 0; } }
      w.pose(dt, { look: run && Math.sin(performance.now() / 300) > .3 ? g.head : null, jaw: run ? .35 : 0 }); w.ape.env(g.probe(w.p));
      const chest = w.ape.root.position.clone().add(V(0, -.25, 0)), grab = g.handPose.some(h => h.p.distanceTo(chest) < c.reach) || (!g.vr && d < 1.35);
      if (grab && !this.end) { a.gone = true; w.ape.root.removeFromParent(); g.burst(chest, [0xf2c832, 0xffffff, 0xb06a35], 26); g.sound.thud(chest, 2, 500, .2); g.sound.tone(chest, 500, .4, .3, 'square', 0, 90); g.buzzAll(.8, 120); const n = left.length - 1; if (n) g.say(n + (n === 1 ? ' APE LEFT' : ' APES LEFT'), 1.5); }
    }
    const n = this.apes.filter(a => !a.gone).length; g.hud(this.end ? '' : `${clock(this.t)}   APES ${n}`);
    if (!this.end && !n) { const s = Math.round(c.seconds - this.t), b = g.best('monster', s, true); this.end = 2.5; this.result = ['YOU ATE THEM ALL', `TIME ${s}s   BEST ${b}s`]; g.say('YOU GOT THEM ALL', 2.5); g.sound.growl(g.head, 3, 2, 40); }
    else if (!this.end && this.t <= 0) { this.end = 2.5; this.result = ['THEY ESCAPED', `${n} GOT AWAY`]; g.say("TIME'S UP", 2.5); g.sound.chime(false); }
  }
  stop() { this.apes.forEach(a => { a.w.ape.root.removeFromParent(); a.w.ape.mats.forEach(m => m.dispose()); }); }
}

class LockDoors {
  constructor(g) { this.g = g; }
  start() {
    const g = this.g, A = g.areas.house, an = A.anchors; this.night = g.store.night || 1; g.enter('house', V(-.4, .8, .2), -Math.PI / 2); this.t = -TUNE.lockDoors.prep; this.root = new T.Group(); g.scene.add(this.root); this.free = []; this.fly = [];
    g.sound.mic(true).then(ok => { if (!ok && g.mode === this) g.say('NO MICROPHONE: STAY STILL WHEN YOU HIDE', 4); });
    const part = n => { const o = g.parts[n].clone(true); o.traverse(q => { if (q.isMesh) { q.material = q.material.clone(); q.material.envMap = A.probes[0].t; q.material.envMapIntensity = 1; } }); return o; };
    this.entries = Object.keys(an).filter(k => /^(door|win)\d/.test(k)).map(k => {   // front door, back door and three windows
      const r = new T.Group(), win = k.startsWith('win'); r.applyMatrix4(an[k]); this.root.add(r); const leaf = part(win ? 'sash' : 'door'), pivot = new T.Group(); r.add(pivot); if (win) { pivot.position.y = .9; pivot.add(leaf); } else { pivot.position.x = -.6; leaf.position.x = .6; pivot.add(leaf); }
      const lock = new T.Group(); lock.position.set(win ? 0 : .34, win ? 1.0 : 1.02, .075); r.add(lock); lock.add(part('plate')); const bolt = part('bolt'); bolt.position.z = .035; lock.add(bolt); const led = new T.Mesh(new T.SphereGeometry(.022, 12, 8), new T.MeshBasicMaterial()); led.position.set(0, .1, .02); lock.add(led); r.updateMatrixWorld(true);
      const M4 = r.matrixWorld, at = (x, z) => V(x, 0, z).applyMatrix4(M4).setY(0), e = { k, win, pivot, bolt, led, locked: 0, open: 0, name: { door0: 'FRONT DOOR', door1: 'BACK DOOR', win2: 'LIVING ROOM WINDOW', win3: 'KITCHEN WINDOW', win4: 'BEDROOM WINDOW' }[k], in: at(0, .8), out: at(0, -.75), side: at(3.4, -.95), p: wpos(lock) };
      e.free = g.interact({ p: e.p, r: .17, fn: () => this.lock(e) }); return e;
    });
    this.closets = Object.keys(an).filter(k => k.startsWith('closet')).map(k => { const r = new T.Group(); r.applyMatrix4(an[k]); this.root.add(r); const doors = [-1, 1].map(s => { const p = new T.Group(); p.position.set(s * .56, .03, .53); p.scale.x = -s; p.add(part('cdoor')); r.add(p); return p; }); r.updateMatrixWorld(true); return { r, doors, shut: 0, inv: r.matrixWorld.clone().invert(), front: V(0, 0, 1.35).applyMatrix4(r.matrixWorld).setY(0), kind: 'closet' }; });
    this.tables = [['table0', 1, .65], ['table1', .9, .6]].map(([k, w, d]) => ({ kind: 'table', w, d, inv: an[k].clone().invert(), c: V().applyMatrix4(an[k]) }));
    this.tv = panel(.78, .64, 640); this.tv.mesh.applyMatrix4(an.tv); this.root.add(this.tv.mesh);
    this.h = new Hunter(g, 'house', { ...TUNE.lockDoors, sees: 12 }); this.h.w.ape.root.visible = false; this.m = { s: 'away', t: 6 }; this.noise = 0;
    g.say(`NIGHT ${this.night}: LOCK THE DOORS AND WINDOWS`, 5);
  }
  lock(e) {
    const g = this.g, m = this.m; if (this.scene || this.won) return; if (m.e === e && ['enter', 'leave'].includes(m.s)) return;
    if (e.locked >= .999 && e.open < .01) { g.sound.click(e.p); return; }
    e.locked = 1; e.want = 0; g.sound.lock(e.p); if (m.e === e && m.s === 'try') { m.foiled = (m.foiled || 0) + 1; if (m.foiled >= m.patience) { m.s = 'giveup'; m.t = 1.4; g.sound.growl(e.p, 3, 1.3, 70); } }
  }
  hiding() {                                            // which closet or table is your head inside?
    const h = this.g.head; for (const c of this.closets) { const l = h.clone().applyMatrix4(c.inv); if (!c.broken && Math.abs(l.x) < .56 && l.z > -.5 && l.z < .5) return c; } for (const t of this.tables) { const l = h.clone().applyMatrix4(t.inv); if (Math.abs(l.x) < t.w && Math.abs(l.z) < t.d && h.y < .95) return t; } return null;
  }
  tick(dt) {
    const g = this.g, m = this.m, h = this.h, w = h.w, c = TUNE.lockDoors, hour = Math.floor(this.t / c.hour); if (!this.scene && !this.won) this.t += dt;
    const hide = this.hide = this.hiding(), talk = g.sound.talking(), move = T.MathUtils.clamp((g.motion - 1.1) / 2, 0, 1); this.noise = Math.max(this.noise - dt * 2, talk, move * .8);
    if (this.t > 0 && !this.here) { this.here = true; g.sound.growl(V(14, 1, 0), 9, 3, 38); g.say("IT'S HERE", 2.5); }
    // doors, windows, bolts
    for (const e of this.entries) { e.open += ((e.want || 0) - e.open) * Math.min(1, dt * 7); if (e.win) e.pivot.position.y = .9 + e.open * .62 + (e.shake || 0) * .02 * Math.sin(this.t * 60); else e.pivot.rotation.y = -e.open * 1.75 + (e.shake || 0) * .02 * Math.sin(this.t * 60); e.bolt.position.x = -.09 + e.locked * .17; e.led.material.color.setHex(e.locked > .98 ? 0x35ff6a : e.locked > .02 ? (Math.sin(this.t * 16) > 0 ? 0xffb020 : 0x401800) : 0xff2a1a); e.shake = Math.max(0, (e.shake || 0) - dt * 3); }
    for (const q of this.closets) { q.shut += ((hide === q ? 1 : 0) - q.shut) * Math.min(1, dt * 5); if (!q.broken) q.doors.forEach((d, i) => { d.rotation.y = (i ? 1 : -1) * (1 - q.shut) * 1.95; }); }
    this.fly.forEach(f => { f.v.y -= 9 * dt; f.o.position.addScaledVector(f.v, dt); if (f.o.position.y < .05) { f.o.position.y = .05; f.v.multiplyScalar(.3); f.s *= .8; } f.o.rotation.x += f.s * dt; f.o.rotation.y += f.s * .6 * dt; });
    if (this.scene) return this.kill(dt);
    if (this.won) { if ((this.won -= dt) < 0) g.finish('YOU SURVIVED', `NIGHT ${this.night} DONE. NIGHT ${this.night + 1} IS NEXT`); this.drawTV(hour); return; }
    if (this.t >= c.hour * 6) { this.won = 4; g.store.night = this.night + 1; g.save(); g.sound.chime(); g.say('6 AM. YOU MADE IT.', 4); w.ape.root.visible = false; g.flicker = 0; g.boost = 1.6; return; }
    let see = false, jaw = .06, look = null, reachFor = null; m.t -= dt;
    if (this.t > 0) {
      const hard = Math.min(1, (this.night - 1) * .15 + this.t / (c.hour * 6) * .35);
      if (m.s === 'away') { w.ape.root.visible = false; if ((m.step = (m.step || 1) - dt) < 0) { m.step = .9; const a = this.t * .25; g.sound.thud(V(2.5 + Math.cos(a) * 9, .2, -2.4 + Math.sin(a) * 8), 1.6, 150); }
        if (m.t < 0) { const open = this.entries.filter(e => e.locked < .5), from = open.length && Math.random() < .75 ? open : this.entries, e = from[Math.floor(Math.random() * from.length)]; Object.assign(m, { s: 'come', e, foiled: 0, patience: 1 + Math.round(Math.random() + hard) }); w.put(e.side.x, e.side.z, 0); } }
      else if (m.s === 'come') { w.ape.root.visible = true; if (w.go(m.e.out, 1.7, dt, false) < .15) { m.s = 'try'; m.beat = 0; } }
      else if (m.s === 'try') { const e = m.e; w.go(e.in, 0, dt, false); look = g.head; jaw = .2; reachFor = e.p.clone(); if ((m.beat -= dt) < 0) { m.beat = .75; e.shake = 1; g.sound.rattle(e.p); if (Math.random() < .25) g.sound.growl(e.p, 1.6, 1, 50); }
        e.locked = Math.max(0, e.locked - dt / (c.pick - 3 * hard)); if (e.locked <= 0) { m.s = 'enter'; m.t = 1.5; e.want = 1; g.sound.thud(e.p, 4, 260, .4); g.sound.growl(e.p, 5, 1.8, 58); g.say('IT GOT IN. HIDE!', 2.5); } }
      else if (m.s === 'giveup') { jaw = .4; if (m.t < 0 && w.go(m.e.side, 2, dt, false) < .3) { m.s = 'away'; m.t = 7 - 4 * hard + Math.random() * 4; } }
      else if (m.s === 'enter') { jaw = .4; if (m.t < .9 && w.go(m.e.in, 1.9, dt, false) < .2) { m.s = 'inside'; m.t = c.inside + 8 * hard; h.state = 'roam'; h.goal = null; m.sawAt = -9; m.under = 0; } }
      else if (m.s === 'inside') {
        const d = w.p.distanceTo(flat(g.head)); h.grumble(dt); see = !hide && h.sees(12);
        if (see) { m.sawAt = this.t; h.state = 'chase'; m.t = Math.max(m.t, 8); m.last = flat(g.head); }
        const knows = this.t - m.sawAt < .9;                 // it watched you climb in
        if (hide && knows && !m.knows) m.knows = hide; if (!hide) m.knows = null;
        const thr = hide?.kind === 'table' ? .35 : .5, heard = this.noise > thr && d < (hide?.kind === 'table' ? 5.5 : 5); m.under = hide?.kind === 'table' && d < 2.6 ? m.under + dt : Math.max(0, m.under - dt * .3);
        if (hide !== m.spot) { m.spot = hide; m.camp = 0; } if (hide) m.camp += dt;      // staying in one spot through visit after visit gets you sniffed out
        if (hide && (m.knows === hide || heard || m.under > 7 || m.camp > 48)) { m.attack = hide; }
        if (m.attack && hide === m.attack) { h.state = 'chase'; jaw = .35; const goal = hide.kind === 'closet' ? hide.front : this.beside(hide); if (w.travel(h.nav, goal, c.chase, dt) || w.p.distanceTo(goal) < .5 || (hide.kind === 'table' && d < 1.75)) { this.long = m.camp > 48; return this.begin(hide); } }
        else { m.attack = null; if (h.state === 'chase' && this.t - m.sawAt < 5) { jaw = .3; if (see) { w.travel(h.nav, flat(g.head), c.chase, dt); if (d < .95) return this.begin(null); } else if (w.travel(h.nav, m.last, c.chase, dt)) m.sawAt -= 1.5 * dt * 4; }
          else { h.state = 'roam'; if (m.t < 0) { if (w.travel(h.nav, m.e.in, 1.6, dt) || w.p.distanceTo(m.e.in) < .8 || m.t < -14) { m.s = 'leave'; } }
            else if (!h.goal || w.travel(h.nav, h.goal, c.roam + .3 * hard, dt)) { const near = hide && Math.random() < .4 ? h.nav.nearest(g.head) : Math.floor(Math.random() * h.nav.n.length); h.goal = h.nav.n[near]; } } }
        look = see || knows ? g.head : null; g.flicker = T.MathUtils.clamp(1 - d / 7, 0, 1) * (h.state === 'chase' ? 1 : .6);
      }
      else if (m.s === 'leave') { if (w.go(m.e.out, 1.7, dt, false) < .2 && !m.gone) { m.gone = true; } if (m.gone && w.go(m.e.side, 1.9, dt, false) < .3) { m.gone = false; m.s = 'away'; m.t = 9 - 4 * hard; g.flicker = 0; g.say('IT LEFT. LOCK THE ' + m.e.name, 3); } }
      if (w.ape.root.visible) { w.pose(dt, { look, jaw, reachFor, spread: .1 }); w.ape.env(g.probe(w.p), .9); }
      if (m.s !== 'inside') { h.voice = 2; }
    }
    this.drawTV(hour); const open = this.entries.filter(e => e.locked < .02).length, alarm = m.s === 'try' && this.entries.includes(m.e) ? '  ' + m.e.name + '!' : ''; g.hud(this.t < 0 ? `COMING IN ${Math.ceil(-this.t)}   UNLOCKED ${open}` : `${hour || 12} AM${alarm}${hide ? '   HIDDEN' : ''}${hide && this.noise > .2 ? '  SHHH' : ''}`, alarm || (hide && this.noise > .2) ? '#ff5a48' : '#fff');
  }
  drawTV(hour) {
    const n = Math.ceil(-this.t), big = this.won ? '6 AM' : this.t < 0 ? String(n) : hour === 0 ? '12 AM' : hour + ' AM', open = this.entries.filter(e => e.locked < .02), key = [big, open.length, this.m.s].join();
    this.tv.draw(key, (c, w, h) => { c.fillStyle = '#050506'; c.fillRect(0, 0, w, h); const line = (t, y, s, col) => { c.fillStyle = col; c.font = `700 ${s}px "Courier New",monospace`; c.fillText(t, w / 2, y, w - 30); };
      line(this.won ? 'GOOD MORNING' : this.t < 0 ? 'LOCK THE DOORS AND WINDOWS' : this.m.s === 'inside' ? 'IT IS INSIDE. HIDE.' : "IT'S HERE.", 70, 44, '#ff4a3a'); line(big, h * .42, 170, '#fff'); if (!this.won) { if (open.length) { line('NOT LOCKED:', h * .68, 36, '#ffb45c'); open.slice(0, 3).forEach((e, i) => line(e.name, h * .77 + i * 42, 36, '#ffb45c')); } else line('ALL LOCKED', h * .74, 44, '#5cff8c'); } });
  }
  beside(t) { let best, bd = 1e9; const m = t.inv.clone().invert(); for (const [x, z] of [[0, t.d + .75], [0, -t.d - .75], [t.w + .75, 0], [-t.w - .75, 0]]) { const p = V(x, 0, z).applyMatrix4(m).setY(0), q = p.clone(); q.y = .55; if (World.pushOut(q, .3)) continue; const d = p.distanceTo(flat(this.g.head)); if (d < bd) { bd = d; best = p; } } return best || flat(t.c).add(V(0, 0, 1.4)); }
  /* ---- the ways it gets you ---- */
  begin(hide) { const g = this.g; this.scene = { kind: hide ? hide.kind : 'grab', hide, t: 0, from: this.h.w.p.clone(), did: {} }; g.freeze = true; g.flicker = 0; g.hud(''); g.sayT = 0; g.buzzAll(1, 300); }
  once(k, at, fn) { const s = this.scene; if (s.t >= at && !s.did[k]) { s.did[k] = true; fn(); } }
  kill(dt) {
    const g = this.g, s = this.scene, w = this.h.w, me = g.head.clone(), t = s.t += dt, face = () => { w.yaw = Math.atan2(me.x - w.p.x, me.z - w.p.z); }, ease = x => { x = T.MathUtils.clamp(x, 0, 1); return x * x * (3 - 2 * x); };
    w.ape.env(g.probe(w.p), 1); const neck = me.clone().add(V(0, -.2, 0));
    if (s.kind === 'table') {                                                          // bends over backwards, back snaps, jaw unhinges
      const to = flat(me).sub(s.from), away = to.length(); to.normalize(); const stop = Math.max(.62, away - .85), slide = ease((t - 2.35) / .35);
      w.p.copy(s.from).addScaledVector(to, slide * Math.max(0, away - .5)); if (t < .7) { face(); w.pose(dt, { look: V(me.x, 2.4, me.z), jaw: .1, lift: ease(t / .6) * .22 }); return; }
      this.once('snap', .7, () => { g.sound.crack(wpos(w.ape.root)); g.buzzAll(1, 200); }); this.once('jaw', 1.55, () => { g.sound.crack(me); g.sound.growl(me, 5, 1.6, 70); }); this.once('bite', 2.65, () => { g.sound.splat(me); g.burst(me.clone().addScaledVector(to, -.4), [0x8c1010, 0xc42020], 30); });
      const k = ease((t - .7) / .14), jerk = t > .84 && t < 1.5 ? Math.sin(t * 70) * .03 * (Math.sin(t * 9) > 0 ? 1 : 0) : 0, A = w.ape, yaw = Math.atan2(to.x, to.z);
      A.root.position.set(w.p.x, T.MathUtils.lerp(1.64, .5, k) + jerk, w.p.z); A.root.rotation.set(0, yaw + Math.PI, 0, 'YXZ'); A.root.quaternion.multiply(Q().setFromAxisAngle(JAWX, Math.PI * k)); if (k < .5) A.root.rotation.set(-k * 2.6, yaw, 0, 'YXZ'); A.root.updateMatrixWorld(true);
      A.look(.05, 0, jerk * 6 + (t > 1.5 ? Math.sin(t * 5) * .12 : 0)); const j = ease((t - 1.55) / .3); A.turn('jaw', JAWX, .1 + j * .85); A.b.jaw.scale.setScalar(1 + j * .35);
      const side = V(to.z, 0, -to.x); ['L', 'R'].forEach((S, i) => { const q = w.p.clone().addScaledVector(side, (i ? 1 : -1) * .7).addScaledVector(to, slide * .5 - .1); q.y = .12; A.reach(S, q, handQuat(S, to.clone().addScaledVector(side, (i ? 1 : -1) * .5).normalize(), UP), V(0, 1, 0)); A.curl(S, .1, .1, 0); });
      g.black(ease((t - 2.55) / .12)); if (t > 3.5) this.lose('IT ATE YOU', this.long ? 'YOU HID IN ONE SPOT TOO LONG' : 'IT FOUND YOU UNDER THE TABLE'); return;
    }
    if (s.kind === 'closet') {                                                         // rips the doors off, then chokes you
      const f = s.hide.front; w.p.lerpVectors(s.from, f, ease(t / .3)); if (t > .75) w.p.lerpVectors(f, flat(me), ease((t - .75) / .4) * .22); face(); const squeeze = ease((t - 1.1) / 1.9);
      this.once('rip', .4, () => { s.hide.broken = true; g.sound.thud(me, 6, 500, .5); g.sound.crack(me); g.sound.growl(me, 5, 2.4, 75); s.hide.doors.forEach((d, i) => { const o = new T.Group(); this.root.add(o); d.updateWorldMatrix(true, false); o.applyMatrix4(d.matrixWorld); d.visible = false; o.add(d.children[0]); const fwd = f.clone().sub(flat(me)).normalize(); this.fly.push({ o, s: 7, v: fwd.multiplyScalar(3.4).add(V(0, 2.4, 0)).add(V(fwd.z, 0, -fwd.x).multiplyScalar(i ? 1 : -1)) }); }); });
      if (t > 1.1 && t < 3 && (s.beat = (s.beat || 0) - dt) < 0) { s.beat = .55 - squeeze * .3; g.sound.tone(null, 58, .9, .2, 'sine', 0, 40); g.buzzAll(.4 + squeeze * .6, 90); }
      w.pose(dt, { look: me, jaw: .25 + squeeze * .5 + Math.sin(t * 40) * .06, reachFor: t > .7 ? neck.clone().add(V(Math.sin(t * 50) * .012 * squeeze, 0, 0)) : me.clone().add(V(0, .1, 0)), spread: t > .7 ? .05 : .3, grip: t > .95 ? .45 : .1 }); g.black(squeeze * .55 * (.8 + .2 * Math.sin(t * 14)), 0x4a0000);
      this.once('pop', 3.05, () => { g.sound.splat(me); g.sound.thud(me, 7, 900, .3); g.burst(me, [0x8c1010, 0xc42020, 0xf3dcb8, 0xffffff], 60, 3.4); }); if (t > 3.05) g.black(t < 3.17 ? .8 : ease((t - 3.45) / .25), t < 3.17 ? 0xff2010 : 0x000000); if (t > 4.3) this.lose('POP', this.long ? 'YOU HID IN ONE SPOT TOO LONG' : 'IT FOUND YOU IN THE CLOSET'); return;
    }
    face(); w.pose(dt, { look: me, jaw: .5 + Math.sin(t * 30) * .25, reachFor: neck, spread: .08, grip: .3 }); this.once('g', 0, () => g.sound.growl(me, 5, 1.5, 85)); g.black(ease((t - 1) / .4)); if (t > 1.7) this.lose('CAUGHT', 'HIDE BEFORE IT SEES YOU');
  }
  lose(a, b) { this.g.finish(a, `${b}. NIGHT ${this.night}`); }
  stop() { const g = this.g; this.entries.forEach(e => e.free()); this.root.removeFromParent(); this.h.stop(); g.boost = 1; if (!g.settings.mic) g.sound.mic(false); }
}
