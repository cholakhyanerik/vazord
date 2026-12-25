// Прогресс игрока: в браузере всегда, а на площадке с облаком — ещё и там.
// Если хранилище закрыто, игра просто живёт без него.

const SEND_EVERY = 5000; // мс: у площадок есть предел запросов

// ---------- что бывает в сохранении ----------
// Хранилище и облако могли испортиться. Негодное значение отбрасываем: иначе игра не откроется уже никогда.
const isObject = (value) => value !== null && typeof value === 'object' && !Array.isArray(value);
const known = (pairs) => Object.fromEntries(pairs.filter(([, value]) => value !== undefined));

const amount = (value) => (Number.isFinite(value) && value >= 0 ? value : undefined);
const level = (value) => (Number.isInteger(value) && value >= 0 ? value : undefined);
const flag = (value) => (typeof value === 'boolean' ? value : undefined);
const text = (value) => (typeof value === 'string' ? value : undefined);
const day = (value) => (typeof value === 'string' && /^\d{4}-\d\d-\d\d$/.test(value) ? value : undefined);
const names = (value) => (Array.isArray(value) ? value.filter((item) => typeof item === 'string') : undefined);
const each = (check) => (value) => (isObject(value) ? known(Object.entries(value).map(([key, item]) => [key, check(item)])) : undefined);
const fields = (read) => (value) => (isObject(value) ? read(value) : undefined);

/** Прогресс: ключ → проверка. Только это уходит в облако и принимается оттуда. */
const PROGRESS = {
  coins: amount,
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
const DEVICE = { language: text, sound: flag, name: text }; // настройки устройства в облако не отправляем

const checked = (data) => known(Object.entries(PROGRESS).map(([key, check]) => [key, check(data[key])]));

// ---------- браузер ----------
const memory = {}; // прогресс этой вкладки: он же уходит в облако и заменяет закрытое хранилище
const written = {}; // ключ → последний записанный текст: по нему видно, что изменилось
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

export function save(key, value) {
  const changed = put(key, value);
  if (key in DEVICE) return;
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

/** Сводит прогресс с двух устройств: драмы и задания берём из свежего, достижения и шаг подарка не теряем. */
export function merge(mine, theirs) {
  if (!theirs) return mine;
  const [fresh, old] = (mine.savedAt ?? 0) >= (theirs.savedAt ?? 0) ? [mine, theirs] : [theirs, mine];
  const result = { ...old, ...fresh };
  // это устройство ещё не видело облака, значит, сравнивать даты бессмысленно: оставляем больший кошелёк
  if (!mine.synced && (old.coins ?? 0) > (fresh.coins ?? 0)) {
    result.coins = old.coins;
    result.savedAt = after(fresh.savedAt); // иначе другое устройство с датой fresh вернёт прежнюю сумму
  }
  const gifts = [mine.gift, theirs.gift].filter(Boolean);
  if (gifts.length) {
    // день из будущего — это сбитые часы: с ним подарка не было бы до самого этого дня
    const last = gifts.map((gift) => gift.last).sort().at(-1), today = localDay(new Date());
    result.gift = { step: Math.max(...gifts.map((gift) => gift.step)), last: last > today ? today : last };
  }
  for (const key of ['owned', 'maps']) result[key] = [...new Set([...(mine[key] ?? []), ...(theirs[key] ?? [])])];
  for (const key of ['records', 'upgrades', 'stats']) result[key] = highest(mine[key], theirs[key]);
  return result;
}

/** Читает облако до начала игры. Не ответило — играем с тем, что есть в браузере. */
export async function connectCloud(platform) {
  const mine = known(Object.keys(PROGRESS).map((key) => [key, load(key)]));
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
  Object.assign(memory, merge(mine, isObject(theirs) ? checked(theirs) : null), { synced: true });
  for (const [key, value] of Object.entries(memory)) put(key, value);
  // сведённое нужно и другим устройствам, но без новостей не пишем: там могут играть прямо сейчас
  if (Object.keys(memory).some((key) => JSON.stringify(memory[key]) !== JSON.stringify(theirs?.[key]))) timer = setTimeout(send, SEND_EVERY);
  addEventListener('pagehide', send);
  addEventListener('visibilitychange', () => document.hidden && send());
}
