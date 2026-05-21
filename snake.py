import pygame
import random
import os
import sys
pygame.init()

# Colour
white = (255, 255, 255)
black = (0, 0, 0)
red = (213, 50, 80)
green = (0, 255, 0)
blue = (50, 153, 213)
yellow = (255, 215, 0)
grid_color = (70, 173, 233)
gray = (100, 100, 100)

# window game
width = 800
height = 600
display = pygame.display.set_mode((width, height))
pygame.display.set_caption('Змейка')

# setup time
clock = pygame.time.Clock()
snake_block = 20 # размеры змейки
snake_speed = 10 # скорость

# fonts text
font_style = pygame.font.SysFont(None, 25)
score_font = pygame.font.SysFont(None, 35)
menu_font = pygame.font.SysFont(None, 50)

# Функции рекорда
def get_high_score():
    if os.path.exists('record.txt'):
        with open('record.txt', 'r') as f:
            try:
                return int(f.read())
            except:
                return 0
    return 0

def save_high_score(score):
    with open('record.txt', 'w') as f:
        f.write(str(score))

# Отображение счетчика очков
def draw_score(score, high_score):
    value = score_font.render(f'Счет: {score}  Рекорд: {high_score}', True, white)
    display.blit(value, [10, 10])

# Отрисовка сетки
def draw_grid():
    for x in range(0, width, snake_block):
        pygame.draw.line(display, grid_color, (x, 0), (x, height))
    for y in range(0, height, snake_block):
        pygame.draw.line(display, grid_color, (0, y), (width, y))

# Отрисовка змейки
def draw_snake(snake_block, snake_list):
    for x in snake_list:
        pygame.draw.rect(display, green, [x[0], x[1],
snake_block, snake_block])

# Отрисовка стен
def draw_walls(walls):
    for wall in walls:
        pygame.draw.rect(display, gray, [wall[0], wall[1], snake_block, snake_block])

# Вывод сообщении
def message(msg, color, y_offset=0):
    mesg = font_style.render(msg, True, color)
    text_rect = mesg.get_rect(center=(width / 2, height / 2 + y_offset))
    display.blit(mesg, text_rect)

# Генерация случайных стен
def generate_random_walls():
    walls = []
    num_structures = random.randint(15, 25)

    # Поиск точки начала стен
    for _ in range(num_structures):
        while True:
            start_x = random.randrange(0, width, snake_block)
            start_y = random.randrange(0, height, snake_block)
            if not (300 < start_x < 500 and 200 < start_y < 400):
                break
        # Тип постройки и её длина
        structure_type = random.choice(['horizont', 'vert', 'square', 'l_shape'])
        wall_len = random.randint(4, 10)

        if structure_type == 'horizont':
            for i in range(wall_len):
                wx = start_x + (i * snake_block)
                wy = start_y
                if wx < width and [wx, wy] not in walls:
                    walls.append([wx, wy])

        elif structure_type == 'vert':
            for i in range(wall_len):
                wx = start_x
                wy = start_y + (i * snake_block)
                if wy < height and [wx, wy] not in walls:
                    walls.append([wx, wy])

        elif structure_type == 'square':
            size = random.randint(2, 4)
            for i in range(size):
                for j in range(size):
                    wx = start_x + (i * snake_block)
                    wy = start_y + (j * snake_block)
                    if wx < width and wy < height and [wx, wy] not in walls:
                        walls.append([wx, wy])

        elif structure_type == 'l_shape':
            for i in range(wall_len // 2):
                wx = start_x + (i * snake_block)
                wy = start_y
                if wx < width and wy < height and [wx, wy] not in walls:
                    walls.append([wx, wy])
            for i in range(wall_len // 2):
                wx = start_x
                wy = start_y + (i * snake_block)
                if wx < width and wy < height and [wx, wy] not in walls:
                    walls.append([wx, wy])

    return walls

# Особая генерация еды
def generate_food(walls, snake_list):
    while True:
        fx = random.randrange(0, width, snake_block)
        fy = random.randrange(0, height, snake_block)
        if [fx, fy] not in walls and [fx, fy] not in snake_list:
            return fx, fy

# Главное меню игры
def start_menu():
    menu = True
    while menu:
        display.fill(blue)

        title = menu_font.render('ЗМЕЙКА', True, yellow)
        display.blit(title, title.get_rect(center=(width / 2, height / 2 - 100)))

        message('Нажми 1 - ПРОСТОЙ режим', white, -20)
        message('Нажми 2 - СЛОЖНЫЙ режим', red, 20)
        message('Нажми Q или ESC - Выход', black, 80)

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1:
                    game_loop('easy')
                if event.key == pygame.K_2:
                    game_loop('hard')
                if event.key == pygame.K_q or event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

# Основа игры
def game_loop(mode):
    game_over = False
    game_close = False

    # Начальные координаты (центр экрана)
    x1 = width / 2
    y1 = height / 2

    # Переменные для изменения координат передвижения
    x1_change = 0
    y1_change = 0

    # Хранение блоков змейки
    snake_list = []
    leng_snake = 1

    score = 0

    high_score = get_high_score()

    walls = []
    if mode == 'hard':
        walls = generate_random_walls()

    # Генерация первой еды
    food_x, food_y = generate_food(walls, snake_list)
    food_type = 'normal'

    # Главный цикл игры
    while not game_over:

        # Цикл когда поражение
        while game_close:
            display.fill(black)

            # Проверка рекорда
            if score > high_score:
                high_score = score
                save_high_score(high_score)

            message(f'Вы проиграли! Итоговый счет: {score}', red, -40)
            message('Q - Выход, C - Заново, M - В меню', white, 10)
            draw_score(score, high_score)

            pygame.display.update()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    game_over = True
                    game_close = False
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_q: # Когда нажали Q выходим
                        game_over = True
                        game_close = False
                    if event.key == pygame.K_c: # Когда нажали C играем заново тот же режим
                        game_loop(mode)
                    if event.key == pygame.K_m:
                        start_menu() # Возврат в главное меню

        # Отслеживание нажатий клавиш
        for event in pygame.event.get():
            if event.type == pygame.QUIT: # Если нажали крестик окна
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN: # Управление WASD с проверкой что нельзя войти в себя
                if (event.key == pygame.K_a or event.key == pygame.K_LEFT) and x1_change == 0: # Влево
                    x1_change = -snake_block
                    y1_change = 0
                elif (event.key == pygame.K_d or event.key == pygame.K_RIGHT) and x1_change == 0: # Влево
                    x1_change = snake_block
                    y1_change = 0
                elif (event.key == pygame.K_w or event.key == pygame.K_UP) and y1_change == 0: # Вверх
                    y1_change = -snake_block
                    x1_change = 0
                elif (event.key == pygame.K_s or event.key == pygame.K_DOWN) and y1_change == 0: # Вниз
                    y1_change = snake_block
                    x1_change = 0

        # Проверка если змейка врезалась в край экрана - проигрыш
        if x1 >= width or x1 < 0 or y1 >= height or y1 < 0:
            game_close = True

        # Обновление координат головы змейки
        x1 += x1_change
        y1 += y1_change

        if [x1, y1] in walls:
            game_close = True

        # Отрисовка фона и сетки
        display.fill(blue)
        draw_grid()

        draw_walls(walls)

        # Отрисовка еды в зависимотси от её типа
        if food_type == 'normal':
            pygame.draw.rect(display, red, [food_x, food_y, snake_block, snake_block])
        elif food_type == 'golden':
            pygame.draw.rect(display, yellow, [food_x, food_y, snake_block, snake_block])

        # Логика тела змейки
        snake_head = []
        snake_head.append(x1)
        snake_head.append(y1)
        snake_list.append(snake_head)

        # Если список координат больше, чем длина змейки, то удаляем хвост
        if len(snake_list) > leng_snake:
            del snake_list[0]

        # Проверка если змейка врезалась сама в себя - проигрыш
        for x in snake_list[:-1]:
            if x == snake_head:
                game_close = True

        # Отображение змейки и счета
        draw_snake(snake_block, snake_list)
        draw_score(score, high_score)

        pygame.display.update()

        # Если змейка съела еду, то генерируем новою и увеличиваем длину змейки
        if x1 == food_x and y1 == food_y:
            if food_type == 'normal':
                score += 1
                leng_snake += 1
            elif food_type == 'golden':
                score += 5
                leng_snake += 2

            # Генерация новой еды
            food_x, food_y = generate_food(walls, snake_list)

            # Вероятсность генероции типов еды
            if random.randint(1, 5) == 1:
                food_type = 'golden'
            else:
                food_type = 'normal'

        clock.tick(snake_speed)

    pygame.quit()
    sys.exit()

start_menu()