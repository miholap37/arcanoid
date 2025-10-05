import pygame
import sys
import os

# Инициализация
pygame.init()
pygame.mixer.init()

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Арканоид с уровнями")

# Автоматическое создание папки sounds если её нет
SOUNDS_DIR = "sounds"
if not os.path.exists(SOUNDS_DIR):
    os.makedirs(SOUNDS_DIR)
    print(f"Создана папка: {SOUNDS_DIR}")

# Загрузка фоновой музыки
def setup_background_music():
    music_file = os.path.join(SOUNDS_DIR, "background_music.wav")
    music_loaded = False
    
    # Проверка существования файла
    if os.path.exists(music_file):
        try:
            pygame.mixer.music.load(music_file)
            pygame.mixer.music.set_volume(0.4)
            pygame.mixer.music.play(-1)
            print("Фоновая музыка запущена успешно!")
            music_loaded = True
        except pygame.error as e:
            print(f"Ошибка загрузки фоновой музыки: {e}")
    else:
        print(f"Фоновой музыки не найдено: {music_file}")
    
    return music_loaded

# Загрузка звука победы
def load_victory_sound():
    victory_file = os.path.join(SOUNDS_DIR, "victory_sound.wav")
    
    if os.path.exists(victory_file):
        try:
            sound = pygame.mixer.Sound(victory_file)
            print("Звук победы загружен успешно!")
            return sound
        except pygame.error as e:
            print(f"Ошибка загрузки звука победы: {e}")
            return None
    else:
        print(f"Звука победы не найдено: {victory_file}")
        return None

# Запускаем фоновую музыку
music_loaded = setup_background_music()

# Загружаем звук победы
victory_sound = load_victory_sound()

# Переменные для игры
victory_sound_played = False
current_level = 1
show_level_message = True
level_message_time = 0
level_completed = False
waiting_for_next_level = False
game_over = False

# Система подсчета очков
score = 0

# Цвета для уровней
BRICK_COLORS_LEVEL_1 = [
    (255, 0, 0),      # Красный - 50 очков
    (255, 105, 180),  # Розовый - 40 очков
    (255, 20, 147),   # Глубокий розовый - 30 очков
    (255, 192, 203),  # Светло-розовый - 20 очков
    (255, 69, 0)      # Красно-оранжевый - 10 очков
]

BRICK_COLORS_LEVEL_2 = [
    (0, 255, 0),      # Зеленый - 100 очков
    (0, 200, 100),    # Изумрудный - 80 очков
    (100, 255, 100),  # Светло-зеленый - 60 очков
    (0, 150, 0),      # Темно-зеленый - 40 очков
    (50, 200, 50)     # Зелено-салатовый - 20 очков
]

# Очки за каждый цвет кирпича для разных уровней
BRICK_POINTS_LEVEL_1 = [50, 40, 30, 20, 10]
BRICK_POINTS_LEVEL_2 = [100, 80, 60, 40, 20]

# Паттерны для разных уровней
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

star_pattern = [
    "         X         ",
    "        XXX        ",
    "       XXXXX       ",
    "      XXXXXXX      ",
    "     XXXXXXXXX     ",
    "    XXXXXXXXXXX    ",
    "   XXXXXXXXXXXXX   ",
    "  XXXXXXXXXXXXXXX  ",
    " XXXXXXXXXXXXXXXXX ",
    "XXXXXXXXXXXXXXXXXXX",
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

def create_level_bricks(level):
    bricks = []
    
    if level == 1:
        pattern = heart_pattern
        colors = BRICK_COLORS_LEVEL_1
        points = BRICK_POINTS_LEVEL_1
    else:
        pattern = star_pattern
        colors = BRICK_COLORS_LEVEL_2
        points = BRICK_POINTS_LEVEL_2
    
    # Вычисляем начальную позицию для центрирования
    pattern_width = len(pattern[0]) * BRICK_WIDTH
    pattern_height = len(pattern) * BRICK_HEIGHT
    start_x = (SCREEN_WIDTH - pattern_width) // 2
    start_y = 50

    # Создаем кирпичи
    for row, pattern_row in enumerate(pattern):
        for col, char in enumerate(pattern_row):
            if char == 'X':  # Создаем кирпич только где есть 'X'
                brick_x = start_x + col * BRICK_WIDTH
                brick_y = start_y + row * BRICK_HEIGHT
                
                # Выбираем цвет
                color_index = (row * 2 + col) % len(colors)
                
                bricks.append({
                    'rect': pygame.Rect(brick_x, brick_y, BRICK_WIDTH, BRICK_HEIGHT),
                    'color': colors[color_index],
                    'color_index': color_index,
                    'points': points[color_index],
                    'active': True,
                    'health': 1
                })
    return bricks

def next_level():
    """Переход на следующий уровень"""
    global current_level, bricks, ball_moving, victory_sound_played
    global show_level_message, level_message_time, waiting_for_next_level, level_completed, game_over
    
    current_level += 1
    bricks = create_level_bricks(current_level)
    ball_moving = False
    victory_sound_played = False
    waiting_for_next_level = False
    level_completed = False
    game_over = False
    
    # Показываем сообщение о новом уровне
    show_level_message = True
    level_message_time = pygame.time.get_ticks()
    
    # Возобновляем фоновую музыку
    if music_loaded:
        pygame.mixer.music.play(-1)
    
    print(f"Начался уровень {current_level}!")

def restart_level():
    """Перезапуск текущего уровня"""
    global ball_x, ball_y, ball_dx, ball_dy, platform_x, ball_moving, bricks
    global victory_sound_played, level_completed, waiting_for_next_level, game_over
    
    # Пересоздаем кирпичи для текущего уровня
    bricks = create_level_bricks(current_level)
    level_completed = False
    waiting_for_next_level = False
    game_over = False
    
    # Сбрасываем позиции
    platform_x = SCREEN_WIDTH // 2 - platform_width // 2
    ball_x = platform_x + platform_width // 2
    ball_y = platform_y - ball_radius
    
    # Сбрасываем скорость
    ball_dx = 5
    ball_dy = -5
    
    # Мяч не двигается до нажатия пробела
    ball_moving = False
    
    # Сбрасываем флаги звуков
    victory_sound_played = False
    
    # Возобновляем фоновую музыку
    if music_loaded:
        pygame.mixer.music.play(-1)
    
    print(f"Перезапуск уровня {current_level}")

def reset_game():
    """Полный перезапуск игры с первого уровня"""
    global ball_x, ball_y, ball_dx, ball_dy, platform_x, ball_moving, bricks
    global victory_sound_played, current_level, score, level_completed, waiting_for_next_level, game_over
    
    # Сбрасываем на первый уровень
    current_level = 1
    bricks = create_level_bricks(current_level)
    level_completed = False
    waiting_for_next_level = False
    game_over = False
    
    # Сбрасываем позиции
    platform_x = SCREEN_WIDTH // 2 - platform_width // 2
    ball_x = platform_x + platform_width // 2
    ball_y = platform_y - ball_radius
    
    # Сбрасываем скорость
    ball_dx = 3
    ball_dy = -3
    
    # Мяч не двигается до нажатия пробела
    ball_moving = False
    
    # Сбрасываем флаги звуков
    victory_sound_played = False
    
    # Показываем сообщение о уровне
    show_level_message = True
    level_message_time = pygame.time.get_ticks()
    
    # Возобновляем фоновую музыку
    if music_loaded:
        pygame.mixer.music.play(-1)
    
    print("Полный перезапуск игры")

# Параметры мяча и платформы
ball_radius = 10
platform_width = 100
platform_height = 15
platform_y = SCREEN_HEIGHT - 50
platform_x = SCREEN_WIDTH // 2 - platform_width // 2

# Начальная позиция мяча на платформе
ball_x = platform_x + platform_width // 2
ball_y = platform_y - ball_radius
ball_dx = 3
ball_dy = -3
ball_moving = False

# Создаем кирпичи для первого уровня
bricks = create_level_bricks(1)

# Шрифт для текста
font = pygame.font.Font(None, 36)
small_font = pygame.font.Font(None, 24)
big_font = pygame.font.Font(None, 72)

# Основной игровой цикл
clock = pygame.time.Clock()
running = True

while running:
    current_time = pygame.time.get_ticks()
    
    # Скрываем сообщение уровня через 3 секунды
    if show_level_message and current_time - level_message_time > 3000:
        show_level_message = False

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        
        # Обработка нажатия пробела
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                if not ball_moving and not show_level_message and not level_completed and not game_over:
                    ball_moving = True  # Запускаем мяч
                elif waiting_for_next_level:
                    # Переходим на следующий уровень по нажатию пробела
                    next_level()
                elif game_over:
                    # Перезапускаем текущий уровень после проигрыша
                    restart_level()
                
            elif event.key == pygame.K_r:
                reset_game()  # Полный перезапуск игры по клавише R
            elif event.key == pygame.K_m and music_loaded:  # M - mute/unmute музыки
                if pygame.mixer.music.get_volume() > 0:
                    pygame.mixer.music.set_volume(0.0)
                else:
                    pygame.mixer.music.set_volume(0.4)
            elif event.key == pygame.K_s:  # S - сброс очков
                score = 0
                print("Очки сброшены")
    
    # Движение платформы
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT] and platform_x > 0:
        platform_x -= 7
    if keys[pygame.K_RIGHT] and platform_x < SCREEN_WIDTH - platform_width:
        platform_x += 7
    
    # Движение мяча (только если не показывается сообщение уровня и не завершен уровень)
    if ball_moving and not show_level_message and not level_completed and not game_over:
        ball_x += ball_dx
        ball_y += ball_dy
        
        # Столкновение со стенами
        if ball_x <= ball_radius or ball_x >= SCREEN_WIDTH - ball_radius:
            ball_dx *= -1
        if ball_y <= ball_radius:
            ball_dy *= -1
        
        # Столкновение с платформой
        platform_rect = pygame.Rect(platform_x, platform_y, platform_width, platform_height)
        ball_rect = pygame.Rect(ball_x - ball_radius, ball_y - ball_radius, ball_radius * 2, ball_radius * 2)
        
        if platform_rect.colliderect(ball_rect):
            # Мяч отскакивает от платформы
            ball_dy = -abs(ball_dy)
        
        # Столкновение с кирпичами
        for brick in bricks:
            if brick['active'] and brick['rect'].colliderect(ball_rect):
                ball_dy *= -1
                brick['active'] = False
                
                # Добавляем очки за разрушенный кирпич
                points = brick['points']
                score += points
                print(f"+{points} очков! Всего: {score}")
                
                break
        
        # Проверка проигрыша (мяч упал вниз)
        if ball_y >= SCREEN_HEIGHT:
            game_over = True
            ball_moving = False
            if music_loaded:
                pygame.mixer.music.stop()
            print("Мяч упал! Нажмите ПРОБЕЛ для перезапуска уровня")
    
    else:
        # Мяч следует за платформой, пока не запущен
        ball_x = platform_x + platform_width // 2
        ball_y = platform_y - ball_radius
    
    # Проверяем завершение уровня (все кирпичи разрушены)
    active_bricks = sum(1 for brick in bricks if brick['active'])
    
    if active_bricks == 0 and not level_completed and not waiting_for_next_level and not game_over:
        level_completed = True
        ball_moving = False
        
        if current_level == 1:
            # Завершили первый уровень - останавливаем фоновую музыку и играем победу
            if music_loaded:
                pygame.mixer.music.stop()
            if victory_sound and not victory_sound_played:
                victory_sound.play()
                victory_sound_played = True
            
            waiting_for_next_level = True
            print("Уровень 1 завершен! Нажмите ПРОБЕЛ для перехода на уровень 2")
        
        elif current_level == 2:
            # Полная победа - игра завершена
            if music_loaded:
                pygame.mixer.music.stop()
            if victory_sound and not victory_sound_played:
                victory_sound.play()
                victory_sound_played = True
            print("Победа! Игра завершена. Нажмите R для новой игры")
    
    # Отрисовка
    screen.fill((0, 0, 0))
    
    # Рисуем кирпичи
    for brick in bricks:
        if brick['active']:
            pygame.draw.rect(screen, brick['color'], brick['rect'])
    
    # Рисуем платформу
    pygame.draw.rect(screen, (224, 7, 120), (platform_x, platform_y, platform_width, platform_height))
    
    # Рисуем мяч
    pygame.draw.circle(screen, (255, 255, 255), (int(ball_x), int(ball_y)), ball_radius)
    
    # Отображаем сообщение уровня
    if show_level_message:
        level_text = big_font.render(f"УРОВЕНЬ {current_level}", True, (255, 255, 0))
        screen.blit(level_text, (SCREEN_WIDTH // 2 - level_text.get_width() // 2, SCREEN_HEIGHT // 2 - 50))
        
        if current_level == 1:
            desc_text = font.render("Сердечко", True, (255, 105, 180))
        else:
            desc_text = font.render("Звезда", True, (0, 255, 0))
        screen.blit(desc_text, (SCREEN_WIDTH // 2 - desc_text.get_width() // 2, SCREEN_HEIGHT // 2 + 20))
    
    # Отображаем очки
    score_text = font.render(f"Очки: {score}", True, (255, 255, 255))
    screen.blit(score_text, (10, 10))
    
    level_text = font.render(f"Уровень: {current_level}/2", True, (200, 200, 255))
    screen.blit(level_text, (10, 50))
    
    # Сообщение о завершении уровня 1
    if waiting_for_next_level:
        completion_text = font.render("Уровень 1 завершен!", True, (255, 255, 0))
        screen.blit(completion_text, (SCREEN_WIDTH // 2 - completion_text.get_width() // 2, SCREEN_HEIGHT // 2 - 50))
        
        next_level_text = font.render("Нажмите ПРОБЕЛ для уровня 2", True, (255, 255, 0))
        screen.blit(next_level_text, (SCREEN_WIDTH // 2 - next_level_text.get_width() // 2, SCREEN_HEIGHT // 2))
    
    # Сообщение о проигрыше (мяч упал)
    if game_over:
        game_over_text = font.render("Мяч упал!", True, (255, 0, 0))
        screen.blit(game_over_text, (SCREEN_WIDTH // 2 - game_over_text.get_width() // 2, SCREEN_HEIGHT // 2 - 30))
        
        restart_text = font.render("Нажмите ПРОБЕЛ для перезапуска уровня", True, (255, 255, 255))
        screen.blit(restart_text, (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, SCREEN_HEIGHT // 2 + 10))
    
    # Отображаем инструкции (только если не показывается сообщение уровня и не завершен уровень)
    if not ball_moving and not level_completed and not show_level_message and not waiting_for_next_level and not game_over:
        text = font.render("Нажмите ПРОБЕЛ для запуска мяча", True, (255, 255, 255))
        screen.blit(text, (SCREEN_WIDTH // 2 - text.get_width() // 2, SCREEN_HEIGHT - 30))
    
    # Информация о музыке
    if not music_loaded:
        music_info = small_font.render("Фоновая музыка: файл не найден", True, (255, 100, 100))
        screen.blit(music_info, (10, SCREEN_HEIGHT - 60))
    elif music_loaded:
        music_status = "Музыка: выкл" if pygame.mixer.music.get_volume() == 0 else "Музыка: вкл"
        music_text = small_font.render(f"{music_status} (M)", True, (180, 180, 180))
        screen.blit(music_text, (10, SCREEN_HEIGHT - 60))
    
    # Отображаем сообщение о полной победе (после второго уровня)
    if current_level == 2 and level_completed:
        win_text = font.render("ПОБЕДА! Нажмите R для новой игры", True, (255, 255, 0))
        screen.blit(win_text, (SCREEN_WIDTH // 2 - win_text.get_width() // 2, SCREEN_HEIGHT // 2 - 20))
        
        # Показываем итоговые очки
        final_score_text = font.render(f"Итоговые очки: {score}", True, (255, 255, 0))
        screen.blit(final_score_text, (SCREEN_WIDTH // 2 - final_score_text.get_width() // 2, SCREEN_HEIGHT // 2 + 20))
    
    pygame.display.flip()
    clock.tick(60)

# Останавливаем музыку перед выходом
if music_loaded:
    pygame.mixer.music.stop()
pygame.quit()
sys.exit()