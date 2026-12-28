from Rubik_base import Polytopo
import numpy as np
from display_logics import DISPLAY_ROTATIONS, DISPLAY_LAYOUT
from rubik_constants import CUBE_FACES_VALID_MOVES
from rotations import (update_after_front_rotation_clockwise, 
                       update_after_back_rotation_clockwise, 
                       update_after_up_rotation_clockwise, 
                       update_after_down_rotation_clockwise,
                       update_after_left_rotation_clockwise,
                       update_after_right_rotation_clockwise
                )



class RubikCube(Polytopo):
    def __init__(self, size):
        # Chiamiamo il costruttore della classe base
        super().__init__(size=size, n_facets=6, n_blocks=size)
        
        self.cube = {}
        
        # Così funzionerà sia con 'Up' che con 'U'
        for face in self.facet_names:
            abbr = self.face_abbreviations[face]
            face_array = np.array([[f"{abbr}{i}{j}" for j in range(size)] for i in range(size)])
            self.cube[face] = face_array  # Chiave con nome lungo
            self.cube[abbr] = face_array  # Chiave con abbreviazione
    
        self.valid_moves = CUBE_FACES_VALID_MOVES

        # Per far funzionare la funzione di ricompensa
        self.prev_correct = self.count_correct_cells()
        self.done = False

    def get_abbreviated_faces(self):
        """Restituisce le abbreviazioni delle facce"""
        return [self.face_abbreviations[face] for face in self.facet_names]
    
    def get_color_for_cell(self, cell_value):
        """Ottiene il colore appropriato per una cella
        
        Args:
            cell_value: Valore della cella (es. 'F00', 'U12', ecc.)
        """
        # Estrae la lettera della faccia (prima lettera dell'ID della cella)
        face_abbr = cell_value[0]
        return self.color_map[face_abbr]
    
    def rotate_face_clockwise(self, face_name):
        """Ruota una faccia in senso orario"""
        # Crea una copia temporanea della faccia prima della rotazione
        temp_face = self.cube[face_name].copy()
        
        # Esegui la rotazione manualmente, ridisponi gli elementi
        for i in range(self.size):
            for j in range(self.size):
                # In una rotazione oraria, l'elemento [i, j] viene spostato a [j, size-1-i]
                self.cube[face_name][j, self.size-1-i] = temp_face[i, j]
    
        # Aggiorna le facce adiacenti
        self._update_adjacent_faces(face_name)
    
    def rotate_face_counterclockwise(self, face_name):
        """Ruota una faccia in senso antiorario"""
        # Applicando 3 volte la rotazione oraria otteniamo una rotazione antioraria
        for _ in range(3):
            self.rotate_face_clockwise(face_name)
    
    def _update_adjacent_faces(self, face_name):
        """
        Aggiorna le facce adiacenti dopo una rotazione.
        Utilizza il dizionario di adiacenze per determinare quali facce aggiornare.
        """
        
        if face_name == 'Front':
            update_after_front_rotation_clockwise(self.cube, self.size)

        elif face_name == 'Back':
            update_after_back_rotation_clockwise(self.cube, self.size)

        elif face_name == 'Up':
            update_after_up_rotation_clockwise(self.cube, self.size)

        elif face_name == 'Down':
            update_after_down_rotation_clockwise(self.cube, self.size)

        elif face_name == 'Left':
            update_after_left_rotation_clockwise(self.cube, self.size)

        elif face_name == 'Right':
            update_after_right_rotation_clockwise(self.cube, self.size)
    
    def apply_move(self, move, axis=None):
        """Applica una mossa in notazione standard (F, F', U, U', ecc.)"""
        face_abbr = move[0]  # Primo carattere è la faccia
        face_name = self.abbr_to_facet[face_abbr]
        
        if len(move) == 1:
            # Rotazione oraria (F, U, ecc.)
            self.rotate_face_clockwise(face_name)
        elif move[1] == "'":
            # Rotazione antioraria (F', U', ecc.)
            self.rotate_face_counterclockwise(face_name)
        elif move[1] == "2":
            # Doppia rotazione (F2, U2, ecc.)
            self.rotate_face_clockwise(face_name)
            self.rotate_face_clockwise(face_name)

    def _get_display_data(self, reference_face):
        """
        Ottiene i dati formattati per la visualizzazione con riferimento a una faccia specifica.
        
        Args:
            reference_face: La faccia di riferimento ('Front', 'Back', ecc.)
        
        Returns:
            Un dizionario con i dati formattati delle facce per la visualizzazione
        """
        # Funzione per formattare una riga
        def row(face_array): 
            return [" ".join(cell for cell in row) for row in face_array]
        
        # Ottieni le rotazioni necessarie per questa visualizzazione
        rotations = DISPLAY_ROTATIONS[reference_face]
        
        # Dizionario delle facce ruotate
        rotated_faces = {}
        for face, rotation in rotations.items():
            rotated_faces[face] = rotate_to_display(self.cube[face], self.size, rotation)
        
        # Formatta le righe di ogni faccia
        formatted_faces = {face: row(rotated) for face, rotated in rotated_faces.items()}
        
        return formatted_faces

    def display_by_face(self, reference_face):
        """
        Visualizza il cubo in formato testuale con riferimento a una faccia specifica.
        
        Args:
            reference_face: La faccia di riferimento ('Front', 'Back', ecc.)
        """
        # Ottieni i dati formattati
        formatted_faces = self._get_display_data(reference_face)
        
        # Ottieni il layout per questa visualizzazione
        layout = DISPLAY_LAYOUT[reference_face]
        
        # Stampa la faccia posteriore al layout
        over_face = layout['over']
        for i in range(self.size):
            print("          " + formatted_faces[over_face][i])

        # Stampa la faccia superiore
        top_face = layout['top']
        for i in range(self.size):
            print("          " + formatted_faces[top_face][i])
        
        # Stampa le facce centrali
        middle_faces = layout['middle']
        for i in range(self.size):
            row_str = " ".join(formatted_faces[face][i] for face in middle_faces)
            print(row_str)
        
        # Stampa la faccia inferiore
        bottom_face = layout['bottom']
        for i in range(self.size):
            print("          " + formatted_faces[bottom_face][i])
    
    # Metodi specifici per comodità
    def display_by_front_face(self):
        """Visualizza il cubo in formato testuale con riferimento alla faccia frontale"""
        self.display_by_face('Front')

    def display_by_back_face(self):
        """Visualizza il cubo in formato testuale con riferimento alla faccia posteriore"""
        self.display_by_face('Back')

    def display_by_up_face(self):
        """Visualizza il cubo in formato testuale con riferimento alla faccia superiore"""
        self.display_by_face('Up')

    def display_by_down_face(self):
        """Visualizza il cubo in formato testuale con riferimento alla faccia inferiore"""
        self.display_by_face('Down')

    def display_by_left_face(self):
        """Visualizza il cubo in formato testuale con riferimento alla faccia sinistra"""
        self.display_by_face('Left')

    def display_by_right_face(self):
        """Visualizza il cubo in formato testuale con riferimento alla faccia destra"""
        self.display_by_face('Right')

    def count_correct_cells(self):
        count = 0
        for face_name in self.facet_names:
            abbr = self.face_abbreviations[face_name]
            face_grid = self.cube[face_name]  # usa nome completo per chiarezza
            for row in face_grid:
                for cell in row:
                    if cell.startswith(abbr):
                        count += 1
        return count
    
    def count_solved_faces(self):
        count = 0
        for face_name in self.facet_names:
            abbr = self.face_abbreviations[face_name]
            face_grid = self.cube[face_name]
            if all(cell.startswith(abbr) for row in face_grid for cell in row):
                count += 1
        return count

    def has_cross(self, face_name):
        face = self.cube[face_name]
        abbr = self.face_abbreviations[face_name]
        
        # Coordinate dei 4 pezzi della croce: sopra, sotto, sinistra, destra
        positions = [(0,1), (1,0), (1,2), (2,1)]
        
        for row, col in positions:
            if not face[row][col].startswith(abbr):
                return False
        return True
    
    def count_solved_crosses(self):
        count = 0
        for face_name in self.facet_names:
            if self.has_cross(face_name):
                count += 1
        return count
    
def rotate_to_display(face, size, rot):
    """Ruota una faccia 3x3 in senso orario di 0, 90, 180 o 270 gradi"""
    assert rot in [0, 90, 180, 270], "Rotazione deve essere 0, 90, 180 o 270 gradi"
    
    def rotate_90(f):
        return [[f[size-1-j][i] for j in range(size)] for i in range(size)]

    rotated = face
    for _ in range(rot // 90):
        rotated = rotate_90(rotated)
    return rotated



# Esempio di utilizzo
if __name__ == "__main__":
    cube = RubikCube(size=3)
    print("Cubo inizializzato")
    #cube.display_by_down_face()
    # Esempio di rotazione
    #cube.rotate_face_clockwise('Down')
    #cube.rotate_face_counterclockwise('Right')
    #cube.apply_move("F2")
    cells = cube.count_correct_cells()
    cells = cube.count_correct_cells()
    faces = cube.count_solved_faces()
    #crosses = cube.count_solved_crosses()
    #print(f"Numero di croci corrette: {crosses}")
    print(f"Numero di facce corrette: {faces}")
    
    print(f"Numero di celle corrette: {cells}")
    
    cube.shuffle(2)
    #print("Rotazione frontale eseguita")
    cube.display()
    # cube.display_by_front_face()
    #cube.display_by_down_face()
    #cube.display_by_front_face()
    cells = cube.count_correct_cells()
    faces = cube.count_solved_faces()
    crosses = cube.count_solved_crosses()
    print(f"Numero di croci corrette: {crosses}")
    print(f"Numero di facce corrette: {faces}")
    
    print(f"Numero di celle corrette: {cells}")
    
    # cube.sexy_move()
    # cube.display_by_front_face()
    