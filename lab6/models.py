class AmuletPart:
    def __init__(self, part_id, name):
        self._part_id = part_id
        self._name = name

    @property
    def part_id(self):
        return self._part_id

    @property
    def name(self):
        return self._name

    def __str__(self):
        return f"Часть амулета №{self._part_id}: {self._name}"

    def __repr__(self):
        return f"AmuletPart({self._part_id!r}, {self._name!r})"

    def __eq__(self, other):
        if isinstance(other, AmuletPart):
            return self._part_id == other._part_id
        return False

    def __hash__(self):
        return hash(self._part_id)


class Player:

    TOTAL_PARTS_NEEDED = 3

    def __init__(self):
        self._inventory = []
        self._collected_parts = set()

    @property
    def inventory(self):
        return list(self._inventory)

    @property
    def collected_parts(self):
        return set(self._collected_parts)

    def add_part(self, part):
        if part.part_id not in self._collected_parts:
            self._collected_parts.add(part.part_id)
            self._inventory.append(str(part))

    def has_full_amulet(self):
        return len(self._collected_parts) >= self.TOTAL_PARTS_NEEDED

    def restore_state(self, collected_parts, inventory):
        self._collected_parts = set(collected_parts)
        self._inventory = list(inventory)

    def __str__(self):
        return f"Игрок (собрано частей: {len(self._collected_parts)}/{self.TOTAL_PARTS_NEEDED})"


class Room:
    def __init__(self, key, name, description, exits, part=None):
        self._key = key
        self._name = name
        self._description = description
        self._exits = list(exits)
        self._part = part

    @property
    def key(self):
        return self._key

    @property
    def name(self):
        return self._name

    @property
    def description(self):
        return self._description

    @property
    def exits(self):
        return list(self._exits)

    @property
    def part(self):
        return self._part

    def has_uncollected_part(self, player):
        return self._part is not None and self._part.part_id not in player.collected_parts

    def take_part(self, player):
        if self.has_uncollected_part(player):
            part = self._part
            player.add_part(part)
            return part
        return None

    def enter(self, player):
        hint = " Кажется, здесь что-то блестит..." if self.has_uncollected_part(player) else ""
        return f"Вы вошли в {self._name}.{hint}"

    def use_altar(self, player):
        return False, "В этой комнате нельзя использовать амулет."

    def get_available_actions(self, player):
        base = ["осмотреться", "взять предмет"]
        return [
            "взять часть амулета (ДОСТУПНО)" if (act == "взять предмет" and self.has_uncollected_part(player))
            else ("предметов нет" if act == "взять предмет" else act)
            for act in base
        ]

    def __str__(self):
        return f"{self._name} ({self._key}): {self._description}"


class AltarRoom(Room):

    def __init__(self, key, name, description, exits):
        super().__init__(key, name, description, exits, part=None)
        self._amulet_used = False

    @property
    def amulet_used(self):
        return self._amulet_used

    @amulet_used.setter
    def amulet_used(self, value):
        self._amulet_used = bool(value)

    def enter(self, player):
        if self._amulet_used:
            return f"Вы вошли в {self._name}. Амулет уже сияет на шее статуи, тайный ход открыт."
        if player.has_full_amulet():
            return f"Вы вошли в {self._name}. Амулет в рюкзаке вибрирует — его можно использовать!"
        return f"Вы вошли в {self._name}. Статуя ждёт полный амулет (у вас {len(player.collected_parts)}/3)."

    def use_altar(self, player):
        if self._amulet_used:
            return True, "Амулет уже активирован на алтаре."
        if player.has_full_amulet():
            self._amulet_used = True
            return True, "Поздравляю! Вы вставили полный амулет и открыли тайный ход!"
        return False, "У вас недостаточно частей амулета для активации алтаря."

    def get_available_actions(self, player):
        base = ["осмотреть статую", "активировать амулет"]
        return [
            "активировать амулет (ДОСТУПНО)" if (act == "активировать амулет" and player.has_full_amulet() and not self._amulet_used)
            else ("амулет активирован" if (act == "активировать амулет" and self._amulet_used)
                  else ("активировать амулет (нужны все 3 части)" if act == "активировать амулет" else act))
            for act in base
        ]
