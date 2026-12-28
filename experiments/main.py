from RubikCube_8 import RubikCube
from Visualizer_6 import RubikCubeVisualizer

size = 3

cube = RubikCube(size=size)

# Decommentare per mescolare il cubo
# cube.shuffle()

gui = RubikCubeVisualizer(cube)
gui.show()
