import pygame
import random
import math

class Particle:
    def __init__(self, x, y, vx, vy, color, life, size=4):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.life = life
        self.max_life = life
        self.size = size
        self.active = True

    def update(self, dt, ts):
        # Apply slight deceleration/damping to particles
        self.vx *= 0.95
        self.vy *= 0.95
        self.x += self.vx * dt * ts
        self.y += self.vy * dt * ts
        self.life -= dt * ts
        if self.life <= 0:
            self.active = False

    def draw(self, surface, offset):
        px = int(self.x - offset[0])
        py = int(self.y - offset[1])
        alpha_ratio = max(0.0, self.life / self.max_life)
        current_size = max(1, int(self.size * alpha_ratio))
        pygame.draw.rect(surface, self.color, pygame.Rect(px - current_size // 2, py - current_size // 2, current_size, current_size))

def spawn_particles(particle_list, x, y, color, count=10, min_speed=50, max_speed=250, size=4, life=0.5, angle_range=(0, 2*math.pi)):
    for _ in range(count):
        angle = random.uniform(angle_range[0], angle_range[1])
        speed = random.uniform(min_speed, max_speed)
        vx = math.cos(angle) * speed
        vy = math.sin(angle) * speed
        p_life = random.uniform(life * 0.5, life * 1.5)
        p_size = random.randint(max(1, size - 2), size + 2)
        particle_list.append(Particle(x, y, vx, vy, color, p_life, p_size))
