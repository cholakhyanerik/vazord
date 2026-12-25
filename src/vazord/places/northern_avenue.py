"""Северный проспект: пешеходная улица из светлого камня."""

from . import Block, Place, Prop

PLACE = Place(
    key="northern_avenue",
    name={"ru": "Северный проспект", "hy": "Հյուսիսային պողոտա", "en": "Northern Avenue"},
    road="granite",
    walk="granite",
    blocks=(
        Block("north_a", -1, 24.0),
        Block("north_b", -1, 20.0),
        Block("north_c", 1, 20.0),
        Block("north_d", 1, 24.0),
    ),
    landmarks=(),
    left=(
        Prop("linden1", 1.4, tree=True),
        Prop("cafe", 2.6),
        Prop("lantern", 0.5),
        Prop("linden2", 1.4, tree=True),
        Prop("bench", 1.8),
        Prop("cafe2", 3.0),
    ),
    right=(
        Prop("linden2", 1.4, tree=True),
        Prop("lantern", 0.5),
        Prop("cafe2", 2.6),
        Prop("linden1", 1.4, tree=True),
        Prop("flowers", 3.3),
        Prop("bench", 1.8),
    ),
    cars=(),
)
