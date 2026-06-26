import pymunk, pygame, math, random
from config import *

class Bullet:
    def __init__(self, space, x, y, angle, speed, is_player=True):
        self.space, self.is_player, self.radius = space, is_player, 4
        self.body = pymunk.Body(0.1, pymunk.moment_for_circle(0.1, 0, 4))
        self.body.position = (x, y)
        self.shape = pymunk.Circle(self.body, 4)
        self.shape.elasticity = self.shape.friction = 0.5
        self.shape.collision_type = COL_P_BULLET if is_player else COL_E_BULLET
        self.shape.bullet_ref = self
        self.body.velocity = (math.cos(angle) * speed, math.sin(angle) * speed)
        self.space.add(self.body, self.shape)
        self.life, self.active = 2.0, True
        
    def update(self, dt, ts):
        self.life -= dt * ts
        if self.life <= 0: self.destroy()
            
    def destroy(self):
        if self.active:
            self.space.remove(self.body, self.shape)
            self.active = False
            
    def draw(self, surface, offset):
        if self.active:
            px, py = int(self.body.position.x - offset[0]), int(self.body.position.y - offset[1])
            color = (255, 255, 255) if self.is_player else ENEMY_COLOR
            pygame.draw.rect(surface, color, pygame.Rect(px - 2, py - 2, 4, 4), 1)

class Enemy:
    def __init__(self, space, x, y):
        self.space, self.radius = space, 18
        self.body = pymunk.Body(body_type=pymunk.Body.STATIC)
        self.body.position = (x, y)
        self.shape = pymunk.Circle(self.body, 18)
        self.shape.collision_type = COL_ENEMY
        self.shape.enemy_ref = self
        self.space.add(self.body, self.shape)
        self.health, self.active = 1, True
        self.shoot_timer = random.uniform(0.2, 1.0)
        
    def update(self, dt, ts, player_pos, bullet_list, particle_list):
        self.shoot_timer -= dt * ts
        if self.shoot_timer <= 0:
            self.shoot_timer = 0.7
            dx, dy = player_pos[0] - self.body.position.x, player_pos[1] - self.body.position.y
            angle = math.atan2(dy, dx)
            bx, by = self.body.position.x + math.cos(angle) * 25, self.body.position.y + math.sin(angle) * 25
            bullet_list.append(Bullet(self.space, bx, by, angle, 1150, is_player=False))

            # Spawn muzzle flash for enemy
            from particles import spawn_particles
            spawn_particles(
                particle_list,
                bx, by,
                NEON_RED,
                count=6,
                min_speed=80,
                max_speed=200,
                size=3,
                life=0.25,
                angle_range=(angle - 0.3, angle + 0.3)
            )
            
    def take_damage(self):
        self.health -= 1
        if self.health <= 0: self.destroy()
                
    def destroy(self):
        if self.active:
            self.space.remove(self.body, self.shape)
            self.active = False
            
    def draw(self, surface, offset):
        if self.active:
            px, py = int(self.body.position.x - offset[0]), int(self.body.position.y - offset[1])
            r = self.radius
            pygame.draw.polygon(surface, ENEMY_COLOR, [(px, py - r), (px - r, py + r), (px + r, py + r)], 1)
