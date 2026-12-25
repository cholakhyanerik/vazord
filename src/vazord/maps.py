"""Карты, которые выбирает игрок. У каждой — свои места, вид впереди и условия."""

from dataclasses import dataclass
from functools import cache

from .light import LIGHTS
from .places import all_places


@dataclass(frozen=True, slots=True)
class Map:
    key: str
    name: dict[str, str]
    about: dict[str, str]
    places: tuple[str, ...]  # ключи мест по порядку; маршрут повторяется по кругу
    view: str = ""  # что видно впереди, в конце улицы: static/city/view_<имя>_<свет>.webp
    view_wide: float = 150.0  # ширина этой картинки, м
    view_low: float = -8.0  # на сколько её низ ниже дороги
    ararat: bool = False  # Арарат виден, только если бежим на юг
    price: int = 0
    coins: float = 1.0  # во сколько раз дороже монеты
    speed: float = 1.0  # во сколько раз быстрее бег
    level: int = 0  # с узоров какой сложности начинается забег
    skip: tuple[str, ...] = ()  # здания, которых на этой карте нет: они уже видны впереди
    light: str = "day"  # время суток из light.py

    def pack(self) -> dict:
        return {
            "key": self.key,
            "name": self.name,
            "about": self.about,
            "places": self.places,
            "view": self.view,
            "viewWide": self.view_wide,
            "viewLow": self.view_low,
            "ararat": self.ararat,
            "price": self.price,
            "coins": self.coins,
            "speed": self.speed,
            "level": self.level,
            "light": self.light,
            "skip": self.skip,
        }


def texts(ru: str, hy: str, en: str) -> dict[str, str]:
    return {"ru": ru, "hy": hy, "en": en}


# Порядок и направления настоящие: от Каскада на юг, к Арарату
CENTRE = ("cascade", "opera", "northern_avenue", "republic_square")


@cache
def all_maps() -> tuple[Map, ...]:
    maps = (
        Map(
            key="centre",
            name=texts("Весь центр", "Ամբողջ կենտրոնը", "City centre"),
            about=texts(
                "От Каскада до Площади Республики, прямо на Арарат",
                "Կասկադից մինչև Հանրապետության հրապարակ՝ ուղիղ դեպի Արարատ",
                "From the Cascade to Republic Square, straight towards Ararat",
            ),
            places=CENTRE,
            ararat=True,
        ),
        Map(
            key="square",
            name=texts("Площадь Республики", "Հանրապետության հրապարակ", "Republic Square"),
            about=texts(
                "Закат, поющие фонтаны и часы на башне",
                "Մայրամուտ, երգող շատրվաններ և աշտարակի ժամացույց",
                "Sunset, singing fountains and the clock tower",
            ),
            places=("republic_square",),
            ararat=True,
            light="dusk",
        ),
        Map(
            key="northern",
            name=texts("Северный проспект", "Հյուսիսային պողոտա", "Northern Avenue"),
            about=texts(
                "Витрины, кафе и Опера в конце улицы",
                "Ցուցափեղկեր, սրճարաններ և Օպերան փողոցի վերջում",
                "Shop windows, cafés and the Opera at the end of the street",
            ),
            places=("northern_avenue",),
            view="opera",
            price=400,
            coins=1.15,
        ),
        Map(
            key="opera",
            name=texts("Опера", "Օպերա", "Opera"),
            about=texts(
                "Лебединое озеро, тень деревьев и Каскад на горизонте",
                "Կարապի լիճ, ծառերի ստվեր և Կասկադը հորիզոնում",
                "Swan Lake, shady trees and the Cascade on the horizon",
            ),
            places=("opera",),
            view="cascade",
            price=800,
            coins=1.25,
            speed=1.04,
        ),
        Map(
            key="mashtots",
            name=texts("Проспект Маштоца", "Մաշտոցի պողոտա", "Mashtots Avenue"),
            about=texts(
                "Платаны, Голубая мечеть и Матенадаран на холме. Машин больше",
                "Սոսիներ, Կապույտ մզկիթ և Մատենադարանը բլրին։ Ավելի շատ մեքենաներ",
                "Plane trees, the Blue Mosque and Matenadaran on the hill. Busier traffic",
            ),
            places=("mashtots",),
            view="matenadaran",
            price=1400,
            coins=1.4,
            speed=1.06,
            level=1,
        ),
        Map(
            key="cascade",
            name=texts("Каскад вечером", "Կասկադը երեկոյան", "Cascade at dusk"),
            about=texts(
                "Самая быстрая карта: вверх по улице Таманяна",
                "Ամենաարագ քարտեզը՝ Թամանյան փողոցով վեր",
                "The fastest map: up Tamanyan Street",
            ),
            places=("cascade",),
            view="cascade",
            price=2200,
            coins=1.6,
            speed=1.12,
            level=1,
            light="night",
            skip=("cascade",),
        ),
    )
    known = {place.key for place in all_places()}
    for item in maps:
        if unknown := set(item.places) - known:
            raise ValueError(f"Карта {item.key}: нет таких мест {sorted(unknown)}")
        if item.light not in LIGHTS:
            raise ValueError(f"Карта {item.key}: нет такого времени суток «{item.light}»")
    if maps[0].price:
        raise ValueError("Первая карта должна быть бесплатной")
    return maps
