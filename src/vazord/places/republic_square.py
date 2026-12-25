"""Площадь Республики: розовый туф, часы на башне, поющие фонтаны."""

from . import Block, Landmark, Place, Prop

PLACE = Place(
    key="republic_square",
    name={"ru": "Площадь Республики", "hy": "Հանրապետության հրապարակ", "en": "Republic Square"},
    road="asphalt",
    walk="carpet",
    blocks=(
        Block("gov_l", -1, 26.0),
        Block("gov_r", 1, 26.0),
    ),
    landmarks=(
        Landmark(-1, 0.18, "tower", 12.0),
        Landmark(1, 0.32, "gallery", 42.0, setback=14.0),
        Landmark(-1, 0.68, "tower", 12.0),
    ),
    left=(
        Prop("lantern5", 0.8),
        Prop("linden1", 1.4, tree=True),
        Prop("flag", 1.2),
        Prop("bench", 2.4),
    ),
    right=(
        Prop("linden2", 1.4, tree=True),
        Prop("lantern5", 0.8),
        Prop("bench", 2.4),
        Prop("flag", 1.2),
    ),
    cars=(),
)
