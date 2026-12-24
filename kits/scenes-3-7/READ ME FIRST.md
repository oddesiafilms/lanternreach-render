# Lanternreach, scenes 3 to 7: source files

Everything after the great hall, as one continuous shot at 30 pictures a second.

| Scene | What it is | Picture numbers |
|---|---|---|
| 3 | the way out of the hall and the duel on the moonlit walkway | 426 to 899 |
| 4 | the library | 900 to 1757 |
| 5 | the staircase tower | 1758 to 2149 |
| 6 | the door, the stairs and the observatory | 2150 to 2757 |
| 7 | the dome opens, the flight over the castle, the dome closes | 2758 to 3332 |

Picture numbers count from the start of the hall, the same clock as `hall5.cpp` in the other kits (time in seconds = number / 30).

## Two versions
- `src/hall`, `src/fin`, `src/*.h`, `src/main11.cpp`: the first look, as approved. `hall11.cpp` draws scenes 3 to 6 on its own, `src/fin` draws scene 7.
- `src/real`: the new realistic look. `hall_r11.cpp` draws scenes 3 to 6, `fr_finale.cpp` with `fr_obs.cpp` and `fr_ext.cpp` draws scene 7. These are written by `mkhall.py`, `rooms.py`, `mkout.py`, `mkfr.py` and `fr_mkfin.py` from the first look, so change those and not the `.cpp` files.

## Building
`bash build.sh` builds the first look into `out/src`. `EMBREE=/path/to/embree bash build.sh` also builds the new look (Embree 4.4 from github.com/RenderKit/embree). It needs g++, and rewrites the folder paths by itself.

To draw: `cd out/src/hall && ./hall11 video 1920 1080 5 900 1000 piece.mp4` (width, height, samples, first picture, last picture + 1, file).

## Not in here
Too big for GitHub, or worked out by the programs themselves:
- `hall6.bake`, `lib.bake`, `lib.probe`: the rooms' lighting. Worked out on the first start, which takes a few minutes, then kept.
- `dome2.tex`: the observatory's sky dome, made by `hall/mkdome2.py`.
- `port2.bake` (223 MB): the paintings. First look: `hall/pbake.cpp`. New look: `real/por/get.py`, `det.py`, `bake.py`, from the National Gallery of Art's open images (list in `used.json`).
- `assets.bin` (446 MB): stone, wood, metal and the scanned props. `real/fetch.py` and `fetch2.py` download them from Poly Haven (CC0) and `pack.py` packs them.
