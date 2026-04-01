import gymnasium as gym
from gymnasium import spaces
import numpy as np
from stable_baselines3 import DQN
from stable_baselines3.common.env_checker import check_env

class TrafficEnv(gym.Env):
    def __init__(self):
        super().__init__()
        self.action_space = spaces.Discrete(3)
        self.observation_space = spaces.Box(low=0.0, high=50.0, shape=(4,), dtype=np.float32)
        self.counts = np.zeros(4, dtype=np.float32)
        self.current_step = 0
        self.max_steps = 100
    
    def reset(self, seed=None, options=None):
        if seed is not None:
            np.random.seed(seed)
        self.counts = np.random.uniform(0, 20, 4).astype(np.float32)
        self.current_step = 0
        return self.counts.copy(), {"steps": 0}
    
    def step(self, action):
        self.current_step += 1
        
        ns_count = float(self.counts[0] + self.counts[2])
        ew_count = float(self.counts[1] + self.counts[3])
        
        if action == 0:  # NS priority
            reward = ns_count * 1.2 - ew_count * 0.3
        elif action == 1:  # EW priority
            reward = ew_count * 1.2 - ns_count * 0.3
        else:  # Balanced
            reward = (ns_count + ew_count) * 0.8
        
        # Update with noise
        self.counts += np.random.normal(1.0, 2.0, 4).astype(np.float32)
        self.counts = np.clip(self.counts, 0.0, 50.0)
        
        terminated = bool(reward < -10.0)  # Native bool!
        truncated = bool(self.current_step >= self.max_steps)
        info = {"ns": ns_count, "ew": ew_count}
        
        return self.counts.copy(), float(reward), terminated, truncated, info

# Validate first
env = TrafficEnv()
check_env(env)  # No errors now!

print("Env OK! Training...")
model = DQN("MlpPolicy", env, verbose=1, learning_rate=1e-3)
model.learn(total_timesteps=5000)
model.save("traffic_dqn.zip")

# Quick test
obs, _ = env.reset()
total_reward = 0
for i in range(20):
    action, _ = model.predict(obs, deterministic=True)
    obs, rew, term, trunc, info = env.step(action)
    total_reward += rew
    print(f"Step {i}: Action {action}, Reward {rew:.1f}, NS/EW {info['ns']:.1f}/{info['ew']:.1f}")
    if term or trunc:
        break
print(f"Avg Reward: {total_reward/20:.1f}")

