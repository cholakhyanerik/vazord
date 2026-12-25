// Дорога: препятствия, монеты и бонусы. Узоры приходят из vazord/patterns.py.
import * as THREE from '../vendor/three.min.js';
import { Blueprint, Pool } from './models.js';
import { LetterPool } from './letters.js';

const COINS = 220;
const BEHIND = 14; // сколько метров позади ещё держим объекты
const RAMP = 6; // длина помоста перед троллейбусом
const pick = (list) => list[Math.floor(Math.random() * list.length)];

export class Track {
  constructor(content, world) {
    this.rules = content.rules;
    this.patterns = content.patterns;
    this.world = world;
    this.map = content.maps[0]; // скорость, цена монет и сложность зависят от карты
    this.leap = 1; // во сколько раз выше обычного прыгает персонаж
    this.specs = content.obstacles.map((o) => ({ ...o, pool: null }));
    this.byCell = Map.groupBy ? Map.groupBy(this.specs, (o) => o.cell) : this.groupByCell();
    this.byCell.set('M', this.byCell.get('V'));
    this.bonusPools = Object.fromEntries(
      Object.entries(content.powerups).map(([key, parts]) => [key, new Pool(new Blueprint(parts, { bright: true }), world)]));

    this.letterEvery = content.progress.letterEvery;
    this.letters = new LetterPool(world);
    this.nextLetter = () => null; // какая буква слова дня нужна сейчас
    this.record = new Blueprint(content.recordLine).make();
    this.record.visible = false;
    world.add(this.record);

    const [coin] = new Blueprint(content.coin, { bright: true }).make().children;
    this.coinMesh = new THREE.InstancedMesh(coin.geometry, coin.material, COINS);
    this.coinMesh.frustumCulled = false;
    this.coinMesh.castShadow = true;
    world.add(this.coinMesh);
    this.dummy = new THREE.Object3D();
    this.items = [];
    this.coins = [];
    this.bonuses = [];
    this.debris = [];
    this.reset();
  }

  /** Модели препятствий для этой карты: у каждого времени суток свои. */
  setMap(map, pools) {
    this.reset();
    this.map = map;
    for (const spec of this.specs) spec.pool = pools.get(`${spec.key} ${map.light}`);
  }

  groupByCell() {
    const map = new Map();
    for (const spec of this.specs) map.set(spec.cell, [...(map.get(spec.cell) ?? []), spec]);
    return map;
  }

  reset() {
    for (const item of [...this.items, ...this.debris]) item.spec.pool.give(item.mesh);
    for (const bonus of this.bonuses) bonus.pool.give(bonus.mesh);
    this.items = [];
    this.debris = [];
    this.coins = [];
    this.bonuses = [];
    this.nextRow = this.rules.firstRow;
    this.nextBonus = this.rules.bonusEvery * 0.6;
    this.letterAt = this.letterEvery * 0.45;
    this.lastLane = 1;
    this.last = null;
  }

  /** Черта там, где закончился самый дальний забег. */
  markRecord(distance) {
    this.record.visible = distance > 60;
    this.record.position.z = -distance;
  }

  /** Освобождает дорогу перед персонажем, который продолжает забег. */
  clear(from, to) {
    this.items = this.items.filter((item) => {
      const front = this.front(item, from);
      if (front > to || front + item.spec.length < from) return true;
      item.spec.pool.give(item.mesh);
      return false;
    });
  }

  laneX(lane) {
    return (lane - 1) * this.rules.lane;
  }

  speedAt(s) {
    return this.map.speed * Math.min(this.rules.speedMax, this.rules.speedStart + s * this.rules.speedPerMetre);
  }

  /** Передний край препятствия. Встречная маршрутка подъезжает к своему ряду вместе с игроком. */
  front(item, s) {
    if (!item.moving) return item.s;
    return item.s + Math.min((item.s - s) * 0.35, item.slack);
  }

  put(cell, lane, s, gap) {
    const spec = pick(this.byCell.get(cell));
    const mesh = spec.pool.take();
    const item = { spec, lane, s, mesh, x: this.laneX(lane), moving: cell === 'M', slack: gap * 1.55 - spec.length };
    mesh.position.set(item.x, 0, -s);
    this.items.push(item);
  }

  spawn(s) {
    while (this.nextRow < s + this.rules.view) this.addPattern();
  }

  addPattern() {
    const level = this.map.level + Math.floor(this.nextRow / this.rules.levelEvery);
    const ready = this.patterns.filter((p) => p.level <= level && p !== this.last);
    // свежие узоры выпадают чаще простых
    const fresh = ready.filter((p) => p.level >= Math.min(level, 3) - 1);
    const pattern = pick(fresh.length ? fresh : ready);
    this.last = pattern;

    const mirror = Math.random() < 0.5;
    const flip = (lane) => (mirror ? 2 - lane : lane);
    const gap = this.rules.gapBase + this.rules.gapPerSpeed * this.speedAt(this.nextRow);
    const start = this.nextRow;

    pattern.rows.forEach((row, i) => {
      [...row].forEach((cell, column) => {
        const s = start + i * gap, lane = flip(column);
        if (cell === '.') return;
        if (cell === 'R') {
          this.put('R', lane, s - RAMP, gap);
          this.put('B', lane, s, gap);
        } else this.put(cell, lane, s, gap);
      });
    });

    // Тропа из монет показывает один из безопасных проходов
    const near = pattern.routes.filter((r) => Math.abs(flip(r[0]) - this.lastLane) <= 1);
    const route = pick(near.length ? near : pattern.routes);
    const lanes = route.map(flip), cells = route.map((column, i) => pattern.rows[i][column]);
    if (Math.random() < 0.72 || cells.includes('R')) this.layCoins(start, gap, lanes, cells);
    if (start > this.nextBonus) {
      const i = Math.floor(Math.random() * lanes.length);
      const roof = 'RB'.includes(cells[i]) ? 2.7 : 0;
      this.addBonus(start + (i + (roof ? 0.3 : 0.5)) * gap, lanes[i], roof);
      this.nextBonus = start + this.rules.bonusEvery;
    } else if (start > this.letterAt && this.nextLetter() && !this.bonuses.some((b) => b.key === 'letter')) {
      const i = Math.floor(Math.random() * lanes.length), roof = 'RB'.includes(cells[i]) ? 2.7 : 0;
      this.addLetter(this.nextLetter(), start + (i + (roof ? 0.3 : 0.5)) * gap, lanes[i], roof);
      this.letterAt = start + this.letterEvery;
    }
    this.lastLane = lanes.at(-1);
    this.route = [...(this.route ?? []), ...lanes.map((lane, i) => ({ s: start + i * gap, lane, cell: cells[i] }))].slice(-60);
    this.nextRow = start + (pattern.rows.length + 0.35) * gap;
  }

  layCoins(start, gap, lanes, cells) {
    const step = 2.5, end = start + (lanes.length - 0.45) * gap;
    for (let s = start - 5; s < end; s += step) {
      const at = Math.max(0, (s - start) / gap), i = Math.min(lanes.length - 1, Math.floor(at)), part = at - i;
      const next = Math.min(lanes.length - 1, i + 1);
      // полосу меняем в середине промежутка между рядами
      const shift = Math.min(1, Math.max(0, (part - 0.5) / 0.22));
      const lane = lanes[i] + (lanes[next] - lanes[i]) * shift;
      let y = 0.75;
      for (const k of [i, next]) {
        const row = start + k * gap, d = s - row - 0.45;
        if (cells[k] === 'L' && Math.abs(d) < 4.6) y = Math.max(y, 0.75 + 1.75 * this.leap * (1 - (d / 4.6) ** 2));
        if (cells[k] === 'H' && Math.abs(d) < 3) y = 0.42;
        if ('RB'.includes(cells[k]) && s < row + 12) {
          if (s >= row) y = 3.4;
          else if (cells[k] === 'R' && s > row - RAMP) y = 0.75 + (2.7 * (s - row + RAMP)) / RAMP;
          else if (cells[k] === 'B') y = 4.2;
        }
      }
      if (this.coins.length < COINS) this.coins.push({ s, x: this.laneX(lane), y, pull: 0 });
    }
  }

  addBonus(s, lane, roof) {
    const key = pick(Object.keys(this.bonusPools));
    const mesh = this.bonusPools[key].take();
    mesh.scale.setScalar(1.25);
    this.bonuses.push({ key, pool: this.bonusPools[key], mesh, s, x: this.laneX(lane), y: 1.05 + roof });
  }

  addLetter(char, s, lane, roof) {
    this.bonuses.push({ key: 'letter', pool: this.letters, mesh: this.letters.take(char), s, x: this.laneX(lane), y: 1.15 + roof });
  }

  /** Препятствие, которое снёс летящий лаваш. */
  knock(item) {
    this.items = this.items.filter((other) => other !== item);
    this.debris.push({ ...item, age: 0, spin: (Math.random() - 0.5) * 8, side: item.lane === 1 ? (Math.random() < 0.5 ? -1 : 1) : item.lane - 1 });
  }

  update(dt, s, time) {
    const old = s - BEHIND;
    this.items = this.items.filter((item) => {
      const front = this.front(item, s);
      if (front + item.spec.length < old) {
        item.spec.pool.give(item.mesh);
        return false;
      }
      item.mesh.position.z = -front;
      return true;
    });
    this.debris = this.debris.filter((bit) => {
      bit.age += dt;
      if (bit.age > 1.1) {
        bit.spec.pool.give(bit.mesh);
        return false;
      }
      bit.mesh.position.x += bit.side * 16 * dt;
      bit.mesh.position.y = Math.max(0, 11 * bit.age - 14 * bit.age * bit.age);
      bit.mesh.position.z -= 20 * dt;
      bit.mesh.rotation.z = bit.age * bit.spin * 0.6;
      bit.mesh.rotation.y = bit.age * bit.spin;
      return true;
    });
    this.bonuses = this.bonuses.filter((bonus) => {
      if (bonus.taken || bonus.s < old) {
        bonus.pool.give(bonus.mesh);
        return false;
      }
      bonus.mesh.position.set(bonus.x, bonus.y + Math.sin(time * 3) * 0.12, -bonus.s);
      // буква покачивается, а не крутится, чтобы её было видно
      bonus.mesh.rotation.y = bonus.key === 'letter' ? Math.sin(time * 2.6) * 0.5 : time * 2.4;
      return true;
    });
    this.coins = this.coins.filter((coin) => !coin.taken && coin.s > old);
    this.coins.forEach((coin, i) => {
      this.dummy.position.set(coin.x, coin.y, -coin.s);
      this.dummy.rotation.y = time * 3.2 + coin.s * 0.25;
      this.dummy.updateMatrix();
      this.coinMesh.setMatrixAt(i, this.dummy.matrix);
    });
    this.coinMesh.count = this.coins.length;
    this.coinMesh.instanceMatrix.needsUpdate = true;
  }
}
