// Прогресс игрока с настоящим содержимым игры.
import assert from 'node:assert/strict';
import { beforeEach, describe, mock, test } from 'node:test';

import { gameContent, open, storage, turn } from './browser.js';

const content = gameContent();
const KEYS = ['coins', 'purse', 'records', 'owned', 'maps', 'upgrades', 'stats', 'gift', 'daily', 'character', 'map', 'savedAt', 'synced'];
const BONUSES = Object.keys(content.rules.bonusTime);
const JUNK = [null, 5, -1, 1e999, 'x', true, [], [null, 7], {}, { centre: null, cat: null, evil: 1 }, { centre: 5, cat: { jump: null } },
  { centre: { score: 'x' }, cat: { jump: 2.5 } }, { magnet: 99, step: 'x', last: {}, day: '2026-12-25' },
  { last: { toString: 1 }, day: { toString: 1 } }];

beforeEach(() => {
  mock.timers.reset();
  mock.timers.enable({ apis: ['setTimeout', 'Date'], now: new Date(2026, 11, 25, 12) });
});

/** Игра с этим сохранением: в браузере и, если есть, в облаке. */
async function start(browser, cloud) {
  const { connectCloud, Progress } = await open(storage(browser), 'store.js', 'progress.js');
  await connectCloud({ hasCloud: cloud !== undefined, readCloud: async () => structuredClone(cloud), writeCloud() {}, onAccount() {} });
  return new Progress(content);
}

/** Всё, к чему прикасаются меню, гараж, подарок и конец забега. */
function play(progress) {
  for (const character of content.characters) {
    for (const stat of content.stats) {
      assert.ok(Number.isFinite(stat.values[progress.level(character, stat)]));
      progress.trainPrice(character, stat);
    }
    assert.ok(Object.values(progress.perks(character, content.rules.bonusTime).time).every(Number.isFinite));
  }
  assert.deepEqual(Object.keys(progress.upgrades).toSorted(), BONUSES.toSorted());
  assert.ok(BONUSES.every((key) => progress.upgradePrice(key) !== undefined));
  progress.missions.filter((mission) => progress.daily.done.includes(mission.id));
  progress.startRun();
  progress.sync({ runs: 1 }, content.maps[0]);
  progress.takeLetter();
  progress.claimGift();
  progress.finish(content.maps[0], 10, 10, 1);
  assert.ok(Number.isFinite(progress.coins) && progress.coins > 0);
  assert.ok(Object.values(progress.records[content.maps[0].key]).every(Number.isFinite));
}

test('испорченное сохранение не мешает играть', async () => {
  const good = { savedAt: 1, coins: 50, owned: ['penka'], gift: { step: 2, last: '2026-12-24' } };
  for (const junk of JUNK) {
    const bad = Object.fromEntries(KEYS.map((key) => [key, junk])); // негодно всё сразу: каждый ключ проверяется сам по себе
    for (const [browser, cloud] of [[bad], [good, bad], [good, { ...bad, savedAt: 2 }], [bad, good], [good, junk]]) {
      try {
        play(await start(browser, cloud));
      } catch (error) {
        throw new Error(`в браузере ${JSON.stringify(browser)}, в облаке ${JSON.stringify(cloud)}`, { cause: error });
      }
    }
  }
});

test('негодное значение из облака не заменяет хорошее', async () => {
  const mine = { synced: true, savedAt: 1, coins: 5000, owned: ['penka'], gift: { step: 6, last: '2026-12-24' } };
  const progress = await start(mine, { synced: true, savedAt: 2, coins: null, owned: 5, gift: { last: '2026-12-24' } });
  assert.equal(progress.coins, 5000);
  assert.ok(progress.owned.has('penka'));
  assert.equal(progress.gift.step, 6);
});

test('уровень выше последнего считается последним', async () => {
  const stats = Object.fromEntries(content.characters.map(({ key }) => [key, Object.fromEntries(content.stats.map((stat) => [stat.key, 99]))]));
  const progress = await start({ stats, upgrades: { magnet: 99 } });
  play(progress);
  for (const character of content.characters) {
    for (const stat of content.stats) assert.equal(progress.trainPrice(character, stat), null);
  }
  assert.equal(progress.upgradePrice('magnet'), null);
});

describe('прогресс с другого устройства посреди игры', () => {
  const [mission] = content.progress.missions[0], { id, kind } = mission;
  let cloud, phone, store, progress;

  /** На другом устройстве тем временем сохранили вот это, и игрок вернулся сюда. */
  async function news(data) {
    mock.timers.tick(60_000);
    cloud = { ...cloud, ...data, savedAt: Date.now() };
    await turn(phone, false);
  }

  beforeEach(async () => {
    cloud = null;
    phone = storage();
    store = await open(phone, 'store.js', 'progress.js');
    await store.connectCloud({ hasCloud: true, readCloud: async () => structuredClone(cloud), writeCloud(data) { cloud = structuredClone(data); }, onAccount() {} });
    progress = new store.Progress(content);
    store.onNews(() => progress.restore());
  });

  test('следующее сохранение не отменяет чужого', async () => {
    progress.earn(100);
    await store.send();
    const before = progress.coins;
    await news({ purse: { ...cloud.purse, 'd-other': { earned: 5000, spent: 0 } }, coins: before + 5000, owned: ['usach'] });
    assert.equal(progress.coins, before + 5000);
    progress.earn(10);
    await store.send();
    assert.equal(cloud.coins, before + 5010);
    assert.deepEqual(cloud.owned, ['usach']);
    assert.deepEqual(cloud.purse['d-other'], { earned: 5000, spent: 0 });
  });

  test('забег, который другое устройство уже видело, не считается дважды', async () => {
    progress.startRun();
    progress.missions = [mission]; // известное задание вместо сегодняшнего
    progress.sync({ [kind]: 2 }, content.maps[0]);
    progress.earn(1); // посреди забега что-то сохранилось и ушло в облако
    await store.send();
    await news({ daily: { ...cloud.daily, counts: { [id]: 3 } } }); // а там прибавили ещё
    progress.sync({ [kind]: 2 }, content.maps[0]);
    assert.equal(progress.count(mission), 3);
    progress.sync({ [kind]: 3 }, content.maps[0]);
    assert.equal(progress.count(mission), 4);
  });

  test('награды за задания не выплачиваются снова, когда другое устройство сохранилось позже', async () => {
    progress.startRun();
    const totals = Object.fromEntries(progress.missions.map((each) => [each.kind, each.goal]));
    const play = () => content.maps.forEach((map) => progress.sync(totals, map));
    play();
    assert.ok(progress.daily.all);
    const { coins } = progress;
    await store.send();
    await news({ daily: { ...cloud.daily, counts: {}, done: [], all: false, letters: 0, adGifts: 0 } });
    play();
    assert.equal(progress.coins, coins);
  });

  test('полночь посреди забега: вчерашнее не оплачивается заново и не портит новый день', async () => {
    progress.startRun();
    const totals = Object.fromEntries(content.progress.missions.flat().map((each) => [each.kind, each.goal]));
    const play = () => content.maps.forEach((map) => progress.sync(totals, map));
    play();
    const { coins } = progress;
    await store.send();
    mock.timers.tick(13 * 60 * 60_000);
    await news({ daily: { day: '2026-12-26', counts: {}, done: [], all: false, letters: 0, adGifts: 0 } });
    const ids = (each) => each.missions.map(({ id }) => id), tomorrow = new store.Progress(content, () => new Date(2026, 11, 26, 12));
    assert.deepEqual(ids(progress), ids(tomorrow));
    const perRun = progress.missions.filter((each) => each.perRun); // рекорд забега засчитывается тому дню, в котором забег кончился
    play();
    assert.equal(progress.daily.day, '2026-12-26');
    assert.deepEqual(progress.daily.done, perRun.map((each) => each.id));
    assert.equal(progress.coins, coins + perRun.reduce((sum, each) => sum + each.reward, 0));
  });

  test('своя же запись в облаке не удваивает забег', async () => {
    progress.startRun();
    progress.missions = [mission]; // известное задание вместо сегодняшнего
    progress.sync({ [kind]: 1 }, content.maps[0]);
    progress.earn(1); // посреди забега что-то сохранилось и ушло в облако
    await store.send();
    progress.sync({ [kind]: 2 }, content.maps[0]);
    mock.timers.tick(60_000);
    await turn(phone, false);
    progress.sync({ [kind]: 2 }, content.maps[0]);
    assert.equal(progress.count(mission), 2);
  });

  test('вчерашние задания не возвращаются', async () => {
    await news({ daily: { day: '2026-12-24', counts: { [id]: 2 }, done: [id], all: true, letters: 3, adGifts: 3 } });
    assert.equal(progress.daily.day, progress.today);
    assert.deepEqual(progress.daily.done, []);
  });
});
