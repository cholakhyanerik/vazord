"""Код в браузере: каждый модуль — правильный JavaScript, а подписи в нём и на странице существуют."""

import re
import shutil
import subprocess
from pathlib import Path

import pytest

from vazord.texts import TEXTS

STATIC = Path(__file__).resolve().parents[1] / "src/vazord/static"
PAGE = (STATIC.parent / "templates/index.html").read_text(encoding="utf-8")
MODULES = sorted((STATIC / "js").glob("*.js"))


@pytest.mark.skipif(shutil.which("node") is None, reason="нужен Node")
def test_every_module_is_valid_javascript():
    jobs = [(path, subprocess.Popen(["node", "--check", path], stderr=subprocess.PIPE)) for path in MODULES]
    errors = {path.name: job.communicate()[1].decode("utf-8", "replace") for path, job in jobs}
    assert not {name: error for name, error in errors.items() if error}


def test_modules_import_files_that_exist():
    for path in MODULES:
        for name in re.findall(r"from '(\.[^']+)'", path.read_text(encoding="utf-8")):
            assert (path.parent / name).is_file(), f"{path.name}: нет файла {name}"


def test_page_uses_known_texts():
    used = set(re.findall(r'data-(?:t|label)="([^"]+)"', PAGE))
    for path in MODULES:
        used |= set(re.findall(r"\bt\('([a-z_]+)'\)", path.read_text(encoding="utf-8")))
    assert used - set(TEXTS) == set()


def test_labels_for_screen_readers_are_translated():
    """Постоянная подпись не меняется вместе с языком: годится только имя игры."""
    assert set(re.findall(r'aria-label="([^"]*)"', PAGE)) == {"Vazord"}
