"""Проспект Маштоца: платаны, бурый туф, Голубая мечеть и крытый рынок."""

from . import Block, Landmark, Place, Prop

PLACE = Place(
    key="mashtots",
    name={"ru": "Проспект Маштоца", "hy": "Մաշտոցի պողոտա", "en": "Mashtots Avenue"},
    road="asphalt",
    walk="basalt",
    blocks=(
        Block("mash_a", -1, 21.0),
        Block("mash_b", -1, 15.0),
        Block("mash_c", 1, 20.4),
        Block("mash_d", 1, 16.0),
    ),
    landmarks=(
        Landmark(-1, 0.22, "mosque", 30.0),
        Landmark(1, 0.5, "market", 36.0, setback=3.0),
    ),
    left=(
        Prop("plane1", 1.4, tree=True),
        Prop("lantern", 0.5),
        Prop("plane3", 1.4, tree=True),
        Prop("flowers", 3.3),
        Prop("plane2", 1.4, tree=True),
        Prop("bench", 2.4),
    ),
    right=(
        Prop("plane3", 1.4, tree=True),
        Prop("bench", 2.4),
        Prop("plane1", 1.4, tree=True),
        Prop("lantern", 0.5),
        Prop("plane2", 1.4, tree=True),
        Prop("cafe", 3.0),
    ),
    cars=(
        "car_white",
        "car_black",
        "taxi",
        "car_red",
        "car_grey",
    ),
)
