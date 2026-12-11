import json
import pytest
import storage


@pytest.mark.parametrize(
    "parts_set, room, inventory, puzzles",
    [
        (set(), "entrance", [], set()),
        ({1}, "frescoes", ["Часть амулета №1"], set()),
        ({1, 2}, "treasury", ["Часть амулета №1", "Часть амулета №2"], set()),
        ({1, 2, 3}, "altar", ["Часть амулета №1", "Часть амулета №2", "Часть амулета №3"], {"altar_amulet"}),
    ],
)
def test_save_and_load_game(tmp_path, parts_set, room, inventory, puzzles):
    save_file = tmp_path / "temple_save.json"
    state = {
        "current_room": room,
        "collected_parts": parts_set,
        "inventory": inventory,
        "solved_puzzles": puzzles,
        "amulet_used": len(parts_set) == 3,
    }

    storage.save_game(state, filename=save_file)
    assert save_file.exists()

    loaded_state = storage.load_game(filename=save_file)
    assert loaded_state["current_room"] == room
    assert loaded_state["collected_parts"] == parts_set
    assert loaded_state["inventory"] == inventory
    assert loaded_state["solved_puzzles"] == puzzles
    assert loaded_state["amulet_used"] == (len(parts_set) == 3)


def test_load_corrupted_json(tmp_path):
    bad_file = tmp_path / "broken_save.json"
    bad_file.write_text("{broken_json: 123, missing_bracket", encoding="utf-8")

    with pytest.raises(json.JSONDecodeError):
        storage.load_game(filename=bad_file)


def test_load_invalid_structure(tmp_path):
    invalid_file = tmp_path / "invalid_keys.json"
    invalid_file.write_text('{"wrong_key": 123}', encoding="utf-8")

    with pytest.raises(ValueError):
        storage.load_game(filename=invalid_file)
