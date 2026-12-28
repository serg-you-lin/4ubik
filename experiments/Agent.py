from RubikCubeEnv import RubikCubeEnv
from Visualizer_6 import RubikCubeVisualizer
import random
import time
import matplotlib.pyplot as plt

# Attiva la modalità interattiva di matplotlib
plt.ion()
env = RubikCubeEnv()

obs = env.reset()

# Creiamo un visualizzatore per mostrare le mosse
visualizer = RubikCubeVisualizer(env.cube)
# Mostra lo stato iniziale
print("Stato iniziale del cubo dopo lo shuffle:")
visualizer.draw_cube()  # Usa draw_cube invece di show
plt.pause(.5)  # Breve pausa per l'aggiornamento dell'interfaccia

done = False
step_count = 0
max_steps = 100

# Loop principale
while not done and step_count < max_steps:
    # Scegliamo un'azione casuale
    action = random.randint(0, len(env.valid_moves) - 1)
    
    # Eseguiamo un passo nell'ambiente
    obs, reward, done, info = env.step(action)
    
    print(f"Mossa: {info['move']}, Reward: {reward}, Done: {done}")
    
    # Aggiorna la visualizzazione (senza chiamare plt.show())
    visualizer.draw_cube()
    plt.pause(.1)  # Pausa per vedere la mossa
    
    step_count += 1

if done:
    print("Cubo risolto!")
else:
    print("Numero massimo di passi raggiunto.")