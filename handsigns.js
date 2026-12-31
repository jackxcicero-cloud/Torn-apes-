/* Incursion, part 6: the giant's buttons.
   And everything Hippo Man can do once he is inside somebody's head. */
const COMBO = [['RIGHT TRIGGER', 'THE POWER YOU PICKED'], ['GRIP', 'GRAB PEOPLE AND ROCKS'], ['A', 'GROUND SLAM'], ['B', 'SHOVE EVERYBODY'], null, ['L TRIGGER + R TRIGGER', 'SNAP: TURNS TO DUST'], ['L TRIGGER + R GRIP', 'PULL THEM TO YOUR HAND'], ['L TRIGGER + A', 'HUGE SLAM'], ['L TRIGGER + B', 'EVERYBODY FLOATS / DROPS'], null, ['L GRIP + R TRIGGER', 'FREEZE THEM'], ['L GRIP + A', 'METEOR'], ['L GRIP + B', 'RAIN CARS'], null, ['Y', 'ALL POWERS: OPEN / CLOSE'], ['X', 'OWNER MENU']];
/* your hands without the direction you face: x to the left, y up, z forwards. Speeds too */
function handsNow(g, M, dt) {
  const d = g.ahead_(), y = Math.atan2(d.x, d.z), n = Q().setFromAxisAngle(UP, -y); g.hands.forEach((h, i) => {
    const m = M[i], s = i ? -1 : 1, b = g.raw[h.side]?.buttons || [], o = (g.vr ? wpos(h.el.object3D) : g.handPose[i].p.clone()).sub(g.head).divideScalar(g.k), v = m.o ? o.clone().sub(m.o).divideScalar(Math.max(dt, .005)) : V(); m.o = o; if (v.length() > 14) v.set(0, 0, 0); m.v = (m.v || V()).lerp(v.applyQuaternion(n), .5); m.p = o.clone().applyQuaternion(n);
    const q = n.clone().multiply(h.el.object3D.getWorldQuaternion(Q())); m.f = V(0, 0, -1).applyQuaternion(q); m.palm = V(s * Math.sin(TUNE.handRoll), -Math.cos(TUNE.handRoll), 0).applyQuaternion(q); m.thumb = V().crossVectors(m.f, m.palm).multiplyScalar(-s); m.t = !!b[0]?.pressed; m.g = !!b[1]?.pressed; m.on = [3, 4, 5].some(j => b[j]?.touched || b[j]?.pressed); const P = m.t ? m.g ? 'fist' : 'pinch' : m.g ? 'point' : 'open'; m.was = m.pose; m.wasAge = m.age || 0; if (P !== m.pose) { m.pose = P; m.age = 0; m.used = false; m.up = ''; } else m.age += dt;
  });
}
class Signs {          // the giant is played with buttons. The hands are only watched to bang two people together
  constructor(G) { this.G = G; this.M = [{}, {}]; this.cool = 1; }
  tick(dt) {
    const G = this.G, w = G.w, M = this.M, [L, R] = M; handsNow(w.g, M, dt); this.cool -= dt; if (w.mind.on || !L.p || !R.p) return; const [a, b] = G.held; if (typeof a !== 'string' || typeof b !== 'string' || a === b) return;
    const near = R.p.clone().sub(L.p), dist = near.length(), shut = dist > .003 ? -near.divideScalar(dist).dot(R.v.clone().sub(L.v)) : 0; if (dist < .26 && shut > .6) { const m = w.at(a)?.clone(); G.held = [null, null]; w.st(a, 'lift', 0); w.st(b, 'lift', 0); w.fx('boom', [m, 3], '#ffd45a'); if (m) G.duel(a, b, m.setY(land(m.x, m.z))); }
  }
  page(p) { p.draw('book', (c, W, h) => { c.fillStyle = '#1a1028'; c.beginPath(); c.roundRect(0, 0, W, h, 30); c.fill(); c.strokeStyle = '#ffd45a'; c.lineWidth = 8; c.stroke(); c.textAlign = 'center'; c.fillStyle = '#ffd45a'; c.font = '900 50px Impact,"Arial Black",sans-serif'; c.fillText('YOUR BUTTONS', W / 2, 48, W - 40); let y = 112; for (const r of COMBO) { if (!r) { y += 22; continue; } c.textAlign = 'left'; c.font = '900 27px "Courier New",monospace'; c.fillStyle = '#fff'; c.fillText(r[0], 30, y, 340); c.fillStyle = '#ffd45a'; c.fillText(r[1], 385, y, W - 410); y += 60; } c.textAlign = 'center'; }); }
}

/* ---------- inside somebody's head ---------- */
Object.assign(HippoMind.prototype, {
  ids() { const w = this.w; return this.on ? [this.on, ...this.more].filter(id => w.P.get(id)?.st === 'in') : []; },
  apes(id) { const g = this.w.g; return id === this.w.me ? [g.bodies.ape, g.twins.ape] : [this.w.bots.get(id)?.ape || g.net.others.get(id)?.ape].filter(Boolean); },
  later(t, fn) { this.q.push({ t, fn }); },
  kill(id, k = V(0, 3, 0)) { const w = this.w; for (let i = 0; i < 4; i++) w.hit(id, w.boss ? 400 : 160, i ? V() : k, 'mind'); },
  /* a: who, then 0 left arm, 1 right arm, 2 head. Everybody sees it */
  ripped(a, by) {
    const w = this.w, g = w.g, id = [...w.P.keys()][a[0]], part = ['armL', 'armR', 'head'][a[1]], p = id !== undefined && w.at(id)?.clone(); if (!p || !part || !w.lord(by)) return; const z = w.size(id), at = p.clone().add(part === 'head' ? V(0, .05, 0) : V(0, -.25 * z, 0)); for (const [n, ape] of this.apes(id).entries()) { if (part !== 'head') sever(g, ape, part); else if (id !== w.me || n) ape.b.head.scale.setScalar(.001); if (!n) g.loose_?.add(part, ape, at, Q().random(), V((Math.random() - .5) * 2, 5, (Math.random() - .5) * 2)); }
    w.k.gush(at, 40, UP); w.k.sp.put({ p: at, s: .5, s1: 3 * z, c: '#8a0a10', t: .5, tile: SP.splat, glow: 0, a: .95 }); g.sound.splat(at); g.sound.crack(at); g.burst(at, GORE, 110, 3, UP); if (id === w.me) { g.flash(0xa01010, .8); g.say(part === 'head' ? 'YOUR HEAD CAME OFF' : 'THAT WAS YOUR ARM', 3); }
  },
  whole(id) { for (const a of this.apes(id)) { mend(a); if (a.b.head.scale.x < .01 && !a.own) a.b.head.scale.setScalar(1); } },
  rip(part) { const w = this.w; for (const id of this.ids()) { w.fx('rip', [[...w.P.keys()].indexOf(id), part]); if (part === 2) this.later(.7, () => { this.kill(id); if (id === this.on) this.end(); }); else w.hit(id, 45, V(0, 2, 0), 'arm'); } this.busy = .8; this.latch = null; w.g.hands.forEach(h => w.g.buzz(h, 1, 300)); },
  punch() { const w = this.w; this.busy = .4; for (const id of this.ids()) { const p = w.at(id); w.fx('punch', [p], '#ffffff'); w.hit(id, 16, V((Math.random() - .5) * 5, 2.5, (Math.random() - .5) * 5), 'self'); } if (!(this.said > performance.now())) this.talk(2); },
  talk(n = Math.floor(Math.random() * 10)) { this.said = performance.now() + 2200; this.busy = Math.max(this.busy || 0, .6); if (this.on) this.w.say({ do: 'word', v: `p${n}@${this.on}` }); },
  launch() { const w = this.w; this.busy = 1.4; for (const id of this.ids()) { const p = w.at(id); w.fx('boom', [p.clone().add(V(0, -.6, 0)), 2.4], '#c060ff'); w.hit(id, 8, V(0, 34, 0), 'fly'); } this.talk(9); },
  blow() { const w = this.w; this.fat = (this.fat || 1) * 1.55; this.busy = .5; if (this.fat > 3.4) return this.pop(); for (const id of this.ids()) { w.st(id, 'size', 40, Math.min(6, this.fat)); w.g.sound.tone(w.at(id), 180, .5, .5, 'triangle', 0, 420); } w.g.say(`THEY ARE FILLING UP. ${w.g.vr ? 'CLAP' : 'PRESS 8'} TO POP THEM`, 2); },
  pop() { const w = this.w; this.busy = 1; for (const id of this.ids()) { const p = w.at(id).clone(); w.fx('gore', [p]); w.fx('boom', [p, 3 * (this.fat || 1)], '#ff5ad0'); w.fx('gore', [p]); this.kill(id); } this.fat = 1; this.end(); },
  /* their own power, out of their own hand, at their own friends */
  zap(i = 1) {
    const w = this.w, d = w.from(i).d; if (this.zt > performance.now()) return .1; this.zt = performance.now() + 260; for (const id of this.ids().slice(0, 5)) { const p = this.handOf({ id, i })?.clone() || w.at(id).clone(), a = w.aim(p, d, .3, 60, id), r = w.ray(p.clone().addScaledVector(a.d, .3), a.d, 60, id), q = w.P.get(id); w.fx('beam', [p, r.p, .06 * w.size(id), .28], HERO[q.hero].hue); if (r.id && r.id !== w.me && !this.ids().includes(r.id)) w.hit(r.id, 38, a.d.clone().multiplyScalar(9).add(V(0, 3, 0)), 'beam'); else if (r.piece !== -1) w.smash(r.p, .7, 4); } w.g.buzz(w.g.hands[i], 1, 80); return .28;
  },
  everybody() { const w = this.w, me = w.g.head, L = w.folk().filter(f => f.id !== this.on && f.p.distanceTo(w.at(this.on) || me) < 34).slice(0, 20); if (this.more.length) { for (const id of this.more) w.st(id, w.boss ? 'puppet' : 'mind', 0); this.more = []; w.g.say('JUST THE ONE AGAIN', 1.5); return 1; } this.more = L.map(f => f.id); for (const f of L) { w.st(f.id, w.boss ? 'puppet' : 'mind', 45); w.fx('beam', [w.at(this.on) || me, f.p, .05, .6], '#c060ff'); } w.g.say(L.length ? `YOU ARE ALL OF THEM (${L.length + 1})` : 'NOBODY ELSE IS CLOSE', 2.5); return 1; },
  /* the giant's buttons while he plays with a puppet */
  buttons(now, was) { for (const i of [0, 1]) { if (now['t' + i] && !was['t' + i] && !now['g' + i]) this.zap(i); if (now['g' + i] && !was['g' + i] && this.got) this.squeeze(); } if (now.b && !was.b) this.everybody(); if (now.a && !was.a && !(this.busy > 0)) this.punch(); },
  moves(dt) {
    const w = this.w, g = w.g, K = g.keys; this.busy = Math.max(0, (this.busy || 0) - dt); if (!g.vr) { const n = [1, 2, 3, 4, 5, 6, 7, 8].find(i => K['Digit' + i]); if (n && n !== this.key) { if (n === 1) { if (this.got) this.squeeze(); else this.auto ||= .01; } else [0, 0, () => this.rip(2), () => this.rip(Math.random() < .5 ? 0 : 1), () => this.punch(), () => this.launch(), () => this.talk(), () => this.blow(), () => this.pop()][n](); } this.key = n; return; }
    const M = this.M, [L, R] = M; if (!w.boss) handsNow(g, M, dt); else { M[0] = w.giant.signs.M[0]; M[1] = w.giant.signs.M[1]; } if (!M[0].p || !M[1].p || this.t < .8 || this.busy > 0) return; const [l, r] = M, dist = l.p.distanceTo(r.p); void L; void R; if (this.got) return;
    if (this.latch) {          // holding on to something of theirs
      const k = this.latch; if (!M[k.by].g || k.head && !M[1 - k.by].g) { this.latch = null; return; } if (k.head) { if (Math.min(l.p.y, r.p.y) > .24) this.rip(2); } else if (k.fat) { if (dist > .55) { this.latch = null; this.blow(); } } else if (dist > .44) this.rip(k.arm); return;
    }
    const side = h => Math.abs(h.p.x) > .05 && Math.abs(h.p.x) < .30 && h.p.y > -.24 && h.p.y < .16 && h.p.z > -.16 && h.p.z < .24; if (l.g && r.g && side(l) && side(r) && l.p.x * r.p.x < 0 && dist > .16) { this.latch = { by: 0, head: 1 }; g.say('PULL UP', 1.5); g.hands.forEach(h => g.buzz(h, .7, 120)); return; }
    if (l.pose === 'fist' && r.pose === 'fist' && dist < .2) { this.latch = { by: 0, fat: 1 }; g.say('NOW PULL YOUR FISTS APART', 1.5); return; } for (const i of [0, 1]) if (M[i].g && !M[1 - i].g && M[i].age > .12 && dist < .17) { this.latch = { by: i, arm: 1 - i }; g.say('PULL', 1.2); g.buzz(g.hands[i], .7, 120); return; }
    if (l.pose === 'open' && r.pose === 'open' && dist < .2 && this.fat > 1.2 && l.v.clone().sub(r.v).length() > 1) return this.pop(); if (!l.g && !r.g && l.p.y > .12 && r.p.y > .12 && l.v.y > 1 && r.v.y > 1) return this.launch();
    for (const h of M) { const d = h.p.distanceTo(V(0, -.05, .10)); if (h.pose === 'fist' && d < .24 && h.v.length() > 1.5 && (h === l ? r : l).p.distanceTo(V(0, -.05, .10)) > .3) return this.punch(); if (h.pose === 'open' && h.p.distanceTo(V(0, -.10, .13)) < .17 && h.v.length() < .5) { this.mouth = (this.mouth || 0) + dt; if (this.mouth > .5) { this.mouth = 0; if (!(this.said > performance.now())) this.talk(); this.busy = 1.6; return; } } }
  }
});
