import numpy as np
import gym
from gym import spaces
from RubikCube_9 import RubikCube

class RubikCubeEnv(gym.Env):
    def __init__(self):
        super().__init__()
        self.cube = RubikCube(3)
        self.valid_moves = self.cube.valid_moves
        self.prev_correct = self.cube.count_correct_cells()
        self.max_moves = 500
        self.move_counter = 0
        self.completed_episodes = 0
        self.prev_prev_correct = self.prev_correct

        self.observation_space = spaces.Box(low=0, high=5, shape=(54,), dtype=np.int32)
        self.action_space = spaces.Discrete(len(self.valid_moves))

    def reset(self):
        self.cube = RubikCube(3)
        self.cube.shuffle(moves=3)
        self.prev_correct = self.cube.count_correct_cells()
        self.move_counter = 0
        return self.get_observation()
    

    def get_observation(self):
        # Mappatura faccia iniziale -> numero
        face_to_number = {
            'U': 0,
            'F': 1,
            'R': 2,
            'B': 3,
            'L': 4,
            'D': 5
        }

        # Ottieni solo le 6 facce effettive (non 'Up', 'Down', ecc.)
        abbreviated_faces = ['U', 'F', 'R', 'B', 'L', 'D']
        faces = self.cube.cube  # dict completo

        flat = []
        for abbr in abbreviated_faces:
            face = faces[abbr]  # matrice 3x3
            for row in face:
                for cell in row:
                    face_char = cell[0]  # estrae 'U' da 'U02'
                    flat.append(face_to_number[face_char])
        
        return np.array(flat, dtype=np.int32)

    def compute_reward(self):
        current = self.cube.count_correct_cells()
        delta = current - self.prev_correct
        self.prev_prev_correct = self.prev_correct  # salvi il penultimo
        self.prev_correct = current                 # poi aggiorni il precedente
        return delta

    def is_done(self):
        return self.cube.count_correct_cells() == 54

    def step(self, action_index):
        move = self.valid_moves[action_index]
        self.cube.apply_move(move)
        obs = self.get_observation()
        reward = self.compute_reward()
        reward += (self.prev_correct - self.prev_prev_correct) * 0.05 
        if self.is_done():
            reward += 10.0  # Bonus per completamento
            self.completed_episodes += 1
        self.move_counter += 1

        # Penalità forte se superato il numero massimo di mosse e cubo NON risolto
        if self.move_counter >= self.max_moves and not self.is_done():
            reward -= 5.0

        done = self.is_done() or self.move_counter >= self.max_moves
        # print('Done:', done)
        # Log ogni 1000 step globali (puoi abbassare se vuoi)
        if not hasattr(self, 'total_step_count'):
            self.total_step_count = 0
        self.total_step_count += 1

        if self.total_step_count % 1000 == 0:
            print(
                f"[Step {self.total_step_count}] "
                f"Reward: {reward:.3f} | "
                f"Correct Cells: {self.cube.count_correct_cells()} | "
                f"Solved: {self.completed_episodes} | "
                f"Moves: {self.move_counter}"
            )

        return obs, reward, done, {"move": move, "step": self.move_counter}
    

if __name__ == "__main__":
    env = RubikCubeEnv()
    obs = env.reset()
    done = False
    step = 0

    while not done and step < 1:
        action = env.action_space.sample()  # Scegli un'azione casuale
        obs, reward, done, info = env.step(action)
        # print(f"Step {step}: Move: {info['move']} | Reward: {reward} | Done: {done}")
        step += 1

    if done:
        print("\n[RISOLTO] L'agente ha risolto il cubo!")
    else:
        print("\n[NON RISOLTO] Limite di passi raggiunto.")