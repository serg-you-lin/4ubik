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
        self.crosses = 0
        self.prev_crosses = self.cube.count_solved_crosses()
        self.faces = 0
        self.prev_faces = self.cube.count_solved_faces()

        self.observation_space = spaces.Box(low=0, high=5, shape=(54,), dtype=np.int32)
        self.action_space = spaces.Discrete(len(self.valid_moves))

    def reset(self):
        self.cube = RubikCube(3)
        self.cube.shuffle(moves=3)
        self.crosses = self.cube.count_solved_crosses()
        self.faces = self.cube.count_solved_faces()
        self.prev_correct = self.cube.count_correct_cells()
        self.prev_crosses = self.cube.count_solved_crosses()
        self.prev_faces = self.cube.count_solved_faces()
        self.move_counter = 0
        return self.get_observation()

    def get_observation(self):
        face_to_number = {
            'U': 0,
            'F': 1,
            'R': 2,
            'B': 3,
            'L': 4,
            'D': 5
        }

        abbreviated_faces = ['U', 'F', 'R', 'B', 'L', 'D']
        faces = self.cube.cube

        flat = []
        for abbr in abbreviated_faces:
            face = faces[abbr]
            for row in face:
                for cell in row:
                    face_char = cell[0] 
                    flat.append(face_to_number[face_char])

        return np.array(flat, dtype=np.int32)

    def compute_reward(self):
        current_faces = self.cube.count_solved_faces()
        delta_faces = current_faces - self.prev_faces
        self.prev_faces = current_faces

        current_crosses = self.cube.count_solved_crosses()
        delta_crosses = current_crosses - self.prev_crosses
        self.prev_crosses = current_crosses

        current_correct_cells = self.cube.count_correct_cells()
        delta_cells = current_correct_cells - self.prev_correct
        self.prev_correct = current_correct_cells

        # Iniziamo con i reward per i miglioramenti
        reward = delta_cells * 0.01  # premiamo le piccole correzioni

        # Premi per miglioramenti nelle facce complete
        reward += delta_faces * 0.2  # premiamo i miglioramenti nelle facce complete

        # Premi per le croci
        reward += delta_crosses * 0.2  # oppure un valore che trovi equilibrato

        # Aggiungiamo bonus per il completamento del cubo
        if self.is_done():
            reward += 10  # Bonus per aver completato il cubo
            self.completed_episodes += 1

        # Penalità in caso di scelte sbagliate (può essere personalizzato)
        if self.move_counter >= self.max_moves and not self.is_done():
            reward -= 2

        #reward = np.clip(reward, -10.0, 10.0)

        return reward

    def is_done(self):
        #return self.cube.count_correct_cells() == 54
        return self.cube.count_solved_faces() == 6  # Se tutte le facce sono complete

    def step(self, action_index):
        move = self.valid_moves[action_index]
        self.cube.apply_move(move)
        obs = self.get_observation()
        
        # Calcoliamo la ricompensa per il passo
        reward = self.compute_reward()
        reward += (self.prev_correct - self.prev_prev_correct) * 0.05  # Piccolo bonus per il miglioramento rispetto all'ultimo step 
        
        normalized_reward = reward / self.max_moves

        self.move_counter += 1

        done = self.is_done() or self.move_counter >= self.max_moves

        # Log ogni 1000 step globali
        if not hasattr(self, 'total_step_count'):
            self.total_step_count = 0
        self.total_step_count += 1

        if self.total_step_count % 1000 == 0:
            print(
                f"[Step {self.total_step_count}] "
                f"Reward: {reward:.3f} | "
                f"Correct Cells: {self.cube.count_correct_cells()} | "
                f"Solved: {self.completed_episodes} | "
                f"Moves: {self.move_counter} | "
                f"Crosses: {self.crosses} | Faces: {self.faces} | "
            )

        return obs, normalized_reward, done, {"move": move, "step": self.move_counter}

    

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

    print(env.crosses, env.faces)
    reward = env.compute_reward()
    print('Reward', reward)
    if done:
        print("\n[RISOLTO] L'agente ha risolto il cubo!")
    else:
        print("\n[NON RISOLTO] Limite di passi raggiunto.")