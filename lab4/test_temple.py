import temple


def test_has_all():
    assert temple.has_all({1, 2, 3}, 3) == True
    assert temple.has_all({1, 2}, 3) == False
    assert temple.has_all(set(), 3) == False


def test_describe(capsys):
    temple.describe("entrance")
    captured = capsys.readouterr()
    assert "Вход" in captured.out
    assert "entrance" in captured.out


def test_parts_labels():
    labels = temple.parts_labels({1, 2})
    assert "часть: 1" in labels
    assert "часть: 2" in labels
    assert len(labels) == 2


def test_long_rooms():
    result = temple.long_rooms(temple.rooms)
    assert "entrance" in result
    assert "frescoes" in result
    assert "trap" not in result