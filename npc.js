/* NPC: a floor full of grubs that all look the same. A few of them are people. One player is the Pale One and has ten guesses.
   The lead player's game walks the crowd around; everybody else gets their places a few times a second. */
const ALLSAY = [['FREEZE!', 'NOBODY MOVE'], ['HANDS UP!', 'BOTH HANDS IN THE AIR'], ['SPIN!', 'TURN AROUND AND AROUND']];
/* whoever the Pale One picks is really in his hand: the same holding, tearing, smashing and throwing as in Be the Monster. His own game decides what happens, the others see it */
class Victims extends BeMonster {
  constructor(m) { super(m.g); this.m = m; this.bots = []; this.fly = new Map(); this.dead = new Set(); this.sq = [{}, {}]; this.held = new Map(); this.soft_ = HARD; this.s = { phase: 'play', in: [], out: [], seconds: 0 }; this.clock = 0; this.me = '-'; this.power = 100; this.n = 0; this.hurts = new Map(); this.tag = 'npc'; }
  get monster() { return this.m.monster; }
  get hunter() { return !!this.m.brute?.own; }
  get waking() { return this.m.waking; }
  get brute() { return this.m.brute; }
  set brute(v) {}
  apeOf(id) { return this.held.get(id)?.a; }
  name() { return 'A GRUB'; }
  near(id) { return !this.dead.has(id) && this.where(id); }
  prey() { const o = []; for (const [id, k] of this.held) if (!this.dead.has(id) && this.loose1(id)) o.push([id, k.a.root.position]); return o; }
  take(id, p, yaw) {
    const g = this.g, a = new Ape(g.tpl.lite); a.order(3); a.color(null); g.scene.add(a.root); const w = new Walker(a, null); w.put(p.x, p.z, yaw, p.y); w.pose(.03, {}); a.root.updateMatrixWorld(true); a.env(g.probe(p)); this.held.set(id, { a, w, t: 0, out: 0 }); if (!this.hunter) return; let S = 'L'; if (g.vr) { S = this.m.with || 'R'; }
    const h = this.handAt(S), v = g.vr ? this.seize(id, S)?.v : this.seizeAt(id, new T.Ray(g.head.clone(), a.root.position.clone().sub(g.head).normalize())); this.sq[S === 'L' ? 0 : 1].used = true; if (h) this.mine('hold', id, S, v);
  }
  /* he decides, everybody is told */
  act(what, id, part, v) {
    const say = (k, w = '', q = null, n = 0) => { if (!this.m.solo) this.g.net.say({ t: 'do', g: 'npc', do: 'gore', id, k, what: w, v: q, n }); }, hurt = (how, d) => { const n = (this.hurts.get(id) || 0) + d; this.hurts.set(id, n); this.felt('maul', id, how, v, n); say('maul', how, v, n); if (n >= 7) { this.die(id, 'smash'); say('die', 'smash'); } };
    if (what === 'slam') hurt('slam', 1); else if (what === 'scrape') hurt('scrape', .25); else if (what === 'slash' || what === 'sock' || what === 'smash') { this.felt(what, id, part, v); say(what, part, v); if (what === 'slash') hurt('slash', .5); } else if (what === 'bash') { this.felt('knock', id, '', v); say('knock', '', v); hurt('bash', 1.5); }
    else if (what === 'wall') say('die', 'wall'); else if (what === 'land') { this.die(id, 'smash'); say('die', 'smash'); } else { say(what, part, v); if (what === 'rip' && (part === 'head' || part === 'half')) say('die', part); }
  }
  /* the same on the screens of the others */
  see(d) { const v = Array.isArray(d.v) ? d.v : null; if (this.hunter) return; if (d.k === 'die') this.die(d.id, d.what); else if (EVERYONE.has(d.k)) this.felt(d.k, d.id, d.what, v, d.n); else this.does(d.k, d.id, d.what, v); }
  tick(dt) {
    const g = this.g, on = this.hunter && !this.waking && this.m.s.phase === 'play'; this.n++; if (this.grip) this.grip.t += dt; this.soar(dt); this.maulTick(dt); this.hint = '';
    for (const [id, k] of this.held) { if (this.dead.has(id)) continue; const o = this.spotFor(id); k.t += dt; if (!o) { if ((k.out += dt) > 1.6) { if (this.hunter || k.out > 4) { this.die(id, 'smash'); if (this.hunter) this.act('land', id); } } continue; } k.out = 0; this.floppy(id, k.a, o.p, o.d, dt); k.a.env(g.probe(o.p)); if (k.a.lost?.size && (k.drip = (k.drip || 0) - dt) < 0) { k.drip = .25; g.gore.drops.push({ p: o.p.clone().add(V(0, -.2, 0)), v: V(), s: .8, t: 3 }); } if (on && this.grip?.id === id && this.grip.t > 14) { this.mine('rip', id, 'half'); this.die(id, 'half'); } }
    if (on) { this.batter(dt); if (g.vr) this.hands_(dt); else if (this.grip) { const r = new T.Raycaster(); r.setFromCamera(new T.Vector2(0, 0), g.el.camera); this.hint = this.aim(r.ray); } }
  }
  /* what he can do with the one in his hand */
  help() { const h = this.hint && PARTNAME[this.hint]; return !this.hunter || !this.grip ? '' : h ? `   ${this.g.vr ? this.pull ? 'PULL' : 'SQUEEZE' : 'CLICK'}: ${h}` : this.g.vr ? '   PULL A PART, SMASH IT ON A WALL, OR THROW IT' : '   CLICK A PART, A WALL, OR THROW'; }
  clear() { this.held.forEach(k => { k.a.sores?.forEach(q => q.drop()); k.a.root.removeFromParent(); k.a.mats.forEach(m => m.dispose()); }); this.held.clear(); this.grip = this.pull = null; this.bit = undefined; this.fly.clear(); this.dead.clear(); this.hurts.clear(); this.g.loose_.clear(); this.tidy(); }
  stop() { this.clear(); }
}
class NpcMode {
  constructor(g) { this.g = g; this.place = 'NPC'; this.same = true; }
  start() {
    const g = this.g; this.root = new T.Group(); g.scene.add(this.root); this.s = { phase: 'none', p: [] }; this.P = new Map(); this.crowd = new Map(); this.vic = new Victims(this); this.sent = 0; this.clock = 0; this.waking = false; this.cool = 0; this.order = null; this.where_(g.hubMap >= 0 ? g.hubMap : 2); g.enter(this.map, this.spot(), Math.random() * 6); g.sound.setHum(1.6); this.look(); this.me = g.net.room ? g.net.id : 'me';
    if (g.net.room) g.net.say({ t: 'party', g: 'npc', on: true, map: this.at_ }); else { this.solo = new NpcParty(d => this.party(d), null, { wait: 3 }); this.solo.join('me', this.at_); } g.say('ACT LIKE THE OTHERS', 4);
  }
  /* everybody is the same brown grub in here */
  look() { const g = this.g; g.changed(); for (const o of g.net.others.values()) if (o.pro) g.dress(o.ape, o.pro); }
  /* everybody stays on the ground floor, in one part where every place can be walked to */
  where_(i) {
    const g = this.g, M = BMAPS[this.at_ = i]; this.map = M.area; const N = this.nav = NAV[M.area]; if (!i) (g.areas.play.soft ||= new SoftPlay(g)).reset(); this.vic.vox?.reset(); this.vic.map = M.area; this.vic.vox = g.areas[M.area].rubble ||= new Rubble(g, g.areas[M.area]); const ok = k => N.n[k].y < .1 && N.n[k].length() < 25, seen = new Set(); this.zone = new Set();
    N.n.forEach((_, k) => { if (!ok(k) || seen.has(k)) return; const S = new Set([k]), L = [k]; while (L.length) for (const j of N.next(L.pop())) if (ok(j) && !S.has(j)) { S.add(j); L.push(j); } S.forEach(j => seen.add(j)); if (S.size > this.zone.size) this.zone = S; }); this.spots = [...this.zone].map(k => N.n[k]);
  }
  spot(far) { const g = this.g, A = g.areas[this.map]; World.boxes = A.boxes; World.ceiling = A.ceiling; let n, i = 0; do n = pick(this.spots); while (far && n.distanceTo(far) < 9 && i++ < 60); return V(n.x, n.y + .8, n.z); }
  get host() { return !!this.solo || this.s.host === this.g.net.id; }
  get mine() { return this.P.get(this.me)?.st; }
  apeOf(id) { return id === this.me ? this.g.bodies.ape : this.crowd.get(id)?.ape || this.g.net.others.get(id)?.ape; }
  at(id) { return id === this.me ? this.g.head : this.crowd.get(id)?.w.p.clone().add(V(0, .6, 0)) || this.g.net.others.get(id)?.p; }
  hides(id) { return this.P.get(id)?.st === 'dead' || this.P.size > 0 && !this.P.has(id); }
  ghost(on) { const g = this.g; g.ghost = on; if (g.me === g.bodies.ape) g.me.root.visible = g.twin.root.visible = !on; }
  clear() { this.crowd.forEach(c => { c.ape.root.removeFromParent(); c.ape.mats.forEach(m => m.dispose()); }); this.crowd.clear(); this.vic.clear(); const g = this.g; if (this.brute) { const own = this.brute.own; this.brute.drop(); this.brute = null; if (own) { g.freeze = false; g.k = 1; g.rig.scale.setScalar(1); g.rig.updateMatrixWorld(true); } } this.tv?.stop(); this.tv = null; this.monster = null; this.waking = false; g.black(0); this.ghost(false); }
  party(d) {
    const g = this.g, was = this.s; if (d.map !== undefined && d.map !== this.at_) { this.clear(); this.where_(d.map); if (d.phase === 'wait') g.enter(this.map, this.spot(), Math.random() * 6); } this.s = d; this.P = new Map(d.p.map(([id, st, n]) => [id, { st, n }])); this.clock = d.time; const h = d.hit;
    if (d.phase === 'play' && was.phase !== 'play') {
      this.clear(); this.monster = d.monster; g.gore.wipe?.(); for (let i = 0; i < d.n + d.bots; i++) { const id = i < d.n ? 'c' + i : 'b' + (i - d.n), ape = new Ape(g.tpl.lite); ape.order(3); ape.color(null); g.scene.add(ape.root); const w = new Walker(ape, null), p = this.spot(); w.put(p.x, p.z, Math.random() * 6, p.y - .8); this.crowd.set(id, { id, ape, w, wait: Math.random() * 3, v: .85, act: 0, next: 6 + Math.random() * 8 }); }
      if (d.monster === this.me) { const p = this.spot(); g.enter(this.map, p, 0); this.brute = new Brute(this, 'pale', true); this.brute.wear(p); this.waking = true; g.say('YOU ARE THE PALE ONE. FIND THE REAL PEOPLE', 6); }
      else { this.brute = new Brute(this, 'pale', false); if (this.P.has(this.me)) { const b = g.net.others.get(d.monster)?.p; g.enter(this.map, this.spot(b), Math.random() * 6); g.say('DO WHAT THE OTHERS DO. HE IS LOOKING FOR YOU', 6); } else { this.ghost(true); g.say('ROUND IN PROGRESS. YOU ARE WATCHING', 4); } } this.look();
    }
    if (d.phase === 'wait' && was.phase !== 'wait') { this.clear(); if (was.phase !== 'none') g.enter(this.map, this.spot(), Math.random() * 6); }
    if (h?.what === 'order') { this.order = { n: h.n, t: 5 }; g.sound.tone(null, 520, .4, .18, 'square'); g.sound.tone(null, 390, .5, .18, 'square', .22); if (this.monster !== this.me) g.say(ALLSAY[h.n].join(' '), 3); else g.say(ALLSAY[h.n][0] + ' WATCH WHO IS LATE', 3); }
    if (h?.what === 'right' || h?.what === 'wrong') { this.kill(h.id, h.what === 'right'); const n = d.guesses; g.say(h.id === this.me ? 'HE FOUND YOU' : h.what === 'right' ? (this.monster === this.me ? `GOT ONE! +2 GUESSES` : 'HE FOUND A REAL ONE') : this.monster === this.me ? `WRONG ONE. ${n} GUESSES LEFT` : 'WRONG ONE. HE IS ANGRY', 3); }
    for (const [id, a] of this.P) if (id[0] === 'b' && a.st === 'dead') this.hide(id); for (const i of d.gone || []) this.hide('c' + i);
    if (d.phase === 'end' && was.phase === 'play') { const m = this.monster === this.me, won = d.result === 'monster' ? m : !m; g.say(d.result === 'monster' ? 'THE PALE ONE FOUND EVERYBODY' : d.result === 'left' ? 'THE PALE ONE LEFT' : d.result === 'guesses' ? 'NO GUESSES LEFT. THE GRUBS WIN' : 'TIME IS UP. THE GRUBS WIN', 6); if (won && this.P.has(this.me)) { g.best('npc', (g.store.best_npc || 0) + 1); setTimeout(() => g.sound.chime(), 700); } this.waking = false; }
  }
  hide(id) { const c = this.crowd.get(id); if (c && !c.dead) { c.dead = true; c.ape.root.visible = false; } }
  kill(id, real) {
    const g = this.g, c = this.crowd.get(id), at = this.at(id)?.clone(), yaw = c ? c.w.yaw : Math.random() * 6, y = c ? c.w.p.y : at ? World.floor(at) : 0; this.hide(id); if (id === this.me) { this.ghost(true); g.flash(0x900000, 1); g.buzzAll(1, 600); if (g.parts.spytv) this.tv = new SpyTV(g); } if (at) this.vic.take(id, V(at.x, y, at.z), yaw);
  }
  /* ---------- the Pale One's hands ---------- */
  bodies() { const L = []; this.crowd.forEach((c, id) => { if (!c.dead) L.push([id, c.w.p.clone().add(V(0, .5, 0))]); }); for (const [id, a] of this.P) if (a.st === 'in' && id[0] !== 'b' && id !== this.me) { const p = this.g.net.others.get(id)?.p; if (p) L.push([id, p.clone().add(V(0, -.15, 0))]); } return L; }
  guess(id) { if (this.cool > 0 || this.vic.grip) return; this.cool = 1.1; if (this.solo) this.solo.act('me', 'guess', id); else this.g.net.say({ t: 'do', g: 'npc', do: 'guess', id }); }
  hunting() { return this.brute?.own && this.s.phase === 'play' && !this.waking; }
  get grip() { return this.vic?.grip; }
  dash(dt) { return this.vic.dash(dt); }
  ram(dt, b) { this.vic.ram(dt, b); }
  clasp(S, v) { return this.vic.clasp(S, v); }
  soft(p) { return this.vic.soft(p); }
  sewnHand(S) { return this.vic.grip ? this.vic.sewnHand(S) : null; }
  click(ray) { if (!this.hunting()) return; if (this.vic.grip) return this.vic.click(ray); let best = null, bd = .45; for (const [id, p] of this.bodies()) { const l = p.distanceTo(this.g.head); if (l > 3.4) continue; const d = ray.distanceToPoint(p); if (d < bd) { bd = d; best = id; } } if (best) this.guess(best); }
  hands(dt) { const g = this.g; if (!this.hunting() || !g.vr) return; ['left', 'right'].forEach((k, i) => { const b = g.raw[k]?.buttons, on = !!(b && (b[0]?.pressed || b[1]?.pressed)), was = this['w' + k]; this['w' + k] = on; const h = g.handPose[i].p; let best = null, bd = this.brute.low ? .8 : 1.15; for (const [id, p] of this.bodies()) { const d = p.distanceTo(h); if (d < bd) { bd = d; best = id; } } if (best && this['n' + k] !== best) g.buzz(g.hands[i], .25, 30); this['n' + k] = best; if (on && !was && best && !this.vic.grip && !this.vic.junk?.some(j => j.own && j.held)) { this.with = i ? 'R' : 'L'; this.vic.sq[i].used = true; g.buzz(g.hands[i], 1, 200); this.guess(best); } }); }
  glide(dt) { this.brute?.own && this.brute.walk(dt); }
  /* ---------- the crowd ---------- */
  think(c, dt) {
    const w = c.w, N = this.nav, late = c.id[0] === 'b', O = this.order, slow = O && 5 - O.t < (late ? c.lag ??= 1 + Math.random() * 1.3 : .25); c.next -= dt; if (O && !slow && O.t > 0) { c.act = O.n + 1; w.speed = 0; if (O.n === 2) w.yaw += dt * 5; return; } if (!O) c.lag = undefined; c.act = 0;
    if (late && c.next < 0) { c.tell = Math.random() < .6 ? 4 : 5; c.tt = c.tell === 4 ? 1.6 : 1; c.next = 7 + Math.random() * 9; } if (c.tt > 0) { c.tt -= dt; if (c.tell === 5) { c.act = 5; w.speed = 0; return; } c.wait = 0; }
    if (c.wait > 0) { c.wait -= dt; w.speed = 0; return; } if (c.to === undefined) { c.to = N.nearest(w.p); c.old = -1; }
    const q = N.n[c.to], d = w.go(q, c.tt > 0 ? 3 : c.v, dt, false); if (d < .35) { const L = N.next(c.to).filter(i => i !== c.old && this.zone.has(i)), M = L.length ? L : N.next(c.to), f = w.f, s = M.map(i => [i, N.n[i].clone().sub(q).setY(0).normalize().dot(f) + Math.random() * 1.6]).sort((a, b) => b[1] - a[1]); c.old = c.to; c.to = s[0]?.[0] ?? c.to; if (Math.random() < .22) c.wait = 1 + Math.random() * 3; }
  }
  draw(c, dt) {
    const g = this.g, w = c.w, a = c.ape, d = w.p.distanceTo(g.head); a.root.visible = !c.dead && d < 26; if (!a.root.visible) return; if (d > 13 && (c.skip = (c.skip || 0) + 1) % 3) return; if (d > 13) dt *= 3; const f = w.f, n = c.act; w.pose(dt, { jaw: .02 }); c.up = Math.max(0, (c.up || 0) + (n === 2 ? dt : -dt) * 4); c.up = Math.min(1, c.up);
    if (c.up > 0) { const h = w.p.clone().add(V(0, .74, 0)), r = V(f.z, 0, -f.x), q = S => { const p = wpos(a.b['hand' + S]); return { p: p.lerp(h.clone().addScaledVector(r, S === 'L' ? .34 : -.34).add(V(0, .42, 0)), c.up), q: a.b['hand' + S].getWorldQuaternion(Q()) }; }, L = q('L'), R = q('R'); a.stand(h, f, S => S === 'L' ? L : R); } if (n === 5) a.root.position.y += Math.abs(Math.sin(performance.now() / 130)) * .28; a.env(g.probe(w.p));
  }
  tick(dt) {
    const g = this.g, s = this.s; if (this.solo) this.solo.tick(dt); if (this.s.phase === 'none') return; this.clock = Math.max(0, this.clock - dt); this.cool -= dt; if (this.order && (this.order.t -= dt) <= 0) this.order = null;
    if (this.waking) { const w = this.clock - this.s.seconds; g.black(w > 1 ? 1 : Math.max(0, w)); if (w <= 0) { this.waking = false; g.black(0); g.sound.growl(g.head, 3, 1.4, 50); g.say(g.vr ? 'SQUEEZE NEAR A GRUB TO GUESS. CLICK THE RIGHT STICK TO CRAWL' : 'CLICK A GRUB TO GUESS. C TO CRAWL', 6); } }
    if (this.s.phase === 'play' || this.s.phase === 'end') {
      const H = this.host; this.crowd.forEach(c => { if (c.dead) return; if (H) this.think(c, dt); else if (c.at) { const w = c.w, d = Math.hypot(c.at.x - w.p.x, c.at.z - w.p.z); if (d > 3) w.put(c.at.x, c.at.z, c.at.yaw, 0); else if (d > .06) { w.go(c.at, Math.min(4, d * 5), dt, false); w.speed = Math.min(3, d * 5); } else w.speed = 0; w.yaw = turnTo(w.yaw, c.at.yaw, dt * 7); c.act = c.at.act; } this.draw(c, dt); });
      if (H && !this.solo && (this.sent += dt) > .15) { this.sent = 0; const b = []; let i = 0; this.crowd.forEach(c => { if (!c.dead) b.push(i, Math.round(c.w.p.x * 100) / 100, Math.round(c.w.p.z * 100) / 100, Math.round(c.w.yaw % 6.2832 * 100) / 100, c.act); i++; }); g.net.say({ t: 'pups', g: 'npc', b }); }
    }
    this.hands(dt); this.brute?.tick(dt); this.vic.tick(dt); if (this.tv) { const o = g.net.others.get(this.monster)?.now; if (o) this.tv.tick(dt, V(o[0], o[1], o[2]), new T.Quaternion(o[3], o[4], o[5], o[6]), [this.brute?.f.root]); }
    const left = [...this.P].filter(([id, a]) => a.st === 'in').length, S = this.s; g.hud(S.phase === 'wait' ? `STARTS IN ${Math.ceil(this.clock)}   PLAYERS ${S.in}` : S.phase === 'play' ? `${clock(Math.min(this.clock, S.seconds))}   ${this.monster === this.me ? `GUESSES ${S.guesses}   REAL ONES ${left}${this.vic.help()}` : this.mine === 'in' ? `HE HAS ${S.guesses} GUESSES` : 'YOU ARE DEAD. WATCH THE TV'}` : '', this.monster === this.me && S.guesses < 3 ? '#ff5a40' : '#fff');
  }
  pups(b) { if (!Array.isArray(b)) return this.vic.see(b); const L = [...this.crowd.values()]; for (let i = 0; i + 4 < b.length; i += 5) { const c = L[b[i]]; if (!c) continue; const p = V(b[i + 1], 0, b[i + 2]); p.yaw = b[i + 3]; p.act = b[i + 4]; c.at = p; } }
  stop() { const g = this.g; this.clear(); this.root.removeFromParent(); this.same = false; this.look(); if (!this.solo) g.net.say({ t: 'party', g: 'npc', on: false }); this.s = { phase: 'none', p: [] }; }
}
