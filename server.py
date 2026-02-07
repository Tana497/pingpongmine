import socket                 # Модуль для мережевої взаємодії (TCP/IP)
import json                   # Модуль для кодування/декодування JSON
import threading              # Модуль для роботи з потоками
import time                   # Модуль для затримок і роботи з часом
import random                 # Модуль для випадкових значень

WIDTH, HEIGHT = 800, 600      # Розміри ігрового поля
BALL_SPEED = 5                # Початкова швидкість м'яча
PADDLE_SPEED = 10             # Швидкість руху платформи
COUNTDOWN_START = 3           # Початковий відлік перед стартом гри

class GameServer:             # Клас сервера гри
    def __init__(self, host= "localhost" , port=8080): #192.168.0.54
        self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        # Створюємо TCP-сокет
        self.server.bind((host, port))
        # Прив’язуємо сервер до адреси і порту
        self.server.listen(2)
        # Дозволяємо підключення максимум 2 клієнтів
        print("🎮 Server started")  # Повідомлення в консолі
        self.clients = {0: None, 1: None}
        # Словник для збереження сокетів клієнтів
        self.connected = {0: False, 1: False}
        # Відстежуємо, чи підключений кожен гравець
        self.lock = threading.Lock()
        # Блокування для потокобезпечної роботи з даними
        self.reset_game_state()
        # Ініціалізуємо стан гри
        self.sound_event = None
        # Подія для відтворення звуку у клієнтів

    def reset_game_state(self):
        self.paddles = {0: 250, 1: 250}
        # Початкові позиції платформ
        self.scores = [0, 0]
        # Рахунок гравців
        self.ball = {
            "x": WIDTH // 2,                          # Початкова X-позиція м'яча
            "y": HEIGHT // 2,                         # Початкова Y-позиція м'яча
            "vx": BALL_SPEED * random.choice([-1, 1]),# Швидкість по X
            "vy": BALL_SPEED * random.choice([-1, 1]) # Швидкість по Y
        }

        self.countdown = COUNTDOWN_START
        # Відлік до початку гри
        self.game_over = False
        # Прапорець завершення гри
        self.winner = None
        # Переможець гри


    # --- ОБРОБКА КЛІЄНТА ---
    def handle_client(self, pid):
        conn = self.clients[pid]
        # Отримуємо сокет конкретного гравця
        try:
            while True:
                data = conn.recv(64).decode()
                # Отримуємо команду від клієнта
                with self.lock:
                    # Захищений доступ до спільних даних
                    if data == "UP":
                        self.paddles[pid] = max(60, self.paddles[pid] - PADDLE_SPEED)
                        # Рух платформи вгору з обмеженням
                    elif data == "DOWN":
                        self.paddles[pid] = min(HEIGHT - 100, self.paddles[pid] + PADDLE_SPEED)
                        # Рух платформи вниз з обмеженням
        except:
            with self.lock:
                self.connected[pid] = False
                # Відмічаємо, що гравець відключився
                self.game_over = True
                # Завершуємо гру
                self.winner = 1 - pid
                # Інший гравець автоматично перемагає
                print(f"Гравець {pid} відключився. Переміг гравець {1 - pid}.")


    # --- НАДСИЛАННЯ СТАНУ ГРИ ВСІМ ---
    def broadcast_state(self):
        state = json.dumps({
            "paddles": self.paddles,           # Позиції платформ
            "ball": self.ball,                 # Дані м'яча
            "scores": self.scores,             # Рахунок
            "countdown": max(self.countdown, 0),# Відлік
            "winner": self.winner if self.game_over else None,
            # Переможець (якщо гра завершена)
            "sound_event": self.sound_event    # Подія для звуку
        }) + "\n"

        for pid, conn in self.clients.items():
            # Надсилаємо стан гри кожному клієнту
            if conn:
                try:
                    conn.sendall(state.encode())
                    # Відправляємо дані клієнту
                except:
                    self.connected[pid] = False
                    # Якщо помилка — клієнт відключився


    # --- ЛОГІКА М'ЯЧА ---
    def ball_logic(self):
        while self.countdown > 0:
            time.sleep(1)
            # Затримка 1 секунда
            with self.lock:
                self.countdown -= 1
                # Зменшуємо відлік
                self.broadcast_state()
                # Надсилаємо оновлений стан

        while not self.game_over:
            with self.lock:
                self.ball['x'] += self.ball['vx']
                # Рух м'яча по X
                self.ball['y'] += self.ball['vy']
                # Рух м'яча по Y
                if self.ball['y'] <= 60 or self.ball['y'] >= HEIGHT:
                    self.ball['vy'] *= -1
                    # Відбиття від верхньої/нижньої стіни
                    self.sound_event = "wall_hit"
                    # Подія звуку

                if (self.ball['x'] <= 40 and self.paddles[0] <= self.ball['y'] <= self.paddles[0] + 100) or \
                   (self.ball['x'] >= WIDTH - 40 and self.paddles[1] <= self.ball['y'] <= self.paddles[1] + 100):
                    self.ball['vx'] *= -1
                    # Відбиття від платформи
                    self.sound_event = 'platform_hit'
                    # Подія звуку
                if self.ball['x'] < 0:
                    self.scores[1] += 1
                    # Очко правому гравцю
                    self.reset_ball()
                    # Перезапуск м'яча
                elif self.ball['x'] > WIDTH:
                    self.scores[0] += 1
                    # Очко лівому гравцю
                    self.reset_ball()
                    # Перезапуск м'яча
                if self.scores[0] >= 10:
                    self.game_over = True
                    self.winner = 0
                    # Перемога гравця 0
                elif self.scores[1] >= 10:
                    self.game_over = True
                    self.winner = 1
                    # Перемога гравця 1
                self.broadcast_state()
                # Надсилаємо оновлений стан гри
                self.sound_event = None
                # Скидаємо подію звуку
            time.sleep(0.016)
            # ~60 кадрів на секунду


    # --- СКИДАННЯ М'ЯЧА ---
    def reset_ball(self):
        self.ball = {
            "x": WIDTH // 2,
            "y": HEIGHT // 2,
            "vx": BALL_SPEED * random.choice([-1, 1]),
            "vy": BALL_SPEED * random.choice([-1, 1])
        }
        # Повне перезавантаження м'яча


    # --- ПРИЙОМ ГРАВЦІВ ---
    def accept_players(self):
        for pid in [0, 1]:
            print(f"Очікуємо гравця {pid}...")
            conn, _ = self.server.accept()
            # Очікуємо підключення клієнта
            self.clients[pid] = conn
            # Зберігаємо сокет клієнта
            conn.sendall((str(pid) + "\n").encode())
            # Надсилаємо гравцю його ID
            self.connected[pid] = True
            # Відмічаємо, що гравець підключився
            print(f"Гравець {pid} приєднався")
            threading.Thread(
                target=self.handle_client,
                args=(pid,),
                daemon=True
            ).start()
            # Запускаємо потік для обробки клієнта


    # --- ГОЛОВНИЙ ЦИКЛ СЕРВЕРА ---
    def run(self):
        while True:
            self.accept_players()
            # Чекаємо двох гравців
            self.reset_game_state()
            # Скидаємо стан гри
            threading.Thread(
                target=self.ball_logic,
                daemon=True
            ).start()
            # Запускаємо логіку м'яча
            while not self.game_over and all(self.connected.values()):
                time.sleep(0.1)
                # Очікуємо завершення гри
            print(f"Гравець {self.winner} переміг!")
            # Повідомлення про перемогу
            time.sleep(5)
            # Пауза перед новою грою
            for pid in [0, 1]:
                try:
                    self.clients[pid].close()
                    # Закриваємо сокет
                except:
                    pass
                self.clients[pid] = None
                self.connected[pid] = False
                # Скидаємо стан клієнтів

GameServer().run()
# Створюємо сервер і запускаємо його
