# level.py - Simplified and optimized platform system
import pymunk, pygame, math
from config import *

class Level:
    PLATFORM_PROPS = {'normal': (1.0, 0.0, COL_LEVEL), 'bouncy': (0, 1.0, COL_BOUNCY), 
                      'ice': (0.0, 0.0, COL_ICE), 'hazard': (0, 0, COL_HAZARD)}

    def __init__(self, space, level_num=1):
        self.space = space
        self.level_num = level_num
        self.platforms = []
        self.enemy_spawns = self.build_level()

    def add_platform(self, x, y, w, h, p_type='normal'):
        body = pymunk.Body(body_type=pymunk.Body.STATIC)
        body.position = (x + w / 2, y + h / 2)
        shape = pymunk.Poly.create_box(body, (w, h))
        friction, elasticity, col_type = self.PLATFORM_PROPS[p_type]
        shape.friction, shape.elasticity, shape.collision_type = friction, elasticity, col_type
        self.space.add(body, shape)
        self.platforms.append((x, y, w, h, p_type))

    def build_level(self):
        if self.level_num == 1:
            # FASE 1: Tutorial de Movimento com 1 Inimigo no Final
            self.goal_y = HEIGHT - 950
            base = [(-1000, HEIGHT - 50, WIDTH * 3 + 2000, 500, 'normal'), 
                    (-200, -5000, 50, HEIGHT + 5000, 'normal'),             
                    (WIDTH + 150, -5000, 50, HEIGHT + 5000, 'normal')]
            
            plats = base + [
                # Plataformas amplas e confortáveis para aprender
                (150, HEIGHT - 160, 250, 30, 'normal'),
                (550, HEIGHT - 280, 250, 30, 'normal'),
                (900, HEIGHT - 400, 250, 30, 'normal'),
                (550, HEIGHT - 520, 250, 30, 'normal'),
                (200, HEIGHT - 650, 250, 30, 'normal'),
                (500, HEIGHT - 780, 250, 30, 'normal'),
                # Plataforma final do portal
                (WIDTH // 2 - 140, self.goal_y, 280, 40, 'normal')
            ]
            for p in plats: self.add_platform(p[0], p[1], p[2], p[3], p[4])
            # Retorna 1 inimigo perto do final da fase (no segundo degrau mais alto)
            return [
                (550, HEIGHT - 830)
            ]
            
        elif self.level_num == 2:
            # FASE 2: Glaciação - Rampas de gelo longas com transições elásticas
            self.goal_y = HEIGHT - 1400
            base = [(-1000, HEIGHT - 50, WIDTH * 3 + 2000, 500, 'normal'), 
                    (-200, -5000, 50, HEIGHT + 5000, 'normal'),             
                    (WIDTH + 150, -5000, 50, HEIGHT + 5000, 'normal')]
            
            plats = base + [
                (150, HEIGHT - 160, 200, 30, 'normal'),
                (450, HEIGHT - 240, 200, 30, 'ice'),       # Rampa de gelo inferior
                (750, HEIGHT - 240, 100, 30, 'bouncy'),    # Trampolim que te joga para a esquerda
                
                (350, HEIGHT - 450, 350, 30, 'ice'),       # Rampa de gelo média
                (200, HEIGHT - 550, 100, 30, 'bouncy'),    # Trampolim que te joga para a direita
                
                (400, HEIGHT - 700, 350, 30, 'ice'),       # Rampa de gelo superior
                
                # Escalada técnica vertical
                (850, HEIGHT - 850, 150, 30, 'normal'),
                (1100, HEIGHT - 1000, 150, 30, 'ice'),
                (800, HEIGHT - 1150, 180, 30, 'bouncy'),
                (500, HEIGHT - 1250, 180, 30, 'normal'),
                
                # Plataforma final
                (WIDTH // 2 - 120, self.goal_y, 240, 40, 'normal')
            ]
            for p in plats: self.add_platform(p[0], p[1], p[2], p[3], p[4])
            return [
                (550, HEIGHT - 500),
                (900, HEIGHT - 920),
                (600, HEIGHT - 1300)
            ]
            
        else:
            # FASE 3: Inferno - Caminhos divididos, barreiras de lava e paredes de gelo verticais
            self.goal_y = HEIGHT - 1750
            base = [(-1000, HEIGHT - 50, WIDTH * 3 + 2000, 500, 'normal'), 
                    (-200, -5000, 50, HEIGHT + 5000, 'normal'),             
                    (WIDTH + 150, -5000, 50, HEIGHT + 5000, 'normal')]
            
            plats = base + [
                # Obstáculo de lava no centro do chão base
                (WIDTH // 2 - 700, HEIGHT - 80, 1400, 30, 'hazard'),
                
                # Caminho Esquerdo
                (150, HEIGHT - 200, 150, 25, 'normal'),
                (100, HEIGHT - 380, 150, 25, 'bouncy'),
                (200, HEIGHT - 580, 150, 25, 'ice'),
                (100, HEIGHT - 780, 150, 25, 'hazard'),
                
                # Caminho Direito
                (WIDTH - 300, HEIGHT - 250, 150, 25, 'normal'),
                (WIDTH - 250, HEIGHT - 450, 150, 25, 'bouncy'),
                (WIDTH - 350, HEIGHT - 650, 150, 25, 'ice'),
                (WIDTH - 250, HEIGHT - 850, 150, 25, 'hazard'),
                
                # Plataforma de descanso central
                (WIDTH // 2 - 120, HEIGHT - 1000, 240, 25, 'normal'),
                
                # Lançador central e escudo de lava suspenso
                (WIDTH // 2 - 80, HEIGHT - 1150, 160, 25, 'bouncy'),
                (WIDTH // 2 - 300, HEIGHT - 1350, 600, 25, 'hazard'),
                
                # Paredes laterais de gelo para ricochete vertical ao redor do escudo de lava
                (WIDTH // 2 - 400, HEIGHT - 1500, 40, 250, 'ice'),
                (WIDTH // 2 + 360, HEIGHT - 1500, 40, 250, 'ice'),
                
                # Plataforma pós-escudo
                (WIDTH // 2 - 100, HEIGHT - 1600, 200, 25, 'normal'),
                
                # Plataforma final
                (WIDTH // 2 - 120, self.goal_y, 240, 40, 'normal')
            ]
            for p in plats: self.add_platform(p[0], p[1], p[2], p[3], p[4])
            return [
                (250, HEIGHT - 450),
                (WIDTH - 200, HEIGHT - 550),
                (WIDTH // 2, HEIGHT - 1080),
                (WIDTH // 2 - 250, HEIGHT - 1450),
                (WIDTH // 2, HEIGHT - 1680)
            ]

    def draw(self, surface, offset):
        COLORS = {'normal': (255, 255, 255), 'bouncy': NEON_YELLOW, 'ice': NEON_BLUE, 'hazard': NEON_RED}
        for x, y, w, h, p_type in self.platforms:
            sx, sy = int(x - offset[0]), int(y - offset[1])
            if sx + w < 0 or sx > WIDTH or sy + h < 0 or sy > HEIGHT: continue
            pygame.draw.rect(surface, BG_COLOR, pygame.Rect(sx, sy, w, h))
            color = COLORS.get(p_type, (255, 255, 255))
            pygame.draw.rect(surface, color, pygame.Rect(sx, sy, w, h), 1)
            if y == self.goal_y:
                portal_rect = pygame.Rect(sx + w//2 - 40, sy - 80, 80, 80)
                pygame.draw.arc(surface, (255, 255, 255), portal_rect, 0, math.pi, 2)
                pygame.draw.line(surface, (255, 255, 255), (sx + w//2 - 40, sy), (sx + w//2 - 40, sy - 40), 2)
                pygame.draw.line(surface, (255, 255, 255), (sx + w//2 + 40, sy), (sx + w//2 + 40, sy - 40), 2)
