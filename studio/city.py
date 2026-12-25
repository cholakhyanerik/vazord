"""Что запекаем: имя → сборка и сторона улицы. Запуск: python city.py [имя …]"""

import sys
import time

from bake import bake
from stage import Build
from cars import SHAPES, car, car_paint
import landmarks
from house import tuff_house
from things import OBSTACLES, SIDEWALK
from things import paints as thing_paints

COFFEE = ("ՍՈՒՐՃ", "sign_dark", "letter_light", "awning_red")
PHARMACY = ("ԴԵՂԱՏՈՒՆ", "sign_white", "letter_green")
BREAD = ("ՀԱՑ ՈՒ ԼԱՎԱՇ", "sign_red", "letter_light")
FLOWERS = ("ԾԱՂԻԿՆԵՐ", "sign_green", "letter_light", "awning_green")
BOOKS = ("ԳՐՔԵՐ", "sign_blue", "letter_light")
WINE = ("ԳԻՆԻ", "sign_dark", "letter_light")
SHOES = ("ԿՈՇԻԿ", "sign_white", "letter_dark")
PASTRY = ("ԳԱԹԱ", "sign_brown", "letter_light", "awning_red")
OPTICS = ("ՕՊՏԻԿԱ", "sign_white", "letter_dark")
CARPET = ("ԳՈՐԳԵՐ", "sign_brown", "letter_light")


def plan(rows):
    """Балконы строками сверху вниз: i — решётка, s — камень, c — застеклён, точка — нет."""
    kinds = {"i": "iron", "s": "stone", "c": "closed"}
    rows = rows.split()[::-1]
    return lambda f, i: kinds.get(rows[f][i]) if f < len(rows) else None


THINGS = {
    # туф: Таманян, Опера и карта всего центра
    "tuff_a": (-1, lambda: tuff_house(19.2, 4, bays=6, seed=3, shops=[COFFEE, PHARMACY, BREAD, FLOWERS, BOOKS], near=-1, balconies=plan(".i..i. .c..i. .i..i. ......"))),
    "tuff_b": (-1, lambda: tuff_house(17.0, 4, bays=5, seed=8, wall_mat="tuff_brown", shops=[WINE, PASTRY, BOOKS], style="mix", near=-1, arch_ground=True, balconies=plan("..i.. ..i.. .s.s. ....."))),
    "tuff_c": (1, lambda: tuff_house(19.2, 4, bays=6, seed=21, wall_mat="tuff_ochre", shops=[BOOKS, FLOWERS, SHOES, COFFEE], near=1, balconies=plan("i....i .i..i. .i..c. ......"))),
    "tuff_d": (1, lambda: tuff_house(17.6, 4, bays=5, seed=15, shops=[PASTRY, WINE, OPTICS], style="mix", near=1, arch_ground=True, pilasters=True, balconies=plan("..... .i.i. .s.s. ....."))),
    # Маштоц: выше, темнее, балконы у каждого
    "mash_a": (-1, lambda: tuff_house(21.0, 5, bays=7, seed=5, wall_mat="tuff_brown", shops=[CARPET, BREAD, PHARMACY, SHOES, COFFEE], near=-1, storey=3.2, balconies=plan(".i.c.i. .i.i.c. .c.i.i. .i.i.i. ......."))),
    "mash_b": (-1, lambda: tuff_house(15.0, 2, bays=5, seed=12, wall_mat="tuff_black", trim="trim_dark", shops=[WINE, OPTICS, BOOKS], style="arch", near=-1, ground=4.8, storey=3.9, arch_ground=True, balconies=plan("..i.. .s.s."))),
    "mash_c": (1, lambda: tuff_house(20.4, 5, bays=6, seed=31, wall_mat="tuff", shops=[PHARMACY, PASTRY, CARPET, BOOKS], near=1, storey=3.2, balconies=plan("i.cc.i i.ii.c c.ii.i i.ii.i ......"))),
    "mash_d": (1, lambda: tuff_house(16.0, 3, bays=5, seed=44, wall_mat="tuff_black", trim="trim_dark", shops=[COFFEE, SHOES, WINE], style="mix", near=1, ground=4.6, storey=3.7, arch_ground=True, balconies=plan("..i.. .i.i. ..s.."))),
}

SHINE = [("ԶԱՐԴԵՐ", "sign_dark", "letter_light"), ("ՍՐՃԱՐԱՆ", "sign_dark", "letter_light"), ("ԳՐԱԴԱՐԱՆ", "sign_white", "letter_dark")]
BRIGHT = [("ՀԱԳՈՒՍՏ", "sign_dark", "letter_light"), ("ԳԻՆԵՏՈՒՆ", "sign_brown", "letter_light"), ("ՆՎԵՐՆԵՐ", "sign_white", "letter_dark")]
TERRA = dict(stone="terra", trim="terra_light", arches=True)
THINGS |= {
    "north_a": (-1, lambda: landmarks.northern(24, 6, bays=6, seed=1, near=-1, shops=SHINE), dict(high=26.0)),
    "north_b": (-1, lambda: landmarks.northern(20, 6, bays=5, seed=2, near=-1, shops=BRIGHT, **TERRA), dict(high=26.0)),
    "north_c": (1, lambda: landmarks.northern(20, 6, bays=5, seed=3, near=1, shops=BRIGHT), dict(high=26.0)),
    "north_d": (1, lambda: landmarks.northern(24, 6, bays=6, seed=4, near=1, shops=SHINE, **TERRA), dict(high=26.0)),
    "gov_l": (-1, lambda: landmarks.government_wing(26, -1, 6), dict(width=26.0)),
    "gov_r": (1, lambda: landmarks.government_wing(26, 1, 6), dict(width=26.0)),
    "tower": (-1, lambda: landmarks.clock_tower(-1), dict(width=12.0)),
    "gallery": (1, lambda: landmarks.gallery(1), dict(width=42.0, wall=11.3 + 14.0, around=False, extra=lambda: open_ground(25.3))),
    "opera": (-1, lambda: landmarks.opera(near=-1), dict(width=52.0, wall=11.3 + 12.0, around=False, extra=lambda: open_ground(23.3))),
    "cascade": (1, lambda: landmarks.cascade_tiers(), dict(width=37.0, wall=11.3 + 9.0, around=False, extra=lambda: open_ground(20.3))),
    "mosque": (-1, lambda: landmarks.mosque(-1), dict(width=30.0)),
    "market": (1, lambda: landmarks.market(1), dict(width=36.0, wall=11.3 + 3.0)),
}


def open_ground(wall):
    """Вокруг просторно: только земля и дома через дорогу."""
    ground, far = Build(), Build()
    ground.box(-420, 420, -wall - 6, 40, -0.3, -0.001, "paving")
    ground.box(-420, 420, -2 * wall, -wall - 6, -0.3, 0.0, "asphalt")
    far.box(-420, 420, -wall - 20, -wall - 11.3, 0, 16, "tuff")
    return [ground, far]


CARS = {"car_white": ("sedan", "#d6d6d2", 0.0), "car_black": ("suv", "#1d2023", 0.3), "car_red": ("hatch", "#7a1518", 0.2), "taxi": ("sedan", "#e2dfd6", 0.0), "car_grey": ("sedan", "#7d848a", 0.5)}


def parked(name, side):
    kind, color, metal = CARS[name]
    b = car(kind, "body", taxi=name == "taxi")
    paints = lambda: {"body": car_paint("body", color, b.arches, SHAPES[kind]["length"], metal)}  # noqa: E731
    return b, dict(place=side * 7.65, size=1024, samples=18, direct=True, paints=paints, blob=True)


for _name in CARS:
    for _side, _tail in ((-1, "l"), (1, "r")):
        THINGS[f"{_name}_{_tail}"] = (_side, lambda n=_name, s=_side: parked(n, s))

SMALL = {"lantern", "lantern5", "bench", "flag"}
for _name, _make in OBSTACLES.items():
    _size = 1536 if _name == "trolleybus" else 1024
    THINGS[_name] = (0, lambda m=_make, z=_size: (m(), dict(place=0.0, size=z, samples=18, direct=True, paints=thing_paints, blob=True)))
for _name, _make in SIDEWALK.items():
    _size = 512 if _name in SMALL else 1024
    THINGS[_name] = (0, lambda m=_make, z=_size: (m(), dict(place=0.0, size=z, samples=18, direct=True, paints=thing_paints, blob=_name not in ("flag",))))

if __name__ == "__main__":
    for name in sys.argv[1:] or THINGS:
        side, make, *more = THINGS[name]
        started = time.time()
        made = make()
        b, options = made if isinstance(made, tuple) else (made, more[0] if more else {})
        bake(b, name, side, **options)
        print("==", name, round(time.time() - started), "c", flush=True)
