from RubikCubeEnvGym_4 import RubikCubeEnv
from stable_baselines3 import PPO
# from PlotAgent import RealtimeMetricsCallback
import time
import os



os.makedirs("models", exist_ok=True)

env = RubikCubeEnv()
# callback = RealtimeMetricsCallback(env)

model = PPO("MlpPolicy", env, verbose=1, learning_rate=0.0001, tensorboard_log="./ppo_rubik_tensorboard/")
model.learn(total_timesteps=500_000)

# Salvataggio con timestamp
timestamp = time.strftime("%Y%m%d-%H%M%S")
model_name = f"models/ppo_rubik_{timestamp}"
model.save(model_name)
print('Volte che ha risolto:', env.completed_episodes)
print(f"Modello salvato come: {model_name}")