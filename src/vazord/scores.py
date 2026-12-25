"""Таблица лучших забегов в SQLite. У каждой карты своя."""

import sqlite3
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path

from .rules import RULES

NAME_LIMIT = 16
TOP = 10


class BadRun(ValueError):
    """Забег, которого не могло быть."""


@dataclass(frozen=True, slots=True)
class Run:
    name: str
    score: int
    distance: int
    coins: int
    seconds: float
    character: str
    map: str

    @classmethod
    def parse(cls, data: object, characters: set[str], speeds: dict[str, float]) -> Run:
        """speeds — карты и то, во сколько раз на них быстрее бег."""
        if not isinstance(data, dict):
            raise BadRun("ожидался объект")
        try:
            run = cls(
                name=" ".join(str(data["name"]).split())[:NAME_LIMIT],
                score=int(data["score"]),
                distance=int(data["distance"]),
                coins=int(data["coins"]),
                seconds=float(data["seconds"]),
                character=str(data["character"]),
                map=str(data["map"]),
            )
        except (KeyError, TypeError, ValueError, OverflowError) as error:
            raise BadRun("не хватает данных") from error
        if not run.name:
            raise BadRun("нет имени")
        if run.character not in characters:
            raise BadRun("нет такого персонажа")
        if run.map not in speeds:
            raise BadRun("нет такой карты")
        if min(run.score, run.distance, run.coins) < 0 or not 0 < run.seconds < 24 * 3600:
            raise BadRun("числа вне границ")
        # Простая защита от выдуманных рекордов: быстрее предельной скорости не пробежать.
        if run.distance > RULES["speedMax"] * speeds[run.map] * run.seconds + 5:
            raise BadRun("слишком быстро")
        if run.coins > run.distance or run.score > 2 * run.distance + RULES["coinScore"] * 2 * run.coins + 5:
            raise BadRun("слишком много очков")
        return run


class Scores:
    def __init__(self, path: Path):
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)
        with closing(self._connect()) as db, db:
            db.execute(
                """create table if not exists runs (
                    id integer primary key,
                    name text not null,
                    score integer not null,
                    distance integer not null,
                    coins integer not null,
                    seconds real not null,
                    character text not null,
                    at text not null default current_timestamp
                )"""
            )
            # до появления карт все бегали по центру
            if "map" not in {row["name"] for row in db.execute("pragma table_info(runs)")}:
                db.execute("alter table runs add column map text not null default 'centre'")
            db.execute("create index if not exists runs_by_map on runs (map, score desc)")

    def _connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.path, timeout=5)
        db.row_factory = sqlite3.Row
        return db

    def add(self, run: Run) -> int:
        """Сохраняет забег и возвращает его место на этой карте."""
        with closing(self._connect()) as db, db:
            db.execute(
                "insert into runs (name, score, distance, coins, seconds, character, map) values (?, ?, ?, ?, ?, ?, ?)",
                (run.name, run.score, run.distance, run.coins, run.seconds, run.character, run.map),
            )
            better = db.execute("select count(*) from runs where map = ? and score > ?", (run.map, run.score))
            return better.fetchone()[0] + 1

    def top(self, map_key: str) -> list[dict]:
        with closing(self._connect()) as db:
            rows = db.execute(
                "select name, score, distance, character from runs where map = ? order by score desc, id limit ?",
                (map_key, TOP),
            )
            return [dict(row) for row in rows]
