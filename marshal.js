/* The Marshal: a skin from a friend's drawing. He holds a real gun (the slide, trigger and hammer move, shells fly out), and he can fly through walls.
   Left stick click: fly and walk through walls. Right stick click: put the gun away or take it out. On a computer: N, T, and V to shoot. */
const GUN_TILT = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), -.78);          // a controller is held tilted: the barrel points where you point
class Marshal {
  constructor(g) { this.g = g; this.guns = new Map(); this.fx = []; this.shells = []; this.bleed = []; this.hp = 100; this.away = false; this.was = {}; }
  async load() {
    if (this.asked) return; this.asked = true; const s = (await this.g.glb_('blaster.glb')).scene; s.updateMatrixWorld(true); s.traverse(o => { if (o.isMesh) o.material.envMap = this.g.areas.lobby.probes[0].t; }); this.src = s; this.shellG = s.getObjectByName('shell');
    const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'); x.translate(64, 64); for (let i = 0; i < 11; i++) { x.rotate(.571); const l = 34 + (i * 37 % 29), q = x.createLinearGradient(0, 0, l, 0); q.addColorStop(0, '#fffbe0'); q.addColorStop(.45, 'rgba(255,190,70,.9)'); q.addColorStop(1, 'rgba(255,90,10,0)'); x.fillStyle = q; x.beginPath(); x.moveTo(0, -9); x.quadraticCurveTo(l * .5, -5, l, 0); x.quadraticCurveTo(l * .5, 5, 0, 9); x.fill(); }
    this.flashM = new T.MeshBasicMaterial({ map: new T.CanvasTexture(c), transparent: true, blending: T.AdditiveBlending, depthWrite: false, side: T.DoubleSide }); this.line = new T.CylinderGeometry(.006, .006, 1, 6, 1, true).rotateX(Math.PI / 2); this.lineM = new T.MeshBasicMaterial({ color: 0xffd890, transparent: true, blending: T.AdditiveBlending, depthWrite: false });
  }
  get on() { const g = this.g; return g.me === g.bodies.ape && g.me.kind === 'marshal' && !g.ghost; }
  get flying() { return !!this.fly_ && this.on && !this.g.freeze && this.g.k === 1; }
  toggle() {
    const g = this.g; if (!this.fly_) { this.safe = g.head.clone(); this.fly_ = true; g.vel.set(0, 0, 0); g.say(g.vr ? 'FLYING. LEFT STICK MOVES YOU. WALLS CANNOT STOP YOU' : 'W A S D, SPACE UP, SHIFT DOWN. WALLS CANNOT STOP YOU', 3); g.sound.tone(null, 300, .4, .4, 'sine', 0, 700); return; }
    this.fly_ = false; g.vel.set(0, 0, 0); const p = g.head.clone(); for (let i = 0; i < 6; i++) World.pushOut(p, .2); const q = p.clone(); if (p.distanceTo(g.head) > 1 || World.pushOut(q, .16) && q.distanceTo(p) > .05) { p.copy(this.safe); g.fadeOut = .6; } g.rig.position.add(p.sub(wpos(g.cam))); g.rig.updateMatrixWorld(true); g.lastHead = null; g.hands.forEach(h => { h.last = null; }); g.say('NO MORE FLYING', 1.5); g.sound.tone(null, 700, .4, .4, 'sine', 0, 250);
  }
  /* moves you with nothing in the way. true: the game skips its own walls and floors */
  move(dt) {
    const g = this.g, h = wpos(g.cam); g.rig.position.addScaledVector(g.vel, dt); const to = h.clone().addScaledVector(g.vel, dt), L = g.limit - .5, c = V(Math.max(-L, Math.min(L, to.x)), Math.max(World.deep ? -5 : .25, Math.min(60, to.y)), Math.max(-L, Math.min(L, to.z))); g.rig.position.add(c.sub(to)); g.rig.updateMatrixWorld(true); g.lastHead = null; g.strokes = []; g.hist = []; g.phase = 0;
    for (const o of g.hands) { const p = wpos(o.el.object3D); o.touch = false; o.goal = null; o.last = null; if (g.vr && g.pad[o.side]) o.pos.copy(p); o.flow = V(); }
  }
  /* the gun in somebody's right hand. The hand bones run along the fingers, so it is fitted on the body standing with its arms out */
  gun(a) {
    let q = this.guns.get(a); if (q || !this.src) return q; const o = this.src.clone(true), at = new T.Group(), m = new T.Matrix4().makeBasis(V(0, 1, 0), V(0, 0, 1), V(1, 0, 0)).setPosition(-.838, -.292, .012).premultiply(a.rest.handR.inv); m.decompose(at.position, at.quaternion, at.scale); at.add(o); a.b.handR.add(at); const P = n => o.getObjectByName(n); P('shell').visible = false; const flash = new T.Group(); for (let i = 0; i < 3; i++) { const f = new T.Mesh(new T.PlaneGeometry(.30, .30), this.flashM); if (i) { f.rotation.y = Math.PI / 2; f.rotation.order = 'ZYX'; f.rotation.z = i * 1.57; f.position.z = -.09; f.scale.set(1.2, .7, 1); } flash.add(f); } flash.position.set(0, .082, -.19); flash.visible = false; o.add(flash);
    o.traverse(r => { if (r.isMesh) { r.frustumCulled = false; r.renderOrder = a.ord || 0; } }); q = { a, at, o, slide: P('slide'), trig: P('trigger'), ham: P('hammer'), flash, k: 0, t: 0, pull: 0 }; q.z0 = q.slide.position.z; this.guns.set(a, q); return q;
  }
  drop(a) { const q = this.guns.get(a); if (q) { q.at.removeFromParent(); this.guns.delete(a); } }
  /* where the barrel ends and where it points */
  aim(q) { q.o.updateWorldMatrix(true, false); const o = V(0, .082, -.185).applyMatrix4(q.o.matrixWorld), d = V(0, 0, -1).transformDirection(q.o.matrixWorld); return { o, d }; }
  shoot() {
    const g = this.g, q = this.guns.get(g.me); if (!q || this.cool > 0) return; this.cool = .16; let { o, d } = this.aim(q); if (!g.vr) { d = g.ahead_(); } const end = World.sweep(o, o.clone().addScaledVector(d, 60), .02), far = end.p.distanceTo(o); let hit = null, best = far;
    for (const [id, w] of g.net.others) { if (!w.p || !w.ape.root.visible || w.area !== g.place_()) continue; for (const [y, r, head] of [[.03, .20, 1], [-.28, .22, 0], [-.50, .22, 0]]) { const c = w.p.clone().add(V(0, y, 0)).sub(o), t = c.dot(d); if (t > 0 && t < best && c.addScaledVector(d, -t).length() < r) { best = t; hit = { id, head }; } } }
    const p = o.clone().addScaledVector(d, best), R = v => Math.round(v * 100) / 100; this.show(g.me, o, p, hit?.id, hit?.head, end.hit && !hit ? 1 : 0); if (g.net.room) g.net.say({ t: 'gun', k: 'shot', a: [o.x, o.y, o.z, p.x, p.y, p.z].map(R), id: hit?.id || '', h: hit?.head ? 1 : 0, w: end.hit && !hit ? 1 : 0 }); g.buzz(g.hands[1], 1, 90);
  }
  /* what everybody sees */
  show(ape, o, p, id, head, wall) {
    const g = this.g, S = g.sound, q = this.guns.get(ape), d = p.clone().sub(o), l = d.length(); if (l < .01) return; d.divideScalar(l); S.thud(o, 9, 150, .28); S.thud(o, 6, 1900, .10, 'bandpass'); S.thud(o, 2.5, 500, .7, 'lowpass', .05);
    if (q) { q.k = 1; q.t = .05; q.flash.rotation.z = Math.random() * 6; const s = this.shellG.clone(); s.visible = true; g.scene.add(s); s.position.copy(o).addScaledVector(d, -.12); const side = V().crossVectors(d, UP).normalize(); this.shells.push({ s, v: side.multiplyScalar(1.2 + Math.random()).add(V(0, 1.8 + Math.random(), 0)), t: 3, n: 0 }); if (this.shells.length > 20) this.shells.shift().s.removeFromParent(); }
    const m = new T.Mesh(this.line, this.lineM); m.position.copy(o); m.lookAt(p); m.position.addScaledVector(d, l / 2); m.scale.set(1, 1, l); g.scene.add(m); this.fx.push({ m, t: .06 });
    if (id) { const w = id === g.net.id ? null : g.net.others.get(id), v = w?.ape || g.me; g.burst(p, GORE, 60, 2.4, d); S.splat(p); const back = World.sweep(p, p.clone().addScaledVector(d, 2.5).add(V(0, -.5, 0)), .03); if (back.hit) g.gore?.splat(back.p, d.clone().negate(), 1.4); this.bleed.push({ id, t: 6, n: 0, off: p.clone().sub(w ? w.p || p : g.head) }); if (this.bleed.length > 12) this.bleed.shift(); if (id === g.net.id) this.hurt(head, d); void v; }
    else if (wall) { S.thud(p, 1.6, 2600, .06, 'bandpass'); g.burst(p, [0x8a8278, 0xc8bfae, 0xffd890], 14, 1.6, d.clone().negate()); }
  }
  hurt(head, d) {
    const g = this.g; g.flash(0xa01010, .5); g.buzzAll(1, 250); if (!g.freeze) { g.vel.add(d.clone().setY(.25).multiplyScalar(2.2)); g.lift_ = .2; } if (g.mode || this.dead > 0) return; this.hp -= head ? 100 : 34; this.calm = 6; if (this.hp > 0) return; this.hp = 100; this.dead = 2.6; g.net.say({ t: 'gun', k: 'down' }); this.fall(g.net.id, 1); g.say('YOU GOT SHOT', 2.5); g.flash(0x700000, 1);
  }
  fall(id, mine) { const g = this.g, w = mine ? null : g.net.others.get(id), a = mine ? g.me : w?.ape, p = (mine ? g.head : w?.p)?.clone(); if (!a || !p) return; g.burst(p, GORE, 160, 3.2); g.sound.splat(p); g.sound.crack(p); for (let i = 0; i < 4; i++) g.gore?.splat(V(p.x + Math.random() * 1.6 - .8, World.floor(p, .1) + .004, p.z + Math.random() * 1.6 - .8), UP, 1.2 + Math.random()); for (const [k, s] of [['armL', 1], ['armR', -1], ['head', 0]]) g.loose_?.add(k, a, p.clone().add(V(s * .2, s ? -.25 : 0, 0)), Q().random(), V(s * 2 + Math.random() - .5, 2.4, Math.random() * 2 - 1)); if (w) { w.gone = performance.now() + 2600; } }
  heard(d) {
    const g = this.g, w = g.net.others.get(d.by); if (!w) return; if (d.k === 'out') w.gunOff = !d.on; else if (d.k === 'down') this.fall(d.by); else if (d.k === 'shot' && w.area === g.place_()) this.show(w.ape, V(...d.a.slice(0, 3)), V(...d.a.slice(3)), d.id, d.h, d.w);
  }
  tick(dt) {
    const g = this.g, L = g.raw?.left?.buttons, R = g.raw?.right?.buttons, K = g.keys, now = { fly: g.vr ? !!L?.[3]?.pressed : !!K.KeyN, gun: g.vr ? !!R?.[3]?.pressed : !!K.KeyT, fire: g.vr ? (R?.[0]?.value || 0) > .6 : !!K.KeyV }, was = this.was, on = this.on; this.was = now; this.cool = Math.max(0, (this.cool || 0) - dt);
    if (on) {
      this.load(); if (!this.told && g.areaName === 'lobby') { this.told = 1; g.say(g.vr ? 'TRIGGER SHOOTS. CLICK THE LEFT STICK TO FLY THROUGH WALLS' : 'V SHOOTS. N FLIES THROUGH WALLS', 6); } if (g.mode !== this.mode_) { this.mode_ = g.mode; this.set(!!g.mode); this.fly_ = false; }
      if (now.fly && !was.fly && !g.freeze && g.k === 1) this.toggle(); if (now.gun && !was.gun) this.set(!this.away); if (now.fire && !was.fire && !this.away && !g.mods.open && !(this.dead > 0)) this.shoot();
    } else if (this.fly_) this.fly_ = false;
    const want = new Map(); if (on && !this.away && this.src) { want.set(g.bodies.ape, now.fire ? 1 : g.vr ? R?.[0]?.value || 0 : 0); want.set(g.twins.ape, 0); } for (const w of g.net.others.values()) if (w.ape.kind === 'marshal') { this.load(); if (!w.gunOff && this.src) want.set(w.ape, 0); }
    for (const a of [...this.guns.keys()]) if (!want.has(a)) this.drop(a); for (const [a, pull] of want) {
      const q = this.gun(a); q.k = Math.max(0, q.k - dt * 7); q.t -= dt; q.flash.visible = q.t > 0; const p = a === g.twins.ape ? this.guns.get(g.bodies.ape)?.pull || 0 : Math.max(pull, q.k); q.pull = p; q.trig.rotation.x = -.42 * p; q.ham.rotation.x = q.k > 0 ? .1 : .75 * p; q.slide.position.z = q.z0 + .036 * Math.sin(Math.min(1, q.k) * Math.PI) * (q.k > 0 ? 1 : 0); q.o.rotation.x = .20 * q.k * q.k; q.o.position.z = .025 * q.k; a.curl('R', .42 + .28 * p, .86, 1);
    }
    if (this.dead > 0 && (this.dead -= dt) <= 0 && !g.mode) { g.place(); g.vel.set(0, 0, 0); g.fadeOut = 1; } if (this.hp < 100 && (this.calm -= dt) < 0) this.hp = 100;
    for (const [, w] of g.net.others) if (w.gone > performance.now()) w.ape.root.visible = w.tag.mesh.visible = false;
    for (const f of this.fx) if ((f.t -= dt) <= 0) f.m.removeFromParent(); this.fx = this.fx.filter(f => f.t > 0);
    for (const s of this.shells) { s.t -= dt; const f = World.floor(s.s.position, .1) + .006; s.v.y -= 9.8 * dt; s.s.position.addScaledVector(s.v, dt); if (s.s.position.y < f) { s.s.position.y = f; if (s.n++ < 3) g.sound.tone(s.s.position, 3200 + Math.random() * 900, .12, .07, 'triangle'); s.v.multiplyScalar(.4).y *= -1; } else { s.s.rotation.x += dt * 14; s.s.rotation.y += dt * 9; } if (s.t <= 0) s.s.removeFromParent(); } this.shells = this.shells.filter(s => s.t > 0);
    for (const b of this.bleed) { b.t -= dt; if ((b.n -= dt) > 0) continue; b.n = .22; const h = b.id === g.net.id ? g.head : g.net.others.get(b.id)?.p; if (!h) { b.t = 0; continue; } const p = h.clone().add(b.off); g.burst(p, GORE, 5, .7); if (Math.random() < .5) g.gore?.splat(V(p.x + Math.random() * .2 - .1, World.floor(p, .1) + .004, p.z + Math.random() * .2 - .1), UP, .35 + Math.random() * .3); } this.bleed = this.bleed.filter(b => b.t > 0);
  }
  set(away) { this.away = away; this.g.sound.lock?.(this.g.head); if (this.g.net.room) this.g.net.say({ t: 'gun', k: 'out', on: away ? 0 : 1 }); }
}
/* The sign over somebody's head: gold for the owner, green for moderators. The Marshal has the orange one from his drawing, with the crown */
function roleSign(o, p) {
  const k = p.role === 'owner' ? 'owner' : p.role === 'mod' ? p.hats?.skin === 'marshal' ? 'marshal' : 'mod' : ''; if (o.signK === k) return; o.signK = k; if (!k) { if (o.badge) o.badge.mesh.visible = false; return; } if (!o.badge) { o.badge = panel(.62, .25, 768); o.badge.mesh.position.set(0, .175, .002); o.tag.mesh.add(o.badge.mesh); } o.badge.mesh.visible = true;
  o.badge.draw(k, (c, w, h) => { const [a, b, ink] = { owner: ['#ffe680', '#e0a010', '#3a2400'], mod: ['#7dff9a', '#1f9d45', '#04240f'], marshal: ['#ee9a2e', '#ee9a2e', '#0d0b0b'] }[k], g = c.createLinearGradient(0, h * .36, 0, h * .96), y = h * .66; g.addColorStop(0, a); g.addColorStop(1, b); c.lineJoin = 'round'; c.lineWidth = 13; c.strokeStyle = ink; if (k === 'marshal') { c.fillStyle = b; c.beginPath(); [[-62, 0], [-70, -78], [-34, -40], [-12, -92], [14, -42], [48, -88], [60, 0]].forEach(([x, z], i) => c[i ? 'lineTo' : 'moveTo'](w / 2 + x, y - h * .27 + z)); c.closePath(); c.fill(); c.stroke(); } c.fillStyle = g; c.beginPath(); c.ellipse(w / 2, y, w * .47, h * .285, 0, 0, 7); c.fill(); c.stroke(); c.fillStyle = ink; c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = '900 88px "Arial Black",Impact,sans-serif'; c.fillText(k === 'owner' ? 'OWNER' : 'MODERATOR', w / 2, y + 4, w * .80); });
}
