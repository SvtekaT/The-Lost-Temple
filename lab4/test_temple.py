import temple


def test_has_all():
    assert temple.has_all({1, 2, 3}, 3)
    assert temple.has_all({1, 2}, 3) == False
    assert temple.has_all(set(), 3) == False


def test_describe(capsys):
    temple.describe("entrance")
    captured = capsys.readouterr()
    assert "Вход" in captured.out
    assert "entrance" in captured.out

def test_move():
    new_room, message = temple.move("entrance", "frescoes")
    assert new_room == "frescoes"
    assert "Вы переходите в: Зал фресок" in message

    new_room, message = temple.move("entrance", "secret")
    assert new_room == "secret"
    assert "Вы переходите в: Тайный ход" in message

    new_room, message = temple.move("entrance", "kitchen")
    assert new_room == "entrance"
    assert message == "Такого перехода нет из этого зала."

def test_random_event():
    possible_events = {
        "Ловушка сработала! Стрелы свистят мимо вас — вы едва увернулись!",
        "Произошёл обвал! Часть потолка рухнула, но вы успели отскочить.",
        "Вы нашли подсказку, нацарапанную на стене: «Три части — один путь».",
        None,
    }

    for i in range(100):
        event = temple.random_event("entrance")
        assert event in possible_events