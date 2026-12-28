import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from matplotlib.animation import FuncAnimation

# 1. Crea il tesseratto
tesseract = np.empty((3, 3, 3, 3), dtype=object)
for x in range(3):
    for y in range(3):
        for z in range(3):
            for w in range(3):
                tesseract[x, y, z, w] = (x, y, z, w)

# 2. Funzione di rotazione
def rotate_plane(tesseract, fixed_axis, fixed_index, plane_axes, k=1):
    slicer = [slice(None)] * 4
    slicer[fixed_axis] = fixed_index
    subcube = tesseract[tuple(slicer)]
    subcube = np.moveaxis(subcube, plane_axes, (0, 1))
    rotated = np.rot90(subcube, k=k, axes=(0,1))
    rotated = np.moveaxis(rotated, (0, 1), plane_axes)
    tesseract[tuple(slicer)] = rotated

# 3. Prepara il plot
fig = plt.figure(figsize=(12, 10))
ax = fig.add_subplot(111, projection='3d')

# Aggiungi uno spazio per il testo sotto il grafico
plt.subplots_adjust(bottom=0.2)
text_ax = fig.add_axes([0.1, 0.01, 0.8, 0.1])  # [left, bottom, width, height]
text_ax.axis('off')
movement_text = text_ax.text(0.5, 0.5, '', ha='center', va='center', fontsize=12,
                           bbox=dict(facecolor='lightblue', alpha=0.5, boxstyle='round,pad=1'))

# Definisci una colormap più varia
color_map = plt.cm.viridis

# Per tracciare le linee che connettono i punti
def draw_connections(ax, points, coords):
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

# Per memorizzare le coordinate dei punti per le connessioni
point_coords = np.zeros((3, 3, 3, 3))

def init():
    ax.set_xlim(0, 2)
    ax.set_ylim(0, 2)
    ax.set_zlim(0, 2)
    ax.set_xlabel('X')
    ax.set_ylabel('Y')
    ax.set_zlabel('Z')
    return scatter, title, movement_text

def update(frame):
    # Scegli il tipo di rotazione in base al frame
    rotation_index = (frame // 4) % len(rotation_types)
    rotation = rotation_types[rotation_index]
    
    # Esegui la rotazione
    rotate_plane(
        tesseract, 
        fixed_axis=rotation["fixed_axis"], 
        fixed_index=rotation["fixed_index"], 
        plane_axes=rotation["plane_axes"], 
        k=1
    )
    
    # Aggiorna il testo informativo
    movement_text.set_text(rotation["description"])
    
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
    
    # Cancella le linee precedenti
    for line in ax.lines:
        line.remove()
    
    # Disegna le nuove connessioni
    draw_connections(ax, tesseract, coords)
    
    # Aggiorna i punti
    scatter._offsets3d = (xs, ys, zs)
    scatter.set_array(np.array(color_values))
    
    # Aggiorna il titolo per includere informazioni sul frame e sul tipo di rotazione
    axis_names = ['X', 'Y', 'Z', 'W']
    fixed_axis = axis_names[rotation["fixed_axis"]]
    plane_axes = [axis_names[i] for i in rotation["plane_axes"]]
    title.set_text(f'Rotazione nel piano {plane_axes[0]}{plane_axes[1]} (asse fisso {fixed_axis}={rotation["fixed_index"]}) - Frame {frame+1}')
    
    return scatter, title, movement_text

# 4. Crea animazione
anim = FuncAnimation(fig, update, frames=60, init_func=init, blit=False, interval=2000)

plt.tight_layout()
plt.show()