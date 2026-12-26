"""Код в браузере: модули правильны и проходят свои тесты, а подписи в них и на странице существуют."""

import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from vazord.texts import TEXTS

STATIC = Path(__file__).resolve().parents[1] / "src/vazord/static"
PAGE = (STATIC.parent / "templates/index.html").read_text(encoding="utf-8")
MODULES = sorted((STATIC / "js").glob("*.js"))
MODULE_TESTS = sorted((Path(__file__).parent / "js").glob("*.test.js"))

# на GitHub пропускать нельзя: там без Node проверки прогресса молча исчезли бы
needs_node = pytest.mark.skipif(shutil.which("node") is None and "CI" not in os.environ, reason="нужен Node 22.15+")


@needs_node
def test_every_module_is_valid_javascript():
    jobs = [(path, subprocess.Popen(["node", "--check", path], stderr=subprocess.PIPE)) for path in MODULES]
    errors = {path.name: job.communicate()[1].decode("utf-8", "replace") for path, job in jobs}
    assert not {name: error for name, error in errors.items() if error}


@needs_node
def test_modules_pass_their_own_tests():
    assert MODULE_TESTS  # без списка файлов node запустил бы всё, что найдёт сам
    run = subprocess.run(["node", "--test", *MODULE_TESTS], capture_output=True, encoding="utf-8", timeout=60)
    assert run.returncode == 0, run.stdout + run.stderr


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
    """Постоянная подпись не меняется вместе с языком: все берутся из texts.py, и имя игры тоже."""
    assert re.findall(r'aria-label="([^"]*)"', PAGE) == []
