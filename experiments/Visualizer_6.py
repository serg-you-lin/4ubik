import matplotlib.pyplot as plt
from matplotlib.widgets import Button
import matplotlib.patches as patches
import numpy as np
from matplotlib.path import Path
from display_logics import DISPLAY_LAYOUT, DISPLAY_ROTATIONS
from rubik_constants import OPPOSITE_FACETS

BASE_SIZE = 3  

class RubikCubeVisualizer:
    def __init__(self, cube):
        self.cube = cube
        self.fig, self.ax = plt.subplots(figsize=(12, 14))
        self.fig.subplots_adjust(bottom=0.25)

        # Faccia di riferimento iniziale
        self.reference_face = 'Front'
        # Faccia frontale relativa alla vista corrente
        self.relative_face = self.reference_face
        
        # Inizializzazione dell'attributo layout_rotation
        self.layout_rotation = 0

        # Mappatura tra facce assolute e relative
        self.relative_to_absolute = {
            'Front': 'Front',
            'Back': 'Back',
            'Left': 'Left',
            'Right': 'Right',
            'Up': 'Up',
            'Down': 'Down'
        }
        
        self.use_relative_rotation = True  # di default
        
        # Parametri per posizionare i pulsanti
        button_width = 0.08
        button_height = 0.035
        spacing_x = 0.015
        spacing_y = 0.02
        start_x = 0.7
        start_y = 0.2

        # Etichette e facce
        faces = ['Front', 'Back', 'Left', 'Right', 'Up', 'Down']
        self.buttons = {}

        for i, face in enumerate(faces):
            row = i // 1
            col = i % 1
            base_x = start_x + col * (2 * button_width + spacing_x * 2)
            base_y = start_y + row * (button_height + spacing_y)

            # Pulsante CW
            ax_cw = plt.axes([base_x, base_y, button_width, button_height])
            btn_cw = Button(ax_cw, f"{face[0]}")
            btn_cw.on_clicked(lambda event, f=face: self.rotate_face(f, clockwise=True))
            self.buttons[(face, 'CW')] = btn_cw

            # Pulsante CCW
            ax_ccw = plt.axes([base_x + button_width + spacing_x, base_y, button_width, button_height])
            btn_ccw = Button(ax_ccw, f"{face[0]}'")
            btn_ccw.on_clicked(lambda event, f=face: self.rotate_face(f, clockwise=False))
            self.buttons[(face, 'CCW')] = btn_ccw

        # Pulsante per sexy move
        ax_sexy = plt.axes([start_x, start_y + button_height + spacing_y * 16, button_width * 2 + spacing_x, button_height])
        btn_sexy = Button(ax_sexy, "Sexy Move")
        btn_sexy.on_clicked(lambda event: (self.sexy_move_relative(), self.draw_cube(self.reference_face)))
        self.buttons['sexy'] = btn_sexy

        # Toggle rotazione relativa/assoluta
        ax_toggle = plt.axes([start_x, start_y + button_height + spacing_y * 18, button_width * 2 + spacing_x, button_height])
        self.toggle_button = Button(ax_toggle, "Switch to Absolute")
        self.toggle_button.on_clicked(self.toggle_rotation_mode)

        # Titoli
        self.fig.suptitle('Cubo di Rubik - Interattivo', fontsize=16)
        self.ax.set_title('Usa i pulsanti per ruotare le facce del cubo')
        
        # Connetti l'evento di click al canvas
        self.fig.canvas.mpl_connect('button_press_event', self.on_click)
        
        # Aggiungi frecce per ruotare il layout
        self.add_rotation_arrows()
        
        # Disegna il cubo con la faccia iniziale
        self.update_relative_mapping()
        self.draw_cube(self.reference_face)

    def toggle_rotation_mode(self, event):
        self.use_relative_rotation = not self.use_relative_rotation
        mode = "Switch to Absolute" if self.use_relative_rotation else "Switch to Relative"
        self.toggle_button.label.set_text(mode)

    def update_relative_mapping(self):
        """
        Aggiorna la mappatura tra le facce relative e assolute in base alla vista
        e alla rotazione corrente.
        """
        # Reset della mappatura
        self.relative_to_absolute = {
            'Front': self.reference_face,
            'Back': None,
            'Left': None,
            'Right': None,
            'Up': None,
            'Down': None
        }
        
        # Ottieni il layout per la faccia di riferimento
        layout = DISPLAY_LAYOUT[self.reference_face]
        
        # Associa le facce adiacenti in base al layout
        self.relative_to_absolute['Up'] = layout['top']
        self.relative_to_absolute['Down'] = layout['bottom']
        
        # Le facce centrali dipendono dalla rotazione del layout
        middle_faces = layout['middle']
        if self.reference_face in middle_faces:
            idx = middle_faces.index(self.reference_face)
            self.relative_to_absolute['Left'] = middle_faces[(idx - 1) % 3]
            self.relative_to_absolute['Right'] = middle_faces[(idx + 1) % 3]
        else:
            # Per le altre facce, usa l'ordine del layout
            self.relative_to_absolute['Left'] = middle_faces[0]
            self.relative_to_absolute['Right'] = middle_faces[2]
        
        # La faccia posteriore è l'opposta di quella frontale
        opposites = OPPOSITE_FACETS
        self.relative_to_absolute['Back'] = opposites[self.reference_face]
        
        # Applica l'effetto della rotazione del layout
        if self.layout_rotation != 0:
            # Per ogni 90 gradi in senso orario
            rotations = (self.layout_rotation // 90) % 4
            for _ in range(rotations):
                # Rotazione in senso orario delle posizioni relative
                old_mapping = self.relative_to_absolute.copy()
                self.relative_to_absolute['Up'] = old_mapping['Left']
                self.relative_to_absolute['Right'] = old_mapping['Up']
                self.relative_to_absolute['Down'] = old_mapping['Right']
                self.relative_to_absolute['Left'] = old_mapping['Down']
        
        # Stampa di debug per verificare la mappatura
        print(f"Vista attuale: {self.reference_face}, Rotazione: {self.layout_rotation}°")
        print("Mappatura relativa -> assoluta:")
        for rel, abs_face in self.relative_to_absolute.items():
            print(f"{rel} -> {abs_face}")

    def on_click(self, event):
        """Gestisce i click sul canvas per cambiare la faccia di riferimento o ruotare il layout"""
        if event.inaxes == self.ax:
            x, y = event.xdata, event.ydata
            
            # Controlla se è stato cliccato un pulsante di rotazione
            if (self.cw_arrow_area['x'] <= x <= self.cw_arrow_area['x'] + self.cw_arrow_area['width'] and
                self.cw_arrow_area['y'] <= y <= self.cw_arrow_area['y'] + self.cw_arrow_area['height']):
                # Rotazione in senso orario di 90°
                self.layout_rotation = (self.layout_rotation + 90) % 360
                self.update_relative_mapping()
                self.draw_cube(self.reference_face)
                self.ax.set_title(f'Vista dalla faccia: {self.reference_face} - Rotazione: {self.layout_rotation}°')
                self.fig.canvas.draw_idle()
                return
            
            if (self.ccw_arrow_area['x'] <= x <= self.ccw_arrow_area['x'] + self.ccw_arrow_area['width'] and
                self.ccw_arrow_area['y'] <= y <= self.ccw_arrow_area['y'] + self.ccw_arrow_area['height']):
                # Rotazione in senso antiorario di 90°
                self.layout_rotation = (self.layout_rotation - 90) % 360
                self.update_relative_mapping()
                self.draw_cube(self.reference_face)
                self.ax.set_title(f'Vista dalla faccia: {self.reference_face} - Rotazione: {self.layout_rotation}°')
                self.fig.canvas.draw_idle()
                return
            
            # Altrimenti, controlla se è stata cliccata una faccia
            clicked_face = self.get_clicked_face(x, y)
            if clicked_face:
                self.reference_face = clicked_face
                self.layout_rotation = 0  # Reset della rotazione quando si cambia faccia
                self.update_relative_mapping()
                self.draw_cube(self.reference_face)
                self.ax.set_title(f'Vista dalla faccia: {self.reference_face}')
                self.fig.canvas.draw_idle()

    def get_clicked_face(self, x, y):
        """Determina quale faccia è stata cliccata dalle coordinate x, y"""
        positions = self.get_face_positions(self.reference_face)
        cell_size = 1
        
        for face, (base_x, base_y) in positions.items():
            # Calcola l'area della faccia
            face_x_min = base_x
            face_x_max = base_x + cell_size * self.cube.size
            face_y_min = base_y
            face_y_max = base_y + cell_size * self.cube.size
            
            # Verifica se il click è all'interno dell'area della faccia
            if face_x_min <= x < face_x_max and face_y_min <= y < face_y_max:
                return face
        
        return None

    def rotate_face(self, face, clockwise=True):
        if self.use_relative_rotation:
            self.rotate_face_relative(face, clockwise)
        else:
            self.rotate_face_absolute(face, clockwise)

    def rotate_face_relative(self, face_name, clockwise=True):
        """
        Ruota una faccia in base alla mappatura relativa corrente.
        
        Args:
            face_name: Nome relativo della faccia ('Front', 'Back', 'Left', 'Right', 'Up', 'Down')
            clockwise: Se True, rotazione in senso orario; altrimenti, in senso antiorario
        """
        # Converti la faccia relativa in faccia assoluta
        absolute_face = self.relative_to_absolute.get(face_name)
        if absolute_face:
            print(f"Rotazione {face_name}({absolute_face}) {'in senso orario' if clockwise else 'in senso antiorario'}")
            if clockwise:
                self.cube.rotate_face_clockwise(absolute_face)
            else:
                self.cube.rotate_face_counterclockwise(absolute_face)
        else:
            print(f"Errore: faccia {face_name} non mappata correttamente")
            
        self.draw_cube(self.reference_face)

    def rotate_face_absolute(self, face_name, clockwise=True):
        # Manteniamo il metodo originale per retrocompatibilità
        if clockwise:
            self.cube.rotate_face_clockwise(face_name)
        else:
            self.cube.rotate_face_counterclockwise(face_name)
        self.draw_cube(self.reference_face)

    def sexy_move(self):
        if self.use_relative_rotation:
            self.sexy_move_relative()
        else:
            self.sexy_move_absolute()

    def sexy_move_relative(self):
        """Esegue una sexy move sul cubo usando le facce relative"""
        # La sexy move standard è R U R' U'
        # Traduciamo usando la mappatura relativa
        r_face = self.relative_to_absolute.get('Right')
        u_face = self.relative_to_absolute.get('Up')
        
        if r_face and u_face:
            self.cube.rotate_face_clockwise(r_face)      # R
            self.cube.rotate_face_clockwise(u_face)      # U
            self.cube.rotate_face_counterclockwise(r_face)  # R'
            self.cube.rotate_face_counterclockwise(u_face)  # U'
            print("Sexy move relativa eseguita")
        else:
            print("Errore: impossibile eseguire sexy move relativa")
            
        self.draw_cube(self.reference_face)

    def sexy_move_absolute(self):
        """Esegue una sexy move standard sul cubo (metodo originale)"""
        self.cube.sexy_move()
        self.draw_cube(self.reference_face)

    def add_rotation_arrows(self):
        """Aggiunge frecce direzionali con riquadri cliccabili per la rotazione del layout"""
        # Dimensioni delle frecce e dei riquadri
        arrow_length = 0.5  # Lunghezza dei segmenti della L
        arrow_head_size = 0.15  # Dimensione della punta della freccia
        box_size = 1  # Dimensione del riquadro contenitore

        # Coordinate base dei riquadri
        cw_box_corner = (10, 13)  # Angolo superiore destro del riquadro CW
        ccw_box_corner = (-1, 13)  # Angolo superiore sinistro del riquadro CCW

        # Definizione dei riquadri
        self.cw_arrow_area = {
            'x': cw_box_corner[0] - box_size,
            'y': cw_box_corner[1] - box_size,
            'width': box_size,
            'height': box_size
        }

        self.ccw_arrow_area = {
            'x': ccw_box_corner[0],
            'y': ccw_box_corner[1] - box_size,
            'width': box_size,
            'height': box_size
        }

        # Calcolo dei punti centrali dei riquadri
        cw_center_x = self.cw_arrow_area['x'] + self.cw_arrow_area['width'] / 2
        cw_center_y = self.cw_arrow_area['y'] + self.cw_arrow_area['height'] / 2
        
        ccw_center_x = self.ccw_arrow_area['x'] + self.ccw_arrow_area['width'] / 2
        ccw_center_y = self.ccw_arrow_area['y'] + self.ccw_arrow_area['height'] / 2

        # Freccia CW (all'interno del riquadro)
        self.cw_arrow_coords = [
            (cw_center_x - arrow_length/2, cw_center_y + arrow_length/2),  # Punto di partenza
            (cw_center_x + arrow_length/2, cw_center_y + arrow_length/2),  # Linea orizzontale
            (cw_center_x + arrow_length/2, cw_center_y - arrow_length/2),  # Linea verticale
            # Punta della freccia
            (cw_center_x + arrow_length/2 - arrow_head_size, cw_center_y - arrow_length/2 + arrow_head_size),
            (cw_center_x + arrow_length/2, cw_center_y - arrow_length/2),
            (cw_center_x + arrow_length/2 + arrow_head_size, cw_center_y - arrow_length/2 + arrow_head_size),
        ]
        
        # Freccia CCW (all'interno del riquadro)
        self.ccw_arrow_coords = [
            (ccw_center_x + arrow_length/2, ccw_center_y + arrow_length/2),  # Punto di partenza
            (ccw_center_x - arrow_length/2, ccw_center_y + arrow_length/2),  # Linea orizzontale
            (ccw_center_x - arrow_length/2, ccw_center_y - arrow_length/2),  # Linea verticale
            # Punta della freccia
            (ccw_center_x - arrow_length/2 - arrow_head_size, ccw_center_y - arrow_length/2 + arrow_head_size),
            (ccw_center_x - arrow_length/2, ccw_center_y - arrow_length/2),
            (ccw_center_x - arrow_length/2 + arrow_head_size, ccw_center_y - arrow_length/2 + arrow_head_size),
        ]


    def get_face_positions(self, reference_face):
        layout = DISPLAY_LAYOUT[reference_face]
        size = self.cube.size
        
        # Dinamicamente scala le celle
        cell_size = BASE_SIZE / size

        # Coord base in celle (non pixel)
        base_x, base_y = 0, 0  # Centra tutto sul (0,0) inizialmente
        positions = {}
        
        positions[reference_face] = (base_x, base_y)
        
        middle_faces = layout['middle']
        if reference_face in middle_faces:
            idx = middle_faces.index(reference_face)
            positions[middle_faces[(idx - 1) % 3]] = (base_x - 1, base_y)
            positions[middle_faces[(idx + 1) % 3]] = (base_x + 1, base_y)
        else:
            positions[middle_faces[0]] = (base_x - 1, base_y)
            positions[middle_faces[1]] = (base_x, base_y)
            positions[middle_faces[2]] = (base_x + 1, base_y)

        positions[layout['top']] = (base_x, base_y + 1)
        positions[layout['bottom']] = (base_x, base_y - 1)
        positions[layout['over']] = (base_x, base_y + 2)

        # Rotazione layout, se presente
        if self.layout_rotation != 0:
            xs = [x for x, y in positions.values()]
            ys = [y for x, y in positions.values()]
            cx = sum(xs) / len(xs)
            cy = sum(ys) / len(ys)

            angle_rad = np.radians(self.layout_rotation)
            rotated_positions = {}
            for face, (x, y) in positions.items():
                tx, ty = x - cx, y - cy
                rx = tx * np.cos(angle_rad) - ty * np.sin(angle_rad)
                ry = tx * np.sin(angle_rad) + ty * np.cos(angle_rad)
                rotated_positions[face] = (rx + cx, ry + cy)
            positions = rotated_positions

        # Applica scala (pixel) e shift finale
        positions = {face: (x * size * cell_size, y * size * cell_size) for face, (x, y) in positions.items()}

        # Centro layout sullo schermo
        center_target = (3, 4)
        cx, cy = positions[reference_face]
        dx = center_target[0] - cx
        dy = center_target[1] - cy
        positions = {face: (x + dx, y + dy) for face, (x, y) in positions.items()}

        return positions
        
    def rotate_matrix(self, matrix, degrees):
        """
        Ruota una matrice di un certo numero di gradi in senso orario.
        
        Args:
            matrix: La matrice da ruotare
            degrees: Gradi di rotazione (0, 90, 180, 270)
        
        Returns:
            La matrice ruotata
        """
        if degrees == 0:
            return matrix.copy()
        elif degrees == 90:
            return np.rot90(matrix, k=3)  # k=3 equivale a -90 gradi (senso orario)
        elif degrees == 180:
            return np.rot90(matrix, k=2)
        elif degrees == 270:
            return np.rot90(matrix, k=1)
        else:
            raise ValueError(f"Angolo di rotazione non supportato: {degrees}")
        
    def draw_cube(self, reference_face=None):
        """
        Disegna la rappresentazione del cubo con riferimento a una faccia specifica
        
        Args:
            reference_face: La faccia da posizionare al centro ('Front', 'Back', ecc.)
                            Se None, usa la faccia di riferimento attuale
        """
        if reference_face is None:
            reference_face = self.reference_face
        else:
            self.reference_face = reference_face
        
        self.ax.clear()
        self.ax.set_xlim(-3.5, 18.5)
        self.ax.set_ylim(-2, 14)
        self.ax.axis('off')
        
        # Dimensione di ogni cella del cubo
        cell_size = BASE_SIZE / self.cube.size   
        
        # Ottieni le posizioni in base al layout e alla rotazione corrente
        positions = self.get_face_positions(reference_face)
        
        # Ottieni le rotazioni per la faccia di riferimento
        face_rotations = DISPLAY_ROTATIONS[reference_face]
        
        # Disegna ciascuna faccia
        for face, (base_x, base_y) in positions.items():
            # Ottieni l'angolo di rotazione per questa faccia
            rotation_angle = face_rotations[face]
            
            # Aggiunge la rotazione del layout all'angolo di rotazione della faccia
            total_rotation = (rotation_angle + self.layout_rotation) % 360
            
            # Copia la matrice della faccia e ruotala secondo l'angolo totale
            rotated_face = self.rotate_matrix(self.cube.cube[face], total_rotation)
            
            for i in range(self.cube.size):
                for j in range(self.cube.size):
                    x = base_x + j * cell_size
                    y = base_y + (self.cube.size-1-i) * cell_size  # Inverti per corrispondenza visiva
                    
                    # Ottieni il valore e il colore della cella dalla faccia ruotata
                    cell_value = rotated_face[i, j]
                    color = self.cube.get_color_for_cell(cell_value)
                    
                    # Crea il quadrato
                    square = patches.Rectangle(
                        (x, y), cell_size, cell_size,
                        linewidth=1, edgecolor='black', facecolor=color
                    )
                    self.ax.add_patch(square)
                    
                    # Aggiungi il testo per mostrare identificatori
                    self.ax.text(
                        x + cell_size/2, 
                        y + cell_size/2, 
                        cell_value,
                        ha='center', 
                        va='center',
                        fontsize=8
                    )
            
            # Aggiungi etichetta per la faccia
            face_center_x = base_x + (self.cube.size * cell_size) / 2
            face_center_y = base_y + (self.cube.size * cell_size) / 2
            
            # Determina se questa faccia è una faccia relativa e mostra l'etichetta relativa
            relative_label = None
            for rel, abs_face in self.relative_to_absolute.items():
                if abs_face == face:
                    relative_label = rel
                    break
            
            face_label = f"{face[0]}"
            if relative_label:
                face_label += f" ({relative_label[0]})"  # Aggiungi l'iniziale della faccia relativa
            
            self.ax.text(
                face_center_x, 
                face_center_y, 
                face_label,
                ha='center', 
                va='center',
                fontsize=6,
                fontweight='bold',
                bbox=dict(facecolor='white', alpha=0.1, boxstyle='round,pad=0.3')
            )
        
        # Disegna i riquadri per le frecce  
        cw_box = patches.Rectangle(
            (self.cw_arrow_area['x'], self.cw_arrow_area['y']),
            self.cw_arrow_area['width'],
            self.cw_arrow_area['height'],
            linewidth=1, edgecolor='black', facecolor='lightgrey', alpha=0.5
        )
        self.ax.add_patch(cw_box)

        ccw_box = patches.Rectangle(    
            (self.ccw_arrow_area['x'], self.ccw_arrow_area['y']),
            self.ccw_arrow_area['width'],
            self.ccw_arrow_area['height'],
            linewidth=1, edgecolor='black', facecolor='lightgrey', alpha=0.5
        )
        self.ax.add_patch(ccw_box)  

        # Disegna le frecce a L
        # Freccia CW
        cw_path = Path(self.cw_arrow_coords)
        cw_patch = patches.PathPatch(
            cw_path,
            facecolor='none',  # Trasparente all'interno
            edgecolor='blue',
            linewidth=2,
            alpha=0.8
        )
        self.ax.add_patch(cw_patch)
        #self.ax.text(15, 13.2, "CW", ha='right', va='bottom')

        # Freccia CCW
        ccw_path = Path(self.ccw_arrow_coords)
        ccw_patch = patches.PathPatch(
            ccw_path,
            facecolor='none',  # Trasparente all'interno
            edgecolor='green',
            linewidth=2.5,
            alpha=0.8
        )
        self.ax.add_patch(ccw_patch)
        #self.ax.text(2, 13.2, "CCW", ha='left', va='bottom')

        # Aggiorna il canvas
        self.fig.canvas.draw_idle()
    
    def show(self):
        """Mostra la figura"""
        # plt.ion()  # Attiva la modalità interattiva
        plt.show()
        # plt.pause(0.001)

    def show_to_bot(self):
        """Mostra la figura"""
        plt.ion()  # Attiva la modalità interattiva
        plt.show()
        plt.pause(0.001)

if __name__ == "__main__":
    # Esempio di utilizzo:
    from RubikCube_9 import RubikCube  # Assicurati di avere la classe RubikCube definita in RubikCube6.py
    cube = RubikCube(size=3)
    #cube.shuffle()
    visualizer = RubikCubeVisualizer(cube)
    visualizer.show()