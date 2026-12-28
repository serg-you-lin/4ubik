from Rubik_base import Polytopo
import numpy as np
from display_logics import DISPLAY_ROTATIONS, DISPLAY_LAYOUT
from rubik_constants import TESSERACT_CUBES_VALID_MOVES


# Classe derivata per il Tesseratto di Rubik
class RubikTesseract(Polytopo):
    def __init__(self, size):
        # Chiamiamo il costruttore della classe base
        super().__init__(size=size, n_facets=8, n_blocks=size)
        
        self.tesseract = {}
        
        # Così funzionerà sia con 'Up' che con 'U'
        for face in self.facet_names:
            abbr = self.face_abbreviations[face]
            face_array = np.full((size, size, size), f"{abbr}")
            self.tesseract[face] = face_array  # Chiave con nome lungo
            self.tesseract[abbr] = face_array  # Chiave con abbreviazione


        self.valid_moves = TESSERACT_CUBES_VALID_MOVES


    def get_abbreviated_faces(self):
        """Restituisce le abbreviazioni delle facce"""
        return [self.face_abbreviations[face] for face in self.facet_names]

    def get_color_for_cell(self, cell_value):
        """Ottiene il colore appropriato per una cella
        
        Args:
            cell_value: Valore della cella (es. 'F000', 'U012', ecc.)
        """
        # Estrae la lettera della faccia (prima lettera dell'ID della cella)
        face_abbr = cell_value[0]
        return self.color_map[face_abbr]
       
    def rotate_facet(self, facet):
        """
        Rotazione della faccia del cubo (per esempio: rotazione in senso orario)
        """
        # Esegui la logica di rotazione per una faccia (ad esempio la 'F')
        pass  # Implementa la rotazione della faccia (da adattare)

    def shuffle(self):
        # Mescola il cubo randomicamente
        pass

    def display(self):
        """Mostra le facet come array 3D"""
        for facet in self.facet_names:
            print(f"{facet} facet:")
            print(self.tesseract[facet])  # Mostriamo il modello 3D
            print()

    def display_by_cube(self, reference_face):
        """
        Visualizza il cubo in formato testuale con riferimento a una faccia specifica.
        
        Args:
            reference_face: La faccia di riferimento ('Front', 'Back', ecc.)
        """
        # Ottieni i dati formattati
        formatted_cubes = self._get_display_data(reference_face)
        
        # Ottieni il layout per questa visualizzazione
        layout = DISPLAY_LAYOUT[reference_face]
        
        # Stampa la faccia posteriore al layout
        over_cube = layout['over']
        for i in range(self.size):
            print("          " + formatted_cubes[over_cube][i])

        # Stampa la faccia superiore
        upped_cube = layout['top']
        for i in range(self.size):
            print("          " + formatted_cubes[upped_cube][i])
        
        # Stampa le facce centrali
        center_cube = layout['middle']
        for i in range(self.size):
            row_str = " ".join(formatted_cubes[face][i] for face in center_cube)
            print(row_str)
        
        # Stampa la faccia inferiore
        downer_cube = layout['bottom']
        for i in range(self.size):
            print("          " + formatted_cubes[downer_cube][i])

        # Stampa la faccia inferiore
        lefter_cube = layout['bottom']
        for i in range(self.size):
            print("          " + formatted_cubes[lefter_cube][i])

        # Stampa la faccia inferiore
        righter_cube = layout['bottom']
        for i in range(self.size):
            print("          " + formatted_cubes[righter_cube][i])

tesseract = RubikTesseract(3)
cells = tesseract.get_color_for_cell()
print(cells)

