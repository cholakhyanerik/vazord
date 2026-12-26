# Store card for Yandex Games

Ready to paste into the console: open the draft, then "Обновление". Every block has a copy button on GitHub.

- Field names are the ones the console shows. The limits were read on 2026-12-26 in
  [the documentation](https://yandex.ru/dev/games/doc/ru/console/add-new-game/draft.md); `tests/test_store_card.py` checks them.
- The name is `title` in `src/vazord/texts.py`. Change both or neither (5.1.3).
- No text is repeated in two fields (5.11), and no other game or company is named.
- A new character or map changes the numbers and names here too: the test reminds.

## Common

| Field | Value |
| --- | --- |
| Платформы | Десктоп, Android, iOS |
| Ориентация экрана | Любая |
| Возрастной рейтинг | 6+ |
| Категории | Аркады, Казуальные |
| Языки игры | русский, армянский, английский |
| Версия | as the console suggests |
| Игра использует внешние домены | off |

### tags · Теги

```text
раннеры, бесконечный раннер, бесконечные, 3d, на ловкость, на избегание препятствий, с препятствиями, с прыжками, на скорость, на собирание, с прокачкой, с миссиями, ежедневные, персонажи, кошки, животные, веселые, семейные, для 1 игрока, таймкиллер
```

Add them one by one and pick each from the list the console offers: some have a no-break space inside there.

### keywords · Ключевые слова

```text
бегалки, раннер, бесконечный бег, бег кота, прыжки, ереван, армения, арарат, runner, yerevan
```

## Russian (`ru`)

### name · Название

```text
Вазорд
```

### about · Описание

```text
Вазорд по-армянски значит «бегун». Беги по улицам Еревана мимо розовых домов из туфа и старых платанов, уворачивайся от маршруток и забегай на крыши троллейбусов. А впереди, за домами, стоит гора Арарат.

В игре:
• 6 карт: Каскад, Опера, Северный проспект, Площадь Республики, проспект Маштоца и весь центр за один забег. Днём, на закате и вечером.
• 3 персонажа: кот Циран, кофемашина Пенка и таракан Усач. У каждого свой талант.
• Прокачка, которую видно: кроссовки с крыльями, спойлер, шлем и сумка с драмами.
• Бонусы: магнит, кофе и лаваш-самолёт.
• Каждый день: подарок, три задания и армянское слово, буквы которого лежат на дороге.

Пропущенный день ничего не отнимает: подарки продолжатся с того же места.
```

### short · Короткое описание

```text
Беги через весь Ереван к горе Арарат и собирай драмы
```

### how · Как играть

```text
Цель — убежать как можно дальше, набрать драмов и побить свой рекорд. Персонаж бежит сам, а ты меняешь полосу, прыгаешь и делаешь подкаты.

На компьютере: стрелки влево и вправо или A и D — сменить полосу; стрелка вверх, W или пробел — прыжок; стрелка вниз или S — подкат; P или Esc — пауза.
На телефоне: свайп влево или вправо — сменить полосу, вверх — прыжок, вниз — подкат.

Лобовой удар заканчивает забег. Удар сбоку прощается, если в ближайшие секунды не получить второй. Подкат в прыжке быстро возвращает на землю. Магнит притягивает монеты, кофе удваивает очки, лаваш спасает от одной аварии.

За драмы открывай новые карты и персонажей, прокачивай прыжок, манёвр, защиту и кошелёк.
```

### search · Описание для поисковиков

```text
Бесконечный раннер по Еревану: кот, кофемашина и таракан против городских пробок на трёх полосах. Проверь, как далеко добежишь!
```

## Armenian (`hy`)

### name · Название

```text
Վազորդ
```

### about · Описание

```text
Վազիր Երևանի փողոցներով՝ վարդագույն տուֆե տների և ծեր սոսիների կողքով, շրջանցիր երթուղայինները և սլացիր տրոլեյբուսների տանիքներով։ Իսկ հեռվում՝ տների հետևում, երևում է Արարատը։

Խաղում քեզ սպասում են՝
• 6 քարտեզ՝ Կասկադ, Օպերա, Հյուսիսային պողոտա, Հանրապետության հրապարակ, Մաշտոցի պողոտա և ամբողջ կենտրոնը մեկ վազքում։ Կվազես ցերեկը, մայրամուտին և երեկոյան։
• 3 հերոս՝ Ծիրան կատուն, Փրփուր սրճեփը և Բեղավոր ուտիճը։ Ամեն մեկն ունի իր տաղանդը։
• Ուժեղացումներ, որոնք երևում են հերոսի վրա՝ թևավոր մարզակոշիկներ, սպոյլեր, սաղավարտ և դրամներով լի պայուսակ։
• Բոնուսներ՝ մագնիս, սուրճ և թռչող լավաշ։
• Ամեն օր՝ նվեր, երեք նպատակ և օրվա բառ, որի տառերը սփռված են ճանապարհին։

Եթե մի օր բաց թողնես, ոչինչ չես կորցնի։ Նվերները կշարունակվեն նույն տեղից։
```

### short · Короткое описание

```text
Վազիր ամբողջ Երևանով դեպի Արարատ և դրամներ հավաքիր
```

### how · Как играть

```text
Վազիր հնարավորինս հեռու, շատ դրամ հավաքիր և գերազանցիր քո ռեկորդը։ Հերոսը վազում է ինքնուրույն, իսկ դու փոխում ես գոտին, ցատկում և սահում։

Համակարգչով խաղալիս գոտին փոխիր ձախ և աջ սլաքներով կամ A և D ստեղներով, ցատկիր վերևի սլաքով, W կամ բացատի ստեղնով, սահիր ներքևի սլաքով կամ S ստեղնով, իսկ դադարի համար սեղմիր P կամ Esc։
Հեռախոսով խաղալիս մատդ սահեցրու ձախ կամ աջ՝ գոտին փոխելու, վեր՝ ցատկելու, վար՝ սահելու համար։

Ճակատային բախումից հետո վազքն ավարտվում է։ Կողքից ստացած հարվածը կներվի, եթե մի քանի վայրկյանի ընթացքում երկրորդը չստանաս։ Ցատկի ժամանակ սահիր, և արագ կիջնես գետնին։ Մագնիսը ձգում է մետաղադրամները, սուրճը կրկնապատկում է միավորները, իսկ լավաշը փրկում է մեկ բախումից։

Դրամներով բացիր նոր քարտեզներ ու հերոսներ և ուժեղացրու ցատկը, ճարպկությունը, վահանն ու քսակը։
```

### search · Описание для поисковиков

```text
Անվերջ վազքի խաղ Երևանում։ Երեք գոտի, քաղաքային խցանումներ և երեք հերոս՝ կատու, սրճեփ և ուտիճ։ Ստուգիր, թե որքան հեռու կհասնես։
```

## English (`en`)

### name · Название

```text
Vazord
```

### about · Описание

```text
Vazord is Armenian for “runner”. Race through the streets of Yerevan past pink tuff houses and old plane trees, dodge minibuses and run along trolleybus roofs, with Mount Ararat on the horizon.

In the game:
• 6 maps: the Cascade, the Opera, Northern Avenue, Republic Square, Mashtots Avenue and the whole city centre in one run. By day, at sunset and in the evening.
• 3 runners: Tsiran the cat, Crema the coffee machine and Whiskers the cockroach, each with a talent of their own.
• Upgrades you can see: winged sneakers, a spoiler, a helmet and a bag full of drams.
• Power-ups: magnet, coffee and flying lavash.
• Every day: a gift, three goals and an Armenian word whose letters lie on the road.

Miss a day and you lose nothing: the gifts carry on from the same spot.
```

### short · Короткое описание

```text
Dash across Yerevan towards Mount Ararat and collect drams
```

### how · Как играть

```text
Get as far as you can and beat your own record. Your runner does the running: you change lanes, jump and slide.

On a computer: the left and right arrows or A and D change lanes; the up arrow, W or Space jumps; the down arrow or S slides; P or Esc pauses.
On a phone: swipe left or right to change lanes, up to jump, down to slide.

A head-on crash ends the run. A bump from the side is forgiven unless you take another within a few seconds. Slide in mid-air to drop back to the ground fast. The magnet pulls in coins, the coffee doubles your score, the lavash saves you from one crash.

Spend drams on new maps and runners, and upgrade jump, agility, armour and purse.
```

### search · Описание для поисковиков

```text
Endless runner set in Yerevan: guide a cat, a coffee machine or a cockroach along three busy lanes. How far will you get? Start running now!
```

## Before moderation

### comment · Комментарий разработчика

```text
Прогресс сохраняется сам: купленное за драмы и награды — сразу, итог забега — в конце забега или когда игрок закрывает либо обновляет страницу. Он хранится в браузере и в облаке игрока (player.setData).

Реклама только за вознаграждение и только по кнопке игрока: продолжить забег, удвоить драмы на финише, получить драмы в окне подарка (до трёх раз в день). После аварии забег можно продолжить и без рекламы, за драмы.

Язык при первом запуске берётся из ysdk.environment.i18n.lang. В меню его можно сменить, и тогда игра помнит выбор игрока.
```

### reason · Комментарий к публикации

```text
Опубликуем игру сами, когда проверим одобренную версию.
```

- "Опубликую игру самостоятельно после модерации" is ticked, which is why the reason is needed.
- The question about AI is answered by the owner, truthfully; the answer does not affect moderation.
