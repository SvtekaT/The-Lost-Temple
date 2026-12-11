import random

rooms = [
    "entrance",
    "frescoes",
    "treasury",
    "trap",
    "altar",
    "secret",
]

ROOMS = {
    "entrance": {
        "name": "Вход",
        "description": "Длинный пустой коридор, пыль летает в воздухе. "
                       "Каменные стены уходят вдаль, оставляя лишь несколько проходов.",
        "exits": ["frescoes", "treasury", "trap", "altar"],
    },
    "frescoes": {
        "name": "Зал фресок",
        "description": "В этой комнате не так много предметов: один стол, одна полка. "
                       "Зато стены украшены большим количеством разных фресок. "
                       "Интересно, кто их рисовал?",
        "exits": ["entrance", "treasury", "trap", "altar"],
        "part": 1,
    },
    "treasury": {
        "name": "Сокровищница",
        "description": "Самая заполненная комната. Много сундуков и полок, но они пустые. "
                       "Ни единой золотой монетки или драгоценного камня. "
                       "Кажется, кто-то успел всё обчистить до вас.",
        "exits": ["entrance", "frescoes", "trap", "altar"],
        "part": 2,
    },
    "trap": {
        "name": "Ловушка",
        "description": "Пустая комната? Если не считать маленьких отверстий в стенах. "
                       "Это похоже на ловушку со стрелами. Нужно быть осторожнее.",
        "exits": ["entrance", "frescoes", "treasury", "altar"],
        "part": 3,
    },
    "altar": {
        "name": "Алтарь",
        "description": "По центру комнаты стоит большая статуя. "
                       "Кажется, это алтарь — на шее статуи отлично бы подошёл амулет.",
        "exits": ["entrance", "frescoes", "treasury", "trap"],
    },
    "secret": {
        "name": "Тайный ход",
        "description": "Узкий проход, ведущий к выходу из храма.",
        "exits": [],
    },
}

START_ROOM = "entrance"
AMULET_PARTS = [1, 2, 3]
AMULET_PARTS_NEEDED = len(AMULET_PARTS)

parts = set()
inventory = []
solved_puzzles = set()



def get_collected_parts_list(collected_parts):
    return [f"Часть амулета №{p}" for p in AMULET_PARTS if p in collected_parts]


def get_missing_parts(collected_parts):
    return [p for p in AMULET_PARTS if p not in collected_parts]


def get_altar_actions(collected_parts, amulet_used=False):
    base_actions = ["осмотреть статую", "активировать амулет"]
    return [
        "вставить амулет в статую (ДОСТУПНО)" if (act == "активировать амулет" and has_all(collected_parts, AMULET_PARTS_NEEDED) and not amulet_used)
        else ("амулет уже активирован" if (act == "активировать амулет" and amulet_used)
              else ("активировать амулет (нужны все части)" if act == "активировать амулет" else act))
        for act in base_actions
    ]


def get_rooms_with_items(collected_parts):
    return [
        room_key
        for room_key, info in ROOMS.items()
        for part_id in ([info["part"]] if "part" in info else [])
        if part_id not in collected_parts
    ]


def show_help():
    print("Доступные команды:")
    print("help, look, go <комната>, take, use, status, save, load, exit.")


def describe(room):
    info = ROOMS[room]
    print(f"Вы находитесь в: {info['name']} ({room})")
    print(info["description"])
    exits = ", ".join([r for r in rooms if r != room and r != "secret"])
    print(f"Доступные переходы: {exits}")


def move(room, direction):
    exits = ROOMS[room]["exits"]
    if direction == "secret":
        return direction, f"Вы переходите в: {ROOMS[direction]['name']}"
    elif direction not in exits:
        return room, "Такого перехода нет из этого зала."
    return direction, f"Вы переходите в: {ROOMS[direction]['name']}"


def has_all(current_parts, needed):
    return len(current_parts) >= needed


def random_event(room):
    chance = random.random()

    if room == "trap" and chance < 0.3:
        return "Ловушка сработала! Стрелы свистят мимо вас — вы едва увернулись!"

    if chance < 0.1:
        return "Произошёл обвал! Часть потолка рухнула, но вы успели отскочить."

    if chance < 0.2:
        return "Вы нашли подсказку, нацарапанную на стене: «Три части — один путь»."

    return None
