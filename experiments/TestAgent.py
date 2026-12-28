from RubikCubeEnvGym_3 import RubikCubeEnv
from Visualizer_6 import RubikCubeVisualizer
import matplotlib.pyplot as plt
from stable_baselines3 import PPO

model_path = "modelli_promettenti/ppo_34_rubik_20250510-110126.zip"  # Cambia con il nome del tuo file salvato

plt.ion()

env = RubikCubeEnv()
model = PPO.load(model_path, env=env)

obs = env.reset()

# Creiamo un visualizzatore per mostrare le mosse
visualizer = RubikCubeVisualizer(env.cube)
visualizer.draw_cube()  # Usa draw_cube invece di show
plt.pause(.5)  # Breve pausa per l'aggiornamento dell'interfaccia

done = False
step = 0

while not done and step < 500:
    action, _states = model.predict(obs)
    obs, reward, done, info = env.step(action)
    print(f"Step {step}: Move: {info['move']} | Reward: {reward} | Done: {done}")
    # Aggiorna la visualizzazione (senza chiamare plt.show())
    visualizer.draw_cube()
    plt.pause(.1)  # Pausa per vedere la mossa
    step += 1

if done:
    print("\n[RISOLTO] L'agente ha risolto il cubo!")
else:
    print("\n[NON RISOLTO] Limite di passi raggiunto.")