# main.py - основной файл игры
import json
import os
import hashlib
import random
from datetime import datetime

# Класс персонажа из предыдущей лабораторной работы
class Character:
    def __init__(self, name, character_class):
        self.name = name
        self.character_class = character_class  # "Warrior", "Mage", "Archer"
        self.health = 100
        self.attack = 10
        self.defense = 5
        self.level = 1
        self.experience = 0
        self.inventory = []
        
        # Устанавливаем характеристики в зависимости от класса
        self.set_class_stats()
    
    # Установка характеристик персонажа в зависимости от выбранного класса
    def set_class_stats(self):
        if self.character_class == "Warrior":
            self.health = 120
            self.attack = 15
            self.defense = 8
        elif self.character_class == "Mage":
            self.health = 80
            self.attack = 20
            self.defense = 3
        elif self.character_class == "Archer":
            self.health = 90
            self.attack = 18
            self.defense = 4
    
    # Метод для атаки другого персонажа
    def attack_target(self, target):
        damage = self.attack - (target.defense // 2)
        if damage < 1:
            damage = 1
        target.health -= damage
        print(f"{self.name} атакует {target.name} и наносит {damage} урона!")
        print(f"У {target.name} осталось {target.health} здоровья")
        return damage
    
    # Проверка, жив ли персонаж
    def is_alive(self):
        return self.health > 0
    
    # Лечение персонажа
    def heal(self, amount):
        self.health += amount
        if self.health > 120:
            self.health = 120
        print(f"{self.name} восстановил {amount} здоровья. Текущее здоровье: {self.health}")
    
    # Получение опыта
    def gain_experience(self, amount):
        self.experience += amount
        print(f"{self.name} получает {amount} опыта!")
        if self.experience >= self.level * 50:
            self.level_up()
    
    # Повышение уровня
    def level_up(self):
        self.level += 1
        self.experience = 0
        self.attack += 3
        self.defense += 2
        self.health = 120 if self.character_class == "Warrior" else 90
        print(f"{self.name} повысил уровень до {self.level}!")
        print(f"Новые характеристики: Атака={self.attack}, Защита={self.defense}")
    
    # Добавление артефакта в инвентарь
    def add_artifact(self, artifact):
        self.inventory.append(artifact)
        print(f"Артефакт '{artifact}' добавлен в инвентарь!")
    
    # Показать инвентарь
    def show_inventory(self):
        if self.inventory:
            print(f"Инвентарь {self.name}: {', '.join(self.inventory)}")
        else:
            print(f"Инвентарь {self.name} пуст")
    
    # Преобразование в словарь для сохранения
    def to_dict(self):
        return {
            'name': self.name,
            'character_class': self.character_class,
            'health': self.health,
            'attack': self.attack,
            'defense': self.defense,
            'level': self.level,
            'experience': self.experience,
            'inventory': self.inventory
        }
    
    # Создание персонажа из словаря
    @classmethod
    def from_dict(cls, data):
        character = cls(data['name'], data['character_class'])
        character.health = data['health']
        character.attack = data['attack']
        character.defense = data['defense']
        character.level = data['level']
        character.experience = data['experience']
        character.inventory = data['inventory']
        return character

# Класс для управления игрой
class Game:
    def __init__(self):
        self.player = None
        self.current_story = "start"
        self.story_progress = {}
        self.artifacts_pool = self.load_artifacts_pool()
        self.save_file = "save_game.json"
        self.credentials_file = "users.txt"
    
    # Загрузка копилки артефактов из файла
    def load_artifacts_pool(self):
        try:
            with open('artifacts_pool.json', 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            # Создаем начальную копилку артефактов, если файл не найден
            default_pool = {
                "artifacts": [
                    "Меч Древних Королей",
                    "Щит Небесной Защиты",
                    "Посох Вечного Пламени",
                    "Лук Эльфийского Леса",
                    "Амулет Мудрости",
                    "Кольцо Силы",
                    "Плащ Невидимости",
                    "Сапоги Скорости"
                ],
                "available": [
                    "Меч Древних Королей",
                    "Щит Небесной Защиты",
                    "Посох Вечного Пламени",
                    "Лук Эльфийского Леса",
                    "Амулет Мудрости",
                    "Кольцо Силы",
                    "Плащ Невидимости",
                    "Сапоги Скорости"
                ]
            }
            with open('artifacts_pool.json', 'w', encoding='utf-8') as f:
                json.dump(default_pool, f, indent=2, ensure_ascii=False)
            return default_pool
    
    # Сохранение копилки артефактов в файл
    def save_artifacts_pool(self):
        with open('artifacts_pool.json', 'w', encoding='utf-8') as f:
            json.dump(self.artifacts_pool, f, indent=2, ensure_ascii=False)
    
    # Проверка, все ли артефакты собраны
    def check_all_artifacts_collected(self):
        return len(self.artifacts_pool["available"]) == 0
    
    # Генерация новых артефактов, если все собраны
    def generate_new_artifacts(self):
        new_artifacts = [
            "Клинок Рассвета",
            "Доспехи Ледяного Сердца",
            "Арбалет Теней",
            "Ожерелье Жизни",
            "Браслет Маны",
            "Шлем Ярости",
            "Перчатки Ловкости",
            "Пояс Выносливости"
        ]
        self.artifacts_pool["artifacts"] = new_artifacts
        self.artifacts_pool["available"] = new_artifacts.copy()
        self.save_artifacts_pool()
        print("Все артефакты собраны! Созданы новые артефакты для поиска.")
    
    # Получение случайного доступного артефакта
    def get_random_artifact(self):
        if self.artifacts_pool["available"]:
            artifact = random.choice(self.artifacts_pool["available"])
            self.artifacts_pool["available"].remove(artifact)
            self.save_artifacts_pool()
            return artifact
        return None
    
    # Возврат артефактов в копилку
    def return_artifacts_to_pool(self):
        if self.player and self.player.inventory:
            self.artifacts_pool["available"].extend(self.player.inventory)
            # Удаляем дубликаты
            self.artifacts_pool["available"] = list(set(self.artifacts_pool["available"]))
            self.save_artifacts_pool()
            print(f"Артефакты возвращены в копилку: {', '.join(self.player.inventory)}")
    
    # Регистрация нового пользователя
    def register_user(self):
        print("\n=== РЕГИСТРАЦИЯ ===")
        username = input("Введите логин: ").strip()
        
        # Проверка существования пользователя
        if os.path.exists(self.credentials_file):
            with open(self.credentials_file, 'r', encoding='utf-8') as f:
                for line in f:
                    if line.startswith(username + ":"):
                        print("Пользователь с таким логином уже существует!")
                        return None
        
        password = input("Введите пароль: ").strip()
        
        # Сохранение в открытом виде (как требуется в задании)
        with open(self.credentials_file, 'a', encoding='utf-8') as f:
            f.write(f"{username}:{password}\n")
        
        print("Регистрация успешна!")
        return username
    
    # Авторизация пользователя
    def login_user(self):
        print("\n=== АВТОРИЗАЦИЯ ===")
        username = input("Введите логин: ").strip()
        password = input("Введите пароль: ").strip()
        
        if not os.path.exists(self.credentials_file):
            print("Файл с пользователями не найден!")
            return None
        
        with open(self.credentials_file, 'r', encoding='utf-8') as f:
            for line in f:
                parts = line.strip().split(":")
                if len(parts) == 2:
                    stored_user, stored_pass = parts
                    if stored_user == username and stored_pass == password:
                        print("Авторизация успешна!")
                        return username
        
        print("Неверный логин или пароль!")
        return None
    
    # Создание персонажа
    def create_character(self):
        print("\n=== СОЗДАНИЕ ПЕРСОНАЖА ===")
        name = input("Введите имя вашего персонажа: ").strip()
        
        print("Выберите класс персонажа:")
        print("1. Воин (высокое здоровье, средняя атака)")
        print("2. Маг (низкое здоровье, высокая атака)")
        print("3. Лучник (сбалансированный класс)")
        
        class_choice = input("Ваш выбор (1-3): ").strip()
        
        if class_choice == "1":
            character_class = "Warrior"
        elif class_choice == "2":
            character_class = "Mage"
        elif class_choice == "3":
            character_class = "Archer"
        else:
            print("Неверный выбор, установлен класс Воин по умолчанию")
            character_class = "Warrior"
        
        self.player = Character(name, character_class)
        print(f"\nПерсонаж {name} создан! Класс: {character_class}")
        print(f"Характеристики: Здоровье={self.player.health}, Атака={self.player.attack}, Защита={self.player.defense}")
    
    # Сохранение игры
    def save_game(self):
        if not self.player:
            print("Нет активного персонажа для сохранения!")
            return
        
        save_data = {
            'player': self.player.to_dict(),
            'current_story': self.current_story,
            'story_progress': self.story_progress,
            'timestamp': datetime.now().isoformat()
        }
        
        with open(self.save_file, 'w', encoding='utf-8') as f:
            json.dump(save_data, f, indent=2)
        
        print("Игра сохранена успешно!")
    
    # Загрузка игры
    def load_game(self):
        try:
            with open(self.save_file, 'r', encoding='utf-8') as f:
                save_data = json.load(f)
            
            self.player = Character.from_dict(save_data['player'])
            self.current_story = save_data['current_story']
            self.story_progress = save_data['story_progress']
            
            print("Игра загружена успешно!")
            print(f"Добро пожаловать обратно, {self.player.name}!")
            print(f"Уровень: {self.player.level}, Опыт: {self.player.experience}")
            self.player.show_inventory()
            return True
        except FileNotFoundError:
            print("Сохранение не найдено!")
            return False
    
    # Стартовая ветка сюжета
    def start_story_branch(self):
        print("\n=== ПРОЛОГ ===")
        print("Вы просыпаетесь в темной комнате. Вокруг тишина.")
        print("Вы слышите странные звуки снаружи.")
        
        print("\nЧто будете делать?")
        print("1. Осмотреть комнату")
        print("2. Попытаться выбраться через дверь")
        print("3. Остаться на месте и прислушаться")
        
        choice = input("Ваш выбор (1-3): ").strip()
        
        if choice == "1":
            self.current_story = "examine_room"
        elif choice == "2":
            self.current_story = "escape_door"
        elif choice == "3":
            self.current_story = "listen_carefully"
        else:
            print("Неверный выбор, вы остаетесь на месте")
            self.current_story = "listen_carefully"
    
    # Ветка осмотра комнаты
    def examine_room_branch(self):
        print("\n=== ОСМОТР КОМНАТЫ ===")
        print("Вы осторожно осматриваете комнату.")
        print("В углу вы находите старый сундук.")
        
        if "examine_room_chest" not in self.story_progress:
            print("\nЧто будете делать?")
            print("1. Открыть сундук")
            print("2. Игнорировать сундук и продолжить осмотр")
            print("3. Вернуться к двери")
            
            choice = input("Ваш выбор (1-3): ").strip()
            
            if choice == "1":
                print("\nВы открываете сундук и находите там артефакт!")
                artifact = self.get_random_artifact()
                if artifact:
                    self.player.add_artifact(artifact)
                    self.story_progress["examine_room_chest"] = True
                    
                    # Проверяем, все ли артефакты собраны
                    if self.check_all_artifacts_collected():
                        self.generate_new_artifacts()
                
                self.current_story = "examine_room_after_chest"
            elif choice == "2":
                print("\nВы решаете не рисковать и продолжаете осмотр.")
                print("На стене вы замечаете старую карту.")
                self.current_story = "examine_room_map"
            elif choice == "3":
                print("\nВы возвращаетесь к двери.")
                self.current_story = "escape_door"
            else:
                print("\nВы замерли в нерешительности.")
                self.current_story = "examine_room"
        else:
            print("Вы уже открыли сундук в этой комнате.")
            print("Больше здесь ничего интересного.")
            self.current_story = "escape_door"
    
    # Ветка побега через дверь
    def escape_door_branch(self):
        print("\n=== ДВЕРЬ ===")
        print("Вы подходите к двери. Она заперта.")
        
        if "escape_door_unlocked" not in self.story_progress:
            print("\nЧто будете делать?")
            print("1. Попытаться выбить дверь")
            print("2. Поискать ключ")
            print("3. Вернуться и осмотреть комнату")
            
            choice = input("Ваш выбор (1-3): ").strip()
            
            if choice == "1":
                print("\nВы с силой бьете в дверь...")
                if self.player.character_class == "Warrior":
                    print("Ваша сила воина позволяет выбить дверь!")
                    self.story_progress["escape_door_unlocked"] = True
                    self.current_story = "outside"
                else:
                    print("Дверь не поддается. Нужно больше силы!")
                    self.current_story = "escape_door"
            elif choice == "2":
                print("\nВы начинаете поиск ключа...")
                print("Под ковриком вы находите маленький ключик!")
                self.story_progress["escape_door_unlocked"] = True
                self.current_story = "outside"
            elif choice == "3":
                print("\nВы возвращаетесь осматривать комнату.")
                self.current_story = "examine_room"
            else:
                print("\nВы стоите перед дверью в нерешительности.")
                self.current_story = "escape_door"
        else:
            print("Дверь уже открыта.")
            self.current_story = "outside"
    
    # Ветка прослушивания
    def listen_carefully_branch(self):
        print("\n=== ПРИСЛУШИВАНИЕ ===")
        print("Вы замираете и внимательно прислушиваетесь.")
        print("Вы слышите шаги за дверью и тихий разговор.")
        
        if "listen_heard_conversation" not in self.story_progress:
            print("\nВы можете разобрать слова:")
            print("'...артефакт в старой башне...'")
            print("'...страж уже мертв...'")
            print("'...нужно торопиться...'")
            
            self.story_progress["listen_heard_conversation"] = True
        
        print("\nЧто будете делать?")
        print("1. Постучать в дверь")
        print("2. Спрятаться")
        print("3. Подготовиться к бою")
        
        choice = input("Ваш выбор (1-3): ").strip()
        
        if choice == "1":
            print("\nВы стучите в дверь. Шаги затихают.")
            print("Дверь медленно открывается...")
            self.current_story = "meet_stranger"
        elif choice == "2":
            print("\nВы быстро прячетесь за старой мебелью.")
            print("Дверь открывается, и в комнату заглядывает незнакомец.")
            self.current_story = "hide_stranger"
        elif choice == "3":
            print("\nВы занимаете боевую стойку.")
            print("Дверь распахивается, и перед вами появляется враг!")
            self.current_story = "battle_stranger"
        else:
            print("\nВы замираете в нерешительности.")
            self.current_story = "listen_carefully"
    
    # Встреча с незнакомцем
    def meet_stranger_branch(self):
        print("\n=== ВСТРЕЧА С НЕЗНАКОМЦЕМ ===")
        print("Перед вами стоит старый мужчина в плаще.")
        print("Он выглядит уставшим, но дружелюбным.")
        
        print("\nНезнакомец: 'Я рад, что ты в безопасности. Меня зовут Элрон.'")
        print("Элрон: 'В этом замке небезопасно. Монстры повсюду.'")
        
        print("\nЧто вы ответите?")
        print("1. 'Что здесь происходит?'")
        print("2. 'Как мне отсюда выбраться?'")
        print("3. 'Можешь ли ты помочь мне?'")
        
        choice = input("Ваш выбор (1-3): ").strip()
        
        if choice == "1":
            print("\nЭлрон: 'Это древний замок. Когда-то здесь хранились могущественные артефакты.'")
            print("Элрон: 'Но теперь монстры захватили его. Нужно собрать артефакты, чтобы восстановить баланс.'")
            self.current_story = "elron_quest"
        elif choice == "2":
            print("\nЭлрон: 'Выход через главные ворота, но они охраняются.'")
            print("Элрон: 'Есть секретный проход в библиотеке.'")
            self.current_story = "secret_passage"
        elif choice == "3":
            print("\nЭлрон: 'Конечно. Вот, возьми это.'")
            artifact = self.get_random_artifact()
            if artifact:
                self.player.add_artifact(artifact)
                print(f"Элрон дает вам {artifact}")
            print("Элрон: 'Будь осторожен. Удачи.'")
            self.current_story = "outside"
        else:
            print("\nВы молчите. Элрон понимающе кивает.")
            self.current_story = "outside"
    
    # Битва с незнакомцем
    def battle_stranger_branch(self):
        print("\n=== БИТВА ===")
        print("Перед вами стоит воин в темных доспехах!")
        
        # Создаем врага
        enemy = Character("Темный Воин", "Warrior")
        enemy.health = 50
        enemy.attack = 12
        
        print(f"Появляется {enemy.name}! Здоровье: {enemy.health}, Атака: {enemy.attack}")
        
        # Цикл битвы
        while self.player.is_alive() and enemy.is_alive():
            print("\n--- Ход битвы ---")
            print(f"Ваше здоровье: {self.player.health}")
            print(f"Здоровье {enemy.name}: {enemy.health}")
            
            print("\nВаши действия:")
            print("1. Атаковать")
            print("2. Защищаться (восстановить 10 здоровья)")
            print("3. Использовать предмет (если есть)")
            
            choice = input("Ваш выбор (1-3): ").strip()
            
            if choice == "1":
                self.player.attack_target(enemy)
            elif choice == "2":
                self.player.heal(10)
                print(f"{self.player.name} защищается и восстанавливает силы")
            elif choice == "3":
                if self.player.inventory:
                    print(f"У вас есть: {', '.join(self.player.inventory)}")
                    print("Артефакты дают бонус к атаке!")
                    self.player.attack_target(enemy)
                else:
                    print("В инвентаре ничего нет!")
                    continue
            else:
                print("Неверный выбор, вы пропускаете ход")
            
            # Ход врага, если он еще жив
            if enemy.is_alive():
                enemy.attack_target(self.player)
        
        # Результат битвы
        if self.player.is_alive():
            print(f"\nВы победили {enemy.name}!")
            experience_gained = 30
            self.player.gain_experience(experience_gained)
            
            # Шанс получить артефакт после битвы
            if random.random() > 0.5:
                artifact = self.get_random_artifact()
                if artifact:
                    self.player.add_artifact(artifact)
            
            self.current_story = "after_battle_victory"
        else:
            print(f"\nВы проиграли {enemy.name}!")
            print("Игра окончена.")
            self.current_story = "game_over"
    
    # Ветка после победы в битве
    def after_battle_victory_branch(self):
        print("\n=== ПОСЛЕ БИТВЫ ===")
        print("Вы победили врага и можете продолжить путь.")
        
        print("\nКуда вы пойдете?")
        print("1. В глубь коридора")
        print("2. Вернуться в комнату")
        print("3. Осмотреть тело побежденного врага")
        
        choice = input("Ваш выбор (1-3): ").strip()
        
        if choice == "1":
            print("\nВы идете по коридору и находите лестницу наверх.")
            self.current_story = "upstairs"
        elif choice == "2":
            print("\nВы возвращаетесь в комнату.")
            self.current_story = "examine_room"
        elif choice == "3":
            print("\nВы обыскиваете тело врага и находите ключ.")
            print("Это ключ от сокровищницы!")
            self.current_story = "treasury_key"
        else:
            print("\nВы остаетесь на месте.")
            self.current_story = "after_battle_victory"
    
    # Основной игровой цикл
    def game_loop(self):
        print("=== ЗАГРУЗКА ИГРЫ ===")
        
        # Авторизация или регистрация
        print("\n1. Войти")
        print("2. Зарегистрироваться")
        auth_choice = input("Выберите действие (1-2): ").strip()
        
        username = None
        if auth_choice == "1":
            username = self.login_user()
        elif auth_choice == "2":
            username = self.register_user()
        
        if not username:
            print("Не удалось войти в систему. Попробуйте снова.")
            return
        
        # Загрузка или создание игры
        print("\n1. Новая игра")
        print("2. Загрузить игру")
        game_choice = input("Выберите действие (1-2): ").strip()
        
        if game_choice == "2":
            if not self.load_game():
                print("Начинаем новую игру...")
                self.create_character()
        else:
            self.create_character()
        
        # Основной игровой цикл
        while True:
            print(f"\n{'='*50}")
            print(f"Текущее местоположение: {self.current_story}")
            print(f"Игрок: {self.player.name} | Уровень: {self.player.level} | Здоровье: {self.player.health}")
            self.player.show_inventory()
            print(f"{'='*50}")
            
            # Обработка текущей ветки сюжета
            if self.current_story == "start":
                self.start_story_branch()
            elif self.current_story == "examine_room":
                self.examine_room_branch()
            elif self.current_story == "escape_door":
                self.escape_door_branch()
            elif self.current_story == "listen_carefully":
                self.listen_carefully_branch()
            elif self.current_story == "meet_stranger":
                self.meet_stranger_branch()
            elif self.current_story == "battle_stranger":
                self.battle_stranger_branch()
            elif self.current_story == "after_battle_victory":
                self.after_battle_victory_branch()
            elif self.current_story == "game_over":
                print("\n=== ИГРА ОКОНЧЕНА ===")
                break
            elif self.current_story == "outside":
                print("\nВы вышли наружу. Поздравляем, вы прошли первую часть!")
                print("Продолжение следует...")
                break
            else:
                print(f"\nПереход к: {self.current_story}")
                # Если ветка не определена, возвращаемся к началу
                self.current_story = "start"
            
            # Меню действий после каждого шага
            print("\n--- МЕНЮ ДЕЙСТВИЙ ---")
            print("1. Продолжить игру")
            print("2. Сохранить игру")
            print("3. Сохранить и выйти")
            print("4. Выйти без сохранения")
            
            action_choice = input("Выберите действие (1-4): ").strip()
            
            if action_choice == "2":
                self.save_game()
            elif action_choice == "3":
                self.save_game()
                print("Игра сохранена. До свидания!")
                break
            elif action_choice == "4":
                print("Вы выходите без сохранения.")
                print("Прогресс будет потерян, а артефакты возвращены в копилку.")
                confirm = input("Вы уверены? (да/нет): ").strip().lower()
                if confirm == "да":
                    self.return_artifacts_to_pool()
                    print("До свидания!")
                    break
            # Если выбран вариант 1 - просто продолжаем игру

# Запуск игры
if __name__ == "__main__":
    game = Game()
    game.game_loop()# artifacts_pool.py - файл для управления копилкой артефактов
import json

# Функция для инициализации копилки артефактов
def initialize_artifacts_pool():
    artifacts_pool = {
        "artifacts": [
            "Меч Древних Королей",
            "Щит Небесной Защиты",
            "Посох Вечного Пламени",
            "Лук Эльфийского Леса",
            "Амулет Мудрости",
            "Кольцо Силы",
            "Плащ Невидимости",
            "Сапоги Скорости"
        ],
        "available": [
            "Меч Древних Королей",
            "Щит Небесной Защиты",
            "Посох Вечного Пламени",
            "Лук Эльфийского Леса",
            "Амулет Мудрости",
            "Кольцо Силы",
            "Плащ Невидимости",
            "Сапоги Скорости"
        ]
    }
    
    # Сохраняем в файл
    with open('artifacts_pool.json', 'w', encoding='utf-8') as f:
        json.dump(artifacts_pool, f, indent=2, ensure_ascii=False)
    
    print("Копилка артефактов инициализирована!")
    return artifacts_pool

# Функция для генерации новых артефактов
def generate_new_artifacts_pool():
    new_artifacts = [
        "Клинок Рассвета",
        "Доспехи Ледяного Сердца",
        "Арбалет Теней",
        "Ожерелье Жизни",
        "Браслет Маны",
        "Шлем Ярости",
        "Перчатки Ловкости",
        "Пояс Выносливости"
    ]
    
    new_pool = {
        "artifacts": new_artifacts,
        "available": new_artifacts.copy()
    }
    
    with open('artifacts_pool.json', 'w', encoding='utf-8') as f:
        json.dump(new_pool, f, indent=2, ensure_ascii=False)
    
    print("Сгенерирована новая копилка артефактов!")
    return new_pool

# Функция для проверки состояния копилки
def check_pool_status():
    try:
        with open('artifacts_pool.json', 'r', encoding='utf-8') as f:
            pool = json.load(f)
        
        print(f"Всего артефактов: {len(pool['artifacts'])}")
        print(f"Доступно артефактов: {len(pool['available'])}")
        print(f"Собрано артефактов: {len(pool['artifacts']) - len(pool['available'])}")
        
        if pool['available']:
            print("\nДоступные артефакты:")
            for artifact in pool['available']:
                print(f"  - {artifact}")
        
        return pool
    except FileNotFoundError:
        print("Файл с артефактами не найден!")
        return None

# Демонстрация работы с копилкой артефактов
if __name__ == "__main__":
    print("=== ТЕСТ КОПИЛКИ АРТЕФАКТОВ ===")
    
    # Проверяем существование файла
    try:
        with open('artifacts_pool.json', 'r', encoding='utf-8') as f:
            pool = json.load(f)
        print("Копилка артефактов загружена.")
    except FileNotFoundError:
        print("Файл не найден, создаем новую копилку...")
        pool = initialize_artifacts_pool()
    
    # Показываем статус
    check_pool_status()