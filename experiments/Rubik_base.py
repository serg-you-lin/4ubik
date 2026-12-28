import numpy as np
from rubik_constants import COLOR_MAP, OPPOSITE_FACETS, FACE_ABBREVIATIONS

# Classe base per il modello 3D
class Polytopo:
    def __init__(self, size: int, n_facets: int, n_blocks: int = 2):
        self.size = size

        # Validazione che n_facets sia compatibile
        assert n_facets <= len(FACE_ABBREVIATIONS), "Troppe facce richieste"

        # Estrai i primi n_facets nomi e abbreviazioni dalla mappa globale
        self.facet_names = list(FACE_ABBREVIATIONS.keys())[:n_facets]
        self.face_abbreviations = {
            name: FACE_ABBREVIATIONS[name] for name in self.facet_names
        }
        self.abbr_to_facet = {
            abbr: name for name, abbr in self.face_abbreviations.items()
        }

        # Mappa colori leggibile (dove disponibile)
        self.color_map = {
            abbr: COLOR_MAP.get(abbr, abbr) for abbr in self.face_abbreviations.values()
        }

        # Facce opposte (solo quelle valide per il sottoinsieme usato)
        self.opposite_facets = {
            k: v for k, v in OPPOSITE_FACETS.items()
            if k in self.facet_names and v in self.facet_names
        }

        self.reference_face = 'Front' if 'Front' in self.facet_names else self.facet_names[0]

        shape = (n_blocks,) * (self.size - 1)

        # Inizializza il modello con array pieni del colore associato
        self.model = {
            name: np.full(shape, self.face_abbreviations[name])
            for name in self.facet_names
        }

        # Placeholder per strutture avanzate
        self.adjacent_facets = {}
        
    
    def rotate_facet(self, facet_name, clockwise=True):
        """Ruota una faccia del politopo attorno al suo centro."""
        raise NotImplementedError("Subclasses must implement this method.")

    def apply_move(self, move: str, axis: str = None):
        """Applica una mossa. 'move' è una notazione tipo 'F', 'F'', ecc. 'axis' è usato per oggetti 4D."""
        raise NotImplementedError("Subclasses must implement this method.")

    def shuffle(self, moves=20):
        """Mescola intelligentemente usando valid_moves"""
        import random

        if not hasattr(self, 'valid_moves'):
            raise AttributeError("Devi definire 'valid_moves' nella classe figlia")

        sequence = []
        prev_move = None

        for _ in range(moves):
            # Evita la mossa inversa immediata
            possible_moves = [m for m in self.valid_moves if not self._is_inverse(m, prev_move)]
            move = random.choice(possible_moves)
            self.apply_move(move)
            sequence.append(move)
            prev_move = move

        return sequence  # utile per replay/debug

    def _is_inverse(self, m1, m2):
        """Controlla se due mosse sono inverse tra loro"""
        if not m1 or not m2:
            return False
        return m1[0] == m2[0] and (
            (m1.endswith("'") and not m2.endswith("'")) or
            (not m1.endswith("'") and m2.endswith("'"))
        )

    def sexy_move(self):
        """Esegue una sexy move (R U R' U')"""
        self.apply_move('R')
        self.apply_move('U')
        self.apply_move("R'")
        self.apply_move("U'")   

    def solve(self):
        """
        Metodo per mescolare il modello
        """
        raise NotImplementedError("Subclasses must implement this method.")
    
    def display(self):
        """Mostra lo stato attuale del modello"""
        for facet in self.model:
            print(f"{facet} facet:")
            print(self.model[facet])
            print()

    def display_unwrapped(self):
        """
        Show unwrapped model on his facets rapresentation 
        """
        raise NotImplementedError("Subclasses must implement this method.")
    


if __name__ == '__main__':
    model = Polytopo(4, 8)
    model.display()