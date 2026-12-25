// Физика бега: полосы, прыжок, подкат, столкновения. Без графики, поэтому её легко проверять.

const HALF = 1.0; // половина ширины препятствия
const BODY = 0.32; // половина ширины персонажа
const LENGTH = 0.42; // половина длины персонажа
const TALL = 1.3, LOW = 0.62; // высота стоя и в подкате
const STEP = 0.45; // на такой край можно заскочить

export class Runner {
  constructor(rules, track) {
    this.rules = rules;
    this.track = track;
    this.events = [];
    // талант персонажа и прокачка, см. Progress.perks
    this.perks = {
      jump: rules.jumpHeight, laneTime: rules.laneTime, stumble: rules.stumbleTime, coin: 1, lives: 0, slide: 1, time: rules.bonusTime,
    };
    this.reset();
  }

  reset() {
    Object.assign(this, {
      s: 0, x: 0, y: 0, vy: 0, lane: 1, backLane: 1, slide: 0, grounded: true, pace: 1,
      stumble: 0, safe: 0, dead: false, score: 0, coins: 0, drams: 0, paid: 0, seconds: 0, wantJump: 0, wantSlide: 0,
      bonus: { magnet: 0, coffee: 0, lavash: 0 },
      lives: this.perks.lives, jumps: 0, slides: 0, roof: 0, bonuses: 0, runs: 0,
    });
    this.events.length = 0;
  }

  /** Драмы, собранные в этом забеге: монета может стоить больше одного. */
  get purse() {
    return Math.floor(this.drams + 1e-6) - this.paid;
  }

  /** Счётчики для заданий дня. */
  get totals() {
    return {
      runCoins: Math.floor(this.drams + 1e-6), distance: this.s, reach: this.s, jumps: this.jumps,
      slides: this.slides, roof: this.roof, bonuses: this.bonuses, runs: this.runs,
    };
  }

  /** Второй шанс: встаёт на ту же дорогу, препятствия рядом убраны. */
  revive() {
    this.track.clear(this.s - 14, this.s + 38);
    Object.assign(this, {
      dead: false, y: 0, vy: 0, grounded: true, slide: 0, stumble: 0, safe: 2.2, pace: 0.7, wantJump: 0, wantSlide: 0,
      x: this.track.laneX(this.lane), backLane: this.lane,
    });
  }

  get speed() {
    return this.track.speedAt(this.s) * this.pace;
  }

  get state() {
    if (this.dead) return 'fall';
    if (this.slide > 0) return 'slide';
    if (!this.grounded) return 'jump';
    return this.bonus.lavash > 0 ? 'idle' : 'run';
  }

  move(direction) {
    const lane = this.lane + direction;
    if (this.dead || lane < 0 || lane > 2) return;
    this.backLane = this.lane;
    this.lane = lane;
    this.events.push('lane');
  }

  jump() { this.wantJump = 0.16; }
  duck() { this.wantSlide = 0.16; }

  step(dt) {
    if (this.dead) return;
    const { rules, perks } = this;
    this.seconds += dt;
    this.pace = Math.min(1, this.pace + dt * 0.35);
    this.stumble = Math.max(0, this.stumble - dt);
    this.safe = Math.max(0, this.safe - dt);
    for (const key in this.bonus) this.bonus[key] = Math.max(0, this.bonus[key] - dt);

    const ahead = this.speed * dt;
    this.s += ahead;
    this.score += ahead * (this.bonus.coffee > 0 ? 2 : 1);

    const target = this.track.laneX(this.lane), reach = (rules.lane / perks.laneTime) * dt;
    this.x += Math.max(-reach, Math.min(reach, target - this.x));

    this.wantJump -= dt;
    this.wantSlide -= dt;
    if (this.wantJump > 0 && this.grounded) {
      this.vy = (4 * perks.jump) / rules.jumpTime; // время в воздухе не зависит от высоты
      this.grounded = false;
      this.slide = 0;
      this.wantJump = 0;
      this.jumps++;
      this.events.push('jump');
    }
    if (this.wantSlide > 0) {
      if (!this.grounded) this.vy = Math.min(this.vy, -22); // подкат в воздухе — быстро вниз
      else {
        if (this.slide <= 0) this.slides++;
        this.slide = rules.slideTime * perks.slide;
        this.wantSlide = 0;
        this.events.push('slide');
      }
      if (!this.grounded) this.wantSlide = 0.05;
    }
    if (this.grounded) this.slide = Math.max(0, this.slide - dt);

    const floor = this.floor();
    if (this.grounded && floor < this.y - 0.3) this.grounded = false; // сбежал с крыши
    if (this.grounded) this.y = floor;
    else {
      this.vy -= ((8 * perks.jump) / rules.jumpTime ** 2) * dt;
      this.y += this.vy * dt;
      if (this.y <= floor && this.vy <= 0) {
        this.y = floor;
        this.vy = 0;
        this.grounded = true;
        this.events.push('land');
      }
    }
    if (this.grounded && this.y > 2) this.roof += ahead;
    if (this.safe <= 0) this.collide();
    this.collect(dt);
  }

  /** Высота опоры под лапами: дорога, помост или крыша. */
  floor() {
    let best = 0;
    for (const { spec, x, front } of this.near(0.15)) {
      if (Math.abs(this.x - x) > HALF + BODY * 0.6 || spec.rule === 'high') continue;
      if (spec.rule === 'ramp') {
        const h = spec.top * Math.min(1, Math.max(0, (this.s - front) / spec.length));
        if (this.y >= h - 0.8) best = Math.max(best, h);
      } else if (this.y >= spec.top - STEP) best = Math.max(best, spec.top);
    }
    return best;
  }

  *near(margin) {
    for (const item of this.track.items) {
      const front = this.track.front(item, this.s);
      if (this.s + margin >= front && this.s - margin <= front + item.spec.length) {
        yield { item, spec: item.spec, x: item.x, front };
      }
    }
  }

  collide() {
    const head = this.y + (this.slide > 0 ? LOW : TALL);
    for (const { item, spec, x, front } of this.near(LENGTH)) {
      const off = Math.abs(this.x - x);
      if (off > HALF + BODY) continue;
      if (spec.rule === 'ramp') {
        const h = spec.top * Math.min(1, Math.max(0, (this.s - front) / spec.length));
        if (this.y >= h - 0.8) continue;
      } else if (spec.rule === 'high') {
        if (head <= spec.bottom || this.y >= spec.top - STEP) continue;
      } else if (this.y >= spec.top - (spec.rule === 'low' ? 0.5 : STEP)) continue;

      if (this.bonus.lavash > 0) {
        this.bonus.lavash = 0;
        this.safe = 1.4;
        this.track.knock(item);
        this.events.push('smash');
        return;
      }
      const sideways = off > 0.7 && Math.abs(this.x - this.track.laneX(this.lane)) > 0.01;
      if (sideways && this.stumble <= 0) {
        this.lane = this.backLane;
        this.stumble = this.perks.stumble;
        this.pace = 0.8;
        this.safe = 0.2;
        this.events.push('bump');
        return;
      }
      if (this.lives > 0) {
        this.lives--;
        this.safe = 1.6;
        this.track.knock(item);
        this.events.push('smash', 'spared');
        return;
      }
      this.dead = true;
      this.events.push('crash');
      return;
    }
  }

  collect(dt) {
    const magnet = this.bonus.magnet > 0, middle = this.y + (this.slide > 0 ? 0.35 : 0.75);
    for (const coin of this.track.coins) {
      if (coin.taken) continue;
      const ds = coin.s - this.s, dx = coin.x - this.x, dy = coin.y - middle;
      if (magnet && ds < 13 && ds > -3) coin.pull = Math.min(1, coin.pull + dt * 5);
      if (coin.pull > 0) {
        const k = 1 - Math.exp(-dt * 16 * coin.pull);
        coin.x -= dx * k;
        coin.y -= dy * k;
        coin.s -= ds * k * 0.8;
      }
      if (Math.abs(ds) < 0.95 && Math.abs(dx) < 1 && Math.abs(dy) < 1.15) {
        coin.taken = true;
        this.coins++;
        this.drams += this.perks.coin * this.track.map.coins;
        this.score += this.rules.coinScore * (this.bonus.coffee > 0 ? 2 : 1);
        this.events.push('coin');
      }
    }
    for (const bonus of this.track.bonuses) {
      if (bonus.taken) continue;
      if (Math.abs(bonus.s - this.s) < 1.1 && Math.abs(bonus.x - this.x) < 1.2 && Math.abs(bonus.y - middle) < 1.5) {
        bonus.taken = true;
        this.events.push(bonus.key);
        if (bonus.key === 'letter') continue;
        this.bonus[bonus.key] = this.perks.time[bonus.key];
        this.bonuses++;
      }
    }
  }
}
