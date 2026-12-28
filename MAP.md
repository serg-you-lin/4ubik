# Decisions

**D1 - The web interface is static and the 4D engine is in JavaScript.** ✅
Every frame of a turn needs the 4D state, so the engine sits where the drawing
is. A Python server that computes moves would only add delay. `run_web.py` just
serves files.

**D2 - Three.js, copied into `web/vendor/`.** ✅
The library first asked for, "xerpe", was found neither on PyPI nor on npm.
Three.js covers the 3D part, and a local copy (0.188.0) works offline with no
build step.

**D3 - A sticker is a 4D position plus a 4D normal; a move is one rotation.** ✅
No hand-written table of adjacent strips as in `rotations.py`: with 8 cells and
48 moves it would be long and easy to get wrong. The move names are those already
listed in `experiments/rubik_constants.py`, and a test compares the two.

**D4 - Net and hypercube are the same object.** ✅
Cells are hinged and fold by 90 degrees in 4D, so the transition is the real
geometry and not a cross-fade. The net follows `docs/cubi.jpg`: Up in the centre, Down
below Kata.

**D5 - The net opens around whichever cell is in the centre.** ✅
It used to go back to Up at every unfold, which lost the cell just centred. The
layout is one of the 192 rotations of the hypercube; a free 4D turn settles on
the nearest. X, Y and Z follow the net on screen, while the history keeps the
names of the starting layout, so undo does not depend on the view.

**D6 - The background is a star map with real depth.** ✅
Points between 45 and 420 units, not a picture: they shift against each other
when the camera moves. Fixed seed, so the sky is always the same.

**D7 - The name stays "Rubik's Tesseract".** ✅
Without "Rubik" nobody understands at once what it is. It is a registered
trademark, so the README says that the project is personal and not affiliated.

**D8 - The project is called 4ubik (reopening D7).** ✅
Still read as "Rubik", but a name of its own: the 4 says four dimensions. It could
be taken for a 4x4x4 cube, so "a 4D Rubik's cube" always goes next to it. The
trademark note in the README stays.

**D9 - The repo holds the game at the root and the old scripts in `experiments/`.** ✅
The scripts import each other by name, so they moved together. Virtual
environment, trained models, logs and `.blend` files stay out.

**D10 - xeerpe paints the title and the winning screen, nothing else.** ✅
It is the library meant in D2, misspelt there. It makes CSS backgrounds, so it
cannot draw the puzzle, which is WebGL, and its flat stars would not follow the
camera. Copied at 1.1.4 like Three.js, so an update cannot break the page.
