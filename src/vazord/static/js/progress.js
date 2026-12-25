// Прогресс игрока: драмы, персонажи, карты, задания дня, слово, подарки, прокачка.
// Правила и суммы приходят из vazord/progress.py и vazord/garage.py. Здесь нет ни графики, ни страницы.
import { load, localDay, save } from './store.js';

/** Номер дня: одинаковый у всех, у кого сегодня одно и то же число. */
const dayNumber = (day) => Math.round(Date.parse(`${day}T00:00:00Z`) / 864e5);

// Шаги перебора заданий для трёх групп: подобраны так, чтобы наборы подолгу не повторялись
const STEPS = [[1, 2, 1], [2, 3, 3], [3, 4, 1]];

export class Progress {
  constructor({ progress, characters, maps, stats }, now = () => new Date()) {
    this.rules = progress;
    this.characters = characters;
    this.maps = maps;
    this.stats = stats;
    this.now = now;
    this.missions = [];
    this.totals = {}; // счётчики нынешнего забега
    this.restore();
    this.roll();
  }

  /** Берёт сохранённое: при запуске и когда пришёл прогресс с другого устройства, хотя бы и посреди забега. */
  restore() {
    this.coins = load('coins', 0);
    this.records = load('records', {}); // карта → { score, metres }
    this.owned = new Set(load('owned', []));
    this.ownedMaps = new Set(load('maps', []));
    this.trained = load('stats', {}); // персонаж → { качество: уровень }
    const bought = load('upgrades', {});
    this.upgrades = Object.fromEntries(['magnet', 'coffee', 'lavash'].map((key) => [key, Math.min(bought[key] ?? 0, this.rules.upgradePrices.length)]));
    this.gift = { step: 0, last: '', ...load('gift', {}) };
    const day = this.daily?.day, fresh = load('daily', {});
    // у нас уже новый день, просто он не сохранён, или у того устройства спешат часы
    if (day && ((fresh.day ?? '') < day || fresh.day > this.today)) return;
    this.daily = fresh;
    if (day && day !== fresh.day) this.roll(); // задания и счётчики всегда одного дня
    // в общих счётчиках нынешний забег уже есть, а в счётчиках нового дня его и не должно быть: дальше считаем только прибавку
    this.base = Object.fromEntries(this.missions.map(({ id, kind }) => [id, (this.daily.counts[id] ?? 0) - (this.totals[kind] ?? 0)]));
  }

  get today() {
    return localDay(this.now());
  }

  /** Новый день — новые задания и слово. */
  roll() {
    const day = this.today, n = dayNumber(day);
    if (this.daily.day !== day) this.daily = { day, counts: {}, done: [], all: false, letters: 0, adGifts: 0 };
    this.missions = this.rules.missions.map((group, i) => group[(n * STEPS[i][0] + Math.floor(n / 5) * STEPS[i][1] + Math.floor(n / 25) * STEPS[i][2]) % group.length]);
    // два задания одного вида в один день скучны: второе заменяем соседним
    this.missions.forEach((mission, i) => {
      const group = this.rules.missions[i];
      let at = group.indexOf(mission);
      while (this.missions.slice(0, i).some((other) => other.kind === group[at].kind)) at = (at + 1) % group.length;
      this.missions[i] = group[at];
    });
    this.word = this.rules.words[n % this.rules.words.length];
  }

  save() {
    save('coins', this.coins);
    save('records', this.records);
    save('owned', [...this.owned]);
    save('maps', [...this.ownedMaps]);
    save('stats', this.trained);
    save('upgrades', this.upgrades);
    save('gift', this.gift);
    save('daily', this.daily);
  }

  earn(amount) {
    this.coins += amount;
    this.save();
  }

  spend(amount) {
    if (this.coins < amount) return false;
    this.coins -= amount;
    this.save();
    return true;
  }

  // ---------- персонажи ----------
  has(character) {
    return character.price === 0 || this.owned.has(character.key);
  }

  buy(character) {
    if (this.has(character) || !this.spend(character.price)) return false;
    this.owned.add(character.key);
    this.save();
    return true;
  }

  // ---------- карты ----------
  hasMap(map) {
    return map.price === 0 || this.ownedMaps.has(map.key);
  }

  buyMap(map) {
    if (this.hasMap(map) || !this.spend(map.price)) return false;
    this.ownedMaps.add(map.key);
    this.save();
    return true;
  }

  record(map) {
    return this.records[map.key] ?? { score: 0, metres: 0 };
  }

  /** Самое дешёвое из ещё закрытого: персонаж или карта. */
  get nextGoal() {
    const closed = [...this.characters.filter((c) => !this.has(c)), ...this.maps.filter((m) => !this.hasMap(m))];
    return closed.sort((a, b) => a.price - b.price)[0] ?? null;
  }

  // ---------- прокачка персонажа ----------
  level(character, stat) {
    return Math.min(this.trained[character.key]?.[stat.key] ?? 0, stat.values.length - 1);
  }

  /** Уровни всех качеств: { jump: 3, … }. */
  levels(character) {
    return Object.fromEntries(this.stats.map((stat) => [stat.key, this.level(character, stat)]));
  }

  trainPrice(character, stat) {
    return character.prices[this.level(character, stat)] ?? null;
  }

  train(character, stat) {
    const price = this.trainPrice(character, stat);
    if (price === null || !this.has(character) || !this.spend(price)) return false;
    (this.trained[character.key] ??= {})[stat.key] = this.level(character, stat) + 1;
    this.save();
    return true;
  }

  /** Чем этот персонаж отличается в забеге: качества, талант и бонусы вместе. */
  perks(character, bonusTime) {
    const value = Object.fromEntries(this.stats.map((stat) => [stat.key, stat.values[this.level(character, stat)]]));
    const forgiven = this.stats.reduce((sum, stat) => sum + stat.livesAt.filter((n) => n <= this.level(character, stat)).length, 0);
    return {
      jump: value.jump, laneTime: value.agility, stumble: value.armor, coin: value.luck,
      lives: character.talent.lives + forgiven, slide: character.talent.slide, time: this.bonusTimes(bonusTime, character),
    };
  }

  // ---------- прокачка бонусов ----------
  upgradePrice(key) {
    return this.rules.upgradePrices[this.upgrades[key]] ?? null;
  }

  upgrade(key) {
    const price = this.upgradePrice(key);
    if (price === null || !this.spend(price)) return false;
    this.upgrades[key]++;
    this.save();
    return true;
  }

  /** Сколько секунд длится каждый бонус у этого персонажа. */
  bonusTimes(base, character) {
    return Object.fromEntries(Object.entries(base).map(([key, seconds]) => [
      key, (seconds + this.upgrades[key] * this.rules.upgradeSeconds) * (character.talent.bonusTime[key] ?? 1),
    ]));
  }

  // ---------- подарок дня ----------
  get giftReady() {
    return this.gift.last < this.today; // часы, переведённые назад, подарка не дают
  }

  get giftAmount() {
    return this.rules.gifts[this.gift.step % this.rules.gifts.length];
  }

  claimGift() {
    if (!this.giftReady) return 0;
    const amount = this.giftAmount;
    this.gift = { step: this.gift.step + 1, last: this.today };
    this.earn(amount);
    return amount;
  }

  get adGiftsLeft() {
    return Math.max(0, this.rules.ads.giftsPerDay - this.daily.adGifts);
  }

  claimAdGift() {
    if (this.adGiftsLeft === 0) return 0;
    this.daily.adGifts++;
    this.earn(this.rules.ads.gift);
    return this.rules.ads.gift;
  }

  // ---------- задания ----------
  startRun() {
    this.roll();
    this.base = { ...this.daily.counts };
    this.totals = {};
  }

  /** Сверяет счётчики забега с заданиями и возвращает то, что выполнено только что. */
  sync(totals, map) {
    const fresh = [];
    this.totals = totals;
    for (const mission of this.missions) {
      if (mission.map && mission.map !== map.key) continue;
      const { kind, goal, id, perRun } = mission, before = this.base[id] ?? 0, now = totals[kind] ?? 0;
      this.daily.counts[id] = Math.min(goal, Math.max(this.daily.counts[id] ?? 0, perRun ? now : before + now));
      if (this.daily.counts[id] >= goal && !this.daily.done.includes(id)) {
        this.daily.done.push(id);
        this.earn(mission.reward);
        fresh.push({ key: 'goal_done', reward: mission.reward });
      }
    }
    if (!this.daily.all && this.missions.every((m) => this.daily.done.includes(m.id))) {
      this.daily.all = true;
      this.earn(this.rules.allMissions);
      fresh.push({ key: 'goals_all', reward: this.rules.allMissions });
    }
    return fresh;
  }

  count(mission) {
    return Math.floor(this.daily.counts[mission.id] ?? 0);
  }

  // ---------- слово дня ----------
  get letter() {
    return this.word.letters[this.daily.letters] ?? null;
  }

  takeLetter() {
    if (!this.letter) return null;
    this.daily.letters++;
    if (this.letter) {
      this.save();
      return null;
    }
    this.earn(this.rules.wordReward);
    return { key: 'word_done', reward: this.rules.wordReward };
  }

  // ---------- конец забега ----------
  finish(map, score, distance, coins) {
    const { score: best, metres } = this.record(map);
    this.records[map.key] = { score: Math.max(best, score), metres: Math.max(metres, Math.floor(distance)) };
    this.earn(coins);
    return score > best;
  }
}
