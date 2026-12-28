import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from matplotlib.animation import FuncAnimation
from matplotlib.widgets import Slider, Button, RadioButtons

# 1. Crea il tesseratto
tesseract = np.empty((3, 3, 3, 3), dtype=object)
for x in range(3):
    for y in range(3):
        for z in range(3):
            for w in range(3):
                tesseract[x, y, z, w] = (x, y, z, w)

# Fai una copia del tesseratto originale per il reset
original_tesseract = np.copy(tesseract)

# 2. Funzione di rotazione
def rotate_plane(tesseract, fixed_axis, fixed_index, plane_axes, k=1):
    slicer = [slice(None)] * 4
    slicer[fixed_axis] = fixed_index
    subcube = tesseract[tuple(slicer)]
    subcube = np.moveaxis(subcube, plane_axes, (0, 1))
    rotated = np.rot90(subcube, k=k, axes=(0,1))
    rotated = np.moveaxis(rotated, (0, 1), plane_axes)
    tesseract[tuple(slicer)] = rotated

# 3. Prepara il plot con più spazio per i controlli
fig = plt.figure(figsize=(12, 12))
plt.subplots_adjust(left=0.1, bottom=0.35, right=0.9, top=0.9)

ax = fig.add_subplot(111, projection='3d')

# Area per il testo descrittivo
text_ax = fig.add_axes([0.1, 0.25, 0.8, 0.05])
text_ax.axis('off')
movement_text = text_ax.text(0.5, 0.5, '', ha='center', va='center', fontsize=12,
                          bbox=dict(facecolor='lightblue', alpha=0.5, boxstyle='round,pad=1'))

# Definisci una colormap più varia
color_map = plt.cm.viridis

# Per tracciare le linee che connettono i punti
def draw_connections(ax, coords):
    # Crea un reticolo che connette i punti del cubo
    for x in range(3):
        for y in range(3):
            for z in range(3):
                if x < 2:  # Connessioni lungo x
                    ax.plot([coords[x][y][z][0], coords[x+1][y][z][0]],
                            [coords[x][y][z][1], coords[x+1][y][z][1]],
                            [coords[x][y][z][2], coords[x+1][y][z][2]], 'gray', alpha=0.3)
                if y < 2:  # Connessioni lungo y
                    ax.plot([coords[x][y][z][0], coords[x][y+1][z][0]],
                            [coords[x][y][z][1], coords[x][y+1][z][1]],
                            [coords[x][y][z][2], coords[x][y+1][z][2]], 'gray', alpha=0.3)
                if z < 2:  # Connessioni lungo z
                    ax.plot([coords[x][y][z][0], coords[x][y][z+1][0]],
                            [coords[x][y][z][1], coords[x][y][z+1][1]],
                            [coords[x][y][z][2], coords[x][y][z+1][2]], 'gray', alpha=0.3)

# Inizializza gli scatter (punti)
scatter = ax.scatter([], [], [], c=[], cmap=color_map, s=150, alpha=0.8)
title = ax.set_title('Rotazione del tesseratto 4D (w=1)', fontsize=14)

# Definisci movimenti possibili
rotation_types = [
    {"fixed_axis": 3, "fixed_index": 1, "plane_axes": (0, 2), "k": 1, 
     "description": "Rotazione XZ nel piano 4D (w=1): i punti ruotano nel piano XZ mantenendo la dimensione Y costante"},
    {"fixed_axis": 3, "fixed_index": 1, "plane_axes": (0, 1), "k": 1, 
     "description": "Rotazione XY nel piano 4D (w=1): i punti ruotano nel piano XY mantenendo la dimensione Z costante"},
    {"fixed_axis": 3, "fixed_index": 1, "plane_axes": (1, 2), "k": 1, 
     "description": "Rotazione YZ nel piano 4D (w=1): i punti ruotano nel piano YZ mantenendo la dimensione X costante"},
    {"fixed_axis": 0, "fixed_index": 1, "plane_axes": (2, 3), "k": 1, 
     "description": "Rotazione ZW con X fisso: rotazione nel piano ZW mantenendo la dimensione X costante"},
    {"fixed_axis": 1, "fixed_index": 1, "plane_axes": (2, 3), "k": 1, 
     "description": "Rotazione ZW con Y fisso: rotazione nel piano ZW mantenendo la dimensione Y costante"}
]

# Variabile per tenere traccia del tipo di rotazione corrente
current_rotation_index = 0

# Configurazione iniziale
def init():
    ax.set_xlim(0, 2)
    ax.set_ylim(0, 2)
    ax.set_zlim(0, 2)
    ax.set_xlabel('X')
    ax.set_ylabel('Y')
    ax.set_zlabel('Z')
    return update_plot(0)

# Funzione per aggiornare il plot
def update_plot(frame):
    # Cancella le linee precedenti
    for line in ax.lines:
        line.remove()
    
    # Prendi le coordinate dei punti
    xs, ys, zs = [], [], []
    colors = []
    coords = {}  # Per memorizzare le coordinate per le connessioni
    
    # Variabile per dare un colore distintivo a ciascuna posizione originale
    color_values = []
    
    for x in range(3):
        coords[x] = {}
        for y in range(3):
            coords[x][y] = {}
            for z in range(3):
                w = 1  # Visualizziamo sempre lo strato w=1
                val = tesseract[x, y, z, w]
                xs.append(val[0])
                ys.append(val[1])
                zs.append(val[2])
                
                # Usa la somma delle coordinate originali per un colore distintivo
                orig_pos = x + y*3 + z*9
                color_values.append(orig_pos)
                
                # Memorizza le coordinate attuali per le connessioni
                coords[x][y][z] = (val[0], val[1], val[2])
    
    # Disegna le nuove connessioni
    draw_connections(ax, coords)
    
    # Aggiorna i punti
    scatter._offsets3d = (xs, ys, zs)
    scatter.set_array(np.array(color_values))
    
    # Aggiorna il testo informativo
    rotation = rotation_types[current_rotation_index]
    movement_text.set_text(rotation["description"])
    
    # Aggiorna il titolo
    axis_names = ['X', 'Y', 'Z', 'W']
    fixed_axis = axis_names[rotation["fixed_axis"]]
    plane_axes = [axis_names[i] for i in rotation["plane_axes"]]
    title.set_text(f'Rotazione nel piano {plane_axes[0]}{plane_axes[1]} (asse fisso {fixed_axis}={rotation["fixed_index"]})')
    
    fig.canvas.draw_idle()
    return scatter, title, movement_text

# Funzione per eseguire una rotazione
def apply_rotation():
    rotation = rotation_types[current_rotation_index]
    rotate_plane(
        tesseract, 
        fixed_axis=rotation["fixed_axis"], 
        fixed_index=rotation["fixed_index"], 
        plane_axes=rotation["plane_axes"], 
        k=1
    )
    update_plot(0)

# Funzione per resettare il tesseratto
def reset_tesseract(event):
    global tesseract
    tesseract = np.copy(original_tesseract)
    update_plot(0)

# Funzione per cambiare il tipo di rotazione
def change_rotation(label):
    global current_rotation_index
    # Trova l'indice corrispondente al label
    for i, rot in enumerate(rotation_types):
        axis_names = ['X', 'Y', 'Z', 'W']
        fixed_axis = axis_names[rot["fixed_axis"]]
        plane_axes = [axis_names[i] for i in rot["plane_axes"]]
        rotation_label = f'Rotazione {plane_axes[0]}{plane_axes[1]} (fisso {fixed_axis})'
        if label == rotation_label:
            current_rotation_index = i
            break
    update_plot(0)

# Aggiungi controlli interattivi
# 1. Radio button per selezionare il tipo di rotazione
ax_rotation = fig.add_axes([0.1, 0.1, 0.2, 0.1])
rotation_labels = []
for rot in rotation_types:
    axis_names = ['X', 'Y', 'Z', 'W']
    fixed_axis = axis_names[rot["fixed_axis"]]
    plane_axes = [axis_names[i] for i in rot["plane_axes"]]
    rotation_labels.append(f'Rotazione {plane_axes[0]}{plane_axes[1]} (fisso {fixed_axis})')

radio = RadioButtons(ax_rotation, rotation_labels)
radio.on_clicked(change_rotation)

# 2. Pulsante per ruotare in avanti
ax_rotate = fig.add_axes([0.35, 0.1, 0.15, 0.05])
btn_rotate = Button(ax_rotate, 'Ruota in avanti')
btn_rotate.on_clicked(lambda event: apply_rotation())

# 3. Pulsante per ruotare all'indietro
ax_rotate_back = fig.add_axes([0.55, 0.1, 0.15, 0.05])
btn_rotate_back = Button(ax_rotate_back, 'Ruota indietro')
btn_rotate_back.on_clicked(lambda event: rotate_plane(
    tesseract, 
    fixed_axis=rotation_types[current_rotation_index]["fixed_axis"], 
    fixed_index=rotation_types[current_rotation_index]["fixed_index"], 
    plane_axes=rotation_types[current_rotation_index]["plane_axes"], 
    k=-1
) or update_plot(0))

# 4. Pulsante per reset
ax_reset = fig.add_axes([0.75, 0.1, 0.15, 0.05])
btn_reset = Button(ax_reset, 'Reset')
btn_reset.on_clicked(reset_tesseract)

# Inizializza il plot
init()

plt.show()