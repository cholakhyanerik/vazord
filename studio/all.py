"""Собирает картинки для всех карт из уже просчитанных слоёв: uv run all.py"""

import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def needed():
    """Что нужно каждой карте: берём из самой игры."""
    page = subprocess.run(["uv", "run", "python", "-c", "import json; from vazord.app import game_content; print(json.dumps(game_content(online=False)))"], cwd=os.path.join(HERE, ".."), capture_output=True, text=True, check=True, env={k: v for k, v in os.environ.items() if k != "VIRTUAL_ENV"}).stdout
    content = json.loads(re.search(r"\{.*\}", page, re.S)[0])
    lights = {}
    for item in content["maps"]:
        names = lights.setdefault(item["light"], set())
        names |= {o["key"] for o in content["obstacles"]}
        for place in content["places"]:
            if place["key"] in item["places"]:
                names |= {b["model"] for b in (*place["blocks"], *place["landmarks"])} - set(item["skip"])
                names |= {p["model"] for p in (*place["left"], *place["right"]) if not p["tree"]}
                names |= {f"{car}_{side}" for car in place["cars"] for side in "lr"}
    return lights


if __name__ == "__main__":
    for light, names in sorted(needed().items()):
        subprocess.run([sys.executable, os.path.join(HERE, "finish.py"), light, *sorted(names)], check=True)
