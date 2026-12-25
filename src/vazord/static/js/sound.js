// Весь звук синтезируется в браузере: ни одного аудиофайла.

const BEAT = 60 / 132 / 1.5; // восьмая в размере 6/8
const ROOT = 146.83; // ре
const HIJAZ = [0, 1, 4, 5, 7, 8, 10, 12, 13, 16];
// ритм дхола на два такта: D — низкий удар, t — высокий, . — пауза
const DHOL = 'D.tD.tD.ttt.';
// мотивы: ступени лада, «-» — пауза
const TUNES = [
  '4-323-1-2321', '1-234-5-4321', '7-654-5-4-3-', '0-123-2-1-0-',
  '4-565-4-3-23', '7-8767-5-4-5', '4-3-2-321-0-', '5-4-3-4-----',
];

export class Sound {
  constructor(enabled) {
    this.enabled = enabled;
    this.context = null;
  }

  /** Браузер разрешает звук только после касания, поэтому включаем его здесь. */
  wake() {
    if (!this.context) {
      const Context = window.AudioContext ?? window.webkitAudioContext;
      if (!Context) return;
      this.context = new Context();
      this.master = this.context.createGain();
      this.master.gain.value = this.enabled ? 0.8 : 0;
      const limiter = this.context.createDynamicsCompressor();
      this.master.connect(limiter).connect(this.context.destination);
      this.music = this.context.createGain();
      this.music.gain.value = 0;
      this.music.connect(this.master);
      const length = this.context.sampleRate * 0.5;
      this.noise = this.context.createBuffer(1, length, this.context.sampleRate);
      const data = this.noise.getChannelData(0);
      for (let i = 0; i < length; i++) data[i] = Math.random() * 2 - 1;
    }
    if (this.context.state === 'suspended' && !this.held) this.context.resume().catch(() => {});
  }

  /** Полная тишина, пока площадка показывает рекламу или страница не на виду. */
  hold(on) {
    this.held = on;
    if (!this.context) return;
    (on ? this.context.suspend() : this.context.resume()).catch(() => {});
  }

  toggle() {
    this.enabled = !this.enabled;
    this.wake();
    if (this.context) this.master.gain.setTargetAtTime(this.enabled ? 0.8 : 0, this.context.currentTime, 0.03);
    return this.enabled;
  }

  tone(type, from, to, time, volume, { at = 0, out = this.master, attack = 0.004 } = {}) {
    const start = this.context.currentTime + at, osc = this.context.createOscillator(), gain = this.context.createGain();
    osc.type = type;
    osc.frequency.setValueAtTime(from, start);
    osc.frequency.exponentialRampToValueAtTime(Math.max(20, to), start + time);
    gain.gain.setValueAtTime(0.0001, start);
    gain.gain.exponentialRampToValueAtTime(volume, start + attack);
    gain.gain.exponentialRampToValueAtTime(0.0001, start + time);
    osc.connect(gain).connect(out);
    osc.start(start);
    osc.stop(start + time + 0.02);
  }

  hiss(frequency, time, volume, { at = 0, out = this.master, q = 1 } = {}) {
    const start = this.context.currentTime + at, source = this.context.createBufferSource();
    const filter = this.context.createBiquadFilter(), gain = this.context.createGain();
    source.buffer = this.noise;
    filter.type = 'bandpass';
    filter.frequency.value = frequency;
    filter.Q.value = q;
    gain.gain.setValueAtTime(volume, start);
    gain.gain.exponentialRampToValueAtTime(0.0001, start + time);
    source.connect(filter).connect(gain).connect(out);
    source.start(start, 0, Math.min(0.49, time));
  }

  play(name) {
    if (!this.context || !this.enabled || this.held) return;
    const now = this.context.currentTime;
    switch (name) {
      case 'coin': {
        // подряд собранные монеты звучат всё выше
        this.chain = now - (this.lastCoin ?? 0) < 0.5 ? Math.min(12, (this.chain ?? 0) + 1) : 0;
        this.lastCoin = now;
        const pitch = 880 * 2 ** (this.chain / 12);
        this.tone('triangle', pitch, pitch, 0.07, 0.16);
        this.tone('triangle', pitch * 1.5, pitch * 1.5, 0.16, 0.13, { at: 0.05 });
        break;
      }
      case 'lane': this.hiss(1400, 0.09, 0.1); break;
      case 'jump': this.tone('sine', 260, 620, 0.2, 0.2); break;
      case 'land': this.tone('sine', 150, 60, 0.1, 0.22); break;
      case 'slide': this.hiss(700, 0.32, 0.22, { q: 0.7 }); break;
      case 'bump': this.tone('square', 180, 80, 0.16, 0.13); this.hiss(400, 0.14, 0.3); break;
      case 'smash': this.hiss(900, 0.4, 0.45, { q: 0.5 }); this.tone('sine', 220, 50, 0.35, 0.35); break;
      case 'crash':
        this.hiss(300, 0.5, 0.6, { q: 0.4 });
        this.tone('sawtooth', 300, 55, 0.6, 0.2);
        break;
      case 'letter': this.tone('triangle', 660, 660, 0.12, 0.15); this.tone('triangle', 990, 990, 0.2, 0.14, { at: 0.08 }); break;
      case 'prize':
        [0, 4, 7, 12, 16].forEach((n, i) => this.tone('triangle', 523 * 2 ** (n / 12), 523 * 2 ** (n / 12), 0.3, 0.14, { at: i * 0.07 }));
        break;
      case 'place':
      case 'magnet':
      case 'coffee':
      case 'lavash':
        [0, 4, 7, 12].forEach((n, i) => this.tone('triangle', 440 * 2 ** (n / 12), 440 * 2 ** (n / 12), 0.22, 0.13, { at: i * 0.06 }));
        break;
      default:
    }
  }

  startMusic() {
    if (!this.context || this.timer) return;
    this.beat = 0;
    this.nextBeat = this.context.currentTime + 0.1;
    this.tune = TUNES[0];
    this.timer = setInterval(() => this.schedule(), 50);
    this.music.gain.setTargetAtTime(0.5, this.context.currentTime, 0.2);
  }

  stopMusic() {
    if (!this.timer) return;
    clearInterval(this.timer);
    this.timer = null;
    this.music.gain.setTargetAtTime(0, this.context.currentTime, 0.15);
  }

  schedule() {
    while (this.nextBeat < this.context.currentTime + 0.2) {
      const at = Math.max(0, this.nextBeat - this.context.currentTime), i = this.beat % 12, bar = Math.floor(this.beat / 12);
      const out = this.music;
      if (i === 0) this.tune = TUNES[(bar * 3 + (bar % 8 > 3 ? 1 : 0)) % TUNES.length];
      if (DHOL[i] === 'D') this.tone('sine', 120, 52, 0.2, 0.6, { at, out });
      if (DHOL[i] === 't') this.hiss(1900, 0.06, 0.28, { at, out, q: 1.6 });
      const step = this.tune[i];
      if (step !== '-' && bar % 8 !== 7) {
        const note = ROOT * 2 * 2 ** (HIJAZ[Number(step)] / 12);
        this.tone('triangle', note, note, 0.34, 0.22, { at, out });
        this.tone('sawtooth', note * 2, note * 2, 0.12, 0.035, { at, out });
      }
      if (i % 6 === 0) this.tone('triangle', ROOT / 2, ROOT / 2, 0.5, 0.26, { at, out, attack: 0.02 });
      this.beat++;
      this.nextBeat += BEAT;
    }
  }
}
