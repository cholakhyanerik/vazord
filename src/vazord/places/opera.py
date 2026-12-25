"""Театр оперы и балета и Лебединое озеро."""

from . import Block, Landmark, Place, Prop

PLACE = Place(
    key="opera",
    name={"ru": "Опера", "hy": "Օպերա", "en": "Opera"},
    road="asphalt",
    walk="basalt",
    blocks=(
        Block("tuff_a", -1, 19.2),
        Block("tuff_b", -1, 17.0),
        Block("tuff_c", 1, 19.2),
        Block("tuff_d", 1, 17.6),
    ),
    landmarks=(Landmark(-1, 0.25, "opera", 52.0, setback=12.0),),
    left=(
        Prop("plane1", 1.4, tree=True),
        Prop("lantern", 0.5),
        Prop("plane3", 1.4, tree=True),
        Prop("bench", 2.4),
        Prop("linden1", 1.4, tree=True),
        Prop("cafe", 3.0),
        Prop("plane2", 1.4, tree=True),
        Prop("lantern", 0.5),
    ),
    right=(
        Prop("plane2", 1.4, tree=True),
        Prop("cafe2", 3.0),
        Prop("linden2", 1.4, tree=True),
        Prop("lantern", 0.5),
        Prop("plane1", 1.4, tree=True),
        Prop("bench", 2.4),
        Prop("plane3", 1.4, tree=True),
        Prop("flowers", 3.3),
    ),
    cars=(
        "car_white",
        "car_black",
        "taxi",
        "car_red",
        "car_grey",
    ),
)
