// Прогресс игрока: в браузере всегда, а на площадке с облаком — ещё и там.
// Если хранилище закрыто, игра просто живёт без него.

const SEND_EVERY = 5000; // мс: у площадок есть предел запросов

// ---------- что бывает в сохранении ----------
// Хранилище и облако могли испортиться. Негодное значение отбрасываем: иначе игра не откроется уже никогда.
const isObject = (value) => value !== null && typeof value === 'object' && !Array.isArray(value);
const known = (pairs) => Object.fromEntries(pairs.filter(([, value]) => value !== undefined));

const amount = (value) => (typeof value === 'number' && value >= 0 && value <= 1e13 ? value : undefined); // время в мс тоже меньше
const level = (value) => (Number.isInteger(value) && value >= 0 ? value : undefined);
const flag = (value) => (typeof value === 'boolean' ? value : undefined);
const text = (value) => (typeof value === 'string' ? value : undefined);
const account = (value) => (typeof value === 'string' && /^d-[a-z0-9]{1,12}$/.test(value) ? value : undefined);
const day = (value) => (typeof value === 'string' && /^\d{4}-\d\d-\d\d$/.test(value) ? value : undefined);
const names = (value) => (Array.isArray(value) ? value.filter((item) => typeof item === 'string') : undefined);
const each = (check) => (value) => (isObject(value) ? known(Object.entries(value).map(([key, item]) => [key, check(item)])) : undefined);
const fields = (read) => (value) => (isObject(value) ? read(value) : undefined);

/** Прогресс: ключ → проверка. Только это уходит в облако и принимается оттуда. */
const PROGRESS = {
  coins: amount,
  purse: each(fields(({ earned, spent }) => ([earned, spent].every((n) => amount(n) !== undefined) ? { earned, spent } : undefined))), // устройство → его счёт
  records: each(fields(({ score, metres }) => ({ score: amount(score) ?? 0, metres: amount(metres) ?? 0 }))),
  owned: names,
  maps: names,
  upgrades: each(level),
  stats: each(each(level)),
  gift: fields(({ step, last }) => ({ step: level(step) ?? 0, last: day(last) ?? '' })),
  daily: fields((daily) => ({
    day: day(daily.day) ?? '', counts: each(amount)(daily.counts) ?? {}, done: names(daily.done) ?? [], all: daily.all === true,
    letters: level(daily.letters) ?? 0, adGifts: level(daily.adGifts) ?? 0,
  })),
  character: text,
  map: text,
  savedAt: amount, // когда прогресс менялся в последний раз
  synced: flag, // устройство уже читало облако
};
const DEVICE = { language: text, sound: flag, name: text, device: account }; // настройки в облако не отправляем; device там — только имя счёта

const checked = (data) => known(Object.entries(PROGRESS).map(([key, check]) => [key, check(data[key])]));

// ---------- браузер ----------
const memory = {}; // прогресс этой вкладки: он же уходит в облако и заменяет закрытое хранилище
const written = {}; // ключ → последний записанный текст: по нему видно, что изменилось
let device = 'guest'; // имя счёта в кошельке; у браузеров, которые ничего не запоминают, оно общее
let cloud = null;
let timer = null;

// Раньше игра называлась Vazir: забираем прогресс, сохранённый под старым именем
try {
  for (const key of Object.keys(localStorage)) {
    if (!key.startsWith('vazir.')) continue;
    const fresh = key.replace('vazir.', 'vazord.');
    if (localStorage.getItem(fresh) === null) localStorage.setItem(fresh, localStorage.getItem(key));
    localStorage.removeItem(key);
  }
  // Раньше рекорд был один на всю игру, теперь у каждой карты свой
  const old = (key) => JSON.parse(localStorage.getItem(`vazord.${key}`)) ?? 0;
  if (localStorage.getItem('vazord.records') === null && old('best') > 0) {
    localStorage.setItem('vazord.records', JSON.stringify({ centre: { score: old('best'), metres: old('farthest') } }));
  }
  for (const key of ['best', 'farthest']) localStorage.removeItem(`vazord.${key}`);
} catch {
  // хранилище закрыто
}

export function load(key, fallback) {
  if (key in memory) return memory[key]; // хранилище может быть закрыто или переполнено, и там не то, что пришло из облака
  try {
    return (PROGRESS[key] ?? DEVICE[key])(JSON.parse(localStorage.getItem(`vazord.${key}`))) ?? fallback;
  } catch {
    return fallback;
  }
}

/** Записывает в браузер. false — там уже лежит то же самое. */
function put(key, value) {
  const fresh = JSON.stringify(value);
  try {
    written[key] ??= localStorage.getItem(`vazord.${key}`);
  } catch {
    // приватный режим или встроенная страница
  }
  if (written[key] === fresh) return false;
  written[key] = fresh;
  try {
    localStorage.setItem(`vazord.${key}`, fresh);
  } catch {
    // то же самое или кончилось место
  }
  return true;
}

/** Время новой записи: всегда позже той, на которой она основана, даже если часы устройства отстают. */
const after = (savedAt = 0) => Math.max(Date.now(), savedAt + 1);

// ---------- кошелёк ----------
// Каждое устройство ведёт свой счёт, и числа в нём только растут. Поэтому счета с разных устройств сводятся без потерь,
// сколько бы раз их ни сводили и что бы ни показывали часы. Сумма драмов (coins) — итог по всем счетам.
const total = (purse) => Object.values(purse).reduce((sum, { earned, spent }) => sum + earned - spent, 0);

/** Счета из сохранения; null — в нём только сумма: оно старое или счета испорчены. */
const accounts = ({ purse = {}, coins = 0 }) => (coins > 0 && Object.keys(purse).length === 0 ? null : purse);

/** Записывает на счёт столько, чтобы вышла нужная сумма. */
function settle(purse, coins, owner) {
  const change = coins - total(purse), { earned, spent } = purse[owner] ?? { earned: 0, spent: 0 };
  return change === 0 ? purse : { ...purse, [owner]: { earned: earned + Math.max(0, change), spent: spent + Math.max(0, -change) } };
}

export function save(key, value) {
  const changed = put(key, value);
  if (key in DEVICE) return;
  const purse = key === 'coins' && accounts(memory);
  if (purse) put('purse', memory.purse = settle(purse, value, device));
  memory[key] = value;
  if (!changed) return; // игру только открыли: такое сохранение не новее того, что в облаке
  memory.savedAt = after(memory.savedAt);
  put('savedAt', memory.savedAt);
  if (cloud && !timer) timer = setTimeout(send, SEND_EVERY);
}

// ---------- облако ----------
/** Отправить накопленное сейчас: конец забега, уход со страницы. */
export function send() {
  if (!cloud || !timer) return;
  clearTimeout(timer);
  timer = null;
  cloud.writeCloud({ ...memory });
}

/** Дата по часам игрока: день сменяется в его полночь. */
export const localDay = (date) =>
  [date.getFullYear(), date.getMonth() + 1, date.getDate()].map((n) => String(n).padStart(2, '0')).join('-');

/** Из двух наборов чисел берёт большее по каждому ключу, на любой глубине. */
function highest(a = {}, b = {}) {
  const result = { ...a };
  for (const [key, value] of Object.entries(b)) {
    result[key] = typeof value === 'object' ? highest(a[key], value) : Math.max(value, a[key] ?? 0);
  }
  return result;
}

/** Сводит прогресс с двух устройств: драмы складываем, задания берём из свежего, достижения и шаг подарка не теряем. */
export function merge(mine, theirs) {
  // при равных датах прав тот, кто в облаке, иначе два устройства спорили бы без конца
  const [fresh, old] = (mine.savedAt ?? 0) > (theirs.savedAt ?? 0) ? [mine, theirs] : [theirs, mine];
  const result = { ...old, ...fresh };
  const here = accounts(mine), there = accounts(theirs), purse = highest(there ?? {}, here ?? {});
  if (here && there) {
    result.coins = Math.max(0, total(purse)); // одни и те же драмы могли потратить дважды: долг прощаем
  } else if (!mine.synced && (old.coins ?? 0) > (fresh.coins ?? 0)) {
    // старое сохранение без счетов на устройстве, не видевшем облака: сравнивать даты бессмысленно, оставляем больший кошелёк
    result.coins = old.coins;
    result.savedAt = after(fresh.savedAt); // иначе другое устройство с датой fresh вернёт прежнюю сумму
  }
  // старую сумму и прощённый долг могут записать несколько устройств сразу: счёт общий, чтобы они не сложились
  result.purse = settle(purse, result.coins ?? 0, 'shared');
  const gifts = [mine.gift, theirs.gift].filter(Boolean);
  if (gifts.length) {
    // день из будущего — это сбитые часы: с ним подарка не было бы до самого этого дня
    const last = gifts.map((gift) => gift.last).sort().at(-1), today = localDay(new Date());
    result.gift = { step: Math.max(...gifts.map((gift) => gift.step)), last: last > today ? today : last };
  }
  for (const key of ['owned', 'maps']) result[key] = [...new Set([...(theirs[key] ?? []), ...(mine[key] ?? [])])];
  for (const key of ['records', 'upgrades', 'stats']) result[key] = highest(theirs[key], mine[key]);
  return result;
}

/** Имя устройства: случайное, живёт в хранилище. Не записалось — остаёмся гостем, иначе счёт рос бы с каждым запуском. */
function nameDevice() {
  const name = load('device', null) ?? `d-${Math.random().toString(36).slice(2, 12)}`;
  try {
    localStorage.setItem('vazord.device', JSON.stringify(name));
    return name;
  } catch {
    return load('device', 'guest');
  }
}

/** Читает облако до начала игры. Не ответило — играем с тем, что есть в браузере. */
export async function connectCloud(platform) {
  device = nameDevice();
  const mine = known(Object.keys(PROGRESS).map((key) => [key, load(key)]));
  // сумма записывается раньше счёта: если на него не хватило места, верна она
  if (mine.purse && mine.coins !== undefined && accounts(mine)) mine.purse = settle(mine.purse, mine.coins, device);
  Object.assign(memory, mine);
  if (!platform.hasCloud) return; // и synced не ставим: SDK мог не ответить, а в облаке прогресс есть
  let theirs;
  try {
    theirs = await platform.readCloud();
  } catch (error) {
    console.warn('Облачные сохранения недоступны', error);
    return;
  }
  cloud = platform;
  Object.assign(memory, merge(mine, isObject(theirs) ? checked(theirs) : {}), { synced: true });
  for (const [key, value] of Object.entries(memory)) put(key, value);
  // сведённое нужно и другим устройствам, но без новостей не пишем: там могут играть прямо сейчас
  if (Object.keys(memory).some((key) => JSON.stringify(memory[key]) !== JSON.stringify(theirs?.[key]))) timer = setTimeout(send, SEND_EVERY);
  addEventListener('pagehide', send);
  addEventListener('visibilitychange', () => document.hidden && send());
}
