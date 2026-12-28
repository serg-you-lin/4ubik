from mpl_toolkits.mplot3d import Axes3D
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

fig = plt.figure()
ax = fig.add_subplot(111, projection='3d')
ax.axis('off')  # Rimuove gli assi
filled = np.ones((3, 3, 3), dtype=bool)  # Tutti i cubetti sono presenti
colors = np.empty(filled.shape, dtype=object)
colors[...] = 'orange'  # Puoi mappare ogni faccia con il tuo color_map

ax.voxels(filled, facecolors=colors, edgecolor='k')
plt.show()