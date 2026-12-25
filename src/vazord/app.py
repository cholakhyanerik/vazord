"""Веб-приложение: страница игры и таблица рекордов."""

import os
from pathlib import Path

from flask import Flask, jsonify, render_template, request

from .characters import all_characters
from .garage import STATS
from .light import LIGHTS
from .maps import all_maps
from .model import pack
from .obstacles import COIN, LAVASH_BOARD, OBSTACLES, POWERUPS, RECORD_LINE
from .patterns import PATTERNS
from .places import all_places
from .progress import ADS, progress_content
from .rules import RULES
from .scores import NAME_LIMIT, BadRun, Run, Scores
from .texts import LANGUAGES, TEXTS

PLATFORMS = ("web", "yandex")


def ads_mode(platform: str, ads: str | None) -> str:
    """Какая реклама в этой сборке. У площадки — только её собственная."""
    if ads is None:
        ads = platform if platform == "yandex" else os.environ.get("VAZORD_ADS", ADS["mode"])
    allowed = ("yandex", "off") if platform == "yandex" else ("demo", "off")
    if ads not in allowed:
        raise ValueError(f"Для площадки {platform} реклама бывает {' или '.join(allowed)}, а не {ads!r}")
    return ads


def game_content(*, online: bool, ads: str | None = None, platform: str = "web") -> dict:
    """Всё, что нужно браузеру: модели, места, правила и надписи."""
    if platform not in PLATFORMS:
        raise ValueError(f"Неизвестная площадка {platform!r}")
    return {
        "platform": platform,
        "online": online,
        "progress": progress_content(ads_mode(platform, ads)),
        "rules": RULES,
        "languages": LANGUAGES,
        "texts": TEXTS,
        "stats": [stat.pack() for stat in STATS],
        "characters": [c.pack() for c in all_characters()],
        "lights": {key: light.pack() for key, light in LIGHTS.items()},
        "places": [place.pack() for place in all_places()],
        "maps": [item.pack() for item in all_maps()],
        "obstacles": [o.pack() for o in OBSTACLES],
        "patterns": [p.pack() for p in PATTERNS],
        "coin": pack(COIN),
        "powerups": {key: pack(parts) for key, parts in POWERUPS.items()},
        "board": pack(LAVASH_BOARD),
        "recordLine": pack(RECORD_LINE),
    }


def make_flask() -> Flask:
    app = Flask(__name__)
    app.json.ensure_ascii = False
    app.json.sort_keys = False
    app.jinja_env.policies["json.dumps_kwargs"] = {"separators": (",", ":")}  # иначе Jinja сортирует ключи
    app.jinja_env.trim_blocks = app.jinja_env.lstrip_blocks = True
    return app


def create_app(database: Path | None = None, ads: str | None = None) -> Flask:
    app = make_flask()
    app.config["MAX_CONTENT_LENGTH"] = 4096
    scores = Scores(database or Path(os.environ.get("VAZORD_DB", "data/vazord.db")))
    content = game_content(online=True, ads=ads)
    characters = {c.key for c in all_characters()}
    speeds = {item.key: item.speed for item in all_maps()}

    @app.get("/")
    def index():
        return render_template("index.html", content=content, name_limit=NAME_LIMIT)

    @app.get("/api/scores")
    def read_scores():
        return jsonify(top=scores.top(request.args.get("map", all_maps()[0].key)))

    @app.post("/api/scores")
    def add_score():
        try:
            run = Run.parse(request.get_json(silent=True), characters, speeds)
        except BadRun as error:
            return jsonify(error=str(error)), 400
        return jsonify(place=scores.add(run), top=scores.top(run.map)), 201

    return app
