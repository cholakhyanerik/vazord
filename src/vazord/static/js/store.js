// Прогресс игрока: в браузере всегда, а на площадке с облаком — ещё и там.
// Если хранилище закрыто, игра просто живёт без него.

const LOCAL_ONLY = ['language', 'sound', 'name']; // настройки устройства в облако не отправляем
const SEND_EVERY = 5000; // мс: у площадок есть предел запросов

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
  try {
    return JSON.parse(localStorage.getItem(`vazord.${key}`)) ?? fallback;
  } catch {
    return fallback;
  }
}

function put(key, value) {
  try {
    localStorage.setItem(`vazord.${key}`, JSON.stringify(value));
  } catch {
    // приватный режим или встроенная страница
  }
}

const memory = {}; // то же, что в облаке: нужно, если localStorage закрыт

export function save(key, value) {
  put(key, value);
  if (LOCAL_ONLY.includes(key)) return;
  memory[key] = value;
  memory.savedAt = Date.now();
  put('savedAt', memory.savedAt);
  if (cloud && !timer) timer = setTimeout(send, SEND_EVERY);
}

/** Отправить накопленное сейчас: конец забега, уход со страницы. */
export function send() {
  if (!cloud || !timer) return;
  clearTimeout(timer);
  timer = null;
  cloud.writeCloud({ ...memory });
}

const KEYS = ['coins', 'records', 'owned', 'maps', 'upgrades', 'stats', 'gift', 'daily', 'character', 'map'];

/** Из двух наборов чисел берёт большее по каждому ключу, на любой глубине. */
function highest(a = {}, b = {}) {
  const result = { ...a };
  for (const [key, value] of Object.entries(b)) {
    result[key] = typeof value === 'object' ? highest(a[key], value) : Math.max(value, a[key] ?? 0);
  }
  return result;
}

/** Сводит прогресс с двух устройств: драмы и задания берём из свежего, достижения не теряем. */
export function merge(mine, theirs) {
  if (!theirs) return mine;
  const [fresh, old] = (mine.savedAt ?? 0) >= (theirs.savedAt ?? 0) ? [mine, theirs] : [theirs, mine];
  const result = { ...old, ...fresh };
  // это устройство ещё не видело облака, значит, сравнивать даты бессмысленно
  if (!mine.synced) result.coins = Math.max(mine.coins ?? 0, theirs.coins ?? 0);
  for (const key of ['owned', 'maps']) result[key] = [...new Set([...(mine[key] ?? []), ...(theirs[key] ?? [])])];
  for (const key of ['records', 'upgrades', 'stats']) result[key] = highest(mine[key], theirs[key]);
  return result;
}

/** Читает облако до начала игры. Не ответило — играем с тем, что есть в браузере. */
export async function connectCloud(platform) {
  const mine = {};
  for (const key of [...KEYS, 'savedAt', 'synced']) {
    const value = load(key, null);
    if (value !== null) mine[key] = value;
  }
  Object.assign(memory, mine);
  let theirs;
  try {
    theirs = await platform.readCloud();
  } catch (error) {
    console.warn('Облачные сохранения недоступны', error);
    return;
  }
  cloud = platform;
  Object.assign(memory, merge(mine, theirs), { synced: true });
  for (const [key, value] of Object.entries(memory)) put(key, value);
  addEventListener('pagehide', send);
  addEventListener('visibilitychange', () => document.hidden && send());
}
