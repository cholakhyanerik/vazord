"""Проверки сервера, таблицы рекордов и сборок."""

import sqlite3
from contextlib import closing
from zipfile import ZipFile

import pytest

from vazord.app import create_app, game_content
from vazord.export import export, export_yandex

RUN = {"name": "Эрик", "score": 900, "distance": 700, "coins": 40, "seconds": 45.0}
RUN |= {"character": "cat", "map": "centre"}


@pytest.fixture
def client(tmp_path):
    return create_app(tmp_path / "runs.db").test_client()


def test_page_opens(client):
    page = client.get("/")
    assert page.status_code == 200
    assert 'id="content"' in page.text
    assert client.get("/static/js/main.js").status_code == 200


def test_score_is_saved_and_sorted(client):
    assert client.get("/api/scores").json == {"top": []}
    assert client.post("/api/scores", json=RUN).json["place"] == 1
    answer = client.post("/api/scores", json=RUN | {"name": "  Анна   М ", "score": 800})
    assert answer.status_code == 201
    assert answer.json["place"] == 2
    assert [run["name"] for run in answer.json["top"]] == ["Эрик", "Анна М"]


def test_top_is_limited(client):
    for score in range(700, 715):
        client.post("/api/scores", json=RUN | {"score": score})
    top = client.get("/api/scores").json["top"]
    assert len(top) == 10
    assert top[0]["score"] == 714


@pytest.mark.parametrize(
    "change",
    [
        {"name": "   "},
        {"score": -1},
        {"score": 99999},  # столько за такой забег не набрать
        {"distance": 5000},  # быстрее предельной скорости
        {"seconds": 0},
        {"seconds": float("nan")},
        {"coins": "много"},
        {"character": "dragon"},
        {"map": "moon"},
    ],
)
def test_impossible_runs_are_refused(client, change):
    assert client.post("/api/scores", json=RUN | change).status_code == 400
    assert client.get("/api/scores").json == {"top": []}


def test_every_map_has_its_own_top(client):
    client.post("/api/scores", json=RUN)
    fast = RUN | {"map": "cascade", "distance": 1400, "score": 1500}  # быстрее, чем можно в центре
    assert client.post("/api/scores", json=fast).json["place"] == 1
    assert client.post("/api/scores", json=fast | {"map": "centre"}).status_code == 400
    assert [run["score"] for run in client.get("/api/scores?map=cascade").json["top"]] == [1500]
    assert [run["score"] for run in client.get("/api/scores").json["top"]] == [900]


def test_old_table_gets_maps(tmp_path):
    path = tmp_path / "old.db"
    with closing(sqlite3.connect(path)) as db, db:
        db.execute(
            "create table runs (id integer primary key, name text, score integer, distance integer, coins integer,"
            " seconds real, character text, at text)"
        )
        db.execute("insert into runs (name, score, distance, coins, character) values ('Эрик', 500, 400, 20, 'cat')")
    assert create_app(path).test_client().get("/api/scores").json["top"][0]["score"] == 500


@pytest.mark.parametrize("body", ["", "[]", "{}", "не json"])
def test_garbage_is_refused(client, body):
    assert client.post("/api/scores", data=body, content_type="application/json").status_code == 400


def test_long_name_is_cut(client):
    answer = client.post("/api/scores", json=RUN | {"name": "я" * 50})
    assert answer.json["top"][0]["name"] == "я" * 16


def test_export_works_without_server(tmp_path):
    folder = export(tmp_path / "dist")
    html = (folder / "index.html").read_text(encoding="utf-8")
    assert '"online":false' in html
    assert (folder / "static/vendor/three.min.js").exists()


def test_yandex_archive_meets_requirements(tmp_path):
    with ZipFile(export_yandex(tmp_path / "vazord-yandex.zip")) as pack:
        names = pack.namelist()
        html = pack.read("index.html").decode("utf-8")
        size = sum(info.file_size for info in pack.infolist())
    assert "static/js/main.js" in names
    assert all(name.isascii() and " " not in name for name in names)
    assert size < 100 * 1024 * 1024
    # SDK подключён раньше игры, заглушки рекламы нет
    assert html.index('<script src="/sdk.js">') < html.index("static/js/main.js")
    assert '"platform":"yandex"' in html
    assert '"mode":"yandex"' in html


def test_site_does_not_ask_for_yandex_sdk(client):
    assert "/sdk.js" not in client.get("/").text


def test_platforms_do_not_mix_ads(monkeypatch):
    monkeypatch.setenv("VAZORD_ADS", "demo")
    assert game_content(online=False, platform="yandex")["progress"]["ads"]["mode"] == "yandex"
    with pytest.raises(ValueError):
        game_content(online=False, platform="yandex", ads="demo")
    with pytest.raises(ValueError):
        game_content(online=False, platform="web", ads="yandex")
    with pytest.raises(ValueError):
        game_content(online=False, platform="steam")
