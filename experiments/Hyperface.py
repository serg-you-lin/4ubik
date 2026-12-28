# import numpy as np

# # Creo un array 4D 3x3x3x3
# tesseract = np.empty((3, 3, 3, 3), dtype=object)

# # Popolo ogni posizione con una tupla che rappresenta la sua posizione iniziale
# for x in range(3):
#     for y in range(3):
#         for z in range(3):
#             for w in range(3):
#                 tesseract[x, y, z, w] = (x, y, z, w)

# def rotate_plane(tesseract, fixed_axis, fixed_index, plane_axes, k=1):
#     """
#     Ruota una fetta 3D di un tesseratto lungo un piano dato.

#     - fixed_axis: l'asse che resta fisso (0=X, 1=Y, 2=Z, 3=W)
#     - fixed_index: il valore di quell'asse (es. w=1)
#     - plane_axes: gli altri due assi che formano il piano da ruotare (es. (0,2) -> XZ)
#     - k: numero di rotazioni 90° (positivo = antiorario, negativo = orario)
#     """

#     # Ottieni la vista della fetta 3D su cui lavorare
#     slicer = [slice(None)] * 4
#     slicer[fixed_axis] = fixed_index
#     subcube = tesseract[tuple(slicer)]

#     # Sposta gli assi in modo da poter ruotare facilmente
#     subcube = np.moveaxis(subcube, plane_axes, (0, 1))
    
#     # Ruota
#     rotated = np.rot90(subcube, k=k, axes=(0,1))

#     # Riporta gli assi nella posizione originale
#     rotated = np.moveaxis(rotated, (0, 1), plane_axes)
    
#     # Aggiorna il tesseratto
#     tesseract[tuple(slicer)] = rotated


# # Prima della rotazione
# print("Prima:", tesseract[0,0,0,1])

# # Ruoto w=1 nel piano XZ
# rotate_plane(tesseract, fixed_axis=3, fixed_index=1, plane_axes=(0,2), k=1)

# # Dopo la rotazione
# print("Dopo:", tesseract[0,0,0,1])


# import numpy as np
# import matplotlib.pyplot as plt
# from mpl_toolkits.mplot3d import Axes3D
# from matplotlib.animation import FuncAnimation

# # 1. Crea il tesseratto
# tesseract = np.empty((3, 3, 3, 3), dtype=object)
# for x in range(3):
#     for y in range(3):
#         for z in range(3):
#             for w in range(3):
#                 tesseract[x, y, z, w] = (x, y, z, w)

# # 2. Funzione di rotazione (già vista)
# def rotate_plane(tesseract, fixed_axis, fixed_index, plane_axes, k=1):
#     slicer = [slice(None)] * 4
#     slicer[fixed_axis] = fixed_index
#     subcube = tesseract[tuple(slicer)]
#     subcube = np.moveaxis(subcube, plane_axes, (0, 1))
#     rotated = np.rot90(subcube, k=k, axes=(0,1))
#     rotated = np.moveaxis(rotated, (0, 1), plane_axes)
#     tesseract[tuple(slicer)] = rotated

# # 3. Prepara il plot
# fig = plt.figure(figsize=(8,8))
# ax = fig.add_subplot(111, projection='3d')

# # Inizializza scatter (punti)
# scatter = ax.scatter([], [], [], c=[], cmap='Set3', s=100)


# def init():
#     ax.set_xlim(0, 3)
#     ax.set_ylim(0, 3)
#     ax.set_zlim(0, 3)
#     ax.set_xlabel('X')
#     ax.set_ylabel('Y')
#     ax.set_zlabel('Z')
#     return scatter,

# def update(frame):
#     # Ad ogni frame, ruota una fetta
#     rotate_plane(tesseract, fixed_axis=3, fixed_index=1, plane_axes=(0,2), k=1)
    
#     # Prendi le coordinate dei punti
#     xs, ys, zs = [], [], []
#     colors = []

#     for x in range(3):
#         for y in range(3):
#             for z in range(3):
#                 w = 1  # Visualizziamo sempre lo strato w=1
#                 val = tesseract[x,y,z,w]
#                 xs.append(val[0])
#                 ys.append(val[1])
#                 zs.append(val[2])
#                 colors.append(val[3])  # coloriamo per il valore di w (fisso qui)

#     scatter._offsets3d = (xs, ys, zs)
#     scatter.set_array(np.array(colors))
#     return scatter,

# # 4. Crea animazione
# anim = FuncAnimation(fig, update, frames=20, init_func=init, blit=False, interval=2000)

# plt.show()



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
fig = plt.figure(figsize=(10, 8))
ax = fig.add_subplot(111, projection='3d')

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

# Per memorizzare le coordinate dei punti per le connessioni
point_coords = np.zeros((3, 3, 3, 3))

def init():
    ax.set_xlim(0, 2)
    ax.set_ylim(0, 2)
    ax.set_zlim(0, 2)
    ax.set_xlabel('X')
    ax.set_ylabel('Y')
    ax.set_zlabel('Z')
    return scatter, title

def update(frame):
    # Ad ogni frame, ruota una fetta
    rotate_plane(tesseract, fixed_axis=3, fixed_index=1, plane_axes=(0, 2), k=1)
    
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
    
    # Aggiorna il titolo per includere informazioni sul frame
    title.set_text(f'Rotazione del tesseratto 4D (w=1) - Frame {frame+1}')
    
    return scatter, title

# 4. Crea animazione
anim = FuncAnimation(fig, update, frames=20, init_func=init, blit=False, interval=2000)

plt.tight_layout()
plt.show()