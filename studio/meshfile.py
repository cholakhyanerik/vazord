"""Файл сетки: JSON, где координаты, развёртка и треугольники лежат строкой base64.

JSON, а не свой двоичный формат, потому что его отдаёт любой хостинг.
"""

import base64
import json
import os

import numpy as np

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "vazord", "static", "city")


def path_of(name):
    return os.path.join(OUT, f"{name}.json")


def write(name, head, grid, uv, index):
    """grid — координаты в сетке 0…65535 внутри коробки head["low"], head["span"]."""
    head = {**head, "n": len(grid), "t": int(np.size(index)), "wide": len(grid) > 65535}
    body = np.asarray(grid).astype("<u2").tobytes() + np.asarray(uv).astype("<u2").tobytes()
    body += b"\0" * (-len(body) % 4) + np.asarray(index).astype("<u4" if head["wide"] else "<u2").tobytes()
    with open(path_of(name), "w") as file:
        json.dump({**head, "data": base64.b64encode(body).decode()}, file, separators=(",", ":"))


def read(name):
    with open(path_of(name)) as file:
        head = json.load(file)
    data, n = base64.b64decode(head.pop("data")), head["n"]
    grid = np.frombuffer(data, "<u2", n * 3).reshape(-1, 3)
    uv = np.frombuffer(data, "<u2", n * 2, n * 6).reshape(-1, 2)
    index = np.frombuffer(data, "<u4" if head["wide"] else "<u2", head["t"], -(-n * 10 // 4) * 4).reshape(-1, 3)
    return head, grid, uv, index
