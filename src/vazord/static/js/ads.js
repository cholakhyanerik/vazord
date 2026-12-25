// Единственное место, где игра знает про рекламу.
//
// Чтобы подключить ещё одну сеть, опиши поставщика с двумя методами и верни его из createAds:
//   ready(place)  — есть ли сейчас ролик;
//   show(place)   — показать; обещание с true, если просмотр засчитан, и false, если закрыт раньше.
// place: 'revive' — второй шанс, 'double' — удвоить драмы, 'gift' — драмы в окне подарков.
//
// Правила рекламных сетей, под которые сделаны экраны: показ только по нажатию игрока,
// награда названа заранее, она не случайная и её нельзя обменять на деньги.

const NONE = { ready: () => false, show: async () => false };

/** Заглушка: показывает, где и как будет стоять реклама. */
function demo(seconds) {
  const box = document.getElementById('ad'), left = document.getElementById('ad-left'), skip = document.getElementById('ad-skip');
  return {
    ready: () => true,
    show: () => new Promise((done) => {
      let rest = seconds;
      const finish = (watched) => {
        clearInterval(timer);
        box.hidden = true;
        done(watched);
      };
      const timer = setInterval(() => {
        if (document.hidden) return;
        rest--;
        left.textContent = rest;
        if (rest <= 0) finish(true);
      }, 1000);
      left.textContent = rest;
      box.hidden = false;
      skip.onclick = () => finish(false);
      skip.focus({ preventScroll: true });
    }),
  };
}

/** Яндекс Игры: видео за награду. Звук и игру на время ролика останавливает сама площадка. */
function yandex(sdk, failed) {
  return {
    ready: () => true,
    show: () => new Promise((done) => {
      let earned = false, over = false;
      const finish = (error) => {
        if (over) return;
        over = true;
        clearTimeout(silence);
        if (error && !earned) failed();
        done(earned);
      };
      // ролик так и не открылся
      const silence = setTimeout(() => finish(true), 12000);
      sdk.adv.showRewardedVideo({
        callbacks: {
          onOpen: () => clearTimeout(silence),
          onRewarded: () => { earned = true; },
          // порядок onRewarded и onClose в документации не обещан, поэтому чуть ждём
          onClose: () => setTimeout(finish, 200),
          onError: () => finish(true),
        },
      });
    }),
  };
}

export function createAds({ mode, demoSeconds }, platform, failed) {
  if (mode === 'demo') return demo(demoSeconds);
  if (mode === 'yandex' && platform.sdk) return yandex(platform.sdk, failed);
  return NONE;
}
