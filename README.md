# johnsen-stue

**Silent Night** is a small three.js game for the phone browser, played inside a copy of a real living room at Christmas.

It is night and the house is asleep. Seven nisser have fallen off the toy train that circles the tree and hidden around the room. Find them without waking anyone. Everything can be moved: furniture, cushions, curtains, drawers, the blanket on the floor and the ornaments on the tree. "Just play around" leaves out the nisser and the sleeping house.

## Play

The game is plain files without a build step. Any web server will do:

```
python3 -m http.server 8000 --directory game
```

Then open http://localhost:8000.

| | Phone | Computer |
| --- | --- | --- |
| Walk | ring at the bottom left | WASD or arrow keys |
| Look around | swipe | drag |
| Use something, or walk there | tap | click |
| Pick up and carry | press and hold | press and hold |
| Turn what you carry | second finger | wheel, Q and E |
| Crouch, listen | buttons at the bottom right | C, F |
| Menu, sound | button at the top right | Esc, M |

## What is where

- `game/` is the whole game. `js/` holds the code, `data/` the models, baked light and resting places, `tex/` the textures, and `lib/` three.js 0.187.0 and Rapier 0.19.3 with their licences.
- `tools/` holds the scripts that built the room and write into `game/`.
- `tools/dev/` holds the tests, which play the real page in an emulated phone. This one plays a game from start to finish:

```
node tools/dev/play.mjs tools/dev/t_play.mjs
```

## Rebuild the room

The scripts need Python with `bpy`, `numpy`, `scipy`, `opencv-python` and `pillow`, a C++ compiler, and Node with Playwright. They keep half-finished files in `work/`, which is not saved here. Neither are the photos the room was measured and textured from; `solve.py`, `rect.py`, `tex_photo.py`, `tex_photo2.py` and `tile4.py` expect them there.

```
mkdir -p work && cd tools
g++ -O3 -march=native -ffast-math -pthread -o ../work/ao ao.cpp
g++ -O3 -march=native -ffast-math -pthread -o ../work/gi gi.cpp
for part in sofa furn decor shell tree small nbr; do python3 $part.py; done   # models
python3 pack.py          # game/data/room.json and room.txt
python3 gi.py 3072       # baked light: game/data/gi.json and gi.txt
node settle.mjs 10       # where everything comes to rest: game/data/rest.json
node settle_cloth.mjs    # how the blanket lies: game/data/blanket.json
```
