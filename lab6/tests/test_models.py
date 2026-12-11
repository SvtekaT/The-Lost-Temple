import pytest
from models import AmuletPart, Player, Room, AltarRoom
from game import TempleGame


def test_str_methods():
    part = AmuletPart(1, "Солнечный диск")
    assert "Часть амулета №1" in str(part)
    assert "Солнечный диск" in str(part)

    room = Room("frescoes", "Зал фресок", "Красивые стены", ["entrance"], part=part)
    assert "Зал фресок" in str(room)
    assert "frescoes" in str(room)


def test_amulet_assembly_and_encapsulation():
    player = Player()
    p1 = AmuletPart(1, "Диск")
    p2 = AmuletPart(2, "Осколок")
    p3 = AmuletPart(3, "Сердце")

    # Проверка инкапсуляции: изменение возвращаемого списка не меняет _inventory
    inv_copy = player.inventory
    inv_copy.append("Поддельный предмет")
    assert player.inventory == []

    # Проверка сборки
    player.add_part(p1)
    assert not player.has_full_amulet()
    player.add_part(p2)
    player.add_part(p3)
    assert player.has_full_amulet()
    assert len(player.inventory) == 3


@pytest.mark.parametrize(
    "parts_count, expected_success",
    [
        (0, False),
        (1, False),
        (2, False),
        (3, True),
    ],
)
def test_altar_room_full_and_partial_amulet(parts_count, expected_success):
    player = Player()
    for i in range(1, parts_count + 1):
        player.add_part(AmuletPart(i, f"Часть {i}"))

    altar = AltarRoom("altar", "Алтарь", "Статуя", ["entrance"])
    success, message = altar.use_altar(player)

    assert success is expected_success
    assert altar.amulet_used is expected_success


@pytest.mark.parametrize(
    "room_obj",
    [
        Room("frescoes", "Зал фресок", "Описание", ["entrance"]),
        AltarRoom("altar", "Алтарь", "Описание", ["entrance"]),
    ],
)
def test_polymorphism_enter_and_use_altar(room_obj):
    player = Player()
    for i in range(1, 4):
        player.add_part(AmuletPart(i, f"Часть {i}"))

    enter_msg = room_obj.enter(player)
    assert isinstance(enter_msg, str)

    success, action_msg = room_obj.use_altar(player)
    if isinstance(room_obj, AltarRoom):
        assert success is True
        assert "Поздравляю" in action_msg
    else:
        assert success is False
        assert "нельзя использовать" in action_msg


@pytest.mark.parametrize("collected_ids", [[], [1], [1, 3], [1, 2, 3]])
def test_missing_and_collected_parts_disjoint(collected_ids):
    game = TempleGame()
    for pid in collected_ids:
        game.player.add_part(AmuletPart(pid, f"Часть {pid}"))

    collected = game.player.collected_parts
    missing = set(game.get_missing_parts())

    assert collected.isdisjoint(missing)
    assert collected | missing == {1, 2, 3}
