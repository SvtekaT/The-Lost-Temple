import pytest
import temple


@pytest.mark.parametrize(
    "collected, expected",
    [
        (set(), []),
        ({1}, ["Часть амулета №1"]),
        ({1, 3}, ["Часть амулета №1", "Часть амулета №3"]),
        ({1, 2, 3}, ["Часть амулета №1", "Часть амулета №2", "Часть амулета №3"]),
    ],
)
def test_get_collected_parts_list(collected, expected):
    assert temple.get_collected_parts_list(collected) == expected


@pytest.mark.parametrize(
    "collected, expected_missing",
    [
        (set(), [1, 2, 3]),
        ({1}, [2, 3]),
        ({2, 3}, [1]),
        ({1, 2, 3}, []),
    ],
)
def test_get_missing_parts(collected, expected_missing):
    assert temple.get_missing_parts(collected) == expected_missing


@pytest.mark.parametrize(
    "collected, used, expected_second_action",
    [
        ({1, 2}, False, "активировать амулет (нужны все части)"),
        ({1, 2, 3}, False, "вставить амулет в статую (ДОСТУПНО)"),
        ({1, 2, 3}, True, "амулет уже активирован"),
    ],
)
def test_get_altar_actions(collected, used, expected_second_action):
    actions = temple.get_altar_actions(collected, amulet_used=used)
    assert actions[0] == "осмотреть статую"
    assert actions[1] == expected_second_action


@pytest.mark.parametrize(
    "collected, expected_rooms",
    [
        (set(), ["frescoes", "treasury", "trap"]),
        ({1}, ["treasury", "trap"]),
        ({1, 3}, ["treasury"]),
        ({1, 2, 3}, []),
    ],
)
def test_get_rooms_with_items(collected, expected_rooms):
    assert temple.get_rooms_with_items(collected) == expected_rooms
