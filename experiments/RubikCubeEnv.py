from RubikCube_9 import RubikCube
from Visualizer_6 import RubikCubeVisualizer

class RubikCubeEnv:
    def __init__(self):
        self.cube = RubikCube(3)
        self.valid_moves = self.cube.valid_moves
        self.prev_correct = self.cube.count_correct_cells()

    def reset(self):
        visualizer = RubikCubeVisualizer(self.cube)
        visualizer.show()
        self.cube.shuffle(moves=20)       # shuffle con una sola mossa
        self.prev_correct = self.cube.count_correct_cells()
        # print(f"[RESET] Celle corrette dopo shuffle: {self.prev_correct}")
        return self.get_observation()

    def get_observation(self):
        # Flatten delle facce, potrebbe essere migliorato in futuro
        faces = self.cube.cube  # è il dizionario con 'U', 'F', ecc.
        flat = []
        for abbr in self.cube.get_abbreviated_faces():
            face = faces[abbr]
            flat.extend(face.flatten())
        return flat

    def compute_reward(self):
        current = self.cube.count_correct_cells()
        delta = current - self.prev_correct
        self.prev_correct = current
        return delta

    def is_done(self):
        correct =  self.cube.count_correct_cells() == 54
        print(f"Correct cells: {correct}")
        return correct

    def step(self, action_index):
        move = self.valid_moves[action_index]
        self.cube.apply_move(move)
        obs = self.get_observation()
        reward = self.compute_reward()
        done = self.is_done()
        print(f"[RESET] Celle corrette dopo shuffle: {self.prev_correct}")
        return obs, reward, done, {"move": move}