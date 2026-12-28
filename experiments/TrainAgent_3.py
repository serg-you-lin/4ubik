import os
import time
import glob
from stable_baselines3 import PPO
from RubikCubeEnvGym_Bad2 import RubikCubeEnv

total_timesteps = 500_000
step_chunk = 50_000
learning_rate = 0.0001
max_moves = 150  # FISSO, non cambia più
initial_n_steps = 512

timestamp = time.strftime("%Y%m%d-%H%M%S")
run_dir = os.path.join("models", f"run_{timestamp}")
os.makedirs(run_dir, exist_ok=True)

def get_last_model(model_dir):
    models = sorted(glob.glob(os.path.join(model_dir, "ppo_rubik_*.zip")))
    return models[-1] if models else None

n_steps = initial_n_steps
last_model_path = get_last_model(run_dir)
start_step = 0

def load_model(path, env, n_steps):
    tmp_model = PPO("MlpPolicy", env, n_steps=n_steps, learning_rate=learning_rate,
                    verbose=1, tensorboard_log=run_dir)
    return PPO.load(path, env=env, custom_objects={"n_steps": n_steps}, device="auto")

env = RubikCubeEnv()
env.max_moves = max_moves

if last_model_path:
    print(f"[RESUME] Carico modello da {last_model_path}")
    model = load_model(last_model_path, env, n_steps)
    try:
        start_step = int(os.path.basename(last_model_path).split("_")[-1].replace(".zip", ""))
    except:
        start_step = 0
else:
    print("[START] Nuovo modello")
    model = PPO("MlpPolicy", env, verbose=1, learning_rate=learning_rate,
                n_steps=n_steps, tensorboard_log=run_dir)

for step in range(start_step, total_timesteps, step_chunk):
    print(f"\n--- Training {step} → {step + step_chunk} | n_steps: {n_steps}, max_moves: {max_moves} ---")

    model.learn(total_timesteps=step_chunk, log_interval=1)

    save_path = os.path.join(run_dir, f"ppo_rubik_{step + step_chunk}.zip")
    model.save(save_path)
    print(f"[SALVATO] {save_path}")

    # Test esplicito ogni 50k
    if (step + step_chunk) % 50_000 == 0:
        print("\n[TEST] Avvio test modello...")
        test_env = RubikCubeEnv()
        test_env.max_moves = max_moves
        obs = test_env.reset()
        # 🔍 Controllo che il cubo non sia già risolto
        if env.is_done():
            print("❗ WARNING: Cubo già risolto al reset.")
        for i in range(500):
            action, _ = model.predict(obs)
            obs, reward, done, info = test_env.step(action)
            # Stampa le prime 10 mosse (debug utile)
        if i < 10:
            print(f"{i+1}: {info['move']} → reward: {reward}")
            if done:
                print(f"✅ TEST: Cubo risolto dopo {i} mosse.")
                # test_env.render()
                break
        else:
            print("❌ TEST: Cubo NON risolto in 500 mosse.")

    # n_steps può ancora crescere
    if step >= 100_000:
        n_steps = min(n_steps * 2, 8192)

        env = RubikCubeEnv()
        env.max_moves = max_moves  # resta fisso
        model = load_model(save_path, env, n_steps)
