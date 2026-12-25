// Задания дня, подарок и слово: награда названа заранее, даётся один раз, а пропущенный день ничего не отнимает.
import assert from 'node:assert/strict';
import { beforeEach, describe, test } from 'node:test';

import { gameContent, open, storage } from './browser.js';

const content = gameContent(), { gifts, missions, allMissions, words, wordReward, ads } = content.progress;
const [centre] = content.maps;
const day = (n, hour = 12, minute = 0) => new Date(2026, 11, 25 + n, hour, minute);

let phone, now, progress;

/** Игру открыли заново в этот день. */
async function start(date = now) {
  now = date;
  const { Progress } = await open(phone, 'store.js', 'progress.js');
  progress = new Progress(content, () => now);
  return progress;
}

/** Забег с такими счётчиками. Возвращает, сколько драмов принесли задания. */
function run(totals, map = centre) {
  const { coins } = progress;
  progress.startRun();
  progress.sync(totals, map);
  progress.sync(totals, map); // кадр за кадром счётчики те же
  return progress.coins - coins;
}

/** Забег, в котором выполнены все нынешние задания. */
const everything = () => Object.fromEntries(progress.missions.map(({ kind, goal }) => [kind, goal]));

beforeEach(() => {
  phone = storage();
  return start(day(0));
});

describe('задания', () => {
  test('каждый день три, по одному из каждой группы, все разного вида и не такие, как вчера', () => {
    let yesterday = '';
    for (let n = 0; n < 800; n++) {
      now = day(n);
      progress.roll();
      const today = progress.missions;
      assert.equal(today.length, 3);
      today.forEach((mission, i) => assert.ok(missions[i].includes(mission)));
      assert.equal(new Set(today.map(({ kind }) => kind)).size, 3, `${now}: два задания одного вида`);
      const set = today.map(({ id }) => id).join();
      assert.notEqual(set, yesterday, `${now}: задания те же, что вчера`);
      yesterday = set;
    }
  });

  test('каждое задание когда-нибудь выпадает', () => {
    const seen = new Set();
    for (let n = 0; n < 200; n++) {
      now = day(n);
      progress.roll();
      for (const { id } of progress.missions) seen.add(id);
    }
    assert.deepEqual([...seen].toSorted(), missions.flat().map(({ id }) => id).toSorted());
  });

  test('награда за каждое и за все три даётся один раз, даже если открыть игру снова', async () => {
    const promised = progress.missions.reduce((sum, { reward }) => sum + reward, allMissions);
    assert.equal(run(everything()), promised);
    assert.equal(run(everything()), 0);
    await start(day(0, 23, 59));
    assert.equal(run(everything()), 0);
    assert.equal(progress.coins, promised);
  });

  test('новый день — новые задания с нуля', async () => {
    run(everything());
    await start(day(1, 0, 0));
    assert.ok(progress.missions.every((mission) => progress.count(mission) === 0));
    assert.deepEqual(progress.daily.done, []);
    assert.ok(run(everything()) > 0);
  });

  test('сделанное копится за день, а задания на один забег — нет', () => {
    for (const mission of missions.flat()) {
      progress.daily = { day: progress.today, counts: {}, done: [], all: false, letters: 0, adGifts: 0 };
      const { kind, goal, reward, perRun } = mission, map = content.maps.find(({ key }) => key === mission.map) ?? centre;
      const half = { [kind]: Math.ceil(goal / 2) }, paid = [0, 1].map(() => {
        const { coins } = progress;
        progress.startRun();
        progress.missions = [mission, { ...mission, id: 'другое', kind: 'другое' }]; // чтобы не добавилась награда за все
        progress.sync(half, map);
        return progress.coins - coins;
      });
      assert.deepEqual(paid, [0, perRun ? 0 : reward], mission.id);
    }
  });

  test('задание для своей карты на других не засчитывается', () => {
    const local = missions.flat().filter(({ map }) => map);
    assert.ok(local.length);
    for (const mission of local) {
      progress.startRun();
      progress.missions = [mission];
      for (const map of content.maps.filter(({ key }) => key !== mission.map)) {
        progress.sync({ [mission.kind]: mission.goal }, map);
        assert.equal(progress.count(mission), 0, `${mission.id} на карте ${map.key}`);
      }
    }
  });
});

describe('подарок дня', () => {
  test('один в день, по кругу, и сумма названа заранее', async () => {
    for (let n = 0; n < gifts.length * 2; n++) {
      await start(day(n));
      assert.ok(progress.giftReady);
      assert.equal(progress.giftAmount, gifts[n % gifts.length]);
      const { coins } = progress;
      assert.equal(progress.claimGift(), gifts[n % gifts.length]);
      assert.equal(progress.coins - coins, gifts[n % gifts.length]);
      assert.equal(progress.claimGift(), 0);
      await start(day(n, 23, 59));
      assert.equal(progress.giftReady, false);
    }
  });

  test('часы, переведённые назад, ничего не дают', async () => {
    progress.claimGift();
    const { coins } = progress;
    for (const n of [-1, -30, -400]) {
      await start(day(n));
      assert.equal(progress.giftReady, false);
      assert.equal(progress.claimGift(), 0);
    }
    await start(day(0));
    assert.equal(progress.claimGift(), 0);
    assert.equal(progress.coins, coins);
  });

  test('пропущенные дни не сбрасывают шаг', async () => {
    for (const n of [0, 1, 2]) {
      await start(day(n));
      progress.claimGift();
    }
    await start(day(40));
    assert.equal(progress.claimGift(), gifts[3]);
  });

  test('за рекламу — не больше обещанного в день', async () => {
    const watch = () => Array.from({ length: ads.giftsPerDay + 2 }, () => progress.claimAdGift());
    const promised = [...Array(ads.giftsPerDay).fill(ads.gift), 0, 0];
    assert.deepEqual(watch(), promised);
    await start(day(0, 23, 59));
    assert.equal(progress.claimAdGift(), 0);
    await start(day(1));
    assert.deepEqual(watch(), promised);
  });
});

describe('слово дня', () => {
  test('буквы идут по порядку, а награда за слово одна', () => {
    const { letters } = progress.word;
    [...letters].forEach((letter, i) => {
      assert.equal(progress.letter, letter);
      const done = progress.takeLetter(), last = i === letters.length - 1;
      assert.deepEqual(done, last ? { key: 'word_done', reward: wordReward } : null);
      assert.equal(progress.coins, last ? wordReward : 0);
    });
    // на дороге букв больше нет, и собрать слово ещё раз нельзя
    for (const _ of [...letters, '']) {
      assert.equal(progress.takeLetter(), null);
      assert.equal(progress.letter, null);
    }
    assert.equal(progress.coins, wordReward);
  });

  test('собранное хранится до полуночи, а завтра — другое слово с первой буквы', async () => {
    const { word } = progress;
    progress.takeLetter();
    progress.takeLetter();
    await start(day(0, 23, 59));
    assert.equal(progress.word.letters, word.letters);
    assert.equal(progress.letter, word.letters[2]);
    await start(day(1, 0, 0));
    assert.notEqual(progress.word.letters, word.letters);
    assert.equal(progress.letter, progress.word.letters[0]);
  });

  test('каждое слово дожидается своего дня', () => {
    const seen = words.map((_, n) => {
      now = day(n);
      progress.roll();
      return progress.word.letters;
    });
    assert.deepEqual(seen.toSorted(), words.map(({ letters }) => letters).toSorted());
  });
});
