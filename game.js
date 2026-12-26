/* Grubby VR: loads the places, moves the player, runs the lobby and hands over to the game modes. */
const PORTALS = [
  { name: 'BE THE MONSTER', sub: '1 MONSTER, 20 RUNNERS', mode: BeMonster }, { name: 'LOCK THE DOORS', sub: 'SURVIVE UNTIL MORNING', mode: LockDoors },
  { name: 'NIGHT SCHOOL', sub: 'CHEAT ON THE TEST', mode: NightSchool },
  { name: 'BROKEN CARNIVAL', sub: 'WIN 3 TICKETS TO GET OUT', mode: Carnival }, { name: 'STITCHED', sub: 'DO NOT LEAVE YOUR FRIEND', mode: Stitched }];
const HATS = { beanie: 'hat', crown: 'hat', tophat: 'hat', party: 'hat', banana: 'hat', headphones: 'hat', shades: 'face', bowtie: 'neck', computer: 'hat' };
const HAT_NAMES = { beanie: 'BEANIE', crown: 'CROWN', tophat: 'TOP HAT', party: 'PARTY HAT', banana: 'BANANA HAT', headphones: 'HEADPHONES', shades: 'SHADES', bowtie: 'BOW TIE', computer: 'COMPUTER' };
const MILK = ['milka', 'milkb', 'milkc', 'milkd', 'milke'];              // the milk carton body, one per missing face
const MISSING = [['THE CANDY MAN', 'LAST SEEN: A WHITE VAN'], ['THE BUTCHER', 'LAST SEEN: BEHIND YOU'], ['THE TEACHER', 'LAST SEEN: 1959'], ['THE MONSTER', 'LAST SEEN: YOUR CLOSET'], ['THE CLOWN', 'LAST SEEN: WITH YOUR EAR']];
const LOBBY_START = V(0, .8, 3.4);

/* Every picture that is in the headset's memory right now. Letting one go is always safe: it comes back by itself if something still shows it. */
const ONCARD = new Set(); { const P = T.Texture.prototype, on = P.addEventListener, off = P.dispose; P.addEventListener = function (k, f) { if (k === 'dispose' && !this.isRenderTargetTexture) ONCARD.add(this); return on.call(this, k, f); }; P.dispose = function () { ONCARD.delete(this); return off.call(this); }; }
AFRAME.registerComponent('torn-apes', {
  init() {
    this.scene = this.el.object3D; this.rig = document.getElementById('rig').object3D; this.cam = document.getElementById('cam').object3D; this.info = document.getElementById('info');
    this.hands = ['left', 'right'].map((side, i) => ({ side, S: i ? 'R' : 'L', el: document.getElementById(side), pos: V(), last: null, touch: false }));
    this.handPose = [0, 1].map(() => ({ p: V(), q: Q() })); this.vel = V(); this.hist = []; this.sound = new Sound(); this.keys = {}; this.head = V(); this.k = 1; this.speed = 1; this.flicker = 0; this.boost = 1; this.motion = 0; this.things = new Set(); this.parts2 = []; this.pad = {};
    try { this.store = JSON.parse(localStorage.tornApes || '{}'); } catch (e) { this.store = {}; }
    this.profile = this.store.profile || { name: 'GRUB' + Math.floor(1000 + Math.random() * 9000), color: null, hats: {} }; this.profile.name = String(this.profile.name).replace(/^APE(?=\d{4}$)/, 'GRUB'); if (!this.store.tvall && this.profile.hats?.hat === 'computer') this.profile.hats.hat = ''; this.settings = Object.assign({ smooth: false, turn: 5, volume: 8, mic: false, publicVoice: false, copy: true }, this.store.settings); this.settings.mic = false; this.sound.vol = this.settings.volume / 9;
    addEventListener('keydown', e => { this.keys[e.code] = true; this.sound.start(); if (e.code === 'KeyL' && this.mode) this.finish('LEFT THE GAME', ''); if (e.code === 'KeyE') this.use(0, 0); if ((e.code === 'Space' || e.code === 'KeyE') && !e.repeat) this.mode?.push?.(); }); addEventListener('keyup', e => { this.keys[e.code] = false; }); addEventListener('blur', () => { this.keys = {}; });
    let down = null; addEventListener('pointerdown', e => { this.sound.start(); down = [e.clientX, e.clientY]; }); addEventListener('pointerup', e => { if (down && !this.vr && Math.hypot(e.clientX - down[0], e.clientY - down[1]) < 6) this.use(e.clientX / innerWidth * 2 - 1, 1 - e.clientY / innerHeight * 2); down = null; });
    this.el.addEventListener('enter-vr', () => { this.sound.start(); this.settle = 20; }); this.el.addEventListener('exit-vr', () => { if (this.mode) this.finish('LEFT THE GAME', ''); });          // the headset's own menu button closes VR: that leaves the mode too
    this.load().catch(e => { console.error(e); this.info.textContent = location.protocol === 'file:' ? 'Put these files on a website to play. Browsers block 3D models when you open the file directly.' : 'Could not load the game files: ' + e.message; });
  },
  save() { this.store.at = Date.now(); if (this.net) this.net.wait = 2; this.store.profile = this.profile; this.store.settings = this.settings; try { localStorage.tornApes = JSON.stringify(this.store); } catch (e) { /* private browsing */ } },
  best(k, v, low) { const b = this.store['best_' + k]; this.store['best_' + k] = b === undefined ? v : low ? Math.min(b, v) : Math.max(b, v); this.save(); return this.store['best_' + k]; },
  slot(h) { return MILK.includes(h) ? 'body' : HATS[h]; },

  /* ---------- loading ---------- */
  async load() {
    const gl = new T.GLTFLoader(), A = 'assets/', J = u => fetch(A + u).then(r => { if (!r.ok) throw Error(u); return r.json(); }); this.tl = new T.TextureLoader(); this.tex = {}; this.areas = {}; this.pm = new T.PMREMGenerator(this.el.renderer); const size = this.pm._setSize.bind(this.pm); this.pm._setSize = () => size(64);          // small reflections: 90 full-size ones filled a headset's memory
    let n = 0; const count = p => p.then(v => { this.info.textContent = `Loading… ${Math.round(++n / 66 * 100)}%`; return v; }), g = u => count(gl.loadAsync(A + u)), names = ['lobby', 'play', 'house', 'candy', 'basement', 'school', 'carnival', 'den', 'sitcom', 'street', 'bedroom', 'station', 'plant', 'forest', 'morgue', 'steve'];
    const [ape, mon, hats, lite, man, tg, th, tn, tea, tt, tm, clo, tc, tcn, hos, hc, hn, cast, fless, halv, miss, gor, torn, nur, nup, nun, sof, , ...rest] = await Promise.all([g('ape.glb'), g('monster.glb'), g('cosmetics.glb'), g('ape_lite.glb'), g('man.glb'), ...['gore', 'happy', 'normal'].map(k => this.tl.loadAsync(A + 'man_' + k + '.jpg')), g('teacher.glb'), ...['teach', 'normal'].map(k => this.tl.loadAsync(A + 'teacher_' + k + '.jpg')), g('clown.glb'), ...['paint', 'normal'].map(k => this.tl.loadAsync(A + 'clown_' + k + '.jpg')), g('host.glb'), ...['paint', 'normal'].map(k => this.tl.loadAsync(A + 'host_' + k + '.jpg')), g('cast.glb'), g('faceless.glb'), g('halves.glb'), this.tl.loadAsync(A + 'missing.jpg'), g('gore.glb'), g('torn.glb'), g('nurse.glb'), ...['paint', 'normal'].map(k => this.tl.loadAsync(A + 'nurse_' + k + '.jpg')), g('soft.glb'), count(this.sound.voices().catch(() => {})), ...names.flatMap(a => [g(a + '.glb'), count(J(a + '.json')), count(this.tl.loadAsync(A + a + '_light.jpg'))]), count(document.fonts.ready)]);
    this.tpl = { ape: ape.scene, monster: mon.scene, lite: lite.scene, man: man.scene, teacher: tea.scene, clown: clo.scene, host: hos.scene, cast: cast.scene, faceless: fless.scene, halves: halv.scene, gore: gor.scene, torn: torn.scene, nurse: nur.scene, soft: sof.scene }; this.gore = new Gore(this); this.loose_ = new Loose(this); this.senses = new Senses(this); for (const t of [tg, th, tn, tt, tm, tc, tcn, hc, hn, nup, nun]) { t.flipY = false; t.anisotropy = 4; } nup.colorSpace = hc.colorSpace = tc.colorSpace = tt.colorSpace = tg.colorSpace = th.colorSpace = T.SRGBColorSpace; this.manTex = { gore: tg, happy: th, normal: tn }; this.teacherTex = { teach: tt, normal: tm }; this.clownTex = { paint: tc, normal: tcn }; this.hostTex = { paint: hc, normal: hn }; this.nurseTex = { paint: nup, normal: nun }; this.missing = miss.image; this.hats = {}; for (const h in HATS) this.hats[h] = hats.scene.getObjectByName(h); this.monitor = new Monitor(this); this.monitor.fit(this.hats.computer); this.buildMilk(hats.scene, miss.image);
    const PROBES = { lobby: [[0, 3], [-6.5, 4], [0, -6], [7, 0], [13.6, 0], [0, 12.5]], play: [[-19.5, 1.5], [-10.5, 4.5], [-1.5, 1.5], [7.5, 4.5], [16.5, 1.5], [-7.5, -7.5], [7.5, -7.5], [0, 20], [-9, 22], [9, 22], [-27, 12], [27, 10], [-27, -10], [27, -9], [27, 0], [-27, 0], [-16.5, 16.5], [16.5, 16.5], [0, -15], [10, -15], [0, 33]], house: [[0, 0], [6.5, 2.4], [-1, -5], [5.6, -5.4]], candy: [[0, 0], [0, -20]], basement: [[0, 0], [0, -3.4], [0, 6], [0, 9], [0, 11.6]], school: [[0, 0], [-3, -2.6], [3, 2]], carnival: [[0, 5.5], [-5.8, -.6], [0, -4.8], [5.8, -.6]], den: [[0, 31.2], [2, 34.6], [-2, 34.6]], sitcom: [[0, .2], [2.6, .4], [0, 8.4]], street: [[0, 16], [0, 8.5], [0, 3], [0, -3], [0, -8], [0, -14], [-9, -1], [10.5, 8.5], [10.5, -7.5], [10, 1]], bedroom: [[1, .5], [0, -2], [3.9, -.7]], station: [[-2.7, 2.7], [0, 0], [5.4, 0], [0, 5.4], [-5.4, -5.4], [5.4, 5.4]], plant: [[0, -4.7], [0, 4], [-7.6, -4.7], [-7.6, 4.7], [-7.6, 0], [7, -4.7], [7, 3.8], [9.8, 0]], forest: [[0, -3], [1, -20], [-1, -38], [0, -58]], morgue: [[-3, 0], [3, 0], [0, -8], [-2, -13], [3, -16]], steve: [[-3.5, 1.2], [.7, 0], [5, 1.6], [5, -1.2], [.5, -5], [-3, -5]] };
    for (let i = 0; i < 16; i++) await this.addArea(names[i], rest[i * 3], rest[i * 3 + 1], rest[i * 3 + 2], PROBES[names[i]], [7.3, 7.8, 2.9, 12, 2.75, 3.3, 12, 2.9, 6.5, 12, 3.7, 2.95, 7.1, 14, 3, 2.8][i]);
    const lamp = this.lamp = new T.SpotLight(0xfff0d8, 5, 14, .5, .8, 1.3); this.cam.add(lamp, lamp.target); lamp.position.set(.12, .12, 0); lamp.target.position.set(0, -.1, -1);
    this.bodies = { ape: new Ape(this.tpl.ape), monster: new Ape(this.tpl.monster, TUNE.monsterSize) }; this.bodies.ape.own = true; this.twins = { ape: new Ape(this.tpl.ape), monster: new Ape(this.tpl.monster, TUNE.monsterSize) }; this.mirror = new T.Group(); this.scene.add(this.mirror);
    for (const k in this.bodies) { const b = this.bodies[k], t = this.twins[k]; b.order(3); t.order(2); b.b.head.scale.setScalar(.001); b.root.visible = false; this.scene.add(b.root); this.mirror.add(t.root); } this.glowEyes(this.twins.monster);
    this.buildMirror(); this.buildLobby();
    this.shade = new T.Mesh(new T.SphereGeometry(.12, 12, 8), new T.MeshBasicMaterial({ color: 0, transparent: true, opacity: 0, side: T.BackSide, depthTest: false, depthWrite: false })); this.shade.renderOrder = 99; this.cam.add(this.shade);
    this.patch = new T.Mesh(this.shade.geometry, new T.MeshBasicMaterial({ color: 0, side: T.BackSide, transparent: true, depthTest: false, depthWrite: false })); this.patch.renderOrder = 97; this.patch.layers.set(2); this.patch.visible = false; this.cam.add(this.patch);      // only the right eye sees layer 2 in VR
    this.half = new T.Mesh(new T.PlaneGeometry(2, 4), new T.MeshBasicMaterial({ color: 0, transparent: true, depthTest: false, depthWrite: false })); this.half.position.set(1, 0, -.2); this.half.renderOrder = 97; this.half.visible = false; this.cam.add(this.half);
    const hud = this.hudP = panel(1.1, .12, 1024), msg = this.msgP = panel(1.3, .2, 1024); for (const [p, y] of [[hud, .36], [msg, .12]]) { p.mesh.position.set(0, y, -1.2); p.mesh.renderOrder = 98; p.mesh.material.depthTest = false; this.cam.add(p.mesh); }
    this.pop = new T.InstancedMesh(new T.IcosahedronGeometry(.03, 1), new T.MeshStandardMaterial({ roughness: .5 }), 220); this.pop.frustumCulled = false; this.pop.count = 0; this.pop.renderOrder = 3; this.scene.add(this.pop);
    this.town = new TownVan(this); this.house = new GlitchHouse(this); this.memory = new Memory(this); this.woods = new Woods(this); this.voice = new Voice(this); this.mods = new ModMenu(this); this.net = new Net(this); this.changed(true); this.goLobby(); this.ready = true;
    this.info.textContent = 'VR: push off the floor with your hands to move, right stick turns, hold ≡, B or Y to leave a mode. Computer: W A S D, Space to hop, drag to look, click to use things, Q to wave, L for the lobby.';
  },
  texture(n, srgb) { return this.tex[n] ||= this.tl.loadAsync(`assets/tex/${n}.jpg`).then(t => { t.wrapS = t.wrapT = T.RepeatWrapping; t.flipY = false; t.anisotropy = 8; if (srgb) t.colorSpace = T.SRGBColorSpace; return t; }); },
  async addArea(name, gltf, data, light, probes, ceiling) {
    const group = new T.Group(), A = this.areas[name] = { group, ceiling, lit: [], anchors: {}, data, boxes: data.cols.map(([x0, x1, y0, y1, z0, z1, step]) => ({ a: V(x0, z0, -y1), b: V(x1, z1, -y0), step: !!step })) }, jobs = [], cache = {};
    for (const k in data.anchors) A.anchors[k] = new T.Matrix4().fromArray(data.anchors[k]); light.flipY = false; light.channel = 1; light.colorSpace = T.SRGBColorSpace; light.anisotropy = 4;
    const make = (n, lit) => cache[n + lit] ||= (() => {
      if (n.startsWith('glow')) return new T.MeshBasicMaterial({ color: { glowred: 0xff3a28, glowwarm: 0xffd9a0, glowfire: 0xff8a2a, glowlamp: 0xfff2cc }[n] || 0xf2faff });
      const m = new T.MeshStandardMaterial({ roughness: { floor: .55, metal: .5, dark: .55, blue: .5, yellow: .5, red: .5, green: .5, check: .45, plank: .6, cream: .6, teal: .6, oak: .5, honey: .55, white: .6, vanw: .34, vanr: .7, glass2: .05 }[n] || .9 }); m.normalScale.set(1, -1); if (lit) { m.lightMap = light; A.lit.push(m); }
      jobs.push(this.texture(n, true).then(t => { m.map = t; this.tex[n + '_c'] = t; m.needsUpdate = true; }), this.texture(n + '_n').then(t => { m.normalMap = t; m.needsUpdate = true; })); return m;
    })();
    for (const o of [...gltf.scene.children]) { const lit = o.name === name; o.traverse(q => { if (q.isMesh) q.material = make(q.material.name, lit); }); if (lit) group.add(o); else (this.parts ||= {})[o.name] = o; }
    if (name === 'play') { for (const k in cache) cache[k].userData.name = k.replace(/true$/, ''); melt(group, make('white', true).clone()); }
    await Promise.all(jobs); if (name === 'play') { const w = make('white', true); group.traverse(o => { if (o.material?.vertexColors) { o.material.map = w.map; o.material.normalMap = w.normalMap; o.material.roughness = .6; o.material.needsUpdate = true; A.lit.push(o.material); } }); slice(group, 14, [2.42, 4.92]); } this.bright(A, TUNE.brightness[name]);
    // light probes: photograph the room from a few spots so characters are lit by the place they stand in
    const tmp = new T.Scene(); tmp.background = new T.Color(0x020304); tmp.add(group); A.probes = probes.map(([x, z]) => { group.position.set(-x, -1.3, -z); group.updateMatrixWorld(true); return { p: V(x, 0, z), t: this.pm.fromScene(tmp, .03, .05, 40).texture }; });
    group.position.set(0, 0, 0); group.updateMatrixWorld(true); group.visible = false; this.scene.add(group); A.pics = new Set([light]); group.traverse(o => { if (o.isMesh) for (const k of ['map', 'normalMap']) if (o.material[k]) A.pics.add(o.material[k]); }); A.pics.forEach(t => t.dispose()); A.idle = 0;
  },
  /* Only the place you are in stays in the headset's memory. The others are let go a few seconds after you leave and come back when you return. */
  sweep() { const keep = this.areas.lobby.pics; for (const t of [...ONCARD]) if (!keep.has(t)) t.dispose(); },          // a mode is over: clear out its signs, screens and skins
  trim(dt) {
    if ((this.trimT = (this.trimT || 0) + dt) < 1) return; const d = this.trimT, L = Object.values(this.areas); this.trimT = 0; const keep = new Set(), gone = []; for (const A of L) { A.idle = A.group.visible ? 0 : A.idle + d; if (A.idle < 8) { if (A.group.visible || A.held) { A.held = true; A.pics.forEach(t => keep.add(t)); } } else if (A.held) { A.held = false; gone.push(A); } }
    for (const A of gone) A.pics.forEach(t => { if (!keep.has(t)) t.dispose(); });
  },
  bright(A, k) { for (const m of A.lit) m.lightMapIntensity = Math.PI * 2 * k; },
  glowEyes(a) { for (const m of a.mats) if (m.name === 'pupil') { m.emissive.set(0xff1505); m.emissiveIntensity = 3; } },
  probe(p) { let b = null, d = 1e9; for (const q of this.area.probes) { const e = (q.p.x - p.x) ** 2 + (q.p.z - p.z) ** 2; if (e < d) { d = e; b = q; } } return b.t; },

  /* ---------- lobby ---------- */
  buildLobby() {
    const A = this.areas.lobby, G = A.group, title = (text, sub, w, col) => { const p = panel(w, w * .3, 1024); p.draw('x', (c, W, H) => { c.font = '900 116px Impact,"Arial Black",sans-serif'; c.lineWidth = 16; c.strokeStyle = '#1a0f08'; c.strokeText(text, W / 2, H * .36, W - 40); c.fillStyle = col; c.fillText(text, W / 2, H * .36, W - 40); if (sub) { c.font = '700 46px "Courier New",monospace'; c.lineWidth = 9; c.strokeText(sub, W / 2, H * .78, W - 40); c.fillStyle = '#fff'; c.fillText(sub, W / 2, H * .78, W - 40); } }); return p.mesh; };
    this.computer = new Computer(this, A.anchors, G);
    const shape = new T.Shape(); shape.moveTo(-1.2, 0); shape.lineTo(1.2, 0); shape.lineTo(1.2, 2.1); shape.absarc(0, 2.1, 1.2, 0, Math.PI); const geo = new T.ShapeGeometry(shape, 24); this.time = { value: 0 };
    this.gates = PORTALS.map((P, i) => {
      const m = new T.ShaderMaterial({ uniforms: { t: this.time, pic: { value: null }, tint: { value: new T.Color([0xff2a1a, 0xffa01a, 0x2aff9a, 0xff4fc0, 0x7a5cff][i]) } }, vertexShader: 'varying vec2 u; void main(){u=vec2(position.x/2.4+.5,position.y/3.3); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
        fragmentShader: `uniform float t; uniform sampler2D pic; uniform vec3 tint; varying vec2 u; float n(vec2 p){return sin(p.x*7.+t)*sin(p.y*6.-t*1.3)+.5*sin(p.x*15.-t*1.7+p.y*11.);}
          void main(){ vec2 q=(u-.5)*vec2(2.4,3.3); float top=max(0.,q.y-.45), e=1.2-length(vec2(q.x,top)); e=min(e,u.y*3.3); float w=n(u*1.6); vec2 s=u+.012*vec2(w,n(u.yx*1.7+3.)); vec3 c=texture2D(pic,s).rgb; float edge=smoothstep(.42+.07*w,.0,e); c=mix(c,tint*(.75+.35*w),edge); c+=tint*.10*(1.+w); gl_FragColor=vec4(c,1.); }` });
      this.tl.load(`assets/portal${i}.jpg`, t => { m.uniforms.pic.value = t; }); const mesh = new T.Mesh(geo, m); mesh.applyMatrix4(A.anchors['portal' + i]); G.add(mesh);
      const s = title(P.name, P.sub, 3.3, ['#ff5a40', '#ffc04a', '#7dffc0', '#ff8ad8', '#a58cff'][i]); s.position.setFromMatrixPosition(mesh.matrix).add(V([.5, 0, 0, 0, -.5][i], i % 4 ? 4.42 : 4.28, .5)); if (i % 4 === 0) s.scale.multiplyScalar(.8); G.add(s); return { p: V().setFromMatrixPosition(mesh.matrix), P, mesh };
    });
    this.board = panel(4.6, 1.5, 1024); this.board.mesh.position.set(0, 5.95, -8.9); G.add(this.board.mesh); this.sign('GRUBBY VR', 'PICK A PORTAL');
    const cs = title('COSMETICS', '', 2.8, '#ffd76a'); cs.position.set(9.8, 3.55, 0); cs.rotation.y = -Math.PI / 2; G.add(cs); const pc = title('COMPUTER', '', 1.8, '#8dffb5'); pc.position.set(-9.93, 2.3, 4.6); pc.rotation.y = Math.PI / 2; G.add(pc);
    this.stands = [...Object.keys(HATS).slice(0, 8), 'milk', 'computer'].map((h, i) => {
      const at = new T.Group(); at.applyMatrix4(A.anchors['stand' + i]); G.add(at); const spin = new T.Group(); spin.position.y = .2; at.add(spin); const o = this.hats[h === 'milk' ? 'milke' : h].clone(true); o.position.set(0, 0, 0); if (h === 'milk') { o.scale.setScalar(.62); spin.position.y = .37; } const b = new T.Box3().setFromObject(o), c = b.getCenter(V()); o.position.copy(c).negate(); o.traverse(q => { if (q.isMesh) { q.material = q.material.clone(); q.material.envMap = A.probes[4].t; q.material.envMapIntensity = 3; } }); spin.add(o);
      const tag = panel(.5, .16, 512); tag.mesh.position.set(0, -.14, h === 'milk' ? .36 : .29); at.add(tag.mesh); at.updateMatrixWorld(true); const s = { h, spin, tag, area: 'lobby', p: wpos(spin), r: .24 }; s.fn = () => { const w = this.profile.hats, k = HATS[h]; if (h === 'milk') { if (!this.store.escaped) { this.sound.rattle(s.p); return this.say('ESCAPE THE BUTCHER TO WIN THIS', 3); } w.body = MILK[MILK.indexOf(w.body) + 1] || ''; this.sound.chime(!!w.body); return this.changed(); } if (h === 'computer' && !this.store.tvall) { this.sound.rattle(s.p); return this.say('BEAT EVERY CHANNEL TO WIN THIS', 3); } w[k] = w[k] === h ? '' : h; this.sound.chime(!!w[k]); this.changed(); }; this.things.add(s); return s;
    });
  },
  sign(a, b) { this.board.draw(a + b, (c, w, h) => { c.lineWidth = 18; c.strokeStyle = '#1a0f08'; c.font = '900 170px Impact,"Arial Black",sans-serif'; c.strokeText(a, w / 2, h * .38, w - 40); c.fillStyle = '#ffe2a8'; c.fillText(a, w / 2, h * .38, w - 40); c.font = '700 50px "Courier New",monospace'; c.lineWidth = 10; c.strokeText(b, w / 2, h * .82, w - 40); c.fillStyle = '#fff'; c.fillText(b, w / 2, h * .82, w - 40); }); },
  dress(a, p) { a.color(p.color); for (const s of ['body', 'hat', 'face', 'neck']) { const h = p.hats?.[s]; a.wear(s, h && this.slot(h) === s ? s === 'body' && a.own ? this.hats.milklow : this.hats[h] : null); } },
  changed(first) { this.dress(this.bodies.ape, this.profile); this.dress(this.twins.ape, this.profile); this.stands.forEach(s => { const milk = s.h === 'milk', shut = milk ? !this.store.escaped : s.h === 'computer' && !this.store.tvall, on = milk ? !!this.profile.hats.body : this.profile.hats[HATS[s.h]] === s.h; s.tag.draw([on, shut].join(), (c, w, h) => { c.fillStyle = on ? '#2f7a45' : '#20150d'; c.fillRect(0, 0, w, h); c.fillStyle = '#fff'; c.font = '900 58px "Courier New",monospace'; c.fillText(milk ? 'MILK CARTON' : HAT_NAMES[s.h], w / 2, h * .36, w - 20); c.font = '700 40px "Courier New",monospace'; c.fillText(shut ? milk ? 'BEAT THE BUTCHER' : 'BEAT ALL CHANNELS' : on ? (milk ? 'TOUCH: NEXT FACE' : 'WEARING') : 'TOUCH TO WEAR', w / 2, h * .74, w - 20); }); }); if (!first) { this.save(); this.net.update(); } },
  /* The milk carton: a printed box with somebody missing where your face should be. */
  buildMilk(src, photos) {
    const print = (w, h, px, fn) => { const c = document.createElement('canvas'); c.width = px; c.height = Math.round(px * h / w); const x = c.getContext('2d'); x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = '#f3f5f4'; x.fillRect(0, 0, c.width, c.height); fn(x, c.width, c.height); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; return new T.MeshStandardMaterial({ name: 'print', map: t, roughness: .45 }); }, sheet = (w, h, m, x, y, z, ry) => { const p = new T.Mesh(new T.PlaneGeometry(w, h), m); p.position.set(x, y, z); p.rotation.y = ry; return p; };
    const big = (x, w, h, y, s) => { x.font = `900 ${s}px "Arial Black",Impact,sans-serif`; x.fillStyle = '#1d5fb0'; x.fillText('MILK', w / 2, y, w * .86); }, side = print(.45, .74, 384, (x, w, h) => { big(x, w, h, h * .22, 120); x.font = '700 30px Arial'; x.fillText('100% WHOLE GRUB MILK', w / 2, h * .36, w * .84); x.fillText('SHAKE WELL. RUN FAST.', w / 2, h * .43, w * .84); x.strokeStyle = '#222'; x.lineWidth = 4; x.strokeRect(w * .12, h * .52, w * .76, h * .42); x.fillStyle = '#222'; x.font = '900 34px Arial'; x.fillText('NUTRITION FACTS', w / 2, h * .57, w * .7); x.font = '700 24px Arial'; ['BANANA ..... 4%', 'SCREAMS ... 80%', 'HAIR ........... 11%', 'CANDY ........ 5%'].forEach((l, i) => x.fillText(l, w / 2, h * (.65 + i * .07), w * .7)); });
    const add = (o, front) => { o.add(sheet(.45, .74, side, .2735, -.18, -.03, Math.PI / 2), sheet(.45, .74, side, -.2735, -.18, -.03, -Math.PI / 2), sheet(.52, .74, front, 0, -.18, .2085, 0), sheet(.52, .74, back, 0, -.18, -.2685, Math.PI)); return o; }, back = print(.52, .74, 384, (x, w, h) => { big(x, w, h, h * .4, 150); x.font = '700 34px Arial'; x.fillText('DRINK ME', w / 2, h * .62); });
    MILK.forEach((k, i) => { const o = src.getObjectByName('milk').clone(true); this.hats[k] = add(o, print(.52, .74, 640, (x, w, h) => { x.fillStyle = '#b3161a'; x.font = '900 96px "Arial Black",Impact,sans-serif'; x.fillText('MISSING', w / 2, h * .075, w * .9); x.fillStyle = '#111'; x.fillRect(w * .15, h * .145, w * .70, w * .70); x.drawImage(photos, i * 256, 0, 256, 256, w * .15 + 7, h * .145 + 7, w * .70 - 14, w * .70 - 14); x.fillStyle = '#111'; x.font = '900 44px "Courier New",monospace'; x.fillText(MISSING[i][0], w / 2, h * .685, w * .9); x.font = '700 32px "Courier New",monospace'; x.fillText(MISSING[i][1], w / 2, h * .735, w * .9); big(x, w, h, h * .88, 150); })); });
    const low = this.hats.milklow = src.getObjectByName('milklow').clone(true), lab = print(.52, .31, 384, (x, w, h) => big(x, w, h, h * .5, 130)); low.add(sheet(.52, .31, lab, 0, -.395, .2085, 0));
  },
  interact(o) { const s = { ...o, area: this.areaName }; this.things.add(s); return () => this.things.delete(s); },
  goLobby() { this.enter('lobby', LOBBY_START, 0); this.sound.setHum(.25); },
  finish(a, b) { if (!this.mode) return; const m = this.mode; this.mode = null; m.stop(); this.hud(''); this.sign(a, b || 'PICK A PORTAL'); this.goLobby(); this.sweep(); this.fadeOut = 1; this.say(a + (b ? '. ' + b : ''), 5); },
  launch(M) { this.told = false; this.modeT = 0; const m = this.mode = new M(this); this.sound.setHum(1); this.hud(''); m.start(); this.fadeOut = 1; },

  /* ---------- mirrors ---------- */
  buildMirror() {
    this.mirrors = { lobby: { x: 16.93, z: 0, s: -1 } }; const w = 1.7, h = 2;
    const pane = this.pane = new T.Mesh(new T.PlaneGeometry(w, h), new T.ShaderMaterial({ depthFunc: T.AlwaysDepth, vertexShader: 'varying vec2 u; void main(){u=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec2 u; void main(){ vec3 c=mix(vec3(.10,.125,.14),vec3(.025,.032,.04),abs(u.y-.42)*1.7); gl_FragColor=vec4(c,1.); gl_FragDepth=1.; }' })); pane.renderOrder = 1; this.scene.add(pane);
    for (const k in this.mirrors) { const m = this.mirrors[k], G = this.areas[k].group, glass = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ color: 0x1b2226 })); glass.position.set(m.x - .01 * m.s, h / 2 + .06, m.z); glass.rotation.y = m.s * Math.PI / 2; G.add(glass);
      const fm = new T.MeshStandardMaterial({ color: 0x8a6a3a, roughness: .45, metalness: .6, envMap: this.areas[k].probes[k === 'lobby' ? 4 : 0].t }); for (const [a, b, c, d] of [[0, h + .1, .12, w + .24], [0, .03, .12, w + .24], [w / 2 + .06, h / 2 + .06, h + .1, .12], [-w / 2 - .06, h / 2 + .06, h + .1, .12]]) { const q = new T.Mesh(new T.BoxGeometry(.07, c, d), fm); q.position.set(m.x, b, m.z + a); q.renderOrder = 3; G.add(q); } }
  },
  reflect() {
    const m = this.mirrors[this.areaName], h = this.head, d = m ? (h.x - m.x) * m.s : -1, on = m && d > .1 && d < 5 && Math.abs(h.z - m.z) < 4.5, me = this.me, t = this.twin; this.pane.visible = this.mirror.visible = !!on; if (!on) return;
    this.pane.position.set(m.x, 1.06, m.z); this.pane.rotation.y = m.s * Math.PI / 2; this.mirror.position.x = 2 * m.x; this.mirror.scale.x = -1; t.root.position.copy(me.root.position); t.root.quaternion.copy(me.root.quaternion); for (const n in me.b) { t.b[n].position.copy(me.b[n].position); t.b[n].quaternion.copy(me.b[n].quaternion); } t.env(this.probe(h)); this.mode?.mirrored?.(t);
  },

  /* ---------- places ---------- */
  enter(name, at, yaw, asMonster) {
    for (const k in this.areas) { this.areas[k].group.visible = k === name; } const A = this.area = this.areas[name]; this.areaName = name; World.boxes = A.boxes; World.ceiling = A.ceiling; this.limit = name === 'lobby' ? 58 : name === 'candy' ? 40 : name === 'forest' ? 80 : name === 'morgue' ? 25 : name === 'play' ? 37 : name === 'plant' ? 24 : 21; this.scene.fog = name === 'forest' ? new T.Fog(0x0c1420, 2.5, 21) : null; this.speed = 1; this.scene.background = name === 'lobby' ? this.sky(this.night ? 'night' : 'day') : name === 'candy' ? this.sky('candy') : name === 'school' || name === 'carnival' || name === 'street' ? this.sky('night') : new T.Color(name === 'forest' ? 0x0c1420 : name === 'house' ? 0x0a1226 : 0x05070a);
    this.k = asMonster ? TUNE.monsterSize : 1; this.rig.scale.setScalar(this.k); const w = asMonster ? 'monster' : 'ape'; for (const k in this.bodies) { this.bodies[k].root.visible = k === w; this.twins[k].root.visible = k === w; } this.me = this.bodies[w]; this.twin = this.twins[w]; this.me.yaw = undefined;
    this.spawn = { at, yaw }; this.freeze = false; this.flicker = 0; this.black(0); this.place();
  },
  sky(kind = 'day') {                                   // painted skies: sunny street, candy world, and night
    this.skies ||= {}; if (this.skies[kind]) return this.skies[kind]; const c = document.createElement('canvas'); c.width = 2048; c.height = 1024; const x = c.getContext('2d'), g = x.createLinearGradient(0, 0, 0, 1024); ({ day: [['#3f86c9', 0], ['#8fc3e6', .36], ['#f6dcb0', .5], ['#8fa86a', 1]], candy: [['#7cc8f7', 0], ['#ffc2e4', .34], ['#fff0c9', .5], ['#ffc3dc', 1]], night: [['#02040a', 0], ['#0a1226', .4], ['#1a2540', .5], ['#04060a', 1]] })[kind].forEach(([q, a]) => g.addColorStop(a, q)); x.fillStyle = g; x.fillRect(0, 0, 2048, 1024);
    if (kind === 'night') { for (let i = 0; i < 700; i++) { x.fillStyle = `rgba(220,230,255,${Math.random() * .8})`; x.fillRect(Math.random() * 2048, Math.random() * 480, 1.6, 1.6); } const m = x.createRadialGradient(620, 230, 20, 620, 230, 150); m.addColorStop(0, 'rgba(190,205,255,.5)'); m.addColorStop(1, 'rgba(190,205,255,0)'); x.fillStyle = m; x.fillRect(450, 60, 340, 340); x.fillStyle = '#e9edff'; x.beginPath(); x.arc(620, 230, 27, 0, 7); x.fill(); }
    else for (let i = 0; i < 16; i++) { const cx = 90 + i * 124, cy = 270 + (i * 73) % 150, w = 60 + (i * 37) % 60; for (let k = 0; k < 12; k++) { const px = cx + Math.cos(k * 2.4) * w * (k / 12), py = cy + Math.sin(k * 2.4) * w * .16 - (k % 3) * 5, r = w * (.42 - k * .018), q = x.createRadialGradient(px, py, 0, px, py, r); q.addColorStop(0, 'rgba(255,248,236,.5)'); q.addColorStop(1, 'rgba(255,248,236,0)'); x.fillStyle = q; x.fillRect(px - r, py - r, r * 2, r * 2); } }
    const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.mapping = T.EquirectangularReflectionMapping; return this.skies[kind] = t;
  },
  setNight(on) { if (!!this.night === on) return; this.night = on; for (const m of this.areas.lobby.lit) m.color.setHex(on ? 0x8fa8ff : 0xffffff); this.town.v.visible = !on; this.gates.forEach(g => { g.mesh.visible = !on; }); this.lamp.intensity = on ? 14 : 5; },
  place_() { const m = this.mode; return !m ? this.areaName === 'forest' ? 'FOREST' : 'LOBBY' : m.place || (m.constructor.name.slice(0, 5) + this.areaName).toUpperCase().slice(0, 12); },
  /* Friends in the same mode share it: one of you runs the monster for everybody. True if that is you, or if the one who should has gone quiet. */
  leading() { const L = this.net.lead; return !this.net.room || !L || L.p !== this.place_() || L.id === this.net.id || performance.now() - (this.heardLead || 0) > 1500; },
  share(k, v) { if (this.net.room) this.net.say({ t: 'team', k, v }); },      // which friends can see you
  ahead_() { return this.cam.getWorldDirection(V()).negate(); },
  eyeOut(n) { this.patch.visible = n === 1 && this.vr; this.half.visible = n === 1 && !this.vr; },
  flash(col, t) { this.flashT = t; this.flashCol = col; },
  place() {                                             // stand the headset on the spawn point, facing the right way
    const r = this.rig, { at, yaw } = this.spawn; r.position.set(0, 0, 0); r.rotation.set(0, 0, 0); r.updateMatrixWorld(true); const f = this.cam.getWorldDirection(V()).negate(); r.rotation.y = yaw - Math.atan2(-f.x, -f.z); r.updateMatrixWorld(true); const h = wpos(this.cam); r.position.set(at.x - h.x, at.y - h.y, at.z - h.z); r.updateMatrixWorld(true); this.loose(); this.vel.set(0, 0, 0); this.me.yaw = undefined; wpos(this.cam); this.head.copy(wpos(this.cam));
  },
  loose() { this.hands.forEach(q => { q.last = null; q.touch = false; q.rel = null; q.since = 9; }); this.hist = []; this.strokes = []; this.lastHead = null; },

  /* ---------- small helpers for the modes ---------- */
  say(t, s) { this.sayT = s; this.msgP.draw(t, (c, w, h) => { c.font = '900 62px Impact,"Arial Black",sans-serif'; c.lineWidth = 12; c.strokeStyle = '#000'; c.strokeText(t, w / 2, h / 2, w - 30); c.fillStyle = '#ffe2a8'; c.fillText(t, w / 2, h / 2, w - 30); }); },
  hud(t, col = '#fff') { this.hudP.mesh.visible = !!t; this.hudP.draw(t + col, (c, w, h) => { c.font = '700 54px "Courier New",monospace'; c.lineWidth = 10; c.strokeStyle = '#000'; c.strokeText(t, w / 2, h / 2, w - 20); c.fillStyle = col; c.fillText(t, w / 2, h / 2, w - 20); }); },
  black(o, col = 0) { this.dark = o; if (this.shade) this.shade.material.color.setHex(col); },
  burst(p, cols, n, v = 2.2, dir) { if (cols[0] === 0x8c1010) return this.gore.burst(p, n, v, dir); this.bits = Array.from({ length: Math.min(n, 220) }, () => ({ p: p.clone(), v: V(Math.random() - .5, Math.random() * .9, Math.random() - .5).addScaledVector(dir || UP, dir ? Math.random() * .8 : 0).multiplyScalar(v * (.6 + Math.random())), s: .4 + Math.random() * 1.3, t: dir ? 3.2 : 1.4 })); this.bits.forEach((b, i) => this.pop.setColorAt(i, new T.Color(cols[i % cols.length]))); if (this.pop.instanceColor) this.pop.instanceColor.needsUpdate = true; const m = this.pop.material, had = m.envMap; m.envMap = this.probe(p); m.envMapIntensity = this.night ? .5 : 1.5; if (!had) m.needsUpdate = true; },
  buzz(h, k, ms) { const a = this.pad[h.side]?.hapticActuators?.[0]; if (a && a.pulse) a.pulse(k, ms); }, buzzAll(k, ms) { this.hands.forEach(h => this.buzz(h, k, ms)); },
  use(x, y) {                                           // computer players: click what you look at
    if (!this.ready || this.vr) return; const r = new T.Raycaster(); r.setFromCamera(new T.Vector2(x, y), this.el.camera); if (this.mods.click(r.ray) || (this.areaName === 'lobby' && this.computer.click(r.ray))) return;
    let best = null, bd = 1e9; for (const s of this.things) if (s.area === this.areaName && s.p.distanceTo(this.head) < 3.2) { const d = r.ray.distanceToPoint(s.p); if (d < bd && d < Math.max(s.r < .1 ? .07 : .3, s.r * 1.4)) { bd = d; best = s; } } if (best) best.fn(); else if (this.mode) this.mode.click?.(r.ray); else if (this.woods && r.ray.distanceToPoint(this.woods.man.at) < .8) { this.woods.man.click = true; setTimeout(() => { this.woods.man.click = false; }, 300); }
  },
  touchThings() {
    const tips = this.vr ? this.hands.filter(h => this.pad[h.side]).map(h => { const b = this.me.b['f0b' + h.S], d = V(0, 1, 0).applyQuaternion(b.getWorldQuaternion(Q())); return { h, p: wpos(b).addScaledVector(d, .045 * this.k) }; }) : []; this.mods.touch(tips); if (this.areaName === 'lobby') this.computer.touch(tips);
    for (const s of this.things) { if (s.area !== this.areaName) continue; const near = tips.find(t => t.p.distanceTo(s.p) < s.r || t.h.pos.distanceTo(s.p) < s.r * .8); if (near && !s.in) { s.in = true; s.fn(); this.buzz(near.h, .7, 60); } else if (!near && s.in && !tips.some(t => t.p.distanceTo(s.p) < s.r * 1.35)) s.in = false; }
  },

  /* ---------- every frame ---------- */
  tick(t, ms) {
    if (!this.ready) return; const dt = Math.min(ms / 1000, .04); if (dt <= 0) return; this.dt = dt;
    const s = this.el.renderer.xr.getSession && this.el.renderer.xr.getSession(); this.pad = {}; if (s) for (const i of s.inputSources) if (i.gamepad) this.pad[i.handedness] = i.gamepad; this.vr = !!this.el.renderer.xr.isPresenting; this.raw = { ...this.pad }; if (this.lostArm) { if (this.lostArm === 'both') this.pad = {}; else delete this.pad[this.lostArm === true ? 'left' : this.lostArm]; }
    if (this.settle && this.vr && --this.settle === 0) this.place();                 // headset height is known now
    if (!this.freeze) this.move(dt); else this.mode?.glide?.(dt); this.head.copy(wpos(this.cam)); this.pose(dt); this.touchThings();
    if (this.mode) { this.mode.tick(dt); const back = this.keys.KeyM || ['left', 'right'].some(k => this.raw[k]?.buttons.some((b, i) => (i === 5 || i > 11) && b.pressed)); this.hold = back ? (this.hold || 0) + dt : 0; if (this.mode) { if (this.hold > .25) this.say('KEEP HOLDING TO LEAVE...', .2); if (this.hold > 1.1) { this.hold = 0; this.finish('LEFT THE GAME', ''); } else if ((this.modeT = (this.modeT || 0) + dt) > 9 && !this.told && this.sayT < 0) { this.told = true; this.say(this.vr ? 'HOLD \u2261, B OR Y TO LEAVE' : 'PRESS L TO LEAVE', 3); } } }
    else if (this.areaName === 'forest') this.woods.forest(dt);
    else { this.time.value += dt; this.computer.tick(dt); for (const q of this.stands) q.spin.rotation.y += dt * .7; for (const q of this.gates) if (Math.abs(this.head.x - q.p.x) < 1.15 && this.head.z < q.p.z + .35 && this.head.z > q.p.z - .9 && this.head.y < 3.2) { this.sound.tone(null, 180, .3, .7, 'sine', 0, 700); this.launch(q.P.mode); break; } if (!this.mode) this.town.tick(dt); if (!this.mode) this.house.tick(dt); if (!this.mode) this.woods.tick(dt); }
    this.trim(dt); this.memory.tick(dt); this.mods.tick(); this.net.tick(dt); this.voice.tick(dt); this.monitor.tick(dt); this.effects(dt);
  },
  effects(dt) {
    const T0 = performance.now() / 1000, f = 1 - this.flicker * .55 * (Math.sin(T0 * 31) * Math.sin(T0 * 13.7) > .25 ? 1 : 0); this.bright(this.area, TUNE.brightness[this.areaName] * f * this.boost * (this.night ? .16 : 1));
    this.fadeOut = Math.max(0, (this.fadeOut || 0) - dt * 1.6); let o = Math.max(this.dark || 0, this.fadeOut); if (this.flashT > 0) { this.flashT -= dt * 1.4; o = this.flashT * .8; this.shade.material.color.setHex(this.flashCol); if (this.flashT <= 0) this.shade.material.color.setHex(0); } this.shade.material.opacity = o; this.shade.visible = o > .01; if ((this.sayT -= dt) < 0) this.msgP.mesh.visible = false; else this.msgP.mesh.visible = true;
    this.gore.tick(dt); this.loose_.tick(dt); if (this.bits) { const m = new T.Matrix4(); this.bits.forEach((b, i) => { b.t -= dt; b.v.y -= 7 * dt; b.p.addScaledVector(b.v, dt); if (b.p.y < .02) { b.p.y = .02; b.v.multiplyScalar(.4); } const s = b.s * Math.min(1, Math.max(0, b.t * 2)); m.makeScale(s, s, s).setPosition(b.p); this.pop.setMatrixAt(i, m); }); this.pop.count = this.bits.length; this.pop.instanceMatrix.needsUpdate = true; if (this.bits[0].t < 0) { this.bits = null; this.pop.count = 0; } }
    this.sound.listener(this.head, this.cam.getWorldDirection(V()).negate());
  },
  /* Hand walking. A hand that touches something solid stays put and your body moves instead. While you push, your speed is the
     speed of your hands over the last tenth of a second times TUNE.jump, so a hard push off the floor throws you into the air.
     Tapping the ground while already moving keeps the speed you had. */
  move(dt) {
    const rig = this.rig, k = this.k, R = this.raw.right, before = rig.position.clone(), S = this.settings, HR = HAND_R * k, ARM = TUNE.arm * k, tall = Math.sqrt(k), stick = p => p ? [p.axes[2] ?? p.axes[0] ?? 0] : [0];
    const fwd = this.cam.getWorldDirection(V()).negate().setY(0).normalize(), right = fwd.clone().cross(UP), K = this.keys;
    const wx = this.vr ? 0 : (K.KeyD ? 1 : 0) - (K.KeyA ? 1 : 0), wz = this.vr ? 0 : (K.KeyW ? 1 : 0) - (K.KeyS ? 1 : 0), walk = V().addScaledVector(right, wx).addScaledVector(fwd, wz).clampLength(0, 1).multiplyScalar(TUNE.stickSpeed * this.speed * (k > 1 ? 1.4 : 1));
    const [rx] = stick(R), spin = a => { const h = wpos(this.cam); rig.position.sub(h).applyAxisAngle(UP, a).add(h); rig.rotation.y += a; rig.updateMatrixWorld(true); this.loose(); before.copy(rig.position); };
    if (S.smooth) { if (Math.abs(rx) > .2) spin(-rx * dt * S.turn * .55); } else { if (Math.abs(rx) > .7 && !this.snapped) { this.snapped = true; spin(-Math.sign(rx) * S.turn * Math.PI / 20); } if (Math.abs(rx) < .4) this.snapped = false; }
    const F = this.mods.fun, fly = this.mods.has('fly'); if (this.mods.has('fast')) walk.multiplyScalar(2);
    if (fly) { const L = this.raw.left, lx = this.vr ? L?.axes[2] ?? 0 : wx, lz = this.vr ? -(L?.axes[3] ?? 0) : wz, to = V(); if (Math.hypot(lx, lz) > .15) to.addScaledVector(this.cam.getWorldDirection(V()).negate(), lz).addScaledVector(right, lx); if (!this.vr) to.y += (K.Space ? 1 : 0) - (K.ShiftLeft ? 1 : 0); this.vel.lerp(to.clampLength(0, 1).multiplyScalar(this.mods.has('fast') ? 14 : 7), 1 - Math.exp(-6 * dt)); walk.set(0, 0, 0); }
    else this.vel.y -= TUNE.gravity * (F.moon ? .3 : 1) * dt; rig.position.addScaledVector(this.vel, dt);
    rig.position.addScaledVector(walk, dt); rig.updateMatrixWorld(true); let push = V(), n = 0, m = 0; const pushed = V();
    if (this.vr) for (const h of this.hands) {
      if (!this.pad[h.side]) { h.last = null; h.touch = false; continue; }
      const head = wpos(this.cam), goal = wpos(h.el.object3D); goal.sub(head).clampLength(0, ARM).add(head);
      if (!h.last) h.last = World.sweep(head.clone().add(V(0, -.25 * k, 0)), goal, HR).p;
      const probe = goal.clone(); probe.y -= 2 * TUNE.gravity * dt * dt; const s = World.sweep(h.last, probe, HR), was = h.touch; h.touch = s.end && !(this.mode ? this.mode.soft?.(s.p) : this.areaName === 'lobby' && this.house.soft(s.p));          // soft: a hand can rest here without moving the body
      if (h.touch) { if (was) s.p.lerpVectors(h.last, s.p, .03); push.add(s.p).sub(goal); n++; if (!was) { const v = goal.distanceTo(h.last) / dt; this.sound.thud(s.p, Math.min(1, .15 + v * .15), k > 1 ? 200 : 500); this.buzz(h, Math.min(1, .2 + v * .1), 30); } }
      h.since = h.touch ? 0 : (h.since ?? 9) + dt; const rel = goal.clone().sub(rig.position); h.move = h.rel ? h.rel.clone().sub(rel).clampLength(0, 5 * k * dt) : null; h.rel = rel;
      h.goal = goal; h.stick = s.p;
    }
    if (n) { rig.position.addScaledVector(push, 1 / n); this.vel.set(0, 0, 0); } rig.updateMatrixWorld(true); const head = wpos(this.cam); let ground = false;
    if (this.lastHead && this.lastHead.distanceTo(head) > .08 * k) { const s = World.sweep(this.lastHead, head, BODY[0][1] * k); if (s.hit) { rig.position.add(s.p).sub(head); head.copy(s.p); } }          // never fast enough to skip through a wall
    for (let i = 0; i < 3; i++) for (const [o, r] of BODY) { const p = head.clone(); p.y += o * k; const q = p.clone(); if (World.pushOut(q, r * k)) { const d = q.sub(p); if (d.y > 1e-4) ground = true; if (d.y < -1e-4 && this.vel.y > 0) this.vel.y = 0; head.add(d); rig.position.add(d); const m = d.clone().normalize(), into = this.vel.dot(m); if (into < 0) this.vel.addScaledVector(m, -into); } }
    if (Math.abs(head.x) > this.limit || Math.abs(head.z) > this.limit || head.y < -1) return this.place();
    rig.updateMatrixWorld(true); this.lastHead = head.clone(); const moved = rig.position.clone().sub(before), v = moved.clone().divideScalar(dt); this.hist.push({ d: moved.addScaledVector(walk, -dt), dt }); let span = this.hist.reduce((a, q) => a + q.dt, 0); while (this.hist.length > 2 && span - this.hist[0].dt > TUNE.memory) span -= this.hist.shift().dt;
    const live = this.hands.filter(h => h.move && h.goal && h.since < (n ? .001 : .05)); live.forEach(h => { pushed.add(h.move); m++; });          // the hands doing the pushing, for a moment after they leave the ground too
    if (m) { this.strokes.push({ d: pushed.divideScalar(m), dt }); let t = this.strokes.reduce((a, q) => a + q.dt, 0); while (this.strokes.length > 2 && t - this.strokes[0].dt > TUNE.memory) t -= this.strokes.shift().dt; } else this.strokes = [];
    if (this.mode?.calm?.()) this.vel.set(0, Math.min(0, this.vel.y), 0);          // sitting down or reaching for something: hands do not throw you
    else if (n || m) {
      const a = this.hist.reduce((p, q) => p.add(q.d), V()).divideScalar(span), quick = Math.sqrt(this.speed);
      const b = this.strokes.reduce((p, q) => p.add(q.d), V()).divideScalar(Math.max(.07, this.strokes.reduce((t, q) => t + q.dt, 0))).multiplyScalar(TUNE.jump * quick / tall); if (b.y > .4 && b.y > .7 * Math.hypot(b.x, b.z)) b.y *= TUNE.hop; a.multiplyScalar(TUNE.keep);
      const go = !n || b.length() > a.length() ? b : a; if (go.length() > .35 && (n || (go.dot(this.vel) > 0 && go.length() > this.vel.length()))) this.vel.copy(go.multiplyScalar(this.mods.has('fast') ? 1.6 : 1).clampLength(0, TUNE.maxJump * this.speed * tall * (this.mods.has('fast') ? 1.8 : 1)));
    } else if (ground) { const l = Math.hypot(this.vel.x, this.vel.z), f = l ? Math.max(0, l - TUNE.drag * dt) / l : 0; this.vel.x *= f; this.vel.z *= f; if (K.Space && !this.vr) this.vel.y = 4; }
    for (const h of this.hands) if (h.goal) {
      const now = wpos(h.el.object3D); now.sub(head).clampLength(0, ARM).add(head); h.last = h.touch ? h.stick.clone() : World.sweep(h.last || head, now, HR).p;
      if (h.last.distanceTo(now) > TUNE.unstick * k) { const free = World.sweep(head, now, HR * .9); if (!free.hit) { h.last = now; h.touch = false; } }          // a hand left behind a corner comes back to you
      h.speed = h.pos.distanceTo(h.last) / dt; h.pos.copy(h.last); h.goal = null;
    }
    const fast = Math.max(Math.hypot(v.x, v.z), ...(this.vr ? this.hands.map(h => h.speed || 0) : [0])); this.motion += (Math.min(fast, 6) - this.motion) * Math.min(1, dt * 6); this.phase = walk.length() > .1 ? (this.phase || 0) + dt * 7 : 0;
  },
  pose(dt) {
    const me = this.me, head = this.head, dir = this.cam.getWorldDirection(V()).negate(), k = this.k; if (this.freeze && this.vr) this.hands.forEach(h => { if (this.pad[h.side]) h.pos.copy(wpos(h.el.object3D)); });
    me.stand(head, dir, (S, s, F, Lf) => {
      const i = S === 'L' ? 0 : 1, h = this.hands[i], p = this.pad[h.side]; let r;
      if (this.vr && p) { const cq = h.el.object3D.getWorldQuaternion(Q()), f = V(0, 0, -1).applyQuaternion(cq), back = V(-s * Math.sin(TUNE.handRoll), Math.cos(TUNE.handRoll), 0).applyQuaternion(cq); r = { p: h.pos.clone().addScaledVector(f, -.05 * k), q: handQuat(S, f, back) }; me.curl(S, p.buttons[0]?.value || 0, p.buttons[1]?.value || 0, p.buttons.slice(3, 6).some(b => b.touched) ? 1 : 0); }
      else { r = this.mode?.sewnHand?.(S) || (S === 'R' && this.keys.KeyQ ? { p: head.clone().addScaledVector(Lf, -.26 + Math.sin(performance.now() / 90) * .1).addScaledVector(F, .4).add(V(0, .12, 0)), q: handQuat(S, UP, F.clone().negate()) } : null) || me.idleHand(head, S, s, F, Lf, this.phase || 0, k); me.curl(S, .15, .2, 0); h.pos.copy(r.p); } this.handPose[i].p.copy(r.p); this.handPose[i].q.copy(r.q); return r;
    }); me.env(this.probe(head), this.night ? .25 : .8); if (this.ghost) this.pane.visible = this.mirror.visible = false; else this.reflect();
  }
});
