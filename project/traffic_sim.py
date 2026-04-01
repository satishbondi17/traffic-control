import pygame
import random
import math

pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Adaptive Traffic Control Sim")
clock = pygame.time.Clock()

# Colors
RED, GREEN, YELLOW, WHITE, BLACK, GRAY = (255,0,0), (0,255,0), (255,255,0), (255,255,255), (0,0,0), (128,128,128)

class Car:
    def __init__(self, x, y, angle):
        self.x, self.y = x, y
        self.angle = angle
        self.speed = 2
        self.size = 20
    
    def move(self, light_green):
        if light_green:
            self.x += self.speed * math.cos(math.radians(self.angle))
            self.y += self.speed * math.sin(math.radians(self.angle))
    
    def draw(self):
        points = [(self.x + self.size * math.cos(math.radians(self.angle + i)), 
                   self.y + self.size * math.sin(math.radians(self.angle + i))) for i in [0, 90, 180, 270]]
        pygame.draw.polygon(screen, GRAY, points)

# Directions: 0-right, 90-down, 180-left, 270-up
directions = [0, 90, 180, 270]
cars = [[] for _ in directions]  # Cars per direction
light_times = [30, 30]  # NS (0,2), EW (1,3)
current_phase = 0  # 0: NS green, 1: EW green
timer = 0

running = True
while running:
    screen.fill(BLACK)
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
            running = False
    
    # Spawn cars randomly
    if random.randint(1, 20) == 1:
        dir_idx = random.randint(0, 3)
        if dir_idx == 0: cars[0].append(Car(50, 250, 0))
        elif dir_idx == 1: cars[1].append(Car(400, 50, 90))
        elif dir_idx == 2: cars[2].append(Car(750, 250, 180))
        else: cars[3].append(Car(400, 550, 270))
    
    # Adaptive timing: longer green for busier opposite lane
    ns_count = len(cars[0]) + len(cars[2])
    ew_count = len(cars[1]) + len(cars[3])
    if ns_count > ew_count * 1.5:
        light_times[0] = min(45, light_times[0] + 1)
    elif ew_count > ns_count * 1.5:
        light_times[1] = min(45, light_times[1] + 1)
    
    # Update lights
    timer += 1
    if timer >= light_times[current_phase]:
        timer = 0
        current_phase = 1 - current_phase
    
    ns_green = current_phase == 0
    ew_green = current_phase == 1
    
    # Move cars
    for i in range(4):
        green = (i % 2 == 0 and ns_green) or (i % 2 == 1 and ew_green)
        cars[i] = [car for car in cars[i] if car.move(green) and 0 < car.x < WIDTH and 0 < car.y < HEIGHT]
    
    # Draw roads and lights
    pygame.draw.rect(screen, WHITE, (200, 150, 400, 300), 10)  # Intersection
    # Lights (simplified)
    light_color_ns = GREEN if ns_green else (YELLOW if timer < 5 else RED)
    light_color_ew = GREEN if ew_green else (YELLOW if timer < 5 else RED)
    pygame.draw.circle(screen, light_color_ns, (150, 300), 20)
    pygame.draw.circle(screen, light_color_ew, (650, 300), 20)
    
    # Draw cars
    for group in cars:
        for car in group:
            car.draw()
    
    # Info
    font = pygame.font.SysFont(None, 36)
    screen.blit(font.render(f'NS Cars: {ns_count} EW: {ew_count}', True, WHITE), (10, 10))
    screen.blit(font.render(f'Phase: {"NS" if ns_green else "EW"} {timer}/{light_times[current_phase]}s', True, WHITE), (10, 50))
    
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
