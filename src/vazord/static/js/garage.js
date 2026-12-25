// Гараж: прокачка персонажа и бонусов. Персонаж стоит рядом и сразу показывает обновку.
import { drawSum, icon, make } from './panels.js';

export class Garage {
  constructor({ progress, bonusTime, t, number, language, hero, bought, changed }) {
    Object.assign(this, { progress, bonusTime, t, number, language, hero, bought, changed });
    this.tab = 'hero';
    this.root = document.getElementById('shop');
    this.tabs = [...document.querySelectorAll('[data-tab]')];
    for (const tab of this.tabs) tab.onclick = () => {
      this.tab = tab.dataset.tab;
      this.changed();
    };
  }

  /** Есть ли что купить прямо сейчас. */
  get ready() {
    const { progress } = this, hero = this.hero(), enough = (price) => (price ?? Infinity) <= progress.coins;
    return progress.stats.some((stat) => enough(progress.trainPrice(hero, stat)))
      || Object.keys(progress.upgrades).some((key) => enough(progress.upgradePrice(key)));
  }

  draw() {
    for (const tab of this.tabs) tab.setAttribute('aria-pressed', tab.dataset.tab === this.tab);
    this.root.replaceChildren(...(this.tab === 'hero' ? this.stats() : this.bonuses()));
  }

  stats() {
    const { progress } = this, hero = this.hero(), language = this.language();
    return progress.stats.map((stat) => {
      const level = progress.level(hero, stat), { digits } = stat;
      const life = stat.livesAt.includes(level + 1);
      return this.row({
        key: stat.key, name: stat.name[language], level, levels: stat.values.length - 1, price: progress.trainPrice(hero, stat),
        text: stat.show[language].replace('{n}', this.change(stat.values[level], stat.values[level + 1], digits)),
        extra: life ? this.t('extra_life') : null,
        buy: () => progress.train(hero, stat),
      });
    });
  }

  bonuses() {
    const { progress } = this, { upgradePrices, upgradeSeconds } = progress.rules;
    return Object.keys(progress.upgrades).map((key) => {
      const level = progress.upgrades[key], price = progress.upgradePrice(key), seconds = this.bonusTime[key] + level * upgradeSeconds;
      return this.row({
        key, name: this.t(key), level, levels: upgradePrices.length, price,
        text: this.t('bonus_time').replace('{n}', this.change(seconds, price === null ? undefined : seconds + upgradeSeconds)),
        buy: () => progress.upgrade(key),
      });
    });
  }

  /** «Сейчас → после покупки». */
  change(now, next, digits = 1) {
    const show = (n) => this.number(n, digits);
    return next === undefined ? show(now) : `${show(now)} → ${show(next)}`;
  }

  row({ key, name, level, levels, price, text, extra = null, buy }) {
    const button = make('button.buy', price === null ? this.t('max') : drawSum(price, this.number));
    button.disabled = price === null || price > this.progress.coins;
    button.setAttribute('aria-label', `${name}: ${price === null ? this.t('max') : `${price} ֏`}`);
    button.dataset.key = key;
    button.onclick = () => {
      if (!buy()) return;
      this.bought();
      this.draw();
      this.root.querySelector(`[data-key="${key}"]`).focus({ preventScroll: true });
    };
    const pips = make('div.pips', ...Array.from({ length: levels }, (_, i) => make(i < level ? 'i.on' : 'i')));
    return make('div.stat',
      icon(key),
      make('div', make('b', name), make('small', text, extra && make('em', extra)), pips),
      button);
  }
}
