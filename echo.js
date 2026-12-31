/* What the Butler sees: nothing, until something makes a sound. Every noise sends out a ring, and the ring lights up what it passes. Only on his own screen. */
class Echo {
  constructor(m) {
    this.m = m; const g = this.g = m.g, n = 10; this.L = []; this.hot = new Map(); this.was = new Map(); this.R = Array.from({ length: n }, () => new T.Vector4(0, -99, 0, 0)); this.C = Array.from({ length: n }, () => new T.Vector4()); this.hidden = new Map(); this.mine = new Set(); this.scan = 0;
    this.M = new T.ShaderMaterial({ uniforms: { R: { value: this.R }, C: { value: this.C }, who: { value: new T.Vector2() } }, side: T.DoubleSide,
      vertexShader: '#include <common>\n#include <skinning_pars_vertex>\nvarying vec3 w; void main(){\n#include <skinbase_vertex>\n#include <begin_vertex>\n#include <skinning_vertex>\nvec4 q = vec4(transformed, 1.);\n#ifdef USE_INSTANCING\nq = instanceMatrix * q;\n#endif\nq = modelMatrix * q; w = q.xyz; gl_Position = projectionMatrix * viewMatrix * q; }',
      fragmentShader: `uniform vec4 R[${n}], C[${n}]; uniform vec2 who; varying vec3 w; void main(){
        vec3 n = normalize(cross(dFdx(w), dFdy(w))), e = normalize(cameraPosition - w), a = abs(n); float f = 1. - abs(dot(n, e)), far = distance(cameraPosition, w);
        vec2 uv = (a.y > .6 ? w.xz : a.x > a.z ? w.zy : w.xy) * 2., fw = fwidth(uv) * 1.3, g = abs(fract(uv) - .5); vec2 l2 = smoothstep(vec2(.5) - fw - .02, vec2(.5) - fw * .2, g); float ln = max(l2.x, l2.y) * clamp(1.4 - max(fw.x, fw.y) * 4., 0., 1.);
        float t = .13 + .10 * a.x + .05 * a.y + .75 * f * f * f + .55 * ln; vec3 c = vec3(0.);
        for (int i = 0; i < ${n}; i++) { if (C[i].a < .01) continue; float d = distance(w, R[i].xyz), x = R[i].w - d; if (x > 0.) c += C[i].rgb * C[i].a * t * (exp(-x * 5.) * 2.6 + exp(-x * .75) * .55); }
        if (who.x > 1.5) c = max(c, vec3(.30, .34, .42) * (.10 + .8 * f * f)); else if (who.x > .5) c = max(c, vec3(1., .07, .04) * who.y * (.55 + .6 * f));
        gl_FragColor = vec4(c, 1.); }` });
    this.on = false; const E = this, tri = new T.PlaneGeometry(.0001, .0001), mk = tr => { const o = new T.Mesh(tri, new T.MeshBasicMaterial({ color: 0, transparent: tr, opacity: tr ? 0 : 1, depthWrite: false, depthTest: false })); o.frustumCulled = false; o.renderOrder = 1e9; o.onAfterRender = () => { E.on = tr; }; g.scene.add(o); return o; }; this.ends = [mk(false), mk(true)];          // solid things get the black coat, writing in the air stays as it is
    this.oldRender = g.scene.onBeforeRender; g.scene.onBeforeRender = () => { E.on = true; }; Object.defineProperty(g.scene, 'overrideMaterial', { configurable: true, get: () => E.on ? E.M : null, set() {} }); this.bg = g.scene.background; g.scene.background = new T.Color(0);
    /* whatever can be heard sends out a ring */
    const S = g.sound; for (const k of ['thud', 'tone', 'growl']) { const f = S[k]; S[k] = (p, ...a) => { if (p?.isVector3) E.noise(p, k === 'thud' ? a[0] : k === 'tone' ? a[1] * 1.6 : a[0]); return f.call(S, p, ...a); }; }
  }
  noise(p, vol) { if (!(vol > .3)) return; const d = p.distanceTo(this.g.head); if (d > 24) return; this.ring(p, Math.min(9, 1.6 + vol * 1.5), Math.min(1, .3 + vol * .16)); }
  /* where, how far, how bright, how fast. bell: only shows who moves */
  ring(p, far, k = 1, v = 6.5, bell = 0, col) {
    for (const r of this.L) if (!r.bell && r.r < 1.3 && r.p.distanceTo(p) < 1.1) { r.far = Math.max(r.far, far); r.k = Math.max(r.k, k); return; } if (this.L.length >= this.R.length) { const w = this.L.filter(r => !r.bell).sort((a, b) => a.k * (1 - a.r / a.far) - b.k * (1 - b.r / b.far))[0]; if (!w || !bell && w.k * (1 - w.r / w.far) > k) return; this.L.splice(this.L.indexOf(w), 1); }
    this.L.push({ p: p.clone(), far, k, v, bell, r: .05, met: new Set(), c: col || (bell ? [1, .86, .5] : [.72, .84, 1]) });
  }
  tick(dt) {
    const g = this.g, m = this.m, now = performance.now(), prey = m.prey(); if (m.grip) { const h = m.hang(); if (h) prey.push([m.grip.id, h.p]); }
    /* his own steps, everybody's feet and voices */
    const pace = m.brute?.pace || 0; if ((this.step = (this.step || 0) + dt * pace) > 1.5) { this.step = 0; this.ring(V(g.head.x, m.brute.base + .1, g.head.z), 5.5, .75); }
    for (const [id, p] of prey) { const w = this.was.get(id) || { p: p.clone(), v: 0, t: 0 }; this.was.set(id, w); const v = Math.min(12, p.distanceTo(w.p) / Math.max(dt, .004)); w.v += (v - w.v) * Math.min(1, dt * 6); w.p.copy(p); w.t -= dt; if (w.v > 1.9 && w.t < 0) { w.t = .38; this.ring(p, Math.min(9, 2 + w.v * 1.1), Math.min(1, .35 + w.v * .1)); } const o = g.net.others.get(id); if (o && now - (o.spoke || 0) < 160 && o.loud > .12 && !(o.said_ > now)) { o.said_ = now + 320; this.ring(p, 4 + o.loud * 9, .5 + o.loud * .5); this.hot.set(id, 1); } }
    const D = m.dining; if (D && (this.tb = (this.tb || 0) - dt) < 0) { this.tb = m.grip ? 2.2 : 7; this.ring(D.at.clone().setY(1), m.grip ? 22 : 8, .8, 9, 0, [1, .72, .25]); }
    this.L = this.L.filter(r => (r.r += r.v * dt) < r.far * 1.25); this.R.forEach((q, i) => { const r = this.L[i]; if (!r) { this.C[i].w = 0; return; } q.set(r.p.x, r.p.y, r.p.z, r.r); this.C[i].set(...r.c, r.k * Math.min(1, Math.max(0, 1.25 - r.r / r.far) * 1.6)); for (const [id, p] of prey) if (!r.met.has(id) && p.distanceTo(r.p) < Math.min(r.r, r.far)) { r.met.add(id); if (!r.bell || this.was.get(id)?.v > .22) this.hot.set(id, 1); if (r.bell && this.was.get(id)?.v > .22) g.sound.tone(null, 300, .1, .12, 'square', 0, 200); } });
    for (const [id, h] of this.hot) h - dt / 1.6 > 0 ? this.hot.set(id, h - dt / 1.6) : this.hot.delete(id); if ((this.scan -= dt) < 0) { this.scan = .4; this.look(prey); }
  }
  /* see-through things would shine in the dark: they are left out. Bodies get their own colour */
  look(prey) {
    const g = this.g, skip = new Set([g.rig, ...this.ends, this.m.brute?.f.root]); const go = o => { if (skip.has(o)) return; const M = o.material; if (M && !this.hidden.has(o) && (o.isPoints || o.isSprite || o.isLine || (Array.isArray(M) ? M[0] : M).transparent)) { this.hidden.set(o, o.layers.mask); o.layers.mask = 0; } for (const c of o.children) go(c); }; g.scene.children.forEach(go); for (const o of this.hidden.keys()) if (!o.parent) this.hidden.delete(o);
    const own = (o, id) => { if (o.who_ === id) return; o.who_ = id; this.mine.add(o); const E = this, U = this.M.uniforms.who.value; o.onBeforeRender = (r, s, c, G, m) => { if (m !== E.M) return; U.set(id ? 1 : 2, id ? E.hot.get(id) || 0 : 1); m.uniformsNeedUpdate = true; }; o.onAfterRender = (r, s, c, G, m) => { if (m !== E.M) return; U.set(0, 0); m.uniformsNeedUpdate = true; }; };
    for (const [id] of prey) this.m.apeOf(id)?.root.traverse(o => { if (o.isMesh) own(o, id); }); this.m.brute?.f.root.traverse(o => { if (o.isMesh) own(o, 0); });
  }
  drop() { const g = this.g; for (const k of ['thud', 'tone', 'growl']) delete g.sound[k]; delete g.scene.overrideMaterial; g.scene.overrideMaterial = null; g.scene.onBeforeRender = this.oldRender; g.scene.background = this.bg; for (const [o, k] of this.hidden) o.layers.mask = k; for (const o of this.mine) { delete o.onBeforeRender; delete o.onAfterRender; delete o.who_; } this.ends.forEach(o => { o.removeFromParent(); o.material.dispose(); }); this.M.dispose(); }
}
