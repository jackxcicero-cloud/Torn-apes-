/* Voice chat. Your microphone is only sent while VOICE CHAT is on, only while you are talking, and only through the game's
   own server to people in the same room and place. Nothing is recorded. Sound travels as 16,000 one-byte samples a second. */
const VOICE_RATE = 16000, VOICE_PACK = 800;
const VOICE_WORKLETS = `
class Mic extends AudioWorkletProcessor {
  constructor() { super(); this.out = new Uint8Array(${VOICE_PACK}); this.n = 0; this.sum = 0; this.cnt = 0; this.t = 0; this.pow = 0; }
  process(ins) {
    const x = ins[0][0]; if (!x) return true; const step = ${VOICE_RATE} / sampleRate;
    for (let i = 0; i < x.length; i++) {
      this.sum += x[i]; this.cnt++; this.t += step; if (this.t < 1) continue; this.t -= 1;
      const v = Math.max(-1, Math.min(1, this.sum / this.cnt)); this.sum = this.cnt = 0; this.pow += v * v;
      const m = Math.round(Math.log(1 + 255 * Math.abs(v)) / Math.log(256) * 127); this.out[this.n++] = v < 0 ? 127 - m : 128 + m;
      if (this.n === this.out.length) { this.port.postMessage({ b: this.out.slice(), rms: Math.sqrt(this.pow / this.n) }); this.n = 0; this.pow = 0; }
    }
    return true;
  }
}
class Speaker extends AudioWorkletProcessor {
  constructor() { super(); this.q = new Float32Array(${VOICE_RATE}); this.r = 0; this.w = 0; this.f = 0; this.on = false; this.end = 0; this.last = 0; this.live = true;
    this.port.onmessage = e => { if (!e.data) { this.live = false; return; } for (const c of e.data) { const s = c < 128 ? -1 : 1, m = (s < 0 ? 127 - c : c - 128) / 127; this.q[this.w % this.q.length] = s * (Math.pow(256, m) - 1) / 255; this.w++; } if (this.w - this.r > ${VOICE_RATE} * .4) this.r = this.w - ${VOICE_RATE} * .12; }; }
  process(ins, outs) {
    const o = outs[0][0], step = ${VOICE_RATE} / sampleRate, have = this.w - this.r; if (!this.on && (have > ${VOICE_RATE} * .1)) this.on = true;
    for (let i = 0; i < o.length; i++) {
      if (this.on && this.w - this.r >= 2) { const a = this.q[this.r % this.q.length], b = this.q[(this.r + 1) % this.q.length]; this.last = o[i] = a + (b - a) * this.f; this.f += step; while (this.f >= 1) { this.f -= 1; this.r++; } }
      else { this.on = false; this.last *= .97; o[i] = this.last; }
    }
    return this.live;
  }
}
registerProcessor('torn-mic', Mic); registerProcessor('torn-speaker', Speaker);`;

class Voice {
  constructor(g) { this.g = g; this.muted = new Set(); this.hang = 0; this.sent = 0; this.level = 0; }
  get open() { return /^PUBLIC\d+$/.test(this.g.net.room); }
  get allowed() { return !!this.g.net.room && (!this.open || this.g.settings.publicVoice); }          // strangers only if you choose to
  async ready() { const c = this.g.sound.c; if (!c?.audioWorklet) return false; this.load ||= c.audioWorklet.addModule(URL.createObjectURL(new Blob([VOICE_WORKLETS], { type: 'text/javascript' }))).then(() => true, () => false); return this.load; }
  async start() {
    const g = this.g; if (!await g.sound.mic(true) || !await this.ready()) return false; this.stop(); const c = g.sound.c;
    this.src = c.createMediaStreamSource(g.sound.micStream); this.node = new AudioWorkletNode(c, 'torn-mic', { numberOfOutputs: 0, channelCount: 1, channelCountMode: 'explicit' }); this.src.connect(this.node); this.node.port.onmessage = e => this.heard(e.data); this.hear(); return true;
  }
  stop() { this.src?.disconnect(); if (this.node) this.node.port.onmessage = null; this.src = this.node = null; }
  hear() { this.g.net.say({ t: 'hear', on: this.allowed }); }                                            // tell the server whether to send us voices
  heard({ b, rms }) { const g = this.g; if (g.sound.talking() > .12 && rms > .004) this.hang = 6; if (--this.hang < 0 || !g.settings.mic || !this.allowed || !g.net.on || g.net.ws.bufferedAmount > 16000) return; g.net.ws.send(b); this.sent++; }
  async got(buf) {                                      // eight letters of who it is, then the sound
    const id = String.fromCharCode(...new Uint8Array(buf, 0, 8)), o = this.g.net.others.get(id); if (!o || this.muted.has(id) || !this.allowed) return; const b = new Uint8Array(buf, 8); let s = 0; for (const c of b) { const m = (Math.pow(256, (c < 128 ? 127 - c : c - 128) / 127) - 1) / 255; s += m * m; }
    o.loud = Math.min(1, Math.sqrt(s / b.length) * 9); o.spoke = performance.now(); if (!await this.ready()) return; const c = this.g.sound.c;
    if (!o.voice) { const node = new AudioWorkletNode(c, 'torn-speaker', { numberOfInputs: 0, outputChannelCount: [1] }), gain = c.createGain(), pan = this.g.sound.panner(o.p || V()); gain.gain.value = 1.1; pan.refDistance = 2; pan.rolloffFactor = 1; node.connect(gain).connect(pan); o.voice = { node, pan }; }
    o.voice.node.port.postMessage(b);
  }
  drop(o) { if (!o.voice) return; o.voice.node.port.postMessage(null); o.voice.node.disconnect(); o.voice.pan.disconnect(); o.voice = null; }
  ease(o, to, dt) { o.gape = (o.gape || 0) + (to - (o.gape || 0)) * Math.min(1, dt * (to > (o.gape || 0) ? 28 : 13)); return o.gape < .004 ? 0 : o.gape * .5; }
  move(a, o, to, dt) { const j = this.ease(o, to, dt); if (j || o.moved) { a.turn('jaw', V(1, 0, 0), j); o.moved = !!j; } }
  tick(dt) {
    const g = this.g, now = performance.now(), wob = .75 + .25 * Math.sin(now / 47); this.level = g.sound.an ? g.sound.talking() : 0; const was = this.moved; this.move(g.me, this, this.level * wob, dt); if (g.twin && (this.moved || was)) g.twin.b.jaw.quaternion.copy(g.me.b.jaw.quaternion);
    for (const o of g.net.others.values()) { const fresh = now - (o.spoke || 0) < 160; this.move(o.ape, o, fresh ? o.loud * wob : 0, dt); if (o.giant?.root.visible) o.giant.b.jaw && o.giant.turn('jaw', V(1, 0, 0), (o.gape || 0) * .5); if (o.voice && o.p) { o.voice.pan.positionX.value = o.p.x; o.voice.pan.positionY.value = o.p.y; o.voice.pan.positionZ.value = o.p.z; } }
  }
}
