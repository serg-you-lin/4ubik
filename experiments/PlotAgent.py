import matplotlib.pyplot as plt
from stable_baselines3.common.callbacks import BaseCallback
import csv

class RealtimeMetricsCallback(BaseCallback):
    def __init__(self, env, log_interval=10, log_file="training_log.csv", verbose=0):
        super().__init__(verbose)
        self.env = env
        self.log_interval = log_interval
        self.log_file = log_file
        self.metrics = {
            "timesteps": [],
            "ep_rew_mean": [],
            "success_rate": [],
            "count_correct_cells": [],
            "ep_len_mean": []
        }
        self.last_plot = 0

        with open(self.log_file, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(self.metrics.keys())

        plt.ion()
        self.fig, self.axs = plt.subplots(2, 2, figsize=(10, 6))
        self.axs = self.axs.flatten()

    def _on_step(self) -> bool:
        if self.n_calls % self.log_interval == 0:
            rew = self.locals["infos"][-1].get("episode", {}).get("r", None)
            len_ = self.locals["infos"][-1].get("episode", {}).get("l", None)
            success = self.locals["infos"][-1].get("success", 0)
            correct = self.locals["infos"][-1].get("count_correct_cells", 0)

            if rew is not None:
                self.metrics["timesteps"].append(self.num_timesteps)
                self.metrics["ep_rew_mean"].append(rew)
                self.metrics["ep_len_mean"].append(len_)
                self.metrics["success_rate"].append(success)
                self.metrics["count_correct_cells"].append(correct)

                with open(self.log_file, "a", newline="") as f:
                    writer = csv.writer(f)
                    writer.writerow([
                        self.num_timesteps, rew, success, correct, len_
                    ])

                self._plot()

        return True

    def _plot(self):
        for i, key in enumerate(list(self.metrics.keys())[1:]):
            self.axs[i].cla()
            self.axs[i].plot(self.metrics["timesteps"], self.metrics[key], label=key)
            self.axs[i].set_title(key)
            self.axs[i].legend()
        plt.pause(0.001)

    def _on_training_end(self):
        plt.ioff()
        plt.show()
