// Связывает всё вместе: экран меню, забег, пауза, финиш.
import * as THREE from '../vendor/three.min.js';
import { createAds } from './ads.js';
import { Blueprint } from './models.js';
import { City } from './city.js';
import { Garage } from './garage.js';
import { listen } from './input.js';
import { Panels, drawWord, make } from './panels.js';
import { Progress } from './progress.js';
import { connectPlatform } from './platform.js';
import { Puppet } from './puppet.js';
import { Runner } from './runner.js';
import { Sound } from './sound.js';
import { Sparks } from './sparks.js';
import { Stage } from './stage.js';
import { connectCloud, load, onNews, save, send } from './store.js';
import { Track } from './track.js';

const content = JSON.parse(document.getElementById('content').textContent);
const $ = (id) => document.getElementById(id);
const CHANCE_TIME = 7; // секунд на решение после удара
const GOLD = ['#ffc933', '#ffe08a'], DUST = ['#e9d6c4', '#cdb39e'], WOOD = ['#c89a63', '#e2a084', '#f6d9bf', '#8d6539'];

// Площадка и сохранения нужны до всего остального: от них зависят язык и прогресс
const platform = await connectPlatform(content.platform);
await connectCloud(platform);

// ---------- язык ----------
const RUSSIAN_NEAR = ['be', 'kk', 'ky', 'tg', 'tk', 'uk', 'uz']; // своего перевода нет, русский ближе английского
const known = (code) => (Object.hasOwn(content.languages, code) ? code : RUSSIAN_NEAR.includes(code) ? 'ru' : null);
let language = load('language', null);
if (!Object.hasOwn(content.languages, language)) {
  const wanted = platform.language ? [platform.language] : navigator.languages ?? [navigator.language];
  language = wanted.map((code) => known(code.slice(0, 2))).find(Boolean) ?? 'en';
}
const t = (key) => content.texts[key][language];
const LOCALES = { ru: 'ru-RU', hy: 'hy-AM', en: 'en-US' };
/** Число так, как его пишут на выбранном языке; без digits — целое. */
const number = (n, digits = 0) => (digits ? n : Math.floor(n)).toLocaleString(LOCALES[language], { maximumFractionDigits: digits });

/** Подписи на странице: видны сразу, пока улица ещё грузится. */
function label() {
  document.documentElement.lang = language;
  document.title = t('title');
  for (const node of document.querySelectorAll('[data-t]')) node.textContent = t(node.dataset.t);
  for (const node of document.querySelectorAll('[data-label]')) node.setAttribute('aria-label', t(node.dataset.label));
}
label();

// ---------- мир ----------
let stage;
try {
  stage = new Stage($('view'));
} catch (error) {
  $('about').textContent = t('no_webgl');
  $('play').hidden = true;
  throw error;
}
await Promise.race([
  Promise.all([document.fonts.load('800 40px Unbounded', 'Ереван Yerevan'), document.fonts.load('800 40px "Noto Sans Armenian"', 'Երևան')]),
  new Promise((done) => setTimeout(done, 1500)),
]).catch(() => {});

const world = new THREE.Group();
stage.scene.add(world);
const city = new City(content, world, language);
const track = new Track(content, world);
stage.onQuality = (quality) => city.setReach([1, 0.85, 0.7, 0.55][quality], stage.scene.fog); // слабому устройству — улица покороче
const runner = new Runner(content.rules, track);
const sparks = new Sparks(world);
const sound = new Sound(load('sound', true));

const hero = new THREE.Group();
const blob = new THREE.Mesh(
  new THREE.CircleGeometry(0.5, 24).rotateX(-Math.PI / 2),
  new THREE.MeshBasicMaterial({ color: '#2a1018', transparent: true, opacity: 0.2, depthWrite: false }));
const board = new Blueprint(content.board).make();
stage.scene.add(hero, blob, board);

// ---------- карта ----------
let map;

/** Сначала скачиваем улицу, потом показываем: до этого на экране прежняя. */
async function setMap(next) {
  $('loading').hidden = false;
  try {
    const [pictures] = await Promise.all([Stage.load(next), city.load(next)]);
    map = next;
    city.setMap(map);
    track.setMap(map, city.pools);
    stage.setMap(map, content.lights[map.light], pictures);
    return true;
  } catch (error) {
    console.error(error);
    toast(t('no_map'));
    return false;
  } finally {
    $('loading').hidden = true;
  }
}

// ---------- персонажи ----------
const progress = new Progress(content);
const ads = createAds(content.progress.ads, platform, () => notice(t('ad_failed')));
let shown = Math.max(0, content.characters.findIndex((c) => c.key === load('character', '')));
const puppets = new Map();
let puppet;

function showCharacter(index) {
  shown = (index + content.characters.length) % content.characters.length;
  const spec = content.characters[shown];
  if (!puppets.has(spec.key)) puppets.set(spec.key, new Puppet(spec));
  hero.clear();
  puppet = puppets.get(spec.key);
  hero.add(puppet.root);
  puppet.wear(progress.levels(spec));
  if (progress.has(spec)) save('character', spec.key);
  drawMenu();
}

// ---------- экраны ----------
let screen = 'menu';
let place = null, ending = 0;
let revives = 0, adRevive = false, chanceLeft = 0, passed = false, rewards = [];

const fill = (key, values) => Object.entries(values).reduce((line, [name, value]) => line.replace(`{${name}}`, value), t(key));

function setScreen(name) {
  screen = name;
  document.body.dataset.screen = name;
  if (name === 'run') platform.play();
  else platform.rest();
}

function drawMenu() {
  const spec = content.characters[shown], mine = progress.has(spec), { coins } = progress;
  $('who').textContent = spec.name[language];
  $('about').textContent = spec.about[language];
  $('talent').textContent = spec.talent.text[language];
  $('before').hidden = $('after').hidden = content.characters.length < 2;
  $('wallet').textContent = number(coins);
  const play = $('play');
  play.disabled = !mine && coins < spec.price;
  play.textContent = mine ? t('play')
    : coins < spec.price ? `${t('need_more')} ${number(spec.price - coins)} ֏` : `${t('unlock')} ${number(spec.price)} ֏`;
  // подсказка нужна новичку, дальше на её месте рекорд
  const { score } = progress.record(map);
  $('hints').hidden = Object.keys(progress.records).length > 0;
  $('map-name').textContent = map.name[language];
  $('map-best').textContent = score ? `${t('best')}: ${number(score)}` : '';
  $('map-image').src = `static/img/maps/${map.key}.jpg`;
  panels.mark();
  $('to-garage').classList.toggle('new', mine && garage.ready);
  standOn('menu');
}

/** Персонаж стоит ровно над панелью этого экрана, а на широком — справа от неё. */
function standOn(name) {
  const sheet = document.querySelector(`#${name} .sheet`).getBoundingClientRect(), field = $('view').getBoundingClientRect();
  stage.floorAt = (sheet.top - 26 - field.top) / field.height;
  stage.sideAt = (sheet.right - field.left) / field.width;
}

const panels = new Panels({
  progress, ads, t, number,
  chosenMap: () => map,
  pickMap: async (next) => {
    if (!(await setMap(next))) return;
    save('map', next.key);
    drawMenu();
  },
  language: () => language,
  changed: () => drawMenu(),
  reward: (amount) => {
    sound.wake();
    sound.play(amount ? 'prize' : 'magnet');
    drawMenu();
  },
});

// ---------- гараж ----------
const garage = new Garage({
  progress, t, number, bonusTime: content.rules.bonusTime,
  language: () => language,
  hero: () => content.characters[shown],
  changed: () => drawGarage(),
  bought: () => {
    sound.wake();
    sound.play('prize');
    puppet.wear(progress.levels(content.characters[shown]));
    if (garage.tab === 'hero') {
      sparks.burst(0, 0.9, 0, 26, GOLD, 4.5, 0.12);
      hop = 1; // персонаж подпрыгивает от радости
    }
    $('garage-wallet').textContent = number(progress.coins);
  },
});

function drawGarage() {
  $('garage-who').textContent = content.characters[shown].name[language];
  $('garage-wallet').textContent = number(progress.coins);
  $('garage-before').hidden = $('garage-after').hidden = content.characters.filter((c) => progress.has(c)).length < 2;
  garage.draw();
  standOn('garage');
}

function openGarage() {
  // закрытого персонажа прокачать нельзя: показываем того, кем играли
  if (!progress.has(content.characters[shown])) {
    showCharacter(Math.max(0, content.characters.findIndex((c) => c.key === load('character', ''))));
  }
  setScreen('garage');
  drawGarage();
}

/** Следующий из открытых персонажей. */
function turnHero(step) {
  const all = content.characters;
  let next = shown;
  do next = (next + step + all.length) % all.length;
  while (!progress.has(all[next]));
  showCharacter(next);
  drawGarage();
}

function translate() {
  label();
  $('languages').replaceChildren(...Object.entries(content.languages).map(([code, name]) => {
    const button = document.createElement('button');
    button.textContent = name;
    button.lang = code;
    button.setAttribute('aria-pressed', code === language);
    button.onclick = () => {
      language = code;
      save('language', code);
      city.setLanguage(code);
      translate();
    };
    return button;
  }));
  drawMenu();
}

// Сообщения идут по очереди, чтобы не перебивать друг друга
const toasts = [];
let toastTimer = null;
function toast(...parts) {
  toasts.push(parts);
  if (!toastTimer) nextToast();
}
function nextToast() {
  const parts = toasts.shift();
  if (!parts) {
    $('toast').classList.remove('on');
    toastTimer = null;
    return;
  }
  $('toast').replaceChildren(...parts);
  $('toast').classList.add('on');
  toastTimer = setTimeout(nextToast, toasts.length ? 1000 : 1700);
}
/** Сообщение поверх любого экрана. */
function notice(text) {
  hush();
  $('toast').classList.add('notice');
  toast(text);
}
function hush() {
  $('toast').classList.remove('notice');
  toasts.length = 0;
  clearTimeout(toastTimer);
  toastTimer = null;
  $('toast').classList.remove('on');
}

function announce(list) {
  for (const { key, reward } of list) {
    rewards.push({ key, reward });
    sound.play('prize');
    toast(`${t(key)} +${number(reward)} ֏`);
  }
}

function toMenu() {
  if (screen === 'pause') bank(); // бросил забег — собранное всё равно остаётся
  hush();
  sound.stopMusic();
  runner.reset();
  track.reset();
  track.markRecord(0);
  city.reset();
  progress.roll();
  place = null;
  setScreen('menu');
  drawMenu();
}

// Тем временем играли на другом устройстве. Забег от этого не меняется, а суммы на экранах — да
onNews(() => {
  progress.restore();
  if (screen === 'menu') {
    progress.roll();
    drawMenu();
    if (!panels.root.hidden) panels.draw();
  }
  if (screen === 'garage') drawGarage();
  if (screen === 'menu' || screen === 'garage') puppet.wear(progress.levels(content.characters[shown]));
  if (screen === 'chance') offerPay();
  if (screen === 'over') drawNext();
});

function play() {
  if (!$('loading').hidden) return; // улица ещё строится
  sound.wake();
  const spec = content.characters[shown];
  if (!progress.has(spec)) {
    if (!progress.buy(spec)) return;
    save('character', spec.key);
    sound.play('prize');
    drawMenu();
    return;
  }
  hush();
  progress.startRun();
  runner.perks = progress.perks(spec, content.rules.bonusTime);
  track.leap = runner.perks.jump / content.rules.jumpHeight;
  runner.reset();
  track.reset();
  const { metres } = progress.record(map);
  track.markRecord(metres);
  city.reset();
  place = null;
  ending = 0;
  revives = 0;
  adRevive = false;
  passed = metres <= 60;
  rewards = [];
  document.activeElement?.blur();
  setScreen('run');
  sound.startMusic();
}

function pause() {
  if (screen !== 'run' || runner.dead) return;
  setScreen('pause');
  sound.stopMusic();
  $('resume').focus({ preventScroll: true });
}

function resume() {
  if (screen !== 'pause') return;
  sound.wake();
  document.activeElement?.blur();
  setScreen('run');
  sound.startMusic();
}

// ---------- второй шанс ----------
const revivePrice = () => content.progress.revivePrices[revives] ?? null;

const canPay = () => revivePrice() !== null && progress.coins + runner.purse >= revivePrice();

function offerPay() {
  $('chance-pay').hidden = !canPay();
  if (canPay()) $('chance-pay').textContent = fill('chance_pay', { n: number(revivePrice()) });
}

function crashed() {
  const canWatch = !adRevive && ads.ready('revive');
  // на первых метрах проще начать заново
  if (runner.s < 100 || (!canPay() && !canWatch)) return finish();
  hush();
  $('chance-score').textContent = number(runner.score);
  $('chance-ad').hidden = !canWatch;
  offerPay();
  chanceLeft = CHANCE_TIME;
  setScreen('chance');
}

function goOn() {
  runner.revive();
  sound.wake();
  document.activeElement?.blur();
  setScreen('run');
  sound.startMusic();
}

$('chance-pay').onclick = () => {
  if (!canPay()) return offerPay(); // эти драмы только что потратили на другом устройстве
  // сначала тратим накопленное, потом собранное в этом забеге
  const price = revivePrice(), fromPurse = Math.min(price, progress.coins);
  progress.spend(fromPurse);
  runner.paid += price - fromPurse;
  revives++;
  goOn();
};
$('chance-ad').onclick = async () => {
  chanceLeft = Infinity; // пока идёт реклама, время стоит
  const watched = await ads.show('revive');
  if (screen !== 'chance') return; // страницу закрывали, и забег уже засчитан
  if (watched) {
    adRevive = true;
    goOn();
  } else chanceLeft = CHANCE_TIME;
};
$('chance-end').onclick = () => finish();

// ---------- финиш ----------
function bank() {
  const best = progress.finish(map, Math.floor(runner.score), runner.s, runner.purse);
  progress.save();
  return best;
}

function finish() {
  if (screen === 'over') return;
  runner.runs = 1;
  announce(progress.sync(runner.totals, map));
  hush();
  const score = Math.floor(runner.score), isBest = bank();
  $('over').classList.toggle('best', isBest);
  $('verdict').textContent = isBest ? t('new_best') : t('score');
  $('final').textContent = number(score);
  $('metres').textContent = `${number(runner.s)} ${t('metres')}`;
  $('earned').textContent = number(runner.purse);
  $('record').textContent = number(progress.record(map).score);
  $('rewards').hidden = rewards.length === 0;
  $('rewards').lastElementChild.replaceChildren(...rewards.map(({ key, reward }) => make('li', make('span', t(key)), make('span', `+${number(reward)} ֏`))));
  const double = $('double');
  double.hidden = runner.purse < 1 || !ads.ready('double');
  double.disabled = false;
  double.textContent = fill('double_ad', { n: number(runner.purse) });
  drawNext();
  setScreen('over');
  send();
  if (content.online) {
    $('submit').hidden = score < 1;
    $('sent').textContent = '';
    $('submit').querySelector('button').disabled = false;
    $('name').value = load('name', '');
    fetch(`api/scores?map=${map.key}`).then((r) => r.json()).then(({ top }) => drawTop(top)).catch(() => {});
  }
  $('over').scrollTop = 0;
}

/** Ближайшая цель: сколько осталось до следующего персонажа или карты. */
function drawNext() {
  const goal = progress.nextGoal;
  $('next').hidden = !goal;
  if (!goal) return;
  const left = goal.price - progress.coins, name = goal.name[language];
  $('next').firstElementChild.textContent = left > 0 ? fill('next_goal', { name, n: number(left) }) : fill('goal_ready', { name });
  $('next').querySelector('i').style.setProperty('--part', Math.min(1, progress.coins / goal.price));
}

$('next').onclick = () => {
  const goal = progress.nextGoal;
  toMenu();
  if (content.characters.includes(goal)) showCharacter(content.characters.indexOf(goal));
  else panels.open('maps', $('map-pick'));
};

$('double').onclick = async () => {
  const extra = runner.purse;
  $('double').disabled = true;
  if (await ads.show('double')) {
    progress.earn(extra);
    sound.play('prize');
    $('earned').textContent = number(extra * 2);
    $('double').textContent = t('doubled');
    drawNext();
  } else $('double').disabled = false;
};

function drawTop(top) {
  $('leaders').hidden = top.length === 0;
  $('top').replaceChildren(...top.map((run) => {
    const row = document.createElement('li'), name = document.createElement('span'), score = document.createElement('b');
    name.textContent = run.name;
    score.textContent = number(run.score);
    row.append(name, score);
    return row;
  }));
}

$('submit').addEventListener('submit', async (event) => {
  event.preventDefault();
  const button = $('submit').querySelector('button'), name = $('name').value.trim();
  if (!name) return;
  button.disabled = true;
  save('name', name);
  try {
    const answer = await fetch('api/scores', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        name, score: Math.floor(runner.score), distance: Math.floor(runner.s), coins: runner.coins,
        seconds: runner.seconds, character: puppet.spec.key, map: map.key,
      }),
    });
    if (!answer.ok) throw new Error(answer.status);
    const { top } = await answer.json();
    $('sent').textContent = t('saved');
    drawTop(top);
  } catch {
    $('sent').textContent = t('save_failed');
    button.disabled = false;
  }
});

$('play').onclick = play;
$('again').onclick = play;
$('resume').onclick = resume;
$('stop').onclick = pause;
$('to-garage').onclick = openGarage;
$('garage-before').onclick = () => turnHero(-1);
$('garage-after').onclick = () => turnHero(1);
$('garage-back').onclick = () => {
  setScreen('menu');
  drawMenu();
  $('to-garage').focus({ preventScroll: true });
};
$('before').onclick = () => showCharacter(shown - 1);
$('after').onclick = () => showCharacter(shown + 1);
for (const button of document.querySelectorAll('.to-menu')) button.onclick = toMenu;
$('sound').onclick = () => {
  save('sound', sound.toggle());
  $('sound').classList.toggle('off', !sound.enabled);
};
$('sound').classList.toggle('off', !sound.enabled);

listen($('view'), (action) => {
  if (action === 'pause') {
    if (screen === 'garage') $('garage-back').click();
    else if (screen === 'pause') resume();
    else pause();
    return true;
  }
  if (!$('panel').hidden || !$('ad').hidden) return false;
  if (screen === 'garage' && (action === 'left' || action === 'right')) {
    turnHero(action === 'left' ? -1 : 1);
    return true;
  }
  if (screen === 'menu' && (action === 'left' || action === 'right') && content.characters.length > 1) {
    showCharacter(shown + (action === 'left' ? -1 : 1));
    return true;
  }
  if (screen !== 'run') return false;
  if (action === 'left') runner.move(-1);
  if (action === 'right') runner.move(1);
  if (action === 'up') runner.jump();
  if (action === 'down') runner.duck();
  return true;
});
addEventListener('visibilitychange', () => document.hidden && pause());
addEventListener('blur', pause);
// Страницу закрыли или обновили посреди забега: собранное не пропадает. true — раньше, чем store.js отправит всё в облако
addEventListener('pagehide', () => {
  if (!['run', 'pause', 'chance'].includes(screen)) return;
  setScreen('pause'); // из меню забег не засчитается второй раз, если браузер вернёт эту же страницу
  toMenu();
}, true);
addEventListener('contextmenu', (event) => !event.target.closest?.('input') && event.preventDefault());

// Площадка просит замереть: реклама, другая вкладка, свёрнутое окно
let held = false;
platform.onHold((on) => {
  held = on;
  if (on) pause();
  sound.hold(on);
});

// ---------- бонусы на экране ----------
const badges = Object.fromEntries(Object.keys(content.powerups).map((key) => {
  const badge = make('div.bonus', '', make('i'));
  badge.hidden = true;
  $('bonuses').append(badge);
  return [key, badge];
}));

const shownText = new Map();
function put(id, value) {
  if (shownText.get(id) === value) return; // не трогаем страницу без нужды
  shownText.set(id, value);
  $(id).textContent = value;
}

function drawHud() {
  put('score', number(runner.score));
  put('coins', number(runner.purse));
  $('twice').hidden = runner.bonus.coffee <= 0;
  for (const [key, badge] of Object.entries(badges)) {
    const left = runner.bonus[key];
    badge.hidden = left <= 0;
    if (left > 0) {
      if (badge.firstChild.data !== t(key)) badge.firstChild.data = t(key);
      badge.lastChild.style.setProperty('--left', (left / runner.perks.time[key]).toFixed(3));
    }
  }
}

// ---------- кадр ----------
let time = 0, turn = 0, dust = 0, hop = 0;

function pickLetter() {
  const { word } = progress, done = progress.takeLetter();
  sparks.burst(runner.x, runner.y + 1, runner.s, 16, ['#c8203f', '#ffc933'], 5, 0.13);
  toast(drawWord(word, done ? word.letters.length : progress.daily.letters));
  if (done) announce([done]);
}

function handleEvents() {
  for (const name of runner.events) {
    sound.play(name);
    if (name === 'coin') sparks.burst(runner.x, runner.y + 0.9, runner.s + 0.4, 3, GOLD, 3, 0.09);
    if (name === 'land') sparks.burst(runner.x, runner.y + 0.05, runner.s, 7, DUST, 2.4, 0.13);
    if (name === 'smash') { sparks.burst(runner.x, 1, runner.s + 1, 34, WOOD, 9, 0.24); stage.shake = 0.8; }
    if (name === 'bump') { sparks.burst(runner.x, runner.y + 0.8, runner.s, 10, DUST, 4, 0.13); stage.shake = 0.7; }
    if (name === 'crash') { sparks.burst(runner.x, runner.y + 0.8, runner.s + 0.4, 24, [...DUST, '#f4a259'], 6, 0.16); stage.shake = 1.3; }
    if (name === 'spared') toast(t('spared'));
    if (name === 'letter') pickLetter();
    if (name in badges) { sparks.burst(runner.x, runner.y + 1, runner.s, 14, GOLD, 5, 0.12); toast(t(name)); }
  }
  runner.events.length = 0;
}

function advance(dt) {
  time += dt;
  const running = screen !== 'menu' && screen !== 'garage';
  if (screen === 'run') {
    if (!runner.dead) {
      // маленькие шаги, чтобы на большой скорости не пролетать сквозь препятствия
      const steps = Math.ceil(dt / (1 / 120));
      for (let i = 0; i < steps; i++) runner.step(dt / steps);
      track.spawn(runner.s);
      handleEvents();
      announce(progress.sync(runner.totals, map));
      if (!passed && runner.s > progress.record(map).metres) {
        passed = true;
        sound.play('place');
        toast(t('farthest'));
      }
      const here = city.at(runner.s).place;
      if (here !== place) {
        if (place) sound.play('place');
        place = here;
        toast(here.name[language]);
      }
      if (runner.dead) {
        platform.rest();
        ending = 1.15;
        sound.stopMusic();
      }
    } else if ((ending -= dt) <= 0) crashed();
  }
  if (screen === 'chance') {
    chanceLeft -= dt;
    $('chance-end').style.setProperty('--part', Math.max(0, Math.min(1, chanceLeft / CHANCE_TIME)));
    if (chanceLeft <= 0) finish();
  }
  if (screen !== 'pause') track.update(dt, runner.s, time);
  city.update(runner.s);
  world.position.z = runner.s;

  // персонаж
  if (screen !== 'pause') {
    const flying = runner.bonus.lavash > 0 && !runner.dead, state = running ? runner.state : 'idle';
    puppet.update(dt, state, running ? 1.5 + runner.speed * 0.055 : 1);
    // в гараже персонаж поворачивается так, чтобы были видны обновки со всех сторон
    const facing = running ? Math.PI : screen === 'garage' ? 0.5 + Math.sin(time * 0.7) * 1.9 : Math.sin(time * 0.6) * 0.45;
    turn += (facing - turn) * (1 - Math.exp(-dt * (running ? 9 : 4)));
    hop = Math.max(0, hop - dt * 1.9);
    const lean = running ? (track.laneX(runner.lane) - runner.x) * 0.16 : 0;
    const lift = flying ? 0.28 + Math.sin(time * 5) * 0.05 : 0;
    hero.position.set(runner.x, runner.y + lift + (running ? 0 : Math.sin(hop * Math.PI) * 0.55), 0);
    hero.rotation.set(0, turn - lean * 1.6, lean * 0.7);
    // после удара персонаж мигает, пока неуязвим
    hero.visible = !(runner.safe > 0.25 && Math.floor(time * 14) % 2);
    board.visible = flying;
    board.position.set(runner.x, runner.y + lift - 0.12, 0);
    board.rotation.set(Math.sin(time * 6) * 0.05, 0, lean);
    const floor = runner.floor();
    blob.position.set(runner.x, floor + 0.02, 0);
    blob.scale.setScalar(1 / (1 + (runner.y - floor) * 0.45));
    if (screen === 'run' && state === 'run' && (dust -= dt) < 0) {
      dust = 0.13;
      sparks.burst(runner.x, runner.y + 0.05, runner.s - 0.4, 1, DUST, 1.3, 0.1);
    }
    sparks.update(dt);
  }
  stage.follow(dt, runner.x, runner.y, running, runner.s);
  if (running) drawHud();
}

track.nextLetter = () => progress.letter;
const wanted = content.maps.find((m) => m.key === load('map', ''));
map = wanted && progress.hasMap(wanted) ? wanted : content.maps[0];
translate();
showCharacter(shown);
// без улицы показывать нечего, поэтому первую карту просим, пока не загрузится
while (!(await setMap(map))) {
  await new Promise((again) => setTimeout(again, 3000));
  map = content.maps[0];
}
addEventListener('resize', () => {
  if (screen === 'menu') drawMenu();
  if (screen === 'garage') drawGarage();
});
advance(0.001);

if (location.hash === '#debug') {
  // Для проверок: время двигает тест, а не экран
  window.vazord = { setMap: (key) => setMap(content.maps.find((m) => m.key === key)), hero: () => puppet, platform, held: () => held, progress, stage, city, track, runner, advance, play, screen: () => screen, content };
} else {
  stage.render(); // первый кадр уже на экране, когда площадка узнаёт о готовности
  let before = performance.now();
  stage.renderer.setAnimationLoop((now) => {
    const real = (now - before) / 1000;
    before = now;
    if (document.hidden || held) return;
    advance(Math.min(0.05, Math.max(0, real)));
    stage.render();
    if (screen === 'run' && real < 0.5) stage.watchSpeed(real);
  });
}
platform.ready();
