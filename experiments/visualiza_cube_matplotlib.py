# from mpl_toolkits.mplot3d import Axes3D
# import matplotlib.pyplot as plt
# import matplotlib.patches as patches
# import numpy as np

# fig = plt.figure()
# ax = fig.add_subplot(111, projection='3d')
# ax.axis('off')  # Rimuove gli assi
# filled = np.ones((3, 3, 3), dtype=bool)  # Tutti i cubetti sono presenti
# colors = np.empty(filled.shape, dtype=object)
# colors[...] = 'orange'  # Puoi mappare ogni faccia con il tuo color_map

# ax.voxels(filled, facecolors=colors, edgecolor='k')
# plt.show()

import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

def create_cube_faces(origin=(0, 0, 0), size=1):
    """Genera i vertici delle facce di un cubo dato un punto di origine e una dimensione."""
    x, y, z = origin
    d = size
    # Otto vertici del cubo
    vertices = np.array([
        [x, y, z], [x + d, y, z], [x + d, y + d, z], [x, y + d, z],  # base
        [x, y, z + d], [x + d, y, z + d], [x + d, y + d, z + d], [x, y + d, z + d]  # top
    ])

    # Facce del cubo: ogni faccia è una lista di 4 indici nei vertices
    faces = [
        [vertices[j] for j in [0, 1, 2, 3]],  # bottom
        [vertices[j] for j in [4, 5, 6, 7]],  # top
        [vertices[j] for j in [0, 1, 5, 4]],  # front
        [vertices[j] for j in [2, 3, 7, 6]],  # back
        [vertices[j] for j in [1, 2, 6, 5]],  # right
        [vertices[j] for j in [0, 3, 7, 4]],  # left
    ]
    return faces

def plot_two_cubes(distance=2):
    fig = plt.figure()
    ax = fig.add_subplot(111, projection='3d')

    # Primo cubo all'origine
    faces1 = create_cube_faces(origin=(0, 0, 0))
    cube1 = Poly3DCollection(faces1, facecolors='skyblue', edgecolors='k', linewidths=1, alpha=0.9)
    ax.add_collection3d(cube1)

    # Secondo cubo spostato lungo l'asse x
    faces2 = create_cube_faces(origin=(distance, 0, 0))
    cube2 = Poly3DCollection(faces2, facecolors='salmon', edgecolors='k', linewidths=1, alpha=0.9)
    ax.add_collection3d(cube2)

    # Secondo cubo spostato lungo l'asse x
    faces2 = create_cube_faces(origin=(0, distance, 0))
    cube2 = Poly3DCollection(faces2, facecolors='yellow', edgecolors='k', linewidths=1, alpha=0.9)
    ax.add_collection3d(cube2)

    # Secondo cubo spostato lungo l'asse x
    faces2 = create_cube_faces(origin=(distance*-1, 0, 0))
    cube2 = Poly3DCollection(faces2, facecolors='red', edgecolors='k', linewidths=1, alpha=0.9)
    ax.add_collection3d(cube2)

    # Secondo cubo spostato lungo l'asse x
    faces2 = create_cube_faces(origin=(0, distance*-1, 0))
    cube2 = Poly3DCollection(faces2, facecolors='green', edgecolors='k', linewidths=1, alpha=0.9)
    ax.add_collection3d(cube2)

    # Secondo cubo spostato lungo l'asse x
    faces2 = create_cube_faces(origin=(0, 0, distance))
    cube2 = Poly3DCollection(faces2, facecolors='white', edgecolors='k', linewidths=1, alpha=0.9)
    ax.add_collection3d(cube2)

    # Secondo cubo spostato lungo l'asse x
    faces2 = create_cube_faces(origin=(0, 0, distance*-1))
    cube2 = Poly3DCollection(faces2, facecolors='Gray', edgecolors='k', linewidths=1, alpha=0.9)
    ax.add_collection3d(cube2)

    # Secondo cubo spostato lungo l'asse x
    faces2 = create_cube_faces(origin=(0, 0, distance*-2))
    cube2 = Poly3DCollection(faces2, facecolors='Purple', edgecolors='k', linewidths=1, alpha=0.9)
    ax.add_collection3d(cube2)

    # Settaggi visualizzazione
    ax.set_xlim([-1, distance + 2])
    ax.set_ylim([-1, 3])
    ax.set_zlim([-1, 3])
    ax.axis('off')  # Rimuove gli assi

    plt.tight_layout()
    plt.show()

plot_two_cubes(distance=2)

