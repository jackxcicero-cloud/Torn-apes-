/* Learning to move. A coach stands next to a sign in the lobby and does every move; you copy it. New players get it by itself, the button starts it again. */
const LESSONS = [
  { vr: ['WALK', 'PUT A HAND ON THE FLOOR AND PUSH BACK'], pc: ['WALK', 'PRESS W A S D'], do: 'walk', need: 3 },
  { vr: ['JUMP', 'SLAM BOTH HANDS DOWN AT THE FLOOR'], pc: ['JUMP', 'PRESS SPACE'], do: 'jump', need: 1 },
  { vr: ['TURN', 'PUSH THE RIGHT STICK SIDEWAYS'], pc: ['LOOK AROUND', 'HOLD THE MOUSE AND DRAG'], do: 'turn', need: .6 },
  { vr: ['PLAY', 'WALK INTO A GLOWING DOOR. HOLD B OR Y TO COME BACK'], pc: ['PLAY', 'WALK INTO A GLOWING DOOR. PRESS L TO COME BACK'], do: 'wave', need: 9 }];
class Learn {
  constructor(g) {
    this.g = g; this.at = V(2.1, 0, .9); this.yaw = Math.atan2(LOBBY_START.x - this.at.x, LOBBY_START.z - this.at.z); const root = this.root = new T.Group(); root.position.copy(this.at); root.rotation.y = this.yaw; g.areas.lobby.group.add(root);
    this.sign = panel(1.5, .56, 1024); this.sign.mesh.position.set(0, 1.62, 0); this.key = panel(.62, .17, 512); this.key.mesh.position.set(0, .82, .25); root.add(this.sign.mesh, this.key.mesh); root.updateMatrixWorld(true);
    g.things.add(this.btn = { p: wpos(this.key.mesh), r: .2, area: 'lobby', fn: () => { if (g.mode) return; g.sound.click?.(this.btn.p); this.i === undefined ? this.begin() : this.end(); } }); this.sign.mesh.visible = false; this.draw(); if (!g.store.learnt && !Object.keys(g.store).some(k => k.startsWith('best_'))) this.begin();
  }
  begin() { const g = this.g; if (!this.ape) { const a = this.ape = new Ape(g.tpl.lite); a.order(3); a.color([9, 6, 1]); a.cull(); this.root.parent.add(a.root); this.ape.env(g.probe(this.at)); } this.i = 0; this.open(); }
  open() { this.got = 0; this.nice = 0; this.t = 0; this.was = null; this.sign.mesh.visible = this.ape.root.visible = true; this.draw(); }
  end() { const g = this.g; this.i = undefined; this.sign.mesh.visible = false; if (this.ape) this.ape.root.visible = false; g.store.learnt = 1; g.save(); this.draw(); }
  draw() {
    const on = this.i !== undefined, L = on && LESSONS[this.i][this.g.vr ? 'vr' : 'pc'], text = (c, t, x, y, w, col, k) => { c.lineWidth = k; c.strokeStyle = '#1a0f08'; c.strokeText(t, x, y, w); c.fillStyle = col; c.fillText(t, x, y, w); };
    this.key.draw(on, (c, w, h) => { c.fillStyle = on ? '#5a2018' : '#1e5a36'; c.beginPath(); c.roundRect(6, 6, w - 12, h - 12, 40); c.fill(); c.font = '900 76px Impact,"Arial Black",sans-serif'; text(c, on ? 'SKIP' : 'HOW TO PLAY', w / 2, h / 2 + 4, w - 60, '#fff', 12); });
    if (on) this.sign.draw(L.join() + !!this.nice, (c, w, h) => { c.fillStyle = '#120c08d8'; c.beginPath(); c.roundRect(4, 4, w - 8, h - 8, 50); c.fill(); c.font = '900 150px Impact,"Arial Black",sans-serif'; text(c, this.nice ? 'NICE!' : L[0], w / 2, h * .38, w - 80, this.nice ? '#8dffb5' : '#ffd76a', 14); c.font = '900 58px Impact,"Arial Black",sans-serif'; const q = L[1].split('. '); q.forEach((x, i) => text(c, x, w / 2, h * (q.length > 1 ? .68 + i * .19 : .76), w - 70, '#fff', 10)); });
  }
  /* did you do it? */
  check(dt) {
    const g = this.g, D = LESSONS[this.i], y = g.rig.rotation.y, h = g.head, o = this.was; this.was = { h: h.clone(), y }; if (!o || this.nice) return; const d = Math.hypot(h.x - o.h.x, h.z - o.h.z);
    if (D.do === 'walk' && d < .5) this.got += d; if (D.do === 'jump' && g.vel.y > 1.6) this.got = 1; if (D.do === 'turn') this.got += Math.abs(Math.atan2(Math.sin(y - o.y), Math.cos(y - o.y))); if (D.do === 'wave') this.got += dt;
    if (this.got >= D.need) { this.nice = 1.3; g.sound.chime(); this.draw(); }
  }
  tick(dt) {
    if (this.i === undefined) return; const g = this.g; this.t += dt; if (g.vr !== this.vr_) { this.vr_ = g.vr; this.draw(); } if (g.head.distanceTo(this.at) < 9) this.check(dt);
    if (this.nice && (this.nice -= dt) <= 0) { if (++this.i >= LESSONS.length) return this.end(); this.open(); }
    /* the coach */
    const D = LESSONS[this.i].do, t = this.t, T_ = D === 'jump' ? 1.7 : 1.15, u = t % T_ / T_, side = V(Math.cos(this.yaw), 0, -Math.sin(this.yaw)), out = V(Math.sin(this.yaw), 0, Math.cos(this.yaw)); let yaw = this.yaw, y = .56, off = 0, reach;
    const sm = x => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); };
    if (D === 'walk') { const push = u < .55; off = Math.sin(t / 2.3) * .12; y = .56 + (push ? .03 * Math.sin(u / .55 * Math.PI) : 0); reach = (s, F, Lf, p) => { const f = push ? .32 - .55 * u / .55 : -.23 + .55 * sm((u - .55) / .45), h = push ? .05 : .05 + .22 * Math.sin((u - .55) / .45 * Math.PI); return p.addScaledVector(F, f).addScaledVector(Lf, s * .2).setY(h); }; }
    else if (D === 'jump') { const a = u < .4 ? 0 : (u - .4) / .6, air = a * (1 - a) * 4; y = .56 + air * .5 - (u < .4 && u > .28 ? .06 : 0); reach = (s, F, Lf, p) => p.addScaledVector(F, .2).addScaledVector(Lf, s * .24).setY(u < .28 ? .05 + .75 * sm(u / .22) : u < .4 ? .05 + .75 * (1 - sm((u - .28) / .1)) : Math.max(.05, y - .5)); }
    else if (D === 'turn') yaw += Math.floor(t / .7) * Math.PI / 4; else yaw = this.yaw;
    const at = this.at.clone().addScaledVector(side, 1.15).addScaledVector(out, .1 + off).setY(y), F = V(Math.sin(yaw), 0, Math.cos(yaw)), A = this.ape;
    A.stand(at, F, (S, s, f, Lf) => { if (D === 'wave' && s < 0) return { p: at.clone().addScaledVector(Lf, s * (.3 + .1 * Math.sin(t * 7))).addScaledVector(f, .12).setY(y + .22), q: handQuat(S, UP, f.clone()) }; return reach ? { p: reach(s, f, Lf, at.clone()), q: handQuat(S, f, UP) } : A.idleHand(at, S, s, f, Lf, 0, 1); });
  }
}
