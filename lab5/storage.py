import json

DEFAULT_SAVE_FILE = "temple_save.json"


def save_game(state, filename=DEFAULT_SAVE_FILE):
    data_to_save = {
        "current_room": state["current_room"],
        "collected_parts": list(state["collected_parts"]),
        "inventory": list(state["inventory"]),
        "solved_puzzles": list(state["solved_puzzles"]),
        "amulet_used": state.get("amulet_used", False),
    }
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data_to_save, f, ensure_ascii=False, indent=4)


def load_game(filename=DEFAULT_SAVE_FILE):
    with open(filename, "r", encoding="utf-8") as f:
        data = json.load(f)
    return {
        "current_room": data["current_room"],
        "collected_parts": set(data["collected_parts"]),
        "inventory": list(data["inventory"]),
        "solved_puzzles": set(data["solved_puzzles"]),
        "amulet_used": bool(data.get("amulet_used", False)),
    }
