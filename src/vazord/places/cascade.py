"""Улица Таманяна: сад у подножия Каскада."""

from . import Block, Landmark, Place, Prop

PLACE = Place(
    key="cascade",
    name={"ru": "Каскад", "hy": "Կասկադ", "en": "Cascade"},
    road="asphalt",
    walk="basalt",
    blocks=(
        Block("tuff_a", -1, 19.2),
        Block("tuff_b", -1, 17.0),
        Block("tuff_c", 1, 19.2),
        Block("tuff_d", 1, 17.6),
    ),
    landmarks=(Landmark(1, 0.3, "cascade", 37.0, setback=9.0),),
    left=(
        Prop("cypress1", 1.4, tree=True),
        Prop("lantern", 0.5),
        Prop("plane2", 1.4, tree=True),
        Prop("cafe", 3.0),
        Prop("cypress2", 1.4, tree=True),
        Prop("flowers", 3.3),
        Prop("linden1", 1.4, tree=True),
        Prop("lantern", 0.5),
    ),
    right=(
        Prop("linden2", 1.4, tree=True),
        Prop("bench", 2.4),
        Prop("cypress1", 1.4, tree=True),
        Prop("lantern", 0.5),
        Prop("plane1", 1.4, tree=True),
        Prop("flowers", 3.3),
        Prop("cypress2", 1.4, tree=True),
        Prop("cafe2", 3.0),
    ),
    cars=(
        "car_white",
        "car_black",
        "taxi",
        "car_red",
        "car_grey",
    ),
)
