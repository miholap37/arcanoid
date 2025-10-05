import pygame
import sys
import math

# Инициализация
pygame.init()
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Арканоид с сердечком")

# Функции для создания чистых звуков
def create_ultra_clean_bounce():
    """Ультра-чистый звук удара"""
    samples = []
    for i in range(1500):
        amp = 1.0 - (i / 1500) ** 2
        freq = 400
        sample = int(127 + 80 * amp * math.sin(2 * math.pi * freq * i / 44100))
        samples.append(max(0, min(255, sample)))
    return pygame.mixer.Sound(buffer=bytes(samples))

def create_ultra_clean_break():
    """Ультра-чистый звук разрушения"""
    samples = []
    for i in range(2000):
        amp = 1.0 - (i / 2000) ** 1.5
        freq = 900
        sample = int(127 + 85 * amp * math.sin(2 * math.pi * freq * i / 44100))
        samples.append(max(0, min(255, sample)))
    return pygame.mixer.Sound(buffer=bytes(samples))

def create_calm_victory_sound():
    """Спокойный и мелодичный победный звук (5+ секунд)"""
    samples = []
    sample_rate = 44100
    
    # Медленная и красивая победная мелодия
    notes = [
        (523, 600),   # C5 - длинная нота
        (587, 400),   # D5
        (659, 800),   # E5 - еще длиннее
        (698, 400),   # F5
        (784, 1000),  # G5 - самая длинная нота
        (880, 600),   # A5
        (784, 400),   # G5
        (659, 1200),  # E5 - очень протяжная
        (523, 600),   # C5 - возвращение к началу
        (392, 800)    # G4 - низкая нота для завершения
    ]
    
    for note_freq, note_duration in notes:
        note_samples = int(sample_rate * note_duration / 1000)
        for i in range(note_samples):
            # Плавная синусоида вместо квадратной волны
            amplitude = 0.6  # Более тихая громкость
            wave = amplitude * math.sin(2 * math.pi * note_freq * i / sample_rate)
            
            # Плавное затухание в конце каждой ноты
            envelope = 1.0
            if i > note_samples * 0.8:  # Затухание в последние 20% ноты
                envelope = 1.0 - ((i - note_samples * 0.8) / (note_samples * 0.2))
            
            # Небольшое вибрато для выразительности
            vibrato = 0.05 * math.sin(2 * math.pi * 3 * i / sample_rate)
            wave_with_vibrato = wave * (1.0 + vibrato)
            
            sample = int(127 + 80 * envelope * wave_with_vibrato)
            samples.append(max(0, min(255, sample)))
    
    return pygame.mixer.Sound(buffer=bytes(samples))

# Создаем звуки
try:
    bounce_sound = pygame.mixer.Sound("bounce.wav")
    break_sound = pygame.mixer.Sound("break.wav")
    victory_sound = pygame.mixer.Sound("victory.wav")
except:
    bounce_sound = create_ultra_clean_bounce()
    break_sound = create_ultra_clean_break()
    victory_sound = create_calm_victory_sound()  # Исправлено здесь!

# Устанавливаем громкость
bounce_sound.set_volume(0.55)
break_sound.set_volume(0.65)
victory_sound.set_volume(0.4)  # Тихая громкость для спокойного звука

# Функция безопасного воспроизведения звука
def play_sound(sound):
    try:
        sound.play()
    except:
        pass

# Цвета
BRICK_COLORS = [
    (255, 0, 0),      # Красный
    (255, 105, 180),  # Розовый
    (255, 20, 147),   # Глубокий розовый
    (255, 192, 203),  # Светло-розовый
    (255, 69, 0)      # Красно-оранжевый
]

heart_pattern = [
    "   XXXX     XXXX   ",
    "  XXXXXX   XXXXXX  ",
    " XXXXXXXX XXXXXXXX ",
    " XXXXXXXXXXXXXXXXX ",
    "  XXXXXXXXXXXXXXX  ",
    "   XXXXXXXXXXXXX   ",
    "    XXXXXXXXXXX    ",
    "     XXXXXXXXX     ",
    "      XXXXXXX      ",
    "       XXXXX       ",
    "        XXX        ",
    "         X         "
]

BRICK_WIDTH = 20  
BRICK_HEIGHT = 15

def create_heart_bricks():
    bricks = []
    pattern_width = len(heart_pattern[0]) * BRICK_WIDTH
    start_x = (SCREEN_WIDTH - pattern_width) // 2
    start_y = 50

    for row, pattern_row in enumerate(heart_pattern):
        for col, char in enumerate(pattern_row):
            if char == 'X':
                brick_x = start_x + col * BRICK_WIDTH
                brick_y = start_y + row * BRICK_HEIGHT
                color_index = (row * 2 + col) % len(BRICK_COLORS)
                bricks.append({
                    'rect': pygame.Rect(brick_x, brick_y, BRICK_WIDTH, BRICK_HEIGHT),
                    'color': BRICK_COLORS[color_index],
                    'active': True
                })
    return bricks

def reset_game():
    global ball_x, ball_y, ball_dx, ball_dy, platform_x, ball_moving, bricks, score, victory_played
    platform_x = SCREEN_WIDTH // 2 - platform_width // 2
    ball_x = platform_x + platform_width // 2
    ball_y = platform_y - ball_radius
    ball_dx = 4
    ball_dy = -4
    ball_moving = False
    score = 0
    victory_played = False
    bricks = create_heart_bricks()

# Параметры игры
ball_radius = 10
platform_width = 100
platform_height = 15
platform_y = SCREEN_HEIGHT - 50
platform_x = SCREEN_WIDTH // 2 - platform_width // 2
ball_x = platform_x + platform_width // 2
ball_y = platform_y - ball_radius
ball_dx = 4
ball_dy = -4
ball_moving = False
score = 0
victory_played = False

# Создаем кирпичи
bricks = create_heart_bricks()

# Шрифты
font = pygame.font.Font(None, 36)
big_font = pygame.font.Font(None, 72)

# Основной игровой цикл
clock = pygame.time.Clock()
running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and not ball_moving:
                ball_moving = True
            elif event.key == pygame.K_r:
                reset_game()

    # Движение платформы
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT] and platform_x > 0:
        platform_x -= 7
    if keys[pygame.K_RIGHT] and platform_x < SCREEN_WIDTH - platform_width:
        platform_x += 7

    # Движение мяча
    if ball_moving:
        ball_x += ball_dx
        ball_y += ball_dy
        
        if ball_x <= ball_radius or ball_x >= SCREEN_WIDTH - ball_radius:
            ball_dx *= -1
        if ball_y <= ball_radius:
            ball_dy *= -1
        
        platform_rect = pygame.Rect(platform_x, platform_y, platform_width, platform_height)
        ball_rect = pygame.Rect(ball_x - ball_radius, ball_y - ball_radius, ball_radius * 2, ball_radius * 2)

        if platform_rect.colliderect(ball_rect):
            ball_dy = -abs(ball_dy)
            play_sound(bounce_sound)
        
        for brick in bricks:
            if brick['active'] and brick['rect'].colliderect(ball_rect):
                ball_dy *= -1
                brick['active'] = False
                score += 10
                play_sound(break_sound)
                break
               
        if ball_y >= SCREEN_HEIGHT:
            reset_game()
    else:
        ball_x = platform_x + platform_width // 2
        ball_y = platform_y - ball_radius
    
    # Отрисовка
    screen.fill((0, 0, 0))
    
    for brick in bricks:
        if brick['active']:
            pygame.draw.rect(screen, brick['color'], brick['rect'])
    
    pygame.draw.rect(screen, (224, 7, 120), (platform_x, platform_y, platform_width, platform_height))
    pygame.draw.circle(screen, (255, 255, 255), (int(ball_x), int(ball_y)), ball_radius)
    
    score_text = font.render(f"Счет: {score}", True, (255, 255, 255))
    screen.blit(score_text, (10, 10))
    
    if not ball_moving:
        text = font.render("Нажмите ПРОБЕЛ для запуска мяча", True, (255, 255, 255))
        screen.blit(text, (SCREEN_WIDTH // 2 - text.get_width() // 2, SCREEN_HEIGHT - 30))
    
    # Проверяем победу
    active_bricks = sum(1 for brick in bricks if brick['active'])
    if active_bricks == 0:
        # Показываем победное сообщение
        win_text = big_font.render("ПОБЕДА!", True, (255, 255, 0))
        screen.blit(win_text, (SCREEN_WIDTH // 2 - win_text.get_width() // 2, SCREEN_HEIGHT // 2 - 50))
        
        restart_text = font.render("Нажмите R для новой игры", True, (255, 255, 255))
        screen.blit(restart_text, (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, SCREEN_HEIGHT // 2 + 50))
        
        ball_moving = False
        
        # Воспроизводим победный звук только один раз
        if not victory_played:
            play_sound(victory_sound)
            victory_played = True
    
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()
