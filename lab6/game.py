import json
import random
from models import AmuletPart, Player, Room, AltarRoom
from storage import SaveManager


class TempleGame:
    ALL_PART_IDS = [1, 2, 3]

    def __init__(self, save_manager=None):
        self._player = Player()
        self._save_manager = save_manager or SaveManager()
        self._solved_puzzles = set()
        self._rooms = self._create_rooms()
        self._current_room = self._rooms["entrance"]
        self._is_finished = False

    def _create_rooms(self):
        part1 = AmuletPart(1, "Солнечный диск")
        part2 = AmuletPart(2, "Лунный осколок")
        part3 = AmuletPart(3, "Звёздное сердце")

        return {
            "entrance": Room(
                "entrance",
                "Вход",
                "Длинный пустой коридор, пыль летает в воздухе.",
                ["frescoes", "treasury", "trap", "altar"],
            ),
            "frescoes": Room(
                "frescoes",
                "Зал фресок",
                "Стены украшены древними фресками. В углу стоит каменный стол.",
                ["entrance", "treasury", "trap", "altar"],
                part=part1,
            ),
            "treasury": Room(
                "treasury",
                "Сокровищница",
                "Много сундуков и полок, почти всё разграблено.",
                ["entrance", "frescoes", "trap", "altar"],
                part=part2,
            ),
            "trap": Room(
                "trap",
                "Ловушка",
                "В стенах видны маленькие отверстия для стрел.",
                ["entrance", "frescoes", "treasury", "altar"],
                part=part3,
            ),
            "altar": AltarRoom(
                "altar",
                "Алтарь",
                "По центру комнаты стоит большая статуя с выемкой на шее.",
                ["entrance", "frescoes", "treasury", "trap"],
            ),
            "secret": Room(
                "secret",
                "Тайный ход",
                "Узкий проход, ведущий к выходу из храма.",
                [],
            ),
        }

    @property
    def player(self):
        return self._player

    @property
    def rooms(self):
        return self._rooms

    @property
    def current_room(self):
        return self._current_room

    @property
    def solved_puzzles(self):
        return set(self._solved_puzzles)

    def get_collected_parts_list(self):
        return [f"Часть №{p}" for p in self.ALL_PART_IDS if p in self._player.collected_parts]

    def get_missing_parts(self):
        return [p for p in self.ALL_PART_IDS if p not in self._player.collected_parts]

    def get_rooms_with_items(self):
        return [
            room_key
            for room_key, room_obj in self._rooms.items()
            for part_obj in ([room_obj.part] if room_obj.part is not None else [])
            if part_obj.part_id not in self._player.collected_parts
        ]

    def restore_from_data(self, data):
        room_key = data["current_room"]
        if room_key not in self._rooms:
            raise ValueError(f"Неизвестная комната: {room_key}")

        self._current_room = self._rooms[room_key]
        self._player.restore_state(data["collected_parts"], data["inventory"])
        self._solved_puzzles = set(data["solved_puzzles"])

        altar = self._rooms["altar"]
        if isinstance(altar, AltarRoom):
            altar.amulet_used = bool(data.get("amulet_used", "altar_amulet" in self._solved_puzzles))

    def move(self, direction):
        if direction == "secret":
            altar = self._rooms["altar"]
            if isinstance(altar, AltarRoom) and altar.amulet_used:
                self._current_room = self._rooms["secret"]
                self._is_finished = True
                return "Вы вошли в Тайный ход и выбрались из храма! Победа!"
            return "Проход закрыт. Сначала используйте амулет на алтаре."

        if direction not in self._current_room.exits:
            return "Такого перехода нет из этого зала."

        self._current_room = self._rooms[direction]
        # Полиморфный вызов enter() (работает по-разному для Room и AltarRoom)
        return self._current_room.enter(self._player)

    def random_event(self):
        chance = random.random()
        if self._current_room.key == "trap" and chance < 0.3:
            return "Ловушка сработала! Стрелы свистят мимо вас — вы едва увернулись!"
        if chance < 0.1:
            return "Произошёл обвал! Часть потолка рухнула, но вы успели отскочить."
        if chance < 0.2:
            return "Вы нашли подсказку на стене: «Три части — один путь»."
        return None

    def show_help(self):
        print("Доступные команды: help, look, go <комната>, take, use, status, save, load, exit.")

    def describe_current_room(self):
        print(self._current_room)
        exits = ", ".join(self._current_room.exits)
        print(f"Доступные переходы: {exits}")
        print("Доступные действия:", ", ".join(self._current_room.get_available_actions(self._player)))

    def run(self):
        print("Здравствуй, искатель приключений. Собери три части амулета и открой потайной ход.")
        self.show_help()
        self.describe_current_room()

        while not self._is_finished:
            command = input("\nЧто будете делать? ").strip().lower()

            if command == "exit":
                print("Вы покидаете храм. До встречи!")
                break

            elif command == "help":
                self.show_help()

            elif command == "look":
                self.describe_current_room()

            elif command == "status":
                print(self._player)
                print("Собранные части:", self.get_collected_parts_list() or "нет")
                print("Недостающие части:", self.get_missing_parts() or "все собраны!")
                print("Комнаты с предметами:", self.get_rooms_with_items() or "нет")

            elif command == "save":
                self._save_manager.save(self)
                print(f"Игра сохранена в {self._save_manager.filename}.")

            elif command == "load":
                try:
                    self._save_manager.load(self)
                    print("Сохранение успешно загружено!")
                    self.describe_current_room()
                except FileNotFoundError:
                    print("Файл сохранения не найден.")
                except (json.JSONDecodeError, ValueError):
                    print("Ошибка: файл сохранения повреждён.")

            elif command.startswith("go "):
                direction = command[3:].strip()
                msg = self.move(direction)
                print(msg)
                if not self._is_finished and direction in self._rooms and direction == self._current_room.key:
                    self.describe_current_room()

            elif command == "take":
                taken = self._current_room.take_part(self._player)
                if taken:
                    print(f"Вы нашли: {taken} ({len(self._player.collected_parts)}/3).")
                else:
                    print("Здесь больше нечего брать.")

            elif command == "use":
                success, msg = self._current_room.use_altar(self._player)
                print(msg)
                if success:
                    self._solved_puzzles.add("altar_amulet")

            else:
                print("Неизвестная команда. Введите help для списка команд.")

            if not self._is_finished:
                event = self.random_event()
                if event:
                    print(f"\n[Событие] {event}")
