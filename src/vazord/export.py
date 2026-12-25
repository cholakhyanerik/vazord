"""Сборка игры без сервера: папка для любого хостинга или архив для Яндекс Игр.

Общей таблицы рекордов в такой версии нет.
"""

import shutil
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

from flask import render_template

from .app import game_content, make_flask
from .scores import NAME_LIMIT

# Требования Яндекс Игр 1.21 и 1.22
YANDEX_LIMIT = 100 * 1024 * 1024
STATIC = Path(__file__).parent / "static"


def export(target: Path, ads: str | None = None, platform: str = "web") -> Path:
    app = make_flask()
    with app.app_context():
        content = game_content(online=False, ads=ads, platform=platform)
        html = render_template("index.html", content=content, name_limit=NAME_LIMIT)
    target.mkdir(parents=True, exist_ok=True)
    shutil.copytree(STATIC, target / "static", dirs_exist_ok=True)
    (target / "index.html").write_text(html, encoding="utf-8")
    return target


def export_yandex(archive: Path) -> Path:
    """Архив для Консоли Яндекс Игр: index.html в корне, простые имена, меньше 100 МБ."""
    with TemporaryDirectory() as folder:
        root = export(Path(folder), platform="yandex")
        files = sorted(p for p in root.rglob("*") if p.is_file())
        names = [p.relative_to(root).as_posix() for p in files]
        if bad := [name for name in names if not name.isascii() or " " in name]:
            raise ValueError(f"Яндекс Игры не принимают такие имена файлов: {bad}")
        if sum(p.stat().st_size for p in files) > YANDEX_LIMIT:
            raise ValueError("Игра больше 100 МБ, Яндекс Игры её не примут")
        archive.parent.mkdir(parents=True, exist_ok=True)
        with ZipFile(archive, "w", ZIP_DEFLATED) as pack:
            for path, name in zip(files, names, strict=True):
                pack.write(path, name)
    return archive
