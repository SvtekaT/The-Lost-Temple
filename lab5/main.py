import json
import temple
import storage


def main():
    print("Здравствуй, искатель приключений. Я помогу тебе выбраться.")
    print("Собери три части амулета и открой потайной ход.")
    temple.show_help()

    room = temple.START_ROOM
    amulet_used = False
    final = False

    temple.describe(room)

    while not final:
        now = input("\nЧто будете делать? ").strip().lower()

        if now == "exit":
            print("Вы покидаете храм. До встречи!")
            break

        elif now == "help":
            temple.show_help()

        elif now == "status":
            print("Собранные части:", temple.get_collected_parts_list(temple.parts) or "нет")
            print("Недостающие части:", temple.get_missing_parts(temple.parts) or "все собраны!")
            print("Комнаты с оставшимися предметами:", temple.get_rooms_with_items(temple.parts) or "нет")
            if room == "altar":
                print("Действия у алтаря:", temple.get_altar_actions(temple.parts, amulet_used))

        elif now == "save":
            state = {
                "current_room": room,
                "collected_parts": temple.parts,
                "inventory": temple.inventory,
                "solved_puzzles": temple.solved_puzzles,
                "amulet_used": amulet_used,
            }
            storage.save_game(state)
            print("Игра успешно сохранена в temple_save.json.")

        elif now == "load":
            try:
                state = storage.load_game()
                room = state["current_room"]
                temple.parts = state["collected_parts"]
                temple.inventory = state["inventory"]
                temple.solved_puzzles = state["solved_puzzles"]
                amulet_used = state["amulet_used"]
                print("Сохранение успешно загружено!")
                temple.describe(room)
            except FileNotFoundError:
                print("Файл сохранения не найден.")
            except (json.JSONDecodeError, ValueError):
                print("Ошибка: файл сохранения повреждён.")

        elif now == "look":
            temple.describe(room)
            room_info = temple.ROOMS[room]
            if "part" in room_info and room_info["part"] not in temple.parts:
                print("Кажется, здесь что-то блестит...")
            if room == "altar":
                print("Доступные действия у алтаря:", ", ".join(temple.get_altar_actions(temple.parts, amulet_used)))

        elif now.startswith("go "):
            direction = now[3:].strip()
            new_room, message = temple.move(room, direction)

            if new_room == "secret":
                if amulet_used:
                    print("Вы смогли выбраться!")
                    print("Победа!")
                    final = True
                    break
                else:
                    print("Проход закрыт. Сначала используйте амулет на алтаре.")
                    continue

            room = new_room
            print(message)
            temple.describe(room)

        elif now == "take":
            room_info = temple.ROOMS[room]
            part_id = room_info.get("part")

            if part_id and part_id not in temple.parts:
                temple.parts.add(part_id)
                temple.inventory.append(f"Часть амулета №{part_id}")
                print(f"Поздравляю! Вы нашли часть амулета ({len(temple.parts)}/3).")
            else:
                print("Кажется, здесь больше ничего нет.")

        elif now == "use":
            if room == "altar":
                if temple.has_all(temple.parts, temple.AMULET_PARTS_NEEDED):
                    print("Поздравляю! Вы открыли тайный ход!")
                    amulet_used = True
                    temple.solved_puzzles.add("altar_amulet")
                else:
                    print("У вас недостаточно частей амулета.")
            else:
                print("В этой комнате нельзя использовать амулет.")

        else:
            print("Прошу прощения, я не поняла, что вы хотите сделать.")

        event = temple.random_event(room)
        if event:
            print(f"\n[Событие] {event}")


if __name__ == "__main__":
    main()
