import json
import pytest
from models import AmuletPart
from game import TempleGame
from storage import SaveManager


@pytest.mark.parametrize(
    "room_key, part_ids",
    [
        ("entrance", []),
        ("frescoes", [1]),
        ("treasury", [1, 2]),
        ("altar", [1, 2, 3]),
    ],
)
def test_save_and_load_game(tmp_path, room_key, part_ids):
    save_path = tmp_path / "temple_save.json"
    manager = SaveManager(filename=save_path)

    game = TempleGame(save_manager=manager)
    for pid in part_ids:
        game.player.add_part(AmuletPart(pid, f"Часть {pid}"))
    if room_key != "entrance":
        game.move(room_key)

    manager.save(game)
    assert save_path.exists()

    new_game = TempleGame(save_manager=manager)
    manager.load(new_game)

    assert new_game.current_room.key == room_key
    assert new_game.player.collected_parts == set(part_ids)
    assert len(new_game.player.inventory) == len(part_ids)


def test_load_corrupted_json_raises(tmp_path):
    bad_file = tmp_path / "broken_save.json"
    bad_file.write_text("{broken_json: 123, missing_bracket", encoding="utf-8")

    manager = SaveManager(filename=bad_file)
    game = TempleGame(save_manager=manager)

    with pytest.raises(json.JSONDecodeError):
        manager.load(game)