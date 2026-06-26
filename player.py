import pymunk, pygame, math, random
from config import *
import entities

class Player:
    def __init__(self, space, x, y):
        self.space, self.body_radius, self.body_mass = space, 20, 5
        self.body = pymunk.Body(5, float('inf'))
        self.body.position = (x, y)
        self.shape = pymunk.Circle(self.body, 20)
        self.shape.friction, self.shape.elasticity, self.shape.collision_type = 0.5, 0.2, COL_PLAYER
        self.shape.player_ref = self
        self.space.add(self.body, self.shape)
        self.gun_angle, self.active, self.shoot_timer, self.fire_rate = 0, True, 0.0, 0.80  # Slower shooting rate
        self.time_energy, self.slow_motion_active = 1.0, False
        self.ice_contacts = 0
        
    def update(self, dt, ts, mouse_pos, space_down=False):
        if not self.active: return
        self.slow_motion_active = space_down and self.time_energy > 0
        # Drains energy much faster (dt * 0.75) and recovers much slower (dt * 0.08)
        self.time_energy = max(0.0, self.time_energy - dt * 0.75) if self.slow_motion_active else min(1.0, self.time_energy + dt * 0.08)
        if self.shoot_timer > 0: self.shoot_timer -= dt * ts
        self.gun_angle = math.atan2(mouse_pos[1] - self.body.position.y, mouse_pos[0] - self.body.position.x)
        # Apply smooth air resistance (velocity damping) to prevent infinite velocity accumulation
        actual_ts = 0.2 if self.slow_motion_active else 1.0
        damping = 0.02 if getattr(self, 'ice_contacts', 0) > 0 else 0.35
        self.body.velocity *= math.exp(-damping * dt * actual_ts)
        
    def shoot(self, bullet_list, particle_list):
        if not self.active or self.shoot_timer > 0: return
        self.shoot_timer = self.fire_rate
        
        # Vetor unitário da direção do tiro
        tx = math.cos(self.gun_angle)
        ty = math.sin(self.gun_angle)
        
        # Projeção da velocidade atual do jogador na direção do tiro
        proj_velocidade = self.body.velocity.x * tx + self.body.velocity.y * ty
        
        # Se estiver se movendo na direção do tiro, reduz essa velocidade em 80%
        # para que o recoil oposto seja muito mais imediato e responsivo!
        if proj_velocidade > 0:
            self.body.velocity = (
                self.body.velocity.x - tx * proj_velocidade * 0.8,
                self.body.velocity.y - ty * proj_velocidade * 0.8
            )
            
        # Aplica o recoil oposto em coordenadas de mundo
        self.body.apply_impulse_at_world_point((-tx * 4500, -ty * 4500), self.body.position)
        
        bx = self.body.position.x + tx * 35
        by = self.body.position.y + ty * 35
        bullet_angle = self.gun_angle + random.uniform(-0.05, 0.05)
        bullet_list.append(entities.Bullet(self.space, bx, by, bullet_angle, 1500, is_player=True))

        # Spawn shooting sparks (muzzle flash) in the shooting direction
        from particles import spawn_particles
        spawn_particles(
            particle_list, 
            bx, by, 
            NEON_CYAN, 
            count=8, 
            min_speed=100, 
            max_speed=300, 
            size=4, 
            life=0.3, 
            angle_range=(self.gun_angle - 0.4, self.gun_angle + 0.4)
        )

    def take_damage(self):
        if self.active: self.destroy()

    def destroy(self):
        if self.active:
            self.space.remove(self.body, self.shape)
            self.active = False
            
    def draw(self, surface, offset):
        if not self.active: return
        px, py = int(self.body.position.x - offset[0]), int(self.body.position.y - offset[1])
        r = self.body_radius
        # Draw player box
        pygame.draw.rect(surface, (255, 255, 255), pygame.Rect(px - r, py - r, r * 2, r * 2), 1)
        
        # Desenha a linha simples de mira
        pygame.draw.line(surface, (255, 255, 255), (px, py), (px + math.cos(self.gun_angle) * 40, py + math.sin(self.gun_angle) * 40), 1)
        
        
        if self.time_energy < 1.0 or self.slow_motion_active:
            bx, by = px - 20, py - r - 12
            pygame.draw.rect(surface, (40, 60, 80), pygame.Rect(bx, by, 40, 4))
            pygame.draw.rect(surface, (0, 180, 255), pygame.Rect(bx, by, int(40 * self.time_energy), 4))
            pygame.draw.rect(surface, (255, 255, 255), pygame.Rect(bx, by, 40, 4), 1)
