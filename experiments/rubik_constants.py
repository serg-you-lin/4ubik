"""
Modulo per la definizione delle costanti e delle configurazioni del cubo di Rubik.
"""

# Definizione delle facce opposte
OPPOSITE_FACETS = {
    'Up': 'Down',
    'Down': 'Up',
    'Left': 'Right',
    'Right': 'Left',
    'Front': 'Back',
    'Back': 'Front',
    'Ana': 'Kata',
    'Kata': 'Ana'
}

# Mappa per convertire dai nomi lunghi alle abbreviazioni
FACE_ABBREVIATIONS = {
    'Up': 'U',
    'Down': 'D',
    'Left': 'L',
    'Right': 'R',
    'Front': 'F',
    'Back': 'B',
    'Ana': 'A',
    'Kata': 'K'
}

# Mappa inversa dalle abbreviazioni ai nomi lunghi
ABBR_TO_FACET = {v: k for k, v in FACE_ABBREVIATIONS.items()}

# Definizione dei colori standard
COLOR_MAP = {
    'U': 'white',
    'D': 'yellow',
    'F': 'green',
    'B': 'blue',
    'L': 'orange',
    'R': 'red',
    'A': 'purple', 
    'K': 'Black'
}



CUBE_FACES_VALID_MOVES = ["F", "F'", "B", "B'", "L", "L'", "R", "R'", "U", "U'", "D", "D'"]

TESSERACT_CUBES_VALID_MOVES = [f"{face}{axis}" for face in ["F", "B", "L", "R", "U", "D", "A", "K"] for axis in ["X", "X'", "Y", "Y'", "Z", "Z'"]]
