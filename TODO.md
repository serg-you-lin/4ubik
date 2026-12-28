# TODO

- `experiments/RubikTesseract.py` stops with a TypeError on its last lines and its
  `rotate_facet` is empty. The working 4D engine is `web/js/engine.js`: decide
  whether to delete the Python class or port the engine to it.
- Numbered copies in `experiments/` (`RubikCube`, `_8`, `_9`, `RubikCubeEnvGym`, `_2`, `_3`, `_4`,
  `Visualizer_5`, `_6`): choose one of each, then make a package with
  `gen_index.py`.
- `TrainAgent_3.py` imports `RubikCubeEnvGym_Bad2`, which is not in the folder.
- Publish on GitHub with Pages serving `web/`, then a LinkedIn post with a video.
- Learned solver as a public challenge: predict the last scramble move, then beam
  search; score = share solved at 5, 10, 20 and 40 scramble moves.
- Idea, 5D version (5ubik): 10 cells, 810 stickers, 120 moves. `engine.js` can be
  made general; the view needs a second projection, and the net of a 5D cube is
  itself 4D, so it cannot be laid flat like this one.
