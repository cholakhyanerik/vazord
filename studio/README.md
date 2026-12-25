# Studio

Yerevan is drawn here: houses, the Opera, the Cascade, trees, cars, the sky with Ararat.

- The finished pictures are already in `src/vazord/static/city`, so **the game does not need this folder**. It is for changing a building or
  adding a new one.
- A building is modelled in Python in Blender; the sun, the sky and reflected light are really calculated and saved into one picture.
- The game only shows a light mesh with that picture, so the street looks real and runs smoothly.

## Start

Needed: uv and about 2 GB of space; uv installs Python 3.13 and Blender. The sky also needs a C compiler.

```bash
cd studio
uv run city.py tuff_a          # calculate a house: 3 to 8 minutes on an ordinary computer
uv run finish.py day tuff_a    # make the day picture
uv run finish.py night tuff_a  # and the night one: windows, shops and lamps light up by themselves
```

## Files

| File | What is in it |
| --- | --- |
| `city.py` | the list of everything that is calculated: name, side of the street, picture size |
| `house.py` | parts of facades: arches, windows, balconies, cornices, shop windows, the tuff house |
| `landmarks.py` | the Opera, Cascade, Government House, Gallery, mosque, market, Matenadaran, Northern Avenue |
| `things.py`, `cars.py` | obstacles, lamps, cafés, cars |
| `trees.py` | trees: `uv run trees.py` |
| `palette.py`, `stage.py` | materials (tuff, basalt, roof tiles, glazed tiles) and the sun |
| `bake.py`, `finish.py` | calculating the light and putting the pictures together |
| `views.py` | what is seen at the end of the street |
| `sky.c`, `sky.py` | sky and Ararat: `gcc -O3 -ffast-math -fopenmp sky.c -o /tmp/skybin -lm`, then `uv run sky.py day` |
| `ground.py` | asphalt, basalt, granite |
| `all.py` | all pictures for all maps from layers that are already calculated |

- The sun always shines from one side, so a house for the left side of the street cannot stand on the right: calculate a pair for it.
- The font `armenian.ttf` is Noto Sans Armenian, OFL licence.
