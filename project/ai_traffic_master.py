import pygame
import random
import math
import numpy as np
from stable_baselines3 import DQN

# Init
pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("AI Traffic Control: RL + Density Optimized")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 28)
big_font = pygame.font.SysFont(None, 36)

# Colors
RED, GREEN, YELLOW, WHITE, BLACK, GRAY, BLUE, ORANGE = (
    (255,0,0), (0,255,0), (255,255,0), (255,255,255), (0,0,0), 
    (128,128,128), (0,100,255), (255,165,0)
)

# Load RL model
rl_mode = False
try:
    model = DQN.load("traffic_dqn.zip")
    rl_mode = True
    print("🚦 RL LOADED - Smart Control Active!")
except:
    print("⚠️  No RL model - Using heuristic fallback")

class Car:
    def __init__(self, x, y, angle):
        self.x, self.y = x, y
        self.angle = angle
        self.speed = 3
        self.size = 18
        self.color = (random.randint(100,255), random.randint(100,200), random.randint(50,150))
    
    def update(self, light_green):
        if light_green:
            self.x += self.speed * math.cos(math.radians(self.angle))
            self.y += self.speed * math.sin(math.radians(self.angle))
    
    def draw(self):
        # Car body
        points = [(self.x + self.size * math.cos(math.radians(self.angle + i)), 
                  self.y + self.size * math.sin(math.radians(self.angle + i))) 
                 for i in [0, 90, 180, 270]]
        pygame.draw.polygon(screen, self.color, points)
        # Wheels
        for offset in [-8, 8]:
            wx = self.x + offset * math.cos(math.radians(self.angle + 90))
            wy = self.y + offset * math.sin(math.radians(self.angle + 90))
            pygame.draw.circle(screen, BLACK, (int(wx), int(wy)), 3)

# Game state
cars = [[], [], [], []]  # NS-East, NS-West, EW-North, EW-South
light_times = [25, 25]
current_phase = 0  # 0: NS green, 1: EW green
timer = 0
total_cars = 0
avg_wait = 0

def get_state():
    """RL input: cars per direction"""
    return np.array([len(cars[i]) for i in range(4)], dtype=np.float32)

def update_lights(ns_count, ew_count):
    """RL or heuristic decision"""
    if rl_mode:
        action, _ = model.predict(get_state(), deterministic=True)
        if action == 0:  # NS boost
            light_times[0] = min(55, light_times[0] + 3)
        elif action == 1:  # EW boost
            light_times[1] = min(55, light_times[1] + 3)
        return int(action), "RL"
    else:
        if ns_count > ew_count * 1.3:
            light_times[0] = min(50, light_times[0] + 2)
            return 0, "Heuristic"
        elif ew_count > ns_count * 1.3:
            light_times[1] = min(50, light_times[1] + 2)
            return 1, "Heuristic"
        return 2, "Balanced"

# Main loop
running = True
frame_count = 0
while running:
    screen.fill((20, 20, 40))  # Dark road
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
            running = False
        if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
            # Retrain toggle demo
            rl_mode = not rl_mode
            print(f"RL {'ON' if rl_mode else 'OFF'}")
    
    frame_count += 1
    
    # Spawn (queue-aware)
    if random.randint(1, 15) == 1:  # Busier traffic
        probs = [max(0.1, 1/(len(cars[i])+1)) for i in range(4)]
        probs = np.array(probs) / sum(probs)
        dir_idx = np.random.choice(4, p=probs)
        
        if dir_idx == 0: cars[0].append(Car(50, 250, 0))   # NS East->West
        elif dir_idx == 1: cars[1].append(Car(400, 50, 90))  # EW North->South
        elif dir_idx == 2: cars[2].append(Car(750, 250, 180)) # NS West->East
        else: cars[3].append(Car(400, 550, 270))             # EW South->North
    
    # Counts
    ns_count = len(cars[0]) + len(cars[2])
    ew_count = len(cars[1]) + len(cars[3])
    
    # AI Light Control
    action_mode, mode_text = update_lights(ns_count, ew_count)
    
    # Phase switch
    timer += 1
    if timer >= light_times[current_phase]:
        timer = 0
        current_phase = 1 - current_phase
    
    ns_green = current_phase == 0
    ew_green = current_phase == 1
    
    # Move & cull cars
    for i in range(4):
        green = (i in [0,2] and ns_green) or (i in [1,3] and ew_green)
        cars[i] = [car for car in cars[i] if car.update(green) and 
                  0 < car.x < WIDTH and 0 < car.y < HEIGHT]
    
    total_cars = sum(len(group) for group in cars)
    
    # Draw roads
    pygame.draw.rect(screen, (60,60,60), (0, 240, 200, 120))  # Left road
    pygame.draw.rect(screen, (60,60,60), (600, 240, 200, 120)) # Right road
    pygame.draw.rect(screen, (60,60,60), (340, 0, 120, 200))   # Top road
    pygame.draw.rect(screen, (60,60,60), (340, 400, 120, 200)) # Bottom road
    pygame.draw.rect(screen, WHITE, (380, 280, 40, 40), 3)     # Center
    
    # Traffic lights
    light_color_ns = GREEN if ns_green else (YELLOW if timer < 4 else RED)
    light_color_ew = GREEN if ew_green else (YELLOW if timer < 4 else RED)
    pygame.draw.circle(screen, light_color_ns, (180, 300), 25)
    pygame.draw.circle(screen, light_color_ew, (620, 300), 25)
    
    # Cars
    for group in cars:
        for car in group:
            car.draw()
    
    # HUD
    screen.blit(big_font.render(f"AI Traffic Control v1.0", True, WHITE), (20, 20))
    screen.blit(font.render(f"NS: {ns_count} | EW: {ew_count} | Total: {total_cars}", True, WHITE), (20, 60))
    screen.blit(font.render(f"Phase: {'NS' if ns_green else 'EW'} {timer}/{light_times[current_phase]}s", True, WHITE), (20, 90))
    screen.blit(font.render(f"Control: {mode_text} Action:{action_mode} {'🚀' if rl_mode else ''}", True, GREEN if rl_mode else ORANGE), (20, 120))
    screen.blit(font.render("R=Toggle RL | ESC=Quit", True, BLUE), (20, HEIGHT-40))
    
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
print("AI Traffic Demo Complete - Ready for GitHub!")
