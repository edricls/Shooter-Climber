
import pygame, pymunk, sys, random, math
from config import *
from level import Level
from player import Player
from camera import Camera
import entities

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Shooter Climber")
        self.clock = pygame.time.Clock()
        
        # Estado do jogo
        self.state = 'MENU'
        self.menu_time = 0.0
        
        # Pre-alocação de fontes
        self.font_small = pygame.font.SysFont(None, 24)
        self.font_medium = pygame.font.SysFont(None, 36)
        self.font_large = pygame.font.SysFont(None, 74)
        self.font_title = pygame.font.SysFont(None, 120)
        
        # Pre-alocação da superfície de fade para persistência de fósforo CRT
        self.fade_surf = pygame.Surface((WIDTH, HEIGHT))
        self.fade_surf.fill((0, 0, 0))
        self.fade_surf.set_alpha(75)
        
        # Shader Estático de Scanlines CRT
        self.scanline_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        for y in range(0, HEIGHT, 3):
            pygame.draw.line(self.scanline_surf, (0, 0, 0, 50), (0, y), (WIDTH, y), 1)
            
        # Parallax background setup
        self.stars_far = [(random.randint(0, WIDTH), random.randint(0, HEIGHT)) for _ in range(120)]
        self.stars_mid = [(random.randint(0, WIDTH), random.randint(0, HEIGHT)) for _ in range(80)]
        self.stars_near = [(random.randint(0, WIDTH), random.randint(0, HEIGHT)) for _ in range(40)]
        
        self.mountain_step_far = 120
        self.mountain_peaks_far = [random.randint(HEIGHT - 450, HEIGHT - 300) for _ in range(int(WIDTH * 3 // self.mountain_step_far) + 2)]
        
        self.mountain_step_near = 180
        self.mountain_peaks_near = [random.randint(HEIGHT - 350, HEIGHT - 200) for _ in range(int(WIDTH * 3 // self.mountain_step_near) + 2)]

        # Variáveis de sessão de jogo (serão inicializadas ao começar uma fase)
        self.space = None
        self.level_num = 1
        self.level = None
        self.player = None
        self.camera = None
        self.enemies = []
        self.bullets = []
        self.particles = []
        self.start_time = 0
        self.win_time = None
        self.won = False
        self.game_over = False

    def init_level(self, level_num):
        self.space = pymunk.Space()
        self.space.gravity = GRAVITY
        self.level_num = level_num
        self.camera = Camera()
        self.level = Level(self.space, level_num)
        self.bullets, self.enemies = [], [entities.Enemy(self.space, ex, ey) for ex, ey in self.level.enemy_spawns]
        self.particles = []
        self.player = Player(self.space, 100, HEIGHT - 150)
        self.camera.target = self.player
        self.start_time, self.win_time, self.won, self.game_over = pygame.time.get_ticks(), None, False, False
        for col1, col2 in [(COL_P_BULLET, COL_LEVEL), (COL_E_BULLET, COL_LEVEL), (COL_P_BULLET, COL_ENEMY),
                           (COL_E_BULLET, COL_PLAYER), (COL_P_BULLET, COL_HAZARD), (COL_E_BULLET, COL_HAZARD),
                           (COL_P_BULLET, COL_ICE), (COL_E_BULLET, COL_ICE), (COL_P_BULLET, COL_BOUNCY), 
                           (COL_E_BULLET, COL_BOUNCY)]:
            func = {(COL_P_BULLET, COL_ENEMY): self.bullet_hit_enemy, (COL_E_BULLET, COL_PLAYER): self.bullet_hit_player}.get((col1, col2), self.bullet_hit_level)
            self.space.on_collision(col1, col2, begin=func)
        self.space.on_collision(COL_PLAYER, COL_HAZARD, begin=self.player_hit_hazard)
        self.space.on_collision(COL_PLAYER, COL_ICE, begin=self.player_hit_ice, separate=self.player_leave_ice)

    def bullet_hit_level(self, arbiter, space, data):
        bullet = None
        if hasattr(arbiter.shapes[0], "bullet_ref") and arbiter.shapes[0].bullet_ref:
            bullet = arbiter.shapes[0].bullet_ref
        elif hasattr(arbiter.shapes[1], "bullet_ref") and arbiter.shapes[1].bullet_ref:
            bullet = arbiter.shapes[1].bullet_ref
            
        if bullet and bullet.active:
            from particles import spawn_particles
            color = NEON_CYAN if bullet.is_player else NEON_RED
            if arbiter.shapes[1].collision_type == COL_ICE:
                color = NEON_BLUE
            elif arbiter.shapes[1].collision_type == COL_BOUNCY:
                color = NEON_PURPLE
            elif arbiter.shapes[1].collision_type == COL_HAZARD:
                color = NEON_YELLOW
            
            spawn_particles(self.particles, bullet.body.position.x, bullet.body.position.y, color, count=6, min_speed=50, max_speed=180, size=3, life=0.3)
            bullet.destroy()
        return False

    def bullet_hit_enemy(self, arbiter, space, data):
        bullet = arbiter.shapes[0].bullet_ref if hasattr(arbiter.shapes[0], "bullet_ref") else None
        enemy = arbiter.shapes[1].enemy_ref if hasattr(arbiter.shapes[1], "enemy_ref") else None
        
        if bullet and bullet.active:
            from particles import spawn_particles
            spawn_particles(self.particles, bullet.body.position.x, bullet.body.position.y, NEON_RED, count=10, min_speed=80, max_speed=250, size=4, life=0.4)
            bullet.destroy()
            
        if enemy and enemy.active:
            enemy.take_damage()
            if enemy.health <= 0:
                from particles import spawn_particles
                spawn_particles(self.particles, enemy.body.position.x, enemy.body.position.y, NEON_RED, count=25, min_speed=100, max_speed=300, size=6, life=0.6)
        return False

    def bullet_hit_player(self, arbiter, space, data):
        bullet = arbiter.shapes[0].bullet_ref if hasattr(arbiter.shapes[0], "bullet_ref") else None
        player = arbiter.shapes[1].player_ref if hasattr(arbiter.shapes[1], "player_ref") else None
        
        if bullet and bullet.active:
            from particles import spawn_particles
            spawn_particles(self.particles, bullet.body.position.x, bullet.body.position.y, NEON_CYAN, count=10, min_speed=80, max_speed=250, size=4, life=0.4)
            bullet.destroy()
            
        if player and player.active:
            player.take_damage()
            if not player.active:
                from particles import spawn_particles
                spawn_particles(self.particles, player.body.position.x, player.body.position.y, (255, 255, 255), count=40, min_speed=120, max_speed=350, size=6, life=0.7)
                spawn_particles(self.particles, player.body.position.x, player.body.position.y, NEON_CYAN, count=20, min_speed=80, max_speed=200, size=4, life=0.5)
        return False

    def player_hit_hazard(self, arbiter, space, data):
        if self.player and self.player.active:
            from particles import spawn_particles
            spawn_particles(self.particles, self.player.body.position.x, self.player.body.position.y, (255, 255, 255), count=30, min_speed=120, max_speed=350, size=6, life=0.8)
            spawn_particles(self.particles, self.player.body.position.x, self.player.body.position.y, NEON_YELLOW, count=20, min_speed=80, max_speed=250, size=4, life=0.6)
            self.player.destroy()
        return False
        
    def player_hit_ice(self, arbiter, space, data):
        if self.player: self.player.ice_contacts = max(0, getattr(self.player, 'ice_contacts', 0) + 1)
        return True

    def player_leave_ice(self, arbiter, space, data):
        if self.player: self.player.ice_contacts = max(0, getattr(self.player, 'ice_contacts', 0) - 1)
        return True

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
                
            if self.state == 'MENU':
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        self.state = 'SELECTOR'
                    elif event.key == pygame.K_ESCAPE:
                        pygame.quit(); sys.exit()
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    mx, my = pygame.mouse.get_pos()
                    play_rect = pygame.Rect(WIDTH // 2 - 200, HEIGHT // 2, 400, 60)
                    exit_rect = pygame.Rect(WIDTH // 2 - 200, HEIGHT // 2 + 100, 400, 60)
                    if play_rect.collidepoint(mx, my):
                        self.state = 'SELECTOR'
                    elif exit_rect.collidepoint(mx, my):
                        pygame.quit(); sys.exit()
                        
            elif self.state == 'SELECTOR':
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.state = 'MENU'
                    elif event.key == pygame.K_1:
                        self.init_level(1)
                        self.state = 'PLAYING'
                    elif event.key == pygame.K_2:
                        self.init_level(2)
                        self.state = 'PLAYING'
                    elif event.key == pygame.K_3:
                        self.init_level(3)
                        self.state = 'PLAYING'
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    mx, my = pygame.mouse.get_pos()
                    card1 = pygame.Rect(WIDTH // 2 - 550, HEIGHT // 2 - 150, 320, 300)
                    card2 = pygame.Rect(WIDTH // 2 - 160, HEIGHT // 2 - 150, 320, 300)
                    card3 = pygame.Rect(WIDTH // 2 + 230, HEIGHT // 2 - 150, 320, 300)
                    if card1.collidepoint(mx, my):
                        self.init_level(1)
                        self.state = 'PLAYING'
                    elif card2.collidepoint(mx, my):
                        self.init_level(2)
                        self.state = 'PLAYING'
                    elif card3.collidepoint(mx, my):
                        self.init_level(3)
                        self.state = 'PLAYING'
                        
            elif self.state == 'PLAYING':
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        self.reset_game()
                    elif event.key == pygame.K_ESCAPE:
                        self.state = 'SELECTOR'
                    elif event.key == pygame.K_RETURN and self.won and self.level_num < 3:
                        self.init_level(self.level_num + 1)

    def reset_game(self):
        if self.space:
            for s in list(self.space.shapes): self.space.remove(s)
            for b in list(self.space.bodies): self.space.remove(b)
        self.init_level(self.level_num)

    def update(self, dt):
        if self.state == 'MENU' or self.state == 'SELECTOR':
            self.menu_time += dt
            return
            
        # Estado PLAYING
        if self.player.active:
            if self.player.body.position.y > HEIGHT + 200: 
                self.player.destroy()
            elif not self.won:
                px = self.player.body.position.x
                py = self.player.body.position.y
                if (WIDTH // 2 - 45 < px < WIDTH // 2 + 45) and (self.level.goal_y - 90 < py < self.level.goal_y):
                    self.won, self.win_time = True, pygame.time.get_ticks()
        elif not self.game_over:
            self.game_over = True
        
        mx, my = pygame.mouse.get_pos()
        ox, oy = self.camera.get_offset()
        
        space_down = pygame.key.get_pressed()[pygame.K_SPACE] and not self.won and self.player.active
        self.player.update(dt, 1.0, (mx + ox, my + oy), space_down)
        
        if pygame.mouse.get_pressed()[0] and not self.won and self.player.active:
            self.player.shoot(self.bullets, self.particles)
            
        ts = 0.2 if self.player.slow_motion_active else 1.0
        if self.player.active:
            for e in self.enemies: 
                e.update(dt, ts, self.player.body.position, self.bullets, self.particles)
        self.enemies = [e for e in self.enemies if e.active]
        
        for b in self.bullets: 
            b.update(dt, ts)
        self.bullets = [b for b in self.bullets if b.active]
        
        for p in self.particles:
            p.update(dt, ts)
        self.particles = [p for p in self.particles if p.active]
        
        for _ in range(PHYSICS_SUBSTEPS): 
            self.space.step((dt * ts) / PHYSICS_SUBSTEPS)
        self.camera.update()

    def draw_parallax(self, ox, oy):
        # Estrelas distantes
        for x, y in self.stars_far:
            px = int((x - ox * 0.02) % WIDTH)
            py = int((y - oy * 0.02) % HEIGHT)
            pygame.draw.rect(self.screen, (100, 100, 120), pygame.Rect(px, py, 1, 1))
            
        # Estrelas intermediárias
        for x, y in self.stars_mid:
            px = int((x - ox * 0.07) % WIDTH)
            py = int((y - oy * 0.07) % HEIGHT)
            pygame.draw.rect(self.screen, (140, 100, 180), pygame.Rect(px, py, 2, 2))
            
        # Estrelas próximas
        for x, y in self.stars_near:
            px = int((x - ox * 0.15) % WIDTH)
            py = int((y - oy * 0.15) % HEIGHT)
            pygame.draw.rect(self.screen, (180, 220, 255), pygame.Rect(px, py, 3, 3))

        # Montanhas distantes
        points_far = []
        offset_x_far = (ox * 0.04) % self.mountain_step_far
        for i, y in enumerate(self.mountain_peaks_far):
            px = int(i * self.mountain_step_far - offset_x_far - WIDTH)
            py = int(y - oy * 0.04)
            points_far.append((px, py))
        if len(points_far) >= 2:
            pygame.draw.lines(self.screen, (60, 30, 90), False, points_far, 2)
            
        # Montanhas próximas
        points_near = []
        offset_x_near = (ox * 0.09) % self.mountain_step_near
        for i, y in enumerate(self.mountain_peaks_near):
            px = int(i * self.mountain_step_near - offset_x_near - WIDTH)
            py = int(y - oy * 0.09)
            points_near.append((px, py))
        if len(points_near) >= 2:
            pygame.draw.lines(self.screen, (40, 70, 120), False, points_near, 2)

    def draw_card(self, rect, title, subtitle, info1, info2, desc, theme_color, hovered):
        draw_rect = rect.copy()
        if hovered:
            draw_rect = draw_rect.move(0, -15)
            pygame.draw.rect(self.screen, theme_color, draw_rect, 2)
            pygame.draw.rect(self.screen, theme_color, draw_rect.inflate(8, 8), 1)
            text_color = theme_color
        else:
            pygame.draw.rect(self.screen, (100, 100, 100), draw_rect, 1)
            text_color = (200, 200, 200)
            
        pygame.draw.rect(self.screen, (10, 10, 15), draw_rect.inflate(-2, -2))
        
        t1 = self.font_medium.render(title, True, text_color)
        t2 = self.font_small.render(subtitle, True, (255, 255, 255) if hovered else (150, 150, 150))
        i1 = self.font_small.render(info1, True, text_color)
        
        self.screen.blit(t1, (draw_rect.centerx - t1.get_width() // 2, draw_rect.y + 40))
        self.screen.blit(t2, (draw_rect.centerx - t2.get_width() // 2, draw_rect.y + 80))
        
        pygame.draw.line(self.screen, text_color if hovered else (60, 60, 60), 
                         (draw_rect.x + 30, draw_rect.y + 130), (draw_rect.right - 30, draw_rect.y + 130), 1)
        
        if info2:
            i2 = self.font_small.render(info2, True, text_color)
            self.screen.blit(i1, (draw_rect.centerx - i1.get_width() // 2, draw_rect.y + 180))
            self.screen.blit(i2, (draw_rect.centerx - i2.get_width() // 2, draw_rect.y + 220))
        else:
            self.screen.blit(i1, (draw_rect.centerx - i1.get_width() // 2, draw_rect.y + 200))
        
        desc_surf = self.font_small.render(desc, True, (255, 255, 255) if hovered else (140, 140, 140))
        self.screen.blit(desc_surf, (draw_rect.centerx - desc_surf.get_width() // 2, draw_rect.bottom - 50))

    def draw(self):
        self.screen.blit(self.fade_surf, (0, 0))
        
        if self.state == 'MENU':
            ox = self.menu_time * 60
            oy = math.sin(self.menu_time * 0.15) * 80
            self.draw_parallax(ox, oy)
            
            title_text = "Shooter Climber"
            tw = self.font_title.size(title_text)[0]
            self.screen.blit(self.font_title.render(title_text, True, (255, 255, 255)), (WIDTH // 2 - tw // 2, HEIGHT // 3 - 60))
            
            mx, my = pygame.mouse.get_pos()
            play_rect = pygame.Rect(WIDTH // 2 - 200, HEIGHT // 2, 400, 60)
            exit_rect = pygame.Rect(WIDTH // 2 - 200, HEIGHT // 2 + 100, 400, 60)
            
            play_hover = play_rect.collidepoint(mx, my)
            exit_hover = exit_rect.collidepoint(mx, my)
            
            if play_hover:
                pygame.draw.rect(self.screen, NEON_CYAN, play_rect, 2)
                pygame.draw.rect(self.screen, NEON_CYAN, play_rect.inflate(8, 8), 1)
                text_play = self.font_medium.render("JOGAR", True, NEON_CYAN)
            else:
                pygame.draw.rect(self.screen, (100, 100, 100), play_rect, 1)
                text_play = self.font_medium.render("JOGAR", True, (180, 180, 180))
            self.screen.blit(text_play, (play_rect.centerx - text_play.get_width() // 2, play_rect.centery - text_play.get_height() // 2))
            
            if exit_hover:
                pygame.draw.rect(self.screen, NEON_RED, exit_rect, 2)
                pygame.draw.rect(self.screen, NEON_RED, exit_rect.inflate(8, 8), 1)
                text_exit = self.font_medium.render("SAIR", True, NEON_RED)
            else:
                pygame.draw.rect(self.screen, (100, 100, 100), exit_rect, 1)
                text_exit = self.font_medium.render("SAIR", True, (180, 180, 180))
            self.screen.blit(text_exit, (exit_rect.centerx - text_exit.get_width() // 2, exit_rect.centery - text_exit.get_height() // 2))

            
        elif self.state == 'SELECTOR':
            ox = self.menu_time * 60
            oy = math.sin(self.menu_time * 0.15) * 80
            self.draw_parallax(ox, oy)
            
            sel_text = "SELECIONE A FASE"
            stw = self.font_large.size(sel_text)[0]
            self.screen.blit(self.font_large.render(sel_text, True, NEON_CYAN), (WIDTH // 2 - stw // 2, 80))
            
            mx, my = pygame.mouse.get_pos()
            card1 = pygame.Rect(WIDTH // 2 - 550, HEIGHT // 2 - 150, 320, 300)
            card2 = pygame.Rect(WIDTH // 2 - 160, HEIGHT // 2 - 150, 320, 300)
            card3 = pygame.Rect(WIDTH // 2 + 230, HEIGHT // 2 - 150, 320, 300)
            
            hover1 = card1.collidepoint(mx, my)
            hover2 = card2.collidepoint(mx, my)
            hover3 = card3.collidepoint(mx, my)
            
            self.draw_card(card1, "FASE 1", "TUTORIAL", "Dificuldade: FÁCIL", "", "", NEON_CYAN, hover1)
            self.draw_card(card2, "FASE 2", "GLACIAÇÃO", "Dificuldade: MÉDIO", "", "", NEON_BLUE, hover2)
            self.draw_card(card3, "FASE 3", "INFERNO", "Dificuldade: DIFÍCIL", "", "", NEON_RED, hover3)
            
            back_inst = self.font_small.render("Pressione ESC para voltar ao Menu Principal", True, (120, 120, 120))
            self.screen.blit(back_inst, (WIDTH // 2 - back_inst.get_width() // 2, HEIGHT - 80))
            
        elif self.state == 'PLAYING':
            ox, oy = self.camera.get_offset()
            self.draw_parallax(ox, oy)
            
            if self.player.slow_motion_active:
                for lx in range(0, WIDTH, 80): 
                    pygame.draw.line(self.screen, (0, 80, 120), (lx, 0), (lx, HEIGHT), 1)
                for ly in range(0, HEIGHT, 80): 
                    pygame.draw.line(self.screen, (0, 80, 120), (0, ly), (WIDTH, ly), 1)
                    
            self.level.draw(self.screen, (ox, oy))
            for e in self.enemies: 
                e.draw(self.screen, (ox, oy))
            for b in self.bullets: 
                b.draw(self.screen, (ox, oy))
            for p in self.particles:
                p.draw(self.screen, (ox, oy))
            self.player.draw(self.screen, (ox, oy))
            
            self.screen.blit(self.font_small.render(f"FPS: {int(self.clock.get_fps())}", True, (255, 255, 255)), (10, 10))
            self.screen.blit(self.font_small.render(f"FASE {self.level_num}", True, NEON_CYAN), (10, 35))
            
            if self.won or self.game_over:
                t_surf = self.font_large.render("VITÓRIA!" if self.won else "FIM DE JOGO", True, (255, 255, 255))
                self.screen.blit(t_surf, (WIDTH // 2 - t_surf.get_width() // 2, HEIGHT // 2 - 100))
                
                if self.won:
                    s_surf = self.font_medium.render("Você chegou no topo da torre!", True, NEON_GREEN)
                    self.screen.blit(s_surf, (WIDTH // 2 - s_surf.get_width() // 2, HEIGHT // 2 - 30))
                    
                    opt1 = self.font_small.render("Pressione R para reiniciar esta fase", True, (200, 200, 200))
                    opt2 = self.font_small.render("Pressione ESC para voltar ao seletor de fases", True, (200, 200, 200))
                    self.screen.blit(opt1, (WIDTH // 2 - opt1.get_width() // 2, HEIGHT // 2 + 30))
                    self.screen.blit(opt2, (WIDTH // 2 - opt2.get_width() // 2, HEIGHT // 2 + 70))
                    
                    if self.level_num < 3:
                        opt3 = self.font_medium.render("Pressione ENTER para a PRÓXIMA FASE", True, NEON_YELLOW)
                        self.screen.blit(opt3, (WIDTH // 2 - opt3.get_width() // 2, HEIGHT // 2 + 130))
                else:
                    s_surf = self.font_medium.render("Você caiu no abismo.", True, NEON_RED)
                    self.screen.blit(s_surf, (WIDTH // 2 - s_surf.get_width() // 2, HEIGHT // 2 - 30))
                    
                    opt1 = self.font_small.render("Pressione R para tentar novamente", True, (200, 200, 200))
                    opt2 = self.font_small.render("Pressione ESC para voltar ao seletor de fases", True, (200, 200, 200))
                    self.screen.blit(opt1, (WIDTH // 2 - opt1.get_width() // 2, HEIGHT // 2 + 30))
                    self.screen.blit(opt2, (WIDTH // 2 - opt2.get_width() // 2, HEIGHT // 2 + 70))
                    
        self.screen.blit(self.scanline_surf, (0, 0))
        pygame.display.flip()

    def run(self):
        while True:
            dt = min(self.clock.tick(FPS) / 1000.0, 0.1)
            self.handle_events()
            self.update(dt)
            self.draw()

if __name__ == "__main__":
    Game().run()
