import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning, message=".*pkg_resources.*")

import pygame, sys, random
from pygame.math import Vector2

class POWERUP:
    def __init__(self, powerup_type):
        self.type = powerup_type
        self.randomize()
        
    def randomize(self):
        self.x = random.randint(0, cell_number - 1)
        self.y = random.randint(0, cell_number - 1)
        self.pos = Vector2(self.x, self.y)
        
    def draw_powerup(self):
        powerup_rect = pygame.Rect(int(self.pos.x * cell_size), int(self.pos.y * cell_size), cell_size, cell_size)
        if self.type == 'speed':
            pygame.draw.rect(screen, (0, 255, 0), powerup_rect)
            text = game_font.render('S', True, (255, 255, 255))
            text_rect = text.get_rect(center=powerup_rect.center)
            screen.blit(text, text_rect)
        elif self.type == 'slow':
            pygame.draw.rect(screen, (255, 0, 255), powerup_rect)
            text = game_font.render('L', True, (255, 255, 255))
            text_rect = text.get_rect(center=powerup_rect.center)
            screen.blit(text, text_rect)
        elif self.type == 'invincible':
            pygame.draw.rect(screen, (255, 215, 0), powerup_rect)
            text = game_font.render('I', True, (0, 0, 0))
            text_rect = text.get_rect(center=powerup_rect.center)
            screen.blit(text, text_rect)
        elif self.type == 'ghost':
            pygame.draw.rect(screen, (100, 100, 255), powerup_rect)
            text = game_font.render('G', True, (255, 255, 255))
            text_rect = text.get_rect(center=powerup_rect.center)
            screen.blit(text, text_rect)

class SCORE_EFFECT:
    def __init__(self, x, y, score):
        self.x = x
        self.y = y
        self.score = score
        self.lifetime = 60
        self.alpha = 255
        
    def update(self):
        self.lifetime -= 1
        self.y -= 1
        self.alpha = int(255 * (self.lifetime / 60))
        
    def draw(self):
        text = game_font.render('+' + str(self.score), True, (255, 215, 0))
        text.set_alpha(self.alpha)
        text_rect = text.get_rect(center=(self.x, self.y))
        screen.blit(text, text_rect)

class SNAKE:
    def __init__(self):
        self.body = [Vector2(5, 10), Vector2(4, 10), Vector2(3, 10)]
        self.direction = Vector2(0, 0)
        self.new_block = False
        self.base_speed = 150
        self.current_speed = 150

        self.head_up = pygame.image.load('Graphics/head_up.png').convert_alpha()
        self.head_down = pygame.image.load('Graphics/head_down.png').convert_alpha()
        self.head_right = pygame.image.load('Graphics/head_right.png').convert_alpha()
        self.head_left = pygame.image.load('Graphics/head_left.png').convert_alpha()
        
        self.tail_up = pygame.image.load('Graphics/tail_up.png').convert_alpha()
        self.tail_down = pygame.image.load('Graphics/tail_down.png').convert_alpha()
        self.tail_right = pygame.image.load('Graphics/tail_right.png').convert_alpha()
        self.tail_left = pygame.image.load('Graphics/tail_left.png').convert_alpha()

        self.body_vertical = pygame.image.load('Graphics/body_vertical.png').convert_alpha()
        self.body_horizontal = pygame.image.load('Graphics/body_horizontal.png').convert_alpha()

        self.body_tr = pygame.image.load('Graphics/body_tr.png').convert_alpha()
        self.body_tl = pygame.image.load('Graphics/body_tl.png').convert_alpha()
        self.body_br = pygame.image.load('Graphics/body_br.png').convert_alpha()
        self.body_bl = pygame.image.load('Graphics/body_bl.png').convert_alpha()
        self.crunch_sound = pygame.mixer.Sound('Sound/crunch.wav')

    def draw_snake(self, invincible=False, ghost=False):
        self.update_head_graphics()
        self.update_tail_graphics()

        for index, block in enumerate(self.body):
            x_pos = int(block.x * cell_size)
            y_pos = int(block.y * cell_size)
            block_rect = pygame.Rect(x_pos, y_pos, cell_size, cell_size)

            if invincible:
                temp_surface = pygame.Surface((cell_size, cell_size), pygame.SRCALPHA)
                temp_surface.fill((255, 215, 0, 100))
                screen.blit(temp_surface, block_rect)
            elif ghost:
                temp_surface = pygame.Surface((cell_size, cell_size), pygame.SRCALPHA)
                temp_surface.fill((100, 100, 255, 80))
                screen.blit(temp_surface, block_rect)

            if index == 0:
                screen.blit(self.head, block_rect)
            elif index == len(self.body) - 1:
                screen.blit(self.tail, block_rect)
            else:
                previous_block = self.body[index + 1] - block
                next_block = self.body[index - 1] - block
                if previous_block.x == next_block.x:
                    screen.blit(self.body_vertical, block_rect)
                elif previous_block.y == next_block.y:
                    screen.blit(self.body_horizontal, block_rect)
                else:
                    if previous_block.x == -1 and next_block.y == -1 or previous_block.y == -1 and next_block.x == -1:
                        screen.blit(self.body_tl, block_rect)
                    elif previous_block.x == -1 and next_block.y == 1 or previous_block.y == 1 and next_block.x == -1:
                        screen.blit(self.body_bl, block_rect)
                    elif previous_block.x == 1 and next_block.y == -1 or previous_block.y == -1 and next_block.x == 1:
                        screen.blit(self.body_tr, block_rect)
                    elif previous_block.x == 1 and next_block.y == 1 or previous_block.y == 1 and next_block.x == 1:
                        screen.blit(self.body_br, block_rect)

    def update_head_graphics(self):
        head_relation = self.body[1] - self.body[0]
        if head_relation == Vector2(1, 0): self.head = self.head_left
        elif head_relation == Vector2(-1, 0): self.head = self.head_right
        elif head_relation == Vector2(0, 1): self.head = self.head_up
        elif head_relation == Vector2(0, -1): self.head = self.head_down

    def update_tail_graphics(self):
        tail_relation = self.body[-2] - self.body[-1]
        if tail_relation == Vector2(1, 0): self.tail = self.tail_left
        elif tail_relation == Vector2(-1, 0): self.tail = self.tail_right
        elif tail_relation == Vector2(0, 1): self.tail = self.tail_up
        elif tail_relation == Vector2(0, -1): self.tail = self.tail_down

    def move_snake(self):
        if self.new_block == True:
            body_copy = self.body[:]
            body_copy.insert(0, body_copy[0] + self.direction)
            self.body = body_copy[:]
            self.new_block = False
        else:
            body_copy = self.body[:-1]
            body_copy.insert(0, body_copy[0] + self.direction)
            self.body = body_copy[:]

    def add_block(self):
        self.new_block = True

    def play_crunch_sound(self):
        self.crunch_sound.play()

    def reset(self):
        self.body = [Vector2(5, 10), Vector2(4, 10), Vector2(3, 10)]
        self.direction = Vector2(0, 0)
        self.current_speed = self.base_speed

class FRUIT:
    def __init__(self):
        self.randomize()
        self.points = 10

    def draw_fruit(self):
        fruit_rect = pygame.Rect(int(self.pos.x * cell_size), int(self.pos.y * cell_size), cell_size, cell_size)
        screen.blit(apple, fruit_rect)

    def randomize(self):
        self.x = random.randint(0, cell_number - 1)
        self.y = random.randint(0, cell_number - 1)
        self.pos = Vector2(self.x, self.y)
        if random.random() < 0.2:
            self.points = 20
        else:
            self.points = 10

class OBSTACLE:
    def __init__(self, x, y):
        self.pos = Vector2(x, y)
        
    def draw_obstacle(self):
        obstacle_rect = pygame.Rect(int(self.pos.x * cell_size), int(self.pos.y * cell_size), cell_size, cell_size)
        pygame.draw.rect(screen, (139, 69, 19), obstacle_rect)

class MAIN:
    def __init__(self):
        self.snake = SNAKE()
        self.fruit = FRUIT()
        self.powerups = []
        self.powerup_timer = 0
        self.powerup_effect_timer = 0
        self.active_powerup = None
        self.score_effects = []
        self.score = 0
        self.lives = 3
        self.level = 1
        self.level_apple_goal = {1: 5, 2: 8, 3: 12}
        self.apples_eaten = 0
        self.obstacles = []
        self.game_over = False
        self.paused = False
        
        self.control_mode = 'arrow'
        self.custom_keys = {
            'up': pygame.K_UP,
            'down': pygame.K_DOWN,
            'left': pygame.K_LEFT,
            'right': pygame.K_RIGHT
        }
        
        self.invincible = False
        self.ghost = False
        self.wall_wrap = False
        
        self.setup_level()

    def setup_level(self):
        self.apples_eaten = 0
        self.snake.reset()
        self.obstacles = []
        self.powerups = []
        self.active_powerup = None
        self.powerup_effect_timer = 0
        self.invincible = False
        self.ghost = False
        
        if self.level == 1:
            self.wall_wrap = False
        elif self.level == 2:
            self.wall_wrap = True
        elif self.level == 3:
            self.wall_wrap = False
            for i in range(8, 12):
                for j in range(5, 15):
                    self.obstacles.append(OBSTACLE(i, j))

    def update(self):
        if self.game_over or self.paused:
            return
            
        if self.snake.direction != Vector2(0, 0):
            self.snake.move_snake()
            self.check_collision()
            self.check_fail()
        
        self.update_powerups()
        self.update_score_effects()
        
        self.powerup_timer += 1
        if self.powerup_timer >= 300 and len(self.powerups) < 2:
            powerup_types = ['speed', 'slow', 'invincible', 'ghost']
            new_powerup = POWERUP(random.choice(powerup_types))
            while new_powerup.pos in self.snake.body or new_powerup.pos == self.fruit.pos:
                new_powerup.randomize()
            self.powerups.append(new_powerup)
            self.powerup_timer = 0

    def draw_elements(self):
        self.draw_grass()
        
        for obstacle in self.obstacles:
            obstacle.draw_obstacle()
            
        self.fruit.draw_fruit()
        self.snake.draw_snake(self.invincible, self.ghost)
        
        for powerup in self.powerups:
            powerup.draw_powerup()
            
        for effect in self.score_effects:
            effect.draw()
            
        self.draw_score()
        self.draw_lives()
        self.draw_level()
        self.draw_active_powerup()
        
        if self.game_over:
            self.draw_game_over()
        elif self.paused:
            self.draw_paused()

    def check_collision(self):
        if self.fruit.pos == self.snake.body[0]:
            self.apples_eaten += 1
            self.score += self.fruit.points
            effect_x = int(self.fruit.pos.x * cell_size + cell_size / 2)
            effect_y = int(self.fruit.pos.y * cell_size + cell_size / 2)
            self.score_effects.append(SCORE_EFFECT(effect_x, effect_y, self.fruit.points))
            self.fruit.randomize()
            self.snake.add_block()
            self.snake.play_crunch_sound()
            
            for block in self.snake.body[1:]:
                if block == self.fruit.pos:
                    self.fruit.randomize()
                    
            if self.apples_eaten >= self.level_apple_goal.get(self.level, 10):
                self.next_level()

        for i in range(len(self.powerups) - 1, -1, -1):
            if self.powerups[i].pos == self.snake.body[0]:
                self.activate_powerup(self.powerups[i].type)
                del self.powerups[i]

        for block in self.snake.body[1:]:
            if block == self.fruit.pos:
                self.fruit.randomize()

    def activate_powerup(self, powerup_type):
        self.active_powerup = powerup_type
        self.powerup_effect_timer = 300
        
        if powerup_type == 'speed':
            self.snake.current_speed = 75
            self.update_game_speed()
        elif powerup_type == 'slow':
            self.snake.current_speed = 250
            self.update_game_speed()
        elif powerup_type == 'invincible':
            self.invincible = True
        elif powerup_type == 'ghost':
            self.ghost = True

    def update_powerups(self):
        if self.active_powerup:
            self.powerup_effect_timer -= 1
            if self.powerup_effect_timer <= 0:
                self.deactivate_powerup()

    def deactivate_powerup(self):
        self.active_powerup = None
        self.snake.current_speed = self.snake.base_speed
        self.update_game_speed()
        self.invincible = False
        self.ghost = False

    def update_game_speed(self):
        global SCREEN_UPDATE
        pygame.time.set_timer(SCREEN_UPDATE, self.snake.current_speed)

    def check_fail(self):
        head = self.snake.body[0]
        
        if self.ghost:
            if not 0 <= head.x < cell_number:
                if self.wall_wrap:
                    if head.x < 0:
                        self.snake.body[0].x = cell_number - 1
                    elif head.x >= cell_number:
                        self.snake.body[0].x = 0
                else:
                    if head.x < 0:
                        self.snake.body[0].x = cell_number - 1
                    elif head.x >= cell_number:
                        self.snake.body[0].x = 0
            if not 0 <= head.y < cell_number:
                if self.wall_wrap:
                    if head.y < 0:
                        self.snake.body[0].y = cell_number - 1
                    elif head.y >= cell_number:
                        self.snake.body[0].y = 0
                else:
                    if head.y < 0:
                        self.snake.body[0].y = cell_number - 1
                    elif head.y >= cell_number:
                        self.snake.body[0].y = 0
            return
            
        if not 0 <= head.x < cell_number or not 0 <= head.y < cell_number:
            if self.wall_wrap:
                if head.x < 0:
                    self.snake.body[0].x = cell_number - 1
                elif head.x >= cell_number:
                    self.snake.body[0].x = 0
                if head.y < 0:
                    self.snake.body[0].y = cell_number - 1
                elif head.y >= cell_number:
                    self.snake.body[0].y = 0
            else:
                if not self.invincible:
                    self.take_damage()
                else:
                    if head.x < 0:
                        self.snake.body[0].x = cell_number - 1
                    elif head.x >= cell_number:
                        self.snake.body[0].x = 0
                    if head.y < 0:
                        self.snake.body[0].y = cell_number - 1
                    elif head.y >= cell_number:
                        self.snake.body[0].y = 0

        for obstacle in self.obstacles:
            if head == obstacle.pos:
                if not self.invincible:
                    self.take_damage()
                return

        for block in self.snake.body[1:]:
            if block == head:
                if not self.invincible:
                    self.take_damage()
                return

    def take_damage(self):
        self.lives -= 1
        if self.lives <= 0:
            self.game_over = True
        else:
            self.snake.reset()
            self.deactivate_powerup()

    def next_level(self):
        self.level += 1
        if self.level > 3:
            self.level = 1
            self.score += 100
        self.setup_level()

    def update_score_effects(self):
        for i in range(len(self.score_effects) - 1, -1, -1):
            self.score_effects[i].update()
            if self.score_effects[i].lifetime <= 0:
                del self.score_effects[i]

    def draw_grass(self):
        grass_color = (167, 209, 61)
        for row in range(cell_number):
            if row % 2 == 0: 
                for col in range(cell_number):
                    if col % 2 == 0:
                        grass_rect = pygame.Rect(col * cell_size, row * cell_size, cell_size, cell_size)
                        pygame.draw.rect(screen, grass_color, grass_rect)
            else:
                for col in range(cell_number):
                    if col % 2 != 0:
                        grass_rect = pygame.Rect(col * cell_size, row * cell_size, cell_size, cell_size)
                        pygame.draw.rect(screen, grass_color, grass_rect)            

    def draw_score(self):
        score_text = str(self.score)
        score_surface = game_font.render(score_text, True, (56, 74, 12))
        score_x = int(cell_size * cell_number - 60)
        score_y = int(cell_size * cell_number - 40)
        score_rect = score_surface.get_rect(center=(score_x, score_y))
        apple_rect = apple.get_rect(midright=(score_rect.left, score_rect.centery))
        bg_rect = pygame.Rect(apple_rect.left, apple_rect.top, apple_rect.width + score_rect.width + 6, apple_rect.height)

        pygame.draw.rect(screen, (167, 209, 61), bg_rect)
        screen.blit(score_surface, score_rect)
        screen.blit(apple, apple_rect)
        pygame.draw.rect(screen, (56, 74, 12), bg_rect, 2)

    def draw_lives(self):
        lives_text = f'Lives: {self.lives}'
        lives_surface = game_font.render(lives_text, True, (255, 0, 0))
        lives_rect = lives_surface.get_rect(topleft=(10, 10))
        screen.blit(lives_surface, lives_rect)
        
        for i in range(self.lives):
            heart_x = 10 + i * 25
            heart_y = 45
            pygame.draw.circle(screen, (255, 0, 0), (heart_x, heart_y), 8)
            pygame.draw.circle(screen, (200, 0, 0), (heart_x - 5, heart_y - 3), 5)
            pygame.draw.circle(screen, (200, 0, 0), (heart_x + 5, heart_y - 3), 5)

    def draw_level(self):
        level_text = f'Level {self.level} ({self.apples_eaten}/{self.level_apple_goal.get(self.level, 10)})'
        level_surface = game_font.render(level_text, True, (56, 74, 12))
        level_rect = level_surface.get_rect(topright=(cell_size * cell_number - 10, 10))
        screen.blit(level_surface, level_rect)

    def draw_active_powerup(self):
        if self.active_powerup:
            powerup_names = {
                'speed': 'SPEED',
                'slow': 'SLOW',
                'invincible': 'INVINCIBLE',
                'ghost': 'GHOST'
            }
            time_left = (self.powerup_effect_timer + 59) // 60
            text = f'{powerup_names[self.active_powerup]}: {time_left}s'
            text_surface = game_font.render(text, True, (255, 215, 0))
            text_rect = text_surface.get_rect(midtop=(cell_size * cell_number // 2, 10))
            screen.blit(text_surface, text_rect)

    def draw_game_over(self):
        overlay = pygame.Surface((cell_number * cell_size, cell_number * cell_size))
        overlay.fill((0, 0, 0))
        overlay.set_alpha(150)
        screen.blit(overlay, (0, 0))
        
        game_over_text = 'GAME OVER - Press R to restart'
        game_over_surface = game_font.render(game_over_text, True, (255, 255, 255))
        game_over_rect = game_over_surface.get_rect(center=(cell_size * cell_number // 2, cell_size * cell_number // 2 - 30))
        screen.blit(game_over_surface, game_over_rect)
        
        score_text = f'Final Score: {self.score}'
        score_surface = game_font.render(score_text, True, (255, 255, 255))
        score_rect = score_surface.get_rect(center=(cell_size * cell_number // 2, cell_size * cell_number // 2 + 20))
        screen.blit(score_surface, score_rect)

    def draw_paused(self):
        overlay = pygame.Surface((cell_number * cell_size, cell_number * cell_size))
        overlay.fill((0, 0, 0))
        overlay.set_alpha(120)
        screen.blit(overlay, (0, 0))
        
        paused_text = 'PAUSED - Press P to resume'
        paused_surface = game_font.render(paused_text, True, (255, 255, 255))
        paused_rect = paused_surface.get_rect(center=(cell_size * cell_number // 2, cell_size * cell_number // 2))
        screen.blit(paused_surface, paused_rect)

    def restart_game(self):
        self.score = 0
        self.lives = 3
        self.level = 1
        self.game_over = False
        self.paused = False
        self.snake.reset()
        self.fruit.randomize()
        self.powerups = []
        self.score_effects = []
        self.deactivate_powerup()
        self.setup_level()

pygame.mixer.pre_init(44100, -16, 2, 512)
pygame.init()
cell_size = 40
cell_number = 20
screen = pygame.display.set_mode((cell_number * cell_size, cell_number * cell_size))
clock = pygame.time.Clock()
apple = pygame.image.load('Graphics/apple.png').convert_alpha()
game_font = pygame.font.Font('Font/PoetsenOne-Regular.ttf', 25)

SCREEN_UPDATE = pygame.USEREVENT
pygame.time.set_timer(SCREEN_UPDATE, 150)

main_game = MAIN()

waiting_for_key = None
key_config_mode = False

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == SCREEN_UPDATE:
            main_game.update()
        if event.type == pygame.KEYDOWN:
            if key_config_mode:
                if waiting_for_key:
                    main_game.custom_keys[waiting_for_key] = event.key
                    waiting_for_key = None
                    key_config_mode = False
                continue
                
            if event.key == pygame.K_r and main_game.game_over:
                main_game.restart_game()
                pygame.time.set_timer(SCREEN_UPDATE, 150)
                
            if event.key == pygame.K_p:
                main_game.paused = not main_game.paused
                
            if event.key == pygame.K_c:
                if main_game.control_mode == 'arrow':
                    main_game.control_mode = 'wasd'
                else:
                    main_game.control_mode = 'arrow'
                    
            if event.key == pygame.K_o:
                key_config_mode = True
                waiting_for_key = 'up'
                
            if not main_game.game_over and not main_game.paused:
                if main_game.control_mode == 'arrow':
                    if event.key == pygame.K_UP:
                        if main_game.snake.direction.y != 1:
                            main_game.snake.direction = Vector2(0, -1)
                    if event.key == pygame.K_RIGHT:
                        if main_game.snake.direction.x != -1:
                            main_game.snake.direction = Vector2(1, 0)
                    if event.key == pygame.K_DOWN:
                        if main_game.snake.direction.y != -1:
                            main_game.snake.direction = Vector2(0, 1)
                    if event.key == pygame.K_LEFT:
                        if main_game.snake.direction.x != 1:
                            main_game.snake.direction = Vector2(-1, 0)
                elif main_game.control_mode == 'wasd':
                    if event.key == pygame.K_w:
                        if main_game.snake.direction.y != 1:
                            main_game.snake.direction = Vector2(0, -1)
                    if event.key == pygame.K_d:
                        if main_game.snake.direction.x != -1:
                            main_game.snake.direction = Vector2(1, 0)
                    if event.key == pygame.K_s:
                        if main_game.snake.direction.y != -1:
                            main_game.snake.direction = Vector2(0, 1)
                    if event.key == pygame.K_a:
                        if main_game.snake.direction.x != 1:
                            main_game.snake.direction = Vector2(-1, 0)
                else:
                    if event.key == main_game.custom_keys['up']:
                        if main_game.snake.direction.y != 1:
                            main_game.snake.direction = Vector2(0, -1)
                    if event.key == main_game.custom_keys['right']:
                        if main_game.snake.direction.x != -1:
                            main_game.snake.direction = Vector2(1, 0)
                    if event.key == main_game.custom_keys['down']:
                        if main_game.snake.direction.y != -1:
                            main_game.snake.direction = Vector2(0, 1)
                    if event.key == main_game.custom_keys['left']:
                        if main_game.snake.direction.x != 1:
                            main_game.snake.direction = Vector2(-1, 0)

    screen.fill((175, 215, 70))
    main_game.draw_elements()
    
    if key_config_mode:
        config_text = f'Press key for: {waiting_for_key}' if waiting_for_key else 'Key configured!'
        config_surface = game_font.render(config_text, True, (255, 255, 255))
        config_rect = config_surface.get_rect(center=(cell_size * cell_number // 2, cell_size * cell_number // 2))
        pygame.draw.rect(screen, (0, 0, 0), config_rect.inflate(20, 10))
        screen.blit(config_surface, config_rect)
    
    pygame.display.update()
    clock.tick(60)
