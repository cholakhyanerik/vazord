// Площадка, на которой запущена игра: обычный сайт или Яндекс Игры.
// Остальной код не знает, где он работает: он просто вызывает эти методы.

const wait = (ms) => new Promise((done) => setTimeout(done, ms));
const late = (ms, what) => wait(ms).then(() => { throw new Error(`${what}: нет ответа`); });

/** Обычный сайт: ничего особенного не нужно. */
class Web {
  language = null; // язык выбирает браузер
  sdk = null;
  hasCloud = false; // у кого true, у того есть readCloud, writeCloud и onAccount
  ready() {}
  play() {}
  rest() {}
  onHold() {}
  onAccount() {}
}

/** Яндекс Игры. Документация: https://yandex.ru/dev/games/doc/ru/sdk/sdk-about */
class Yandex extends Web {
  hasCloud = true;

  constructor(sdk) {
    super();
    this.sdk = sdk;
    this.language = sdk.environment?.i18n?.lang ?? null;
    this.playing = false;
    this.player = null;
  }

  /** Меню на экране, можно играть. Вызывается один раз. */
  ready() {
    this.sdk.features?.LoadingAPI?.ready();
  }

  /** Начался или продолжился забег. */
  play() {
    if (this.playing) return;
    this.playing = true;
    this.sdk.features?.GameplayAPI?.start();
  }

  /** Меню, пауза, удар, финиш, реклама. */
  rest() {
    if (!this.playing) return;
    this.playing = false;
    this.sdk.features?.GameplayAPI?.stop();
  }

  /** Площадка просит замереть и замолчать: реклама, другая вкладка, свёрнутое окно. */
  onHold(hold) {
    this.sdk.on?.('game_api_pause', () => hold(true));
    this.sdk.on?.('game_api_resume', () => {
      hold(false);
      // после паузы площадка сама отмечает начало игры, а у нас мог открыться экран паузы
      if (!this.playing) this.sdk.features?.GameplayAPI?.stop();
    });
  }

  /** Игрок вошёл в аккаунт и выбирает, какой прогресс оставить (true), и выбрал (false). Облако после этого другое. */
  onAccount(choosing) {
    const { ACCOUNT_SELECTION_DIALOG_OPENED: opened, ACCOUNT_SELECTION_DIALOG_CLOSED: closed } = this.sdk.EVENTS ?? {};
    if (opened) this.sdk.on(opened, () => choosing(true));
    if (closed) this.sdk.on(closed, () => choosing(false));
  }

  async readCloud() {
    const player = await Promise.race([this.sdk.getPlayer(), late(4000, 'getPlayer')]);
    const data = await Promise.race([player.getData(), late(4000, 'getData')]);
    // пишем в облако, только если смогли его прочитать: иначе можно затереть чужой прогресс старым
    this.player = player;
    return data?.vazord ?? null;
  }

  writeCloud(vazord) {
    this.player?.setData({ vazord }, true).catch(() => {});
  }
}

export async function connectPlatform(name) {
  if (name !== 'yandex') return new Web();
  try {
    return new Yandex(await Promise.race([window.YaGames.init(), late(8000, 'YaGames.init')]));
  } catch (error) {
    console.warn('SDK Яндекс Игр не ответил, играем без него', error);
    return new Web();
  }
}
