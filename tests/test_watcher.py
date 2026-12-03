from pathlib import Path

import pytest

from watcher import compare, read_prices, save_report

FIXTURES = Path(__file__).parent / "fixtures"


def test_read_prices():
    rows = read_prices(FIXTURES / "old.csv")

    assert len(rows) == 3
    assert rows[0] == {"id": "1", "name": "Входная дверь Тест", "price": 41000.0}


def test_compare_finds_changes():
    changes, added, removed = compare(
        read_prices(FIXTURES / "old.csv"),
        read_prices(FIXTURES / "new.csv"),
        threshold=5,
    )

    assert len(changes) == 2
    assert len(added) == 1
    assert len(removed) == 0

    door = next(change for change in changes if change["id"] == "1")
    assert door["old_price"] == 41000.0
    assert door["new_price"] == 45000.0
    assert round(door["percent"], 2) == 9.76


def test_threshold_filters_small_changes():
    old = [{"id": "1", "name": "Товар", "price": 100.0}]
    new = [{"id": "1", "name": "Товар", "price": 102.0}]

    changes, _, _ = compare(old, new, threshold=5)

    assert changes == []


def test_added_and_removed_items():
    old = [{"id": "1", "name": "Старый", "price": 100.0}]
    new = [{"id": "2", "name": "Новый", "price": 200.0}]

    changes, added, removed = compare(old, new, threshold=0)

    assert changes == []
    assert added[0]["id"] == "2"
    assert removed[0]["id"] == "1"


def test_bad_price(tmp_path):
    file = tmp_path / "bad.csv"
    file.write_text("id,name,price\n1,Товар,дорого\n", encoding="utf-8")

    with pytest.raises(ValueError, match="цена не число"):
        read_prices(file)


def test_missing_columns(tmp_path):
    file = tmp_path / "bad.csv"
    file.write_text("id,price\n1,100\n", encoding="utf-8")

    with pytest.raises(ValueError, match="Нужны колонки"):
        read_prices(file)


def test_save_report(tmp_path):
    changes = [
        {
            "id": "1",
            "name": "Товар",
            "old_price": 100.0,
            "new_price": 110.0,
            "percent": 10.0,
        }
    ]
    file = tmp_path / "report.csv"

    save_report(changes, file)

    text = file.read_text(encoding="utf-8-sig")
    assert "old_price,new_price,percent" in text
    assert "100.00,110.00,10.00" in text
