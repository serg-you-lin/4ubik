from Rubik_base import Polytopo
import numpy as np
import random

# Classe derivata per il Cubo di Rubik
class RubikCube(Polytopo):
    def __init__(self):
        super().__init__(size=3, n_facets=6)
        # self.model = {
        #     name: np.full((3, 3), color)
        #     for name, color in zip(self.facet_names, self.colors)
        # }
        
        # Definisci le facce opposte
        self.opposite_facets = {
            'Up': 'Down',
            'Down': 'Up',
            'Left': 'Right',
            'Right': 'Left',
            'Front': 'Back',
            'Back': 'Front'
        }

        # Definisci le facce adiacenti e quali bordi sono influenzati
        # Per ogni rotazione di faccia, specifichiamo:
        # 1. Quali facce adiacenti sono coinvolte
        # 2. Quali parti di queste facce vengono aggiornate
        # 3. L'ordine in cui avviene lo spostamento
        self.adjacent_faces = {
            'Up': {
                'faces': ['Back', 'Left', 'Front', 'Right'],  # In ordine antiorario
                'slices': [
                    (0, slice(None)),  # Prima riga di Back
                    (slice(None), 0),  # Prima colonna di Left
                    (0, slice(None)),  # Prima riga di Front
                    (slice(None), 2)   # Ultima colonna di Right
                ],
                'orientations': [True, False, False, True]  # True se c'è inversione dell'ordine
            },
            'Down': {
                'faces': ['Front', 'Left', 'Back', 'Right'],
                'slices': [
                    (2, slice(None)),  # Ultima riga di Front
                    (slice(None), 2),  # Ultima colonna di Left
                    (2, slice(None)),  # Ultima riga di Back
                    (slice(None), 0)   # Prima colonna di Right
                ],
                'orientations': [False, True, False, True]
            },
            'Left': {
                'faces': ['Up', 'Front', 'Down', 'Back'],
                'slices': [
                    (slice(None), 0),  # Prima colonna di Up
                    (slice(None), 0),  # Prima colonna di Front
                    (slice(None), 0),  # Prima colonna di Down
                    (slice(None), 2)   # Ultima colonna di Back
                ],
                'orientations': [False, False, False, True]
            },
            'Right': {
                'faces': ['Up', 'Back', 'Down', 'Front'],
                'slices': [
                    (slice(None), 2),  # Ultima colonna di Up
                    (slice(None), 0),  # Prima colonna di Back
                    (slice(None), 2),  # Ultima colonna di Down
                    (slice(None), 2)   # Ultima colonna di Front
                ],
                'orientations': [False, True, False, False]
            },
            'Front': {
                'faces': ['Up', 'Right', 'Down', 'Left'],
                'slices': [
                    (2, slice(None)),  # Ultima riga di Up
                    (slice(None), 0),  # Prima colonna di Right
                    (0, slice(None)),  # Prima riga di Down
                    (slice(None), 2)   # Ultima colonna di Left
                ],
                'orientations': [False, False, True, True]
            },
            'Back': {
                'faces': ['Up', 'Left', 'Down', 'Right'],
                'slices': [
                    (0, slice(None)),  # Prima riga di Up
                    (slice(None), 0),  # Prima colonna di Left
                    (2, slice(None)),  # Ultima riga di Down
                    (slice(None), 2)   # Ultima colonna di Right
                ],
                'orientations': [False, False, True, True]
            }
        }


    # def _update_adjacent_edges(self, facet_name, clockwise):
    #     """
    #     Aggiorna i bordi delle facce adiacenti dopo una rotazione.
    #     Adattato per funzionare con matrici di qualsiasi dimensione.
    #     """
    #     if facet_name not in self.adjacent_faces:
    #         return
        
    #     adjacent_info = self.adjacent_faces[facet_name]
    #     facets = adjacent_info['faces']
    #     slices = adjacent_info['slices']
    #     orientations = adjacent_info['orientations']
        
    #     # Salva temporaneamente i valori originali
    #     temp_values = []
    #     for i, face in enumerate(facets):
    #         row_slice, col_slice = slices[i]
    #         values = self.model[face][row_slice, col_slice].copy()
            
    #         # Inverti l'ordine se necessario
    #         if orientations[i]:
    #             if isinstance(row_slice, slice) and row_slice.start is None:  # È una colonna
    #                 values = values[::-1]
    #             else:  # È una riga
    #                 values = values[::-1]
            
    #         temp_values.append(values)
        
    #     # Aggiorna i bordi in base alla direzione
    #     for i, face in enumerate(facets):
    #         row_slice, col_slice = slices[i]
            
    #         # Indice della fonte dei dati
    #         if clockwise:
    #             src_idx = (i - 1) % len(facets)
    #         else:
    #             src_idx = (i + 1) % len(facets)
            
    #         src_values = temp_values[src_idx]
            
    #         # Inverti l'ordine se necessario
    #         if orientations[i]:
    #             if isinstance(row_slice, slice) and row_slice.start is None:  # È una colonna
    #                 src_values = src_values[::-1]
    #             else:  # È una riga
    #                 src_values = src_values[::-1]
            
    #         # Assegna i nuovi valori
    #         self.model[face][row_slice, col_slice] = src_values

    def _update_adjacent_edges(self, facet_name, clockwise):
        """
        Aggiorna i bordi delle facce adiacenti dopo una rotazione.
        Adattato per funzionare con matrici di qualsiasi dimensione.
        """
        if facet_name not in self.adjacent_faces:
            return
        
        adjacent_info = self.adjacent_faces[facet_name]
        facets = adjacent_info['faces']
        slices = adjacent_info['slices']
        orientations = adjacent_info['orientations']
        
        # Ottieni la dimensione attuale della matrice
        size = self.model[facet_name].shape[0]  # Assumiamo matrici quadrate

        # Adatta le slice in base alla dimensione
        adapted_slices = []
        for row_slice, col_slice in slices:
            adapted_row = row_slice
            adapted_col = col_slice
            
            # Converti indici specifici all'ultima posizione se necessario
            if isinstance(row_slice, int) and row_slice == 2:
                adapted_row = size - 1
            if isinstance(col_slice, int) and col_slice == 2:
                adapted_col = size - 1
                
            adapted_slices.append((adapted_row, adapted_col))
            
        # Salva temporaneamente i valori originali
        temp_values = []
        for i, face in enumerate(facets):
            row_slice, col_slice = slices[i]
            values = self.model[face][row_slice, col_slice].copy()
            
            # Inverti l'ordine se necessario
            if orientations[i]:
                if isinstance(row_slice, slice) and row_slice.start is None:  # È una colonna
                    values = values[::-1]
                else:  # È una riga
                    values = values[::-1]
            
            temp_values.append(values)
        
        # Aggiorna i bordi in base alla direzione
        for i, face in enumerate(facets):
            row_slice, col_slice = slices[i]
            
            # Indice della fonte dei dati
            if clockwise:
                src_idx = (i - 1) % len(facets)
            else:
                src_idx = (i + 1) % len(facets)
            
            src_values = temp_values[src_idx]
            
            # Inverti l'ordine se necessario
            if orientations[i]:
                if isinstance(row_slice, slice) and row_slice.start is None:  # È una colonna
                    src_values = src_values[::-1]
                else:  # È una riga
                    src_values = src_values[::-1]
            
            # Assegna i nuovi valori
            self.model[face][row_slice, col_slice] = src_values

    # def shuffle(self):
    #     # Esempio base: gira facce random
    #     import random
    #     for _ in range(20):
    #         face = random.choice(self.face_names)
    #         self.rotate_face(face)

    # def shuffle(self):
    #     # Mescola il cubo randomicamente
    #     pass

    # def solve(self):
    #     # Algoritmo di risoluzione
    #     pass

    # def display(self):
    #     """Visualizza il cubo per il debug"""
    #     for face in self.model:
    #         print(f"{face} face:")
    #         print(self.model[face])
    #         print()


cube = RubikCube()
cube.display()

cube.rotate_facet('Up', clockwise=True)
cube.display()

# cube.shuffle()
# cube.display()

