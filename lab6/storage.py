import json


class SaveManager:
    def __init__(self, filename="temple_save.json"):
        self._filename = filename

    @property
    def filename(self):
        return self._filename

    def save(self, game):
        altar = game.rooms.get("altar")
        data = {
            "current_room": game.current_room.key,
            "collected_parts": list(game.player.collected_parts),
            "inventory": game.player.inventory,
            "solved_puzzles": list(game.solved_puzzles),
            "amulet_used": altar.amulet_used if hasattr(altar, "amulet_used") else False,
        }
        with open(self._filename, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)

    def load(self, game):
        with open(self._filename, "r", encoding="utf-8") as f:
            data = json.load(f)

        game.restore_from_data(data)
