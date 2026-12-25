// Сохранения с двух устройств: заработанное не пропадает.
import assert from 'node:assert/strict';
import { beforeEach, describe, mock, test } from 'node:test';

import { closed, open, saved, storage } from './browser.js';

const NOW = new Date(2026, 11, 25, 12).getTime(); // полдень по часам устройства
const MINUTE = 60_000;
const { merge } = await open(storage(), 'store.js');

mock.method(console, 'warn', () => {});
beforeEach(() => at(NOW));

/** Часы устройства, на котором сейчас играют. */
function at(now) {
  mock.timers.reset();
  mock.timers.enable({ apis: ['setTimeout', 'Date'], now });
}

/** Яндекс Игры с облаком, одним на все устройства игрока. */
class Cloud {
  writes = 0;
  constructor(data = null) { this.data = data; }

  async init() {
    if (this.silent) throw new Error('SDK не ответил');
    return { getPlayer: async () => this };
  }

  async getData() {
    if (this.broken) throw new Error('облако не ответило');
    return this.data ? { vazord: structuredClone(this.data) } : {};
  }

  async setData({ vazord }) {
    if (this.deaf) return; // запись потерялась по дороге
    this.data = structuredClone(vazord);
    this.writes++;
  }
}

/** Игру открыли: прочитали облако, и меню сохранило персонажа, как при каждом запуске. */
async function visit(device, cloud) {
  const store = await open(device, 'platform.js', 'store.js');
  globalThis.YaGames = cloud;
  await store.connectCloud(await store.connectPlatform(cloud ? 'yandex' : 'web'));
  store.save('character', store.load('character', 'cat'));
  return store;
}

function earn(store, drams) {
  store.save('coins', store.load('coins', 0) + drams);
  store.send();
}

/** Одинаково, какое из устройств спрашивает: проверяем в обе стороны. */
const bothWays = (a, b, check) => [merge(a, b), merge(b, a)].forEach(check);

describe('merge', () => {
  test('пустое облако ничего не отнимает', () => {
    const mine = { coins: 5, savedAt: 1, owned: ['penka'], gift: { step: 1, last: '2026-12-25' }, character: 'penka' };
    const { purse, ...result } = merge(mine, {});
    assert.deepEqual(result, { ...mine, maps: [], records: {}, upgrades: {}, stats: {} });
    assert.deepEqual(purse, { shared: { earned: 5, spent: 0 } });
  });

  test('задания дня и драмы без счетов — с того устройства, где играли позже', () => {
    const early = { synced: true, savedAt: 1, coins: 900, daily: { day: '2026-12-25', done: ['runs-5'] } };
    const later = { synced: true, savedAt: 2, coins: 100, daily: { day: '2026-12-25', done: [] } };
    bothWays(early, later, (result) => {
      assert.equal(result.coins, 100); // потрачено, а не потеряно
      assert.deepEqual(result.daily, later.daily);
      assert.equal(result.savedAt, 2);
    });
  });

  test('рекорды, прокачка, персонажи и карты не убывают', () => {
    const early = {
      synced: true, savedAt: 1, owned: ['penka'], maps: ['opera'], upgrades: { magnet: 3, coffee: 0 },
      records: { centre: { score: 900, metres: 100 }, opera: { score: 5, metres: 5 } }, stats: { cat: { jump: 4 } },
    };
    const later = {
      synced: true, savedAt: 2, owned: ['usach'], maps: ['opera', 'cascade'], upgrades: { magnet: 1, coffee: 2 },
      records: { centre: { score: 200, metres: 700 } }, stats: { cat: { jump: 1, luck: 2 }, usach: { armor: 1 } },
    };
    bothWays(early, later, (result) => {
      assert.deepEqual(result.owned.toSorted(), ['penka', 'usach']);
      assert.deepEqual(result.maps.toSorted(), ['cascade', 'opera']);
      assert.deepEqual(result.upgrades, { magnet: 3, coffee: 2 });
      assert.deepEqual(result.records, { centre: { score: 900, metres: 700 }, opera: { score: 5, metres: 5 } });
      assert.deepEqual(result.stats, { cat: { jump: 4, luck: 2 }, usach: { armor: 1 } });
    });
  });

  test('старое сохранение без новых ключей сводится без ошибок', () => {
    const records = { centre: { score: 1, metres: 1 } };
    bothWays({ synced: true, coins: 7 }, { synced: true, savedAt: 2, records }, (result) => {
      assert.equal(result.coins, 7);
      assert.deepEqual(result.records, records);
      assert.deepEqual(result.owned, []);
    });
  });

  test('подарок не выдаётся дважды за день, а его шаг не откатывается', () => {
    const early = { synced: true, savedAt: 1, gift: { step: 6, last: '2026-12-24' } };
    const later = { synced: true, savedAt: 2, gift: { step: 1, last: '2026-12-25' } };
    bothWays(early, later, (result) => assert.deepEqual(result.gift, { step: 6, last: '2026-12-25' }));
    bothWays({ synced: true, savedAt: 3 }, early, (result) => assert.deepEqual(result.gift, early.gift));
  });

  test('часы, однажды убежавшие вперёд, не отнимают подарки до того самого дня', () => {
    const wrong = { synced: true, savedAt: 1, gift: { step: 2, last: '2031-01-01' } };
    const right = { synced: true, savedAt: 2, gift: { step: 2, last: '2026-12-24' } };
    bothWays(wrong, right, (result) => assert.deepEqual(result.gift, { step: 2, last: '2026-12-25' }));
  });

  test('устройство, не видевшее облака, оставляет больший кошелёк', () => {
    for (const [mine, theirs] of [[30, 5000], [5000, 30]]) {
      for (const [now, before] of [[1, 2], [2, 1]]) {
        const result = merge({ savedAt: now, coins: mine }, { synced: true, savedAt: before, coins: theirs });
        assert.equal(result.coins, 5000);
      }
    }
  });
});

describe('две встречи с облаком', () => {
  test('сведённый прогресс попадает и в браузер, и в облако, и на третье устройство', async () => {
    const theirs = { synced: true, savedAt: NOW + 30 * MINUTE, coins: 30, owned: ['penka'] }; // здесь часы отстают
    const cloud = new Cloud(theirs), phone = storage({ savedAt: 1, coins: 5000, maps: ['opera'], character: 'cat' });
    await visit(phone, cloud);
    assert.equal(saved(phone, 'coins'), 5000);
    assert.deepEqual(saved(phone, 'owned'), ['penka']);
    mock.timers.tick(5000);
    assert.deepEqual(cloud.data.maps, ['opera']);
    const tablet = await visit(storage(theirs), cloud);
    assert.equal(tablet.load('coins'), 5000);
  });

  test('отставшие часы не отменяют того, что сыграно позже', async () => {
    const cloud = new Cloud(), phone = storage(), laptop = storage();
    earn(await visit(phone, cloud), 900);
    at(NOW - 30 * MINUTE);
    earn(await visit(laptop, cloud), 500);
    at(NOW + MINUTE);
    assert.equal((await visit(phone, cloud)).load('coins'), 1400);
  });

  test('облако, которое не прочиталось, не перезаписывается', async () => {
    const cloud = new Cloud({ synced: true, savedAt: 1, coins: 5000 });
    cloud.broken = true;
    earn(await visit(storage(), cloud), 10);
    mock.timers.tick(5000);
    assert.equal(cloud.writes, 0);
  });

  test('забег без ответа площадки не считается встречей с облаком', async () => {
    for (const failure of ['silent', 'broken']) {
      const cloud = new Cloud({ synced: true, savedAt: 1, coins: 5000 }), phone = storage();
      cloud[failure] = true;
      earn(await visit(phone, cloud), 30);
      assert.equal(saved(phone, 'synced'), null);
      cloud[failure] = false;
      assert.equal((await visit(phone, cloud)).load('coins'), 5000);
    }
  });

  test('открыть игру — не значит сыграть позже', async () => {
    const cloud = new Cloud({ synced: true, savedAt: NOW - 1, coins: 5000 });
    const phone = storage({ synced: true, savedAt: 1, coins: 100, character: 'cat' });
    cloud.broken = true;
    await visit(phone, cloud);
    cloud.broken = false;
    assert.equal((await visit(phone, cloud)).load('coins'), 5000);
  });

  test('без новостей в облако не пишем: там могут играть прямо сейчас', async () => {
    for (const device of [storage(), closed]) {
      const cloud = new Cloud(), first = storage(), second = storage();
      for (const [other, character] of [[first, 'penka'], [second, 'usach']]) {
        cloud.broken = other === first; // первое купило без связи: порядок ключей у устройств разный
        const store = await visit(other, cloud);
        store.save('owned', [...store.load('owned', []), character]);
        earn(store, 10);
        cloud.broken = false;
      }
      for (const next of [first, second]) {
        await visit(next, cloud);
        mock.timers.tick(5000);
      }
      const { writes, data } = cloud;
      for (const next of [first, second, first, device]) {
        await visit(next, cloud);
        mock.timers.tick(5000);
      }
      assert.equal(cloud.writes, writes);
      assert.equal(cloud.data.savedAt, data.savedAt);
    }
  });

  test('при равных датах прав тот, кто в облаке: устройства не спорят', async () => {
    const cloud = new Cloud({ synced: true, savedAt: NOW + 120 * MINUTE, coins: 0 }), devices = [storage(), storage()];
    for (const device of devices) await visit(device, cloud);
    cloud.broken = true;
    for (const [i, device] of devices.entries()) (await visit(device, cloud)).save('character', ['penka', 'usach'][i]);
    cloud.broken = false;
    const seen = [];
    for (const device of [...devices, ...devices, ...devices]) {
      seen.push((await visit(device, cloud)).load('character'));
      mock.timers.tick(5000);
    }
    assert.equal(new Set(seen.slice(1)).size, 1);
  });

  test('хранилище закрыто или переполнено — прогресс берётся из облака', async () => {
    for (const device of [closed, storage({}, { full: true }), storage({ synced: true, savedAt: 1, coins: 100 }, { full: true })]) {
      const cloud = new Cloud({ synced: true, savedAt: 2, coins: 5000, owned: ['penka'] });
      const store = await visit(device, cloud);
      assert.equal(store.load('gift', 'нет'), 'нет');
      store.save('owned', store.load('owned', []));
      earn(store, 10);
      assert.equal(cloud.data.coins, 5010);
      assert.deepEqual(cloud.data.owned, ['penka']);
    }
  });

  test('язык, звук и имя не уходят в облако и не приходят оттуда', async () => {
    const cloud = new Cloud({ synced: true, savedAt: 1, coins: 1, name: 'чужое', language: 'ru' });
    const store = await visit(storage({ name: 'Анна' }), cloud);
    assert.equal(store.load('name', ''), 'Анна');
    assert.equal(store.load('language', null), null);
    for (const [key, value] of [['language', 'hy'], ['sound', false], ['name', 'Ани']]) store.save(key, value);
    earn(store, 1);
    assert.deepEqual(['language', 'sound', 'name'].filter((key) => key in cloud.data), []);
  });

  test('обычный сайт хранит прогресс в браузере', async () => {
    const phone = storage({ coins: 40, owned: ['penka'] });
    earn(await visit(phone), 2);
    const store = await visit(phone);
    assert.equal(store.load('coins'), 42);
    assert.deepEqual(store.load('owned'), ['penka']);
  });
});

describe('кошелёк на нескольких устройствах', () => {
  /** Облако не прочиталось, а игрок играл. */
  async function offline(device, cloud, ...drams) {
    cloud.broken = true;
    const store = await visit(device, cloud);
    for (const n of drams) earn(store, n);
    cloud.broken = false;
  }

  test('заработанное без связи прибавляется к общему', async () => {
    const cloud = new Cloud(), phone = storage(), laptop = storage();
    earn(await visit(phone, cloud), 100);
    earn(await visit(laptop, cloud), 4900);
    await offline(phone, cloud, 10);
    earn(await visit(phone, cloud), 1);
    assert.equal(cloud.data.coins, 5011);
    assert.equal((await visit(laptop, cloud)).load('coins'), 5011);
  });

  test('новое устройство, начавшее без связи, приносит свои драмы', async () => {
    for (const failure of ['silent', 'broken']) {
      const cloud = new Cloud(), phone = storage();
      earn(await visit(storage(), cloud), 5000);
      cloud[failure] = true;
      earn(await visit(phone, cloud), 30);
      cloud[failure] = false;
      assert.equal((await visit(phone, cloud)).load('coins'), 5030);
    }
  });

  test('потраченное без связи не возвращается', async () => {
    const cloud = new Cloud(), phone = storage(), laptop = storage();
    earn(await visit(phone, cloud), 1000);
    earn(await visit(laptop, cloud), 50);
    await offline(phone, cloud, -600);
    assert.equal((await visit(phone, cloud)).load('coins'), 450);
  });

  test('сколько раз ни открывай игру, драмы считаются один раз', async () => {
    const cloud = new Cloud(), phone = storage(), laptop = storage();
    earn(await visit(phone, cloud), 100);
    await offline(phone, cloud, 10);
    for (const device of [phone, phone, laptop, phone, laptop]) {
      assert.equal((await visit(device, cloud)).load('coins'), 110);
      mock.timers.tick(5000); // запись дошла, но устройство об этом не узнало
    }
  });

  test('одни и те же драмы, потраченные дважды, не оставляют долга', async () => {
    const cloud = new Cloud(), phone = storage(), laptop = storage();
    earn(await visit(phone, cloud), 600);
    await visit(laptop, cloud);
    await offline(phone, cloud, -600);
    await offline(laptop, cloud, -600);
    earn(await visit(phone, cloud), 0);
    mock.timers.tick(5000);
    const store = await visit(laptop, cloud);
    assert.equal(store.load('coins'), 0);
    earn(store, 25);
    assert.equal((await visit(phone, cloud)).load('coins'), 25);
  });

  test('закрытое хранилище не плодит счета', async () => {
    const cloud = new Cloud();
    for (let i = 0; i < 5; i++) earn(await visit(closed, cloud), 10);
    assert.equal(cloud.data.coins, 50);
    assert.equal(Object.keys(cloud.data.purse).length, 1);
  });

  test('у устройства один счёт, сколько бы раз ни открывали игру', async () => {
    const cloud = new Cloud(), phone = storage();
    for (let i = 0; i < 5; i++) earn(await visit(phone, cloud), 10);
    assert.deepEqual(Object.values(cloud.data.purse), [{ earned: 50, spent: 0 }]);
  });

  test('старая сумма не удваивается, если первая запись не дошла', async () => {
    const old = { synced: true, savedAt: 1, coins: 5000 };
    const cloud = new Cloud(old), phone = storage(old), laptop = storage(old);
    cloud.deaf = true;
    await visit(phone, cloud);
    mock.timers.tick(5000);
    cloud.deaf = false;
    earn(await visit(laptop, cloud), 1);
    for (const device of [phone, laptop]) assert.equal((await visit(device, cloud)).load('coins'), 5001);
  });

  test('долг, прощённый на двух устройствах, прощается один раз', async () => {
    const purse = { 'd-a': { earned: 600, spent: 600 }, 'd-b': { earned: 0, spent: 600 } };
    const cloud = new Cloud({ synced: true, savedAt: 1, coins: 0, purse }), phone = storage(), laptop = storage();
    cloud.deaf = true;
    await visit(phone, cloud);
    cloud.deaf = false;
    for (const device of [laptop, phone, laptop]) {
      assert.equal((await visit(device, cloud)).load('coins'), 0);
      mock.timers.tick(5000);
    }
  });

  test('испорченные счета не прячут сумму и не делают её бесконечной', async () => {
    for (const purse of [{}, 5, { a: null }, { a: {} }, { a: { earned: 1e308, spent: 0 }, b: { earned: 1e308, spent: 0 } }, { a: { earned: 0, spent: 1e20 } }]) {
      const cloud = new Cloud({ synced: true, savedAt: 1, coins: 5000, purse });
      earn(await visit(storage(), cloud), 10);
      assert.equal(cloud.data.coins, 5010);
    }
  });

  test('счёт, который не записался, восстанавливается по сумме', async () => {
    const cloud = new Cloud(), phone = storage();
    earn(await visit(phone, cloud), 100);
    phone.setItem('vazord.coins', '160'); // на счёт места уже не хватило
    assert.equal((await visit(phone, cloud)).load('coins'), 160);
  });

  test('подделанное имя устройства заменяется обычным', async () => {
    for (const name of ['constructor', '__proto__', 'x'.repeat(1000), '', 5]) {
      const cloud = new Cloud({ synced: true, savedAt: 1, coins: 5000 }), phone = storage({ device: name });
      for (let i = 0; i < 2; i++) earn(await visit(phone, cloud), 10);
      assert.equal(cloud.data.coins, 5020);
      assert.match(saved(phone, 'device'), /^d-[a-z0-9]+$/);
    }
  });

  test('сохранение без счетов работает по-старому, а дальше драмы складываются', async () => {
    const phone = storage({ synced: true, savedAt: 1, coins: 100 }), laptop = storage({ synced: true, savedAt: 2, coins: 5000 });
    const cloud = new Cloud({ synced: true, savedAt: 2, coins: 5000 });
    assert.equal((await visit(phone, cloud)).load('coins'), 5000);
    mock.timers.tick(5000);
    assert.equal((await visit(laptop, cloud)).load('coins'), 5000);
    await offline(phone, cloud, 10);
    await offline(laptop, cloud, 20);
    await visit(phone, cloud);
    mock.timers.tick(5000);
    assert.equal((await visit(laptop, cloud)).load('coins'), 5030);
  });
});
