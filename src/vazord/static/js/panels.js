// Окна меню: подарок дня, задания со словом дня, выбор карты.

export const icon = (name, className = '') => {
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg'), use = document.createElementNS('http://www.w3.org/2000/svg', 'use');
  use.setAttribute('href', `#i-${name}`);
  svg.setAttribute('aria-hidden', 'true');
  if (className) svg.setAttribute('class', className);
  svg.append(use);
  return svg;
};

/** Короткая запись элемента: make('div.row', дети…). */
export function make(tag, ...children) {
  const [name, ...classes] = tag.split('.'), node = document.createElement(name);
  if (classes.length) node.className = classes.join(' ');
  node.append(...children.filter((child) => child !== null && child !== undefined));
  return node;
}

export function drawWord(word, count) {
  const box = make('div.word', ...[...word.letters].map((char, i) => make(i < count ? 'span.got' : 'span', char)));
  box.lang = 'hy';
  return box;
}

/** Сумма со значком драма. */
export const drawSum = (amount, number) => make('span.sum', icon('dram'), number(amount));

export class Panels {
  constructor({ progress, ads, t, number, language, changed, reward, chosenMap, pickMap }) {
    Object.assign(this, { progress, ads, t, number, language, changed, reward, chosenMap, pickMap });
    this.root = document.getElementById('panel');
    this.body = document.getElementById('panel-body');
    this.title = document.getElementById('panel-title');
    this.tiles = [...document.querySelectorAll('[data-panel]')];
    for (const tile of this.tiles) tile.onclick = () => this.open(tile.dataset.panel, tile);
    document.getElementById('panel-close').onclick = () => this.close();
    this.root.addEventListener('click', (event) => event.target === this.root && this.close());
    this.root.addEventListener('keydown', (event) => event.key === 'Escape' && this.close());
  }

  open(name, from) {
    this.name = name;
    this.from = from;
    this.progress.roll();
    this.root.hidden = false;
    this.draw();
    document.getElementById('panel-close').focus({ preventScroll: true });
  }

  close() {
    this.root.hidden = true;
    this.from?.focus({ preventScroll: true });
    this.changed();
  }

  /** Точка на кнопке: там есть что забрать или купить. */
  mark() {
    const { progress } = this, can = {
      gift: progress.giftReady,
      goals: false,
      maps: progress.maps.some((map) => !progress.hasMap(map) && map.price <= progress.coins),
    };
    for (const tile of this.tiles) tile.classList.toggle('new', can[tile.dataset.panel]);
    const done = progress.missions.filter((m) => progress.daily.done.includes(m.id)).length;
    document.getElementById('goals-count').textContent = `${done}/${progress.missions.length}`;
  }

  sum(amount) {
    return drawSum(amount, this.number);
  }

  bar(part) {
    const fill = make('i'), bar = make('div.bar', fill);
    fill.style.setProperty('--part', Math.min(1, part));
    return bar;
  }

  text(key, values) {
    return Object.entries(values).reduce((line, [name, value]) => line.replace(`{${name}}`, value), this.t(key));
  }

  draw() {
    this.root.dataset.name = this.name;
    this.title.textContent = this.t(`${this.name}_title`);
    this.body.replaceChildren(...this[this.name]());
  }

  gift() {
    const { progress } = this, { gifts, ads } = progress.rules, ready = progress.giftReady;
    // сразу после подарка показываем неделю, в которой его забрали
    const taken = progress.gift.step - (ready ? 0 : 1), week = Math.floor(taken / gifts.length) * gifts.length;
    const days = make('ol.days', ...gifts.map((amount, i) => {
      const past = week + i < progress.gift.step, now = ready && week + i === progress.gift.step;
      return make(past ? 'li.past' : now ? 'li.now' : 'li', icon(past ? 'check' : 'dram'), this.number(amount));
    }));
    const claim = make('button.go', ready ? this.text('claim', { n: this.number(progress.giftAmount) }) : this.t('gift_tomorrow'));
    claim.disabled = !ready;
    claim.onclick = () => {
      this.reward(progress.claimGift());
      this.draw();
    };
    const parts = [days, claim, make('p', this.t('gift_rule'))];
    if (this.ads.ready('gift')) {
      const watch = make('button.go.gold', this.text('gift_ad', { n: ads.gift }));
      watch.disabled = progress.adGiftsLeft === 0;
      watch.onclick = async () => {
        watch.disabled = true;
        if (await this.ads.show('gift')) this.reward(progress.claimAdGift());
        this.draw();
      };
      parts.push(watch, make('p', this.text('gift_ad_left', { n: progress.adGiftsLeft })));
    }
    return parts;
  }

  goals() {
    const { progress } = this, { daily, word, rules } = progress, language = this.language();
    const complete = daily.letters >= word.letters.length;
    const wordBox = make('div.wordbox',
      make('h3', `${this.t('word_title')}: ${word.meaning[language]}`),
      drawWord(word, daily.letters),
      make('div', make('span', this.t(complete ? 'word_done' : 'word_hint')), this.sum(rules.wordReward)));
    const rows = progress.missions.map((mission) => {
      const done = daily.done.includes(mission.id), count = progress.count(mission);
      return make(done ? 'div.row.ready' : 'div.row',
        make('b', mission.text[language].replace('{n}', this.number(mission.goal))),
        done ? icon('check') : this.sum(mission.reward),
        done ? null : this.bar(count / mission.goal),
        done ? null : make('small', `${this.number(count)} / ${this.number(mission.goal)}`));
    });
    const all = make(daily.all ? 'div.row.ready' : 'div.row', make('b', this.t('goals_all')), daily.all ? icon('check') : this.sum(rules.allMissions));
    return [wordBox, ...rows, all];
  }

  maps() {
    const { progress } = this, language = this.language(), chosen = this.chosenMap();
    return progress.maps.map((map) => {
      const mine = progress.hasMap(map), here = map === chosen, { score } = progress.record(map);
      const image = make('img');
      image.src = `static/img/maps/${map.key}.jpg`;
      image.alt = '';
      const facts = [
        map.coins > 1 && this.text('map_coins', { n: this.number(map.coins, 2) }),
        map.speed > 1 && this.text('map_speed', { n: this.number(map.speed, 2) }),
        score > 0 && `${this.t('best')}: ${this.number(score)}`,
      ].filter(Boolean);
      const pick = make(mine ? 'button.buy.pick' : 'button.buy', mine ? this.t(here ? 'map_here' : 'map_pick') : this.sum(map.price));
      pick.disabled = here || (!mine && map.price > progress.coins);
      pick.setAttribute('aria-label', `${map.name[language]}: ${mine ? this.t(here ? 'map_here' : 'map_pick') : `${map.price} ֏`}`);
      pick.onclick = () => {
        if (!mine) {
          if (!progress.buyMap(map)) return;
          this.reward(1);
        }
        this.pickMap(map);
        this.close();
      };
      return make(`article.map${here ? '.here' : ''}${mine ? '' : '.closed'}`,
        image,
        make('div', make('b', map.name[language]), make('p', map.about[language]),
          facts.length ? make('ul', ...facts.map((fact) => make('li', fact))) : null),
        pick);
    });
  }
}
