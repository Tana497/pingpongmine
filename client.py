from pygame import *              # Імпортуємо всі модулі з бібліотеки pygame
import socket                     # Імпортуємо модуль socket для роботи з мережею
import json                       # Імпортуємо json для обміну даними у форматі JSON
from threading import Thread      # Імпортуємо Thread для запуску потоків
from menu import * # Імпортуємо функцію стартового меню з файлу menu.py

# --- ПУГАМЕ НАЛАШТУВАННЯ ---
WIDTH, HEIGHT = 800, 600          # Задаємо ширину і висоту вікна гри
init()                            # Ініціалізуємо всі модулі pygame
screen = display.set_mode((WIDTH, HEIGHT))  # Створюємо ігрове вікно
clock = time.Clock()              # Створюємо таймер для контролю FPS
display.set_caption("Пінг-Понг")  # Встановлюємо назву вікна

# --- СЕРВЕР ---
def connect_to_server():
    while True:                   # Нескінченна спроба підключення
        try:
            client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            # Створюємо TCP-сокет
            client.connect(("localhost", 8080))
            # Підключаємося до сервера на localhost:8080
            buffer = ""            # Буфер для накопичення отриманих даних
            game_state = {}        # Словник для зберігання стану гри
            my_id = int(client.recv(24).decode())
            # Отримуємо від сервера ID гравця і перетворюємо в число
            return my_id, game_state, buffer, client
            # Повертаємо всі потрібні змінні
        except:
            pass                  # Якщо помилка — просто пробуємо ще раз

def receive():
    global buffer, game_state, game_over
    # Використовуємо глобальні змінні
    while not game_over:          # Поки гра не завершена
        try:
            data = client.recv(1024).decode()
            # Отримуємо дані від сервера (до 1024 байт)
            buffer += data        # Додаємо дані в буфер
            while "\n" in buffer: # Перевіряємо, чи є завершений пакет
                packet, buffer = buffer.split("\n", 1)
                # Відокремлюємо один JSON-пакет
                if packet.strip():    # Якщо пакет не порожній
                    game_state = json.loads(packet)
                    # Перетворюємо JSON у словник Python
        except:
            game_state["winner"] = -1 # У разі помилки вважаємо, що гра завершена
            break                     # Вихід з циклу

# --- ШРИФТИ ---
font_win = font.Font("C:/Users/USER/Downloads/ping-pong-master/Banty Bold/Banty Bold.ttf", 72)     # Великий шрифт для екрану перемоги 
font_main = font.Font("C:/Users/USER/Downloads/ping-pong-master/Banty Bold/Banty Bold.ttf", 36)    # Основний шрифт для гри

# --- ЗОБРАЖЕННЯ ----
# (поки що не використовується)
''''''
# Фон гри
BG_IMG = transform.scale(image.load('images/Board.png'), (WIDTH, HEIGHT))
# Ліва платформа
PLAYER1_IMG = transform.scale(image.load('images/Player1.png'), (20, 100))
# Права платформа
PLAYER2_IMG = transform.scale(image.load('images/Player2.png'), (20, 100))
# М'яч
BALL_IMG = transform.scale(image.load('images/Ball.png'), (20, 20))
# Ліва частина панелі рахунку
SCORE_BAR_LEFT = transform.scale(image.load('images/ScoreBar.png'), (350, 60))
# Права частина панелі рахунку (віддзеркалена)
SCORE_BAR_RIGHT = transform.flip(
    transform.scale(image.load('images/ScoreBar.png'), (350, 60)),
    True, False
)

# Зображення руху м'яча (ефект)
ball_motion_img = transform.scale(image.load('images/BallMotion.png'), (50, 35))
''''''

# --- ЗВУКИ ---
# (поки що не використовується)
''''''
# Прапорець для запуску музики
is_start_play_music = False
# Чи вже програвався звук поразки
lose_sound_played = False
# Чи вже програвався звук перемоги
win_sound_played = False
# Ініціалізуємо звуковий модуль
mixer.init()
# Завантажуємо фонову музику
mixer.music.load('sounds/newbattle.wav')
# Звук удару об стіну
WALL_HIT_SOUND = mixer.Sound('sounds/Fire 2.mp3')
# Звук удару об платформу
PLATFORM_HIT_SOUND = mixer.Sound('sounds/Fire 4.mp3')
# Звук поразки
LOSE_SOUND = mixer.Sound('sounds/Game Over.mp3')
# Встановлюємо гучність
WALL_HIT_SOUND.set_volume(0.5)
PLATFORM_HIT_SOUND.set_volume(0.5)
LOSE_SOUND.set_volume(0.5)
''''''

# --- ГРА ---
game_over = False                 # Прапорець завершення гри
winner = None                     # Переможець
you_winner = None                 # Чи переміг поточний гравець
my_id, game_state, buffer, client = connect_to_server() 
# Підключаємося до сервера і отримуємо стартові дані
Thread(target=receive, daemon=True).start()
# Запускаємо окремий потік для отримання даних від сервера


while True:                       # Головний ігровий цикл
    for e in event.get():         # Перевіряємо всі події
        if e.type == QUIT:        # Якщо натиснули "закрити вікно"
            exit()                # Завершуємо програму
    # Відлік перед початком гри
    if "countdown" in game_state and game_state["countdown"] > 0:
        # Якщо сервер передав відлік до старту гри
        screen.fill((0, 0, 0))    # Очищаємо екран чорним кольором
        countdown_text = font.Font(None, 72).render(
            str(game_state["countdown"]), True, (255, 255, 255)
        )
        # Створюємо текст з цифрою відліку
        screen.blit(countdown_text, (WIDTH // 2 - 20, HEIGHT // 2 - 30)) # Малюємо текст у центрі екрану
        display.update()          # Оновлюємо екран
        ''''''
        is_start_play_music = True
        ''''''
        continue                 # Пропускаємо малювання гри
    if "winner" in game_state and game_state["winner"] is not None:
        # Якщо гра завершена і є переможець
        screen.fill((20, 20, 20)) # Темний фон
        ''''''
        mixer.music.stop()
        ''''''
        if "winner" in game_state and game_state["winner"] is not None:    # Визначаємо результат тільки один раз
            if game_state["winner"] == my_id:
                you_winner = True
            else:
                you_winner = False
                ''''''
                if not lose_sound_played:
                    LOSE_SOUND.play()
                    lose_sound_played = True
                ''''''
        if you_winner:
            text = "WIN!"
        else:
            text = "NO WIN!"
        win_text = font_win.render(text, True, (255, 215, 0))
        # Створюємо текст перемоги/поразки
        text_rect = win_text.get_rect(center=(WIDTH // 2, HEIGHT // 2))
        screen.blit(win_text, text_rect)
        # Малюємо текст у центрі
        text = font_win.render('К - рестарт', True, (255, 215, 0))
        # Текст підказки перезапуску
        text_rect = text.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 120))
        screen.blit(text, text_rect)
        display.update()          # Оновлюємо екран
        continue                 # Блокуємо гру після перемоги

        ''''''
        # Перезапуск гри
        if key.get_pressed()[K_r]:
            client.close()  # Закриваємо старе з'єднання
            settings = start_menu(WIDTH, HEIGHT, screen) # ЦЕ ВИДАЛЯЄМО поки немає меню
            my_id, game_state, buffer, client = connect_to_server()
            game_over = False
            Thread(target=receive, daemon=True).start()

        continue
        ''''''

    if game_state:
        '''
        screen.fill((30, 30, 30)) # Очищаємо екран
        draw.rect(screen, (0, 255, 0), (20, game_state['paddles']['0'], 20, 100))
        # Малюємо ліву платформу
        draw.rect(screen, (255, 0, 255), (WIDTH - 40, game_state['paddles']['1'], 20, 100))
        # Малюємо праву платформу
        draw.circle(
            screen, (255, 255, 255),
            (game_state['ball']['x'], game_state['ball']['y']), 10
        )
        # Малюємо м’яч

        '''
        screen.blit(BG_IMG, (0, 0))
        screen.blit(PLAYER1_IMG, (20, game_state['paddles']['0']))
        screen.blit(PLAYER2_IMG, (WIDTH - 40, game_state['paddles']['1']))
        screen.blit(BALL_IMG, (game_state['ball']['x'], game_state['ball']['y']))
        ''''''

        score_text = font_main.render(
            f"{game_state['scores'][0]} : {game_state['scores'][1]}",
            True, (255, 255, 255)
        )
        # Текст рахунку
        screen.blit(score_text, (WIDTH // 2 - 25, 20))
        ''''''
        screen.blit(SCORE_BAR_LEFT, (0, 0))
        screen.blit(SCORE_BAR_RIGHT, (450, 0))
        ''''''


        # Виводимо рахунок
        if game_state['sound_event']:
            '''
            # Якщо сервер передав подію звуку
            if game_state['sound_event'] == 'wall_hit':
                pass  # звук удару об стіну
            if game_state['sound_event'] == 'platform_hit':
                pass  # звук удару об платформу
            '''
            # Програвання звуків
            if game_state['sound_event'] == 'wall_hit':
                WALL_HIT_SOUND.play()
            if game_state['sound_event'] == 'platform_hit':
                PLATFORM_HIT_SOUND.play()
            ''''''

    else:
        wating_text = font_main.render(
            "Очікування гравців...", True, (255, 255, 255)
        )
        # Текст очікування
        screen.blit(wating_text, (WIDTH // 2 - 25, 20))

    display.update()              # Оновлюємо екран
    clock.tick(60)                # Обмежуємо FPS до 60


    keys = key.get_pressed()      # Отримуємо стан клавіш
    if keys[K_w]:
        client.send(b"UP")        # Надсилаємо серверу команду руху вгору
    elif keys[K_s]:
        client.send(b"DOWN")      # Надсилаємо серверу команду руху вниз

    # Запуск музики
    if is_start_play_music:
        mixer.music.play(-1)
        is_start_play_music = False