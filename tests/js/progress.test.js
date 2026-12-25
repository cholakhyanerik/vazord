// Прогресс игрока с настоящим содержимым игры.
import assert from 'node:assert/strict';
import { beforeEach, mock, test } from 'node:test';

import { gameContent, open, storage } from './browser.js';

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
  await connectCloud({ hasCloud: cloud !== undefined, readCloud: async () => structuredClone(cloud), writeCloud() {} });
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
