# 4ubik

A Rubik's cube in four dimensions. **[Play it in the browser](https://serg-you-lin.github.io/4ubik/)**

![4ubik, closed and as a net](web/preview.jpg)

> Status: the 4D puzzle is playable in the browser. The 3D cube and the
> reinforcement learning scripts are earlier experiments.

A 3x3x3x3 Rubik's cube: 8 cubic cells, 216 stickers, 48 moves. It can be played
flat, as the 3D net of a tesseract, or closed, as a hypercube seen through a 4D
perspective. The same object folds from one to the other.

## Run

Run `run_web.py`. It needs only Python and a browser: it serves `web/` on
`http://127.0.0.1:8765/` and opens it. Three.js is included, so it works offline.

## Controls

| Input | Action |
|---|---|
| Click a cell, or `U D F B L R A K` | select a cell |
| `X` `Y` `Z` | turn it clockwise about that axis of the net |
| `Shift` + `X` `Y` `Z` | turn it counterclockwise |
| `Space` | fold or unfold |
| Drag, wheel | orbit, zoom |
| `Shift` + drag, or right drag | turn the closed hypercube in 4D |
| Double click a cell | bring it to the centre, in the net too |
| `Ctrl` + `Z` | undo |

Moves are written as cell, axis, optional prime: `RZ`, `AX'`. Clockwise is seen
from the positive end of the axis. The buttons and keys follow the net as it is
laid out on screen; the names are those of the starting layout. In the closed view the cell facing the 4D eye
is hidden, because it would cover the others: centre a neighbour to see it.

`Rewind` plays the history backwards. It is not a solver.

## Tests

```
node --test web/tests/tesseract.test.mjs
```

## Files

| Path | Content |
|---|---|
| `web/js/engine.js` | puzzle state and moves, no graphics |
| `web/js/geometry4d.js` | folding, 4D rotation, projection |
| `web/js/scene.js` | Three.js drawing and transitions |
| `web/js/stars.js` | star map in the background |
| `web/js/skin.js` | title and winning screen, painted with xeerpe |
| `web/js/app.js` | buttons, keyboard, history |
| `experiments/` | where it started: the 3D cube in matplotlib (`main.py`) and PPO training on it; run the scripts from that folder |

## Name

A personal, non-commercial project. The 4 stands for the dimensions, not for a
4x4x4 cube. Rubik's is a registered trademark of its
owner; this project is not affiliated with it or endorsed by it.

## Licence

MIT, see `LICENSE`. Three.js, in `web/vendor/three`, is MIT too, and so is
[xeerpe](https://github.com/nicolacentonze/xeerpe) by Nicola Centonze, in
`web/vendor/xeerpe`, which paints the title and the winning screen.
