// Сохранения с двух устройств: заработанное не пропадает.
import assert from 'node:assert/strict';
import { beforeEach, describe, mock, test } from 'node:test';

import { closed, fire, open, pick, saved, settled, storage, turn } from './browser.js';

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
  reads = 0;
  dialog = {}; // что игра делает, когда игрок вошёл в аккаунт и выбирает прогресс
  account = null; // облако аккаунта, в который вошли
  constructor(data = null) { this.data = data; }

  async init() {
    if (this.silent) throw new Error('SDK не ответил');
    return {
      EVENTS: { ACCOUNT_SELECTION_DIALOG_OPENED: 'opened', ACCOUNT_SELECTION_DIALOG_CLOSED: 'closed' },
      on: (name, listener) => { this.dialog[name] = listener; },
      getPlayer: async () => this.account ?? this,
    };
  }

  async getData() {
    this.reads++;
    if (this.delay) await new Promise((done) => setTimeout(done, this.delay));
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
  return store.send();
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

  test('задания одного дня соединяются: награда за них одна на все устройства', () => {
    const day = '2026-12-25';
    const early = { synced: true, savedAt: 1, daily: { day, counts: { a: 5, b: 1 }, done: ['a'], all: true, letters: 1, adGifts: 3 } };
    const later = { synced: true, savedAt: 2, daily: { day, counts: { b: 2, c: 1 }, done: ['c'], all: false, letters: 4, adGifts: 0 } };
    bothWays(early, later, ({ daily: { done, ...rest } }) => {
      assert.deepEqual(rest, { day, counts: { a: 5, b: 2, c: 1 }, all: true, letters: 4, adGifts: 3 });
      assert.deepEqual(done.toSorted(), ['a', 'c']);
    });
  });

  test('задания другого дня и драмы без счетов — с того устройства, где играли позже', () => {
    const early = { synced: true, savedAt: 1, coins: 900, daily: { day: '2026-12-24', done: ['runs-5'] } };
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

  test('закрытое хранилище и опоздавшее облако: наигранное до ответа прибавляется', async () => {
    const cloud = new Cloud();
    await earn(await visit(closed, cloud), 5000);
    cloud.broken = true;
    const store = await visit(closed, cloud);
    earn(store, 40);
    cloud.broken = false;
    earn(store, -10);
    mock.timers.tick(MINUTE);
    await settled();
    assert.equal(store.load('coins'), 5030);
    await earn(store, 1);
    assert.equal(cloud.data.coins, 5031);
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

describe('игрок вошёл в аккаунт посреди игры', () => {
  const inAccount = () => new Cloud({ synced: true, savedAt: 1, coins: 5000, purse: { 'd-a': { earned: 5000, spent: 0 } }, owned: ['penka'] });

  test('прогресс аккаунта не затирается, а сводится с тем, что наиграно без входа', async () => {
    const guest = new Cloud(), store = await visit(storage(), guest), account = inAccount();
    let news = 0;
    store.onNews(() => news++);
    await earn(store, 100);
    const { writes } = guest;
    guest.dialog.opened();
    guest.account = account;
    await earn(store, 10); // облако читали только что, но уже не это
    mock.timers.tick(MINUTE);
    await settled();
    assert.deepEqual([guest.writes, account.writes, account.reads], [writes, 0, 0]); // пока идёт выбор, молчим
    guest.dialog.closed();
    await settled();
    assert.equal(store.load('coins'), 5110);
    assert.equal(news, 1);
    assert.equal(account.data.coins, 5110);
    assert.deepEqual(account.data.owned, ['penka']);
    assert.equal(guest.writes, writes);
  });

  test('браузер ничего не хранит: его счёт не путается с таким же счётом аккаунта и не прибавляется дважды', async () => {
    const enter = async (drams, purse) => {
      const guest = new Cloud(), store = await visit(closed, guest);
      for (const n of drams) await earn(store, n);
      guest.dialog.opened();
      guest.account = new Cloud({ synced: true, savedAt: 1, coins: purse.earned - purse.spent, purse: { guest: purse } });
      guest.dialog.closed();
      await settled();
      await earn(store, 1);
      assert.equal(guest.account.data.coins, store.load('coins'));
      return store.load('coins');
    };
    assert.equal(await enter([300], { earned: 5000, spent: 0 }), 5001); // игрок выбрал прогресс аккаунта
    assert.equal(await enter([600, -600], { earned: 5000, spent: 0 }), 5001);
    assert.equal(await enter([300], { earned: 300, spent: 0 }), 301); // игрок перенёс в аккаунт прогресс, наигранный без входа
  });

  test('в аккаунте старое сохранение без счетов: остаётся больший кошелёк', async () => {
    const guest = new Cloud(), phone = storage(), store = await visit(phone, guest);
    await earn(store, 10);
    guest.dialog.opened();
    assert.equal(saved(phone, 'synced'), false);
    guest.account = new Cloud({ synced: true, savedAt: 1, coins: 5000 });
    guest.dialog.closed();
    await settled();
    assert.equal(store.load('coins'), 5000);
  });

  test('ответ прежнего облака, пришедший после входа, ничего не решает', async () => {
    const guest = new Cloud(), store = await visit(storage(), guest), account = inAccount();
    await earn(store, 100);
    mock.timers.tick(MINUTE);
    guest.delay = 1000;
    const sent = earn(store, 10); // давно не читали: сначала спросит прежнее облако
    await settled();
    guest.dialog.opened();
    guest.account = account;
    guest.dialog.closed();
    mock.timers.tick(1000);
    await sent;
    assert.equal(account.writes, 0);
    mock.timers.tick(0);
    await settled();
    assert.equal(account.data.coins, 5110);
  });
});

describe('вкладка осталась открытой, а играли на другом устройстве', () => {
  /** Открыли на компьютере, потом десять минут играли на телефоне. */
  async function twoTabs() {
    const cloud = new Cloud(), laptop = storage(), phone = storage(), tab = await visit(laptop, cloud);
    let news = 0;
    tab.onNews(() => news++);
    await earn(tab, 100);
    mock.timers.tick(10 * MINUTE);
    const other = await visit(phone, cloud);
    other.save('owned', ['usach']);
    await earn(other, 5000);
    pick(laptop);
    return { cloud, laptop, phone, tab, news: () => news };
  }

  test('запись не затирает чужое', async () => {
    const { cloud, phone, tab, news } = await twoTabs();
    await earn(tab, 10);
    assert.equal(cloud.data.coins, 5110);
    assert.deepEqual(cloud.data.owned, ['usach']);
    assert.equal(tab.load('coins'), 5110);
    assert.equal(news(), 1);
    assert.equal((await visit(phone, cloud)).load('coins'), 5110);
  });

  test('вернулись во вкладку — прогресс уже новый, а облако не тронуто', async () => {
    const { cloud, laptop, tab, news } = await twoTabs(), { writes } = cloud;
    await turn(laptop, true);
    await turn(laptop, false);
    assert.equal(tab.load('coins'), 5100);
    assert.equal(news(), 1);
    mock.timers.tick(5000);
    assert.equal(cloud.writes, writes);
  });

  test('облако не ответило перед записью — отправим позже и ничего не затрём', async () => {
    const { cloud, tab } = await twoTabs(), { writes } = cloud;
    cloud.broken = true;
    await earn(tab, 10);
    assert.equal(cloud.writes, writes);
    cloud.broken = false;
    mock.timers.tick(30_000);
    await settled();
    assert.equal(cloud.data.coins, 5110);
  });

  test('связь появилась посреди игры — прогресс сводится без перезапуска', async () => {
    const cloud = new Cloud();
    await earn(await visit(storage(), cloud), 5000);
    cloud.broken = true;
    const store = await visit(storage(), cloud);
    await earn(store, 30);
    cloud.broken = false;
    mock.timers.tick(30_000);
    await settled();
    assert.equal(store.load('coins'), 5030);
    assert.equal(cloud.data.coins, 5030);
  });

  test('страницу скрыли сразу после забега — прогресс уходит немедленно', async () => {
    const cloud = new Cloud(), phone = storage(), store = await visit(phone, cloud);
    store.save('coins', 50);
    turn(phone, true);
    assert.equal(cloud.data.coins, 50);
  });

  test('закрыли страницу, не дождавшись облака: прогресс либо в браузере, либо в облаке', async () => {
    for (const device of [storage(), closed]) {
      const cloud = new Cloud(), store = await visit(device, cloud);
      await earn(store, 10);
      mock.timers.tick(MINUTE);
      store.save('coins', 300);
      turn(device, true);
      fire(device, 'pagehide');
      if (device === closed) assert.equal(cloud.data.coins, 300);
      else assert.equal(saved(device, 'coins'), 300);
    }
  });

  test('ошибка на экране не мешает отправить прогресс', async () => {
    const { cloud, tab } = await twoTabs();
    tab.onNews(() => { throw new Error('экран'); });
    mock.method(console, 'error', () => {});
    await earn(tab, 10);
    assert.equal(cloud.data.coins, 5110);
  });

  test('две открытые вкладки с равными датами договариваются', async () => {
    const cloud = new Cloud({ synced: true, savedAt: NOW + 600 * MINUTE, coins: 0 }), devices = [storage(), storage()], tabs = [];
    for (const device of devices) tabs.push(await visit(device, cloud));
    mock.timers.tick(MINUTE);
    cloud.broken = true;
    for (const [i, name] of ['penka', 'usach'].entries()) {
      pick(devices[i]);
      tabs[i].save('character', name);
      mock.timers.tick(1000);
      await settled();
    }
    cloud.broken = false;
    let writes = 0;
    for (let i = 0; i < 8; i++) {
      pick(devices[i % 2]);
      mock.timers.tick(MINUTE);
      await turn(devices[i % 2], false);
      if (i === 3) writes = cloud.writes;
    }
    assert.equal(tabs[0].load('character'), tabs[1].load('character'));
    assert.equal(cloud.writes, writes);
  });

  describe('пять минут укладываются в пределы Яндекса', () => {
    const every = (seconds, act) => (second, ...rest) => second % seconds === 0 && act(second, ...rest);
    const reward = (_, store) => store.save('coins', store.load('coins', 0) + 1);
    const switching = (second, _, device) => turn(device, second % 2 === 0);
    for (const [name, act] of [
      ['награда каждую секунду', every(1, reward)],
      ['забег кончается каждые десять секунд', every(10, (_, store) => earn(store, 1))],
      ['вкладку переключают каждую секунду', every(1, switching)],
    ]) {
      for (const [weather, setup] of [
        ['облако отвечает', () => {}],
        ['облако не отвечает', (cloud) => { cloud.broken = true; }],
        ['облако отвечает через семь секунд', (cloud) => { cloud.delay = 7000; }],
      ]) {
        test(`${name}, ${weather}`, async () => {
          const cloud = new Cloud(), device = storage(), store = await visit(device, cloud);
          setup(cloud);
          for (let second = 0; second < 300; second++) {
            act(second, store, device);
            mock.timers.tick(1000);
            await settled();
          }
          assert.ok(cloud.reads <= 12, `чтений: ${cloud.reads}`); // у getPlayer предел 20
          assert.ok(cloud.writes <= 70, `записей: ${cloud.writes}`); // у setData — 100
        });
      }
    }
  });
});
