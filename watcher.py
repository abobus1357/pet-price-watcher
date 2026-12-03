import argparse
import csv
from pathlib import Path

REQUIRED_COLUMNS = {"id", "name", "price"}


def read_prices(path):
    rows = []

    with open(path, encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        columns = set(reader.fieldnames or [])

        if not REQUIRED_COLUMNS.issubset(columns):
            raise ValueError("Нужны колонки: id, name, price")

        for number, row in enumerate(reader, start=2):
            price_text = str(row["price"]).replace(" ", "").replace(",", ".")

            try:
                price = float(price_text)
            except ValueError as error:
                raise ValueError(f"Строка {number}: цена не число") from error

            rows.append(
                {
                    "id": row["id"],
                    "name": row["name"],
                    "price": price,
                }
            )

    return rows


def compare(old_rows, new_rows, threshold=0.0):
    old_map = {row["id"]: row for row in old_rows}
    new_map = {row["id"]: row for row in new_rows}

    changes = []
    added = []
    removed = []

    for item_id in sorted(new_map):
        if item_id not in old_map:
            added.append(new_map[item_id])
            continue

        before = old_map[item_id]["price"]
        after = new_map[item_id]["price"]

        if before == 0:
            continue

        percent = (after - before) / before * 100

        if abs(percent) >= threshold:
            changes.append(
                {
                    "id": item_id,
                    "name": new_map[item_id]["name"],
                    "old_price": before,
                    "new_price": after,
                    "percent": percent,
                }
            )

    for item_id in sorted(old_map):
        if item_id not in new_map:
            removed.append(old_map[item_id])

    return changes, added, removed


def save_report(changes, path):
    with open(path, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file)
        writer.writerow(["id", "name", "old_price", "new_price", "percent"])

        for change in changes:
            writer.writerow(
                [
                    change["id"],
                    change["name"],
                    f"{change['old_price']:.2f}",
                    f"{change['new_price']:.2f}",
                    f"{change['percent']:.2f}",
                ]
            )


def print_report(changes, added, removed, threshold):
    print(f"Изменения цен (порог {threshold:g}%):")

    if changes:
        for change in changes:
            sign = "+" if change["percent"] > 0 else ""
            print(
                f"{change['id']:>3}  {change['name']:<30}  "
                f"{change['old_price']:.2f} -> {change['new_price']:.2f}  "
                f"{sign}{change['percent']:.2f}%"
            )
    else:
        print("нет")

    print(f"Новых товаров: {len(added)}")
    print(f"Пропавших товаров: {len(removed)}")


def main():
    parser = argparse.ArgumentParser(description="Сравнение цен из двух CSV")
    parser.add_argument("old", help="старый файл с ценами")
    parser.add_argument("new", help="новый файл с ценами")
    parser.add_argument("--threshold", type=float, default=5.0)
    parser.add_argument("--output", help="куда сохранить отчёт")
    args = parser.parse_args()

    old_rows = read_prices(args.old)
    new_rows = read_prices(args.new)

    changes, added, removed = compare(old_rows, new_rows, args.threshold)
    print_report(changes, added, removed, args.threshold)

    if args.output:
        save_report(changes, args.output)
        print(f"Отчёт сохранён: {args.output}")


if __name__ == "__main__":
    main()
