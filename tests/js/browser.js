// То немногое от браузера, что нужно модулям без графики.
import { execFileSync } from 'node:child_process';
import { registerHooks } from 'node:module';

const denied = () => { throw new Error('хранилище недоступно'); };

/** Хранилище браузера: ключи видны через Object.keys, как у настоящего. full — место кончилось: читать можно, писать нельзя. */
export function storage(saved = {}, { full = false } = {}) {
  const store = Object.create({
    getItem(key) { return Object.hasOwn(this, key) ? this[key] : null; },
    setItem(key, value) { if (full) denied(); this[key] = String(value); },
    removeItem(key) { delete this[key]; },
  });
  for (const [key, value] of Object.entries(saved)) store[`vazord.${key}`] = JSON.stringify(value);
  return store;
}

/** Хранилище, закрытое настройками браузера: игра внутри чужой страницы, приватное окно. */
export const closed = new Proxy({}, { get: denied, ownKeys: denied });

// Номер открытия переходит от модуля к тем, кого он подключает: у каждого открытия свои копии всех модулей
registerHooks({
  resolve(name, context, next) {
    const found = next(name, context), visit = context.parentURL?.split('?open=')[1];
    return visit ? { ...found, url: `${found.url}?open=${visit}` } : found;
  },
});
let visits = 0;

const listeners = new Map(); // устройство → что его страница делает по событиям

/** Взяли в руки это устройство: страница, открытая на нём раньше, видит своё хранилище. */
export function pick(device) {
  Object.defineProperty(globalThis, 'localStorage', { value: device, configurable: true, writable: true });
  globalThis.window = globalThis;
  globalThis.document = { hidden: false };
  globalThis.addEventListener = (name, listener) => listeners.get(device).push([name, listener]);
}

/** На странице этого устройства случилось событие. */
export function fire(device, event) {
  for (const [name, listener] of listeners.get(device)) if (name === event) listener({ type: event });
}

/** Страницу на этом устройстве скрыли или показали снова. */
export async function turn(device, hidden) {
  pick(device);
  document.hidden = hidden;
  fire(device, 'visibilitychange');
  await settled();
}

/** Всё, что ждало ответа площадки, закончилось. */
export const settled = () => new Promise((done) => setImmediate(() => setImmediate(done)));

/** Страницу открыли заново: модули игры ничего не помнят о прошлом запуске, а хранилище устройства прежнее. */
export async function open(device, ...modules) {
  listeners.set(device, []);
  pick(device);
  const visit = ++visits;
  return Object.assign({}, ...await Promise.all(modules.map((name) => import(`../../src/vazord/static/js/${name}?open=${visit}`))));
}

/** Что лежит в хранилище устройства под этим ключом. */
export const saved = (device, key) => JSON.parse(device.getItem(`vazord.${key}`));

/** Настоящее содержимое игры: то же, что страница получает от Python. */
export const gameContent = () => JSON.parse(execFileSync('uv', [
  'run', '--frozen', '--quiet', 'python', '-c',
  'import json; from vazord.app import game_content; print(json.dumps(game_content(online=False)))',
], { cwd: import.meta.dirname, encoding: 'utf8' }));
