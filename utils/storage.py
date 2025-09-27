import csv
import json

def save_json(path: str, data: list[dict]):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def save_csv(path: str, data: list[dict]):
    if not data:
        return
    with open(path, "w", newline="", encoding="utf-8") as f_csv:
        writer = csv.DictWriter(f_csv, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)
