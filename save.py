# save.py
# ЛР 2. Сохранение и загрузка мира (JSON), лог (game.log), результаты (records.csv).

import csv
import json
import logging
from datetime import datetime
from pathlib import Path

from constants import WORLD_SIZE, PLAYER_NAME, WOOD

BASE_DIR = Path(__file__).resolve().parent
SAVE_FILE = BASE_DIR / "world_save.json"
LOG_FILE = BASE_DIR / "game.log"
RECORDS_FILE = BASE_DIR / "records.csv"


def setup_logging():
    logging.basicConfig(
        filename=LOG_FILE,
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        encoding="utf-8",
    )


def is_valid(data):
    # Простая проверка: мир 50x50, в клетках только 0, 1, 2, есть инвентарь и позиция
    world = data["world"]
    if len(world) != WORLD_SIZE:
        return False
    for line in world:
        if len(line) != WORLD_SIZE:
            return False
        for block in line:
            if block not in (0, 1, 2):
                return False
    player = data["player"]
    return world[player["row"]][player["col"]] == 0 and "inventory" in player


def load_world():
    # Возвращает данные сохранения или None, если файла нет или он испорчен
    if not SAVE_FILE.exists():
        logging.info("Сохранения нет, создаётся новый мир")
        return None
    try:
        with open(SAVE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not is_valid(data):
            raise ValueError("неверные данные сохранения")
    except (json.JSONDecodeError, ValueError, KeyError, TypeError, IndexError, OSError) as e:
        logging.error("Не удалось загрузить world_save.json: %s. Создаётся новый мир", e)
        return None
    logging.info("Мир загружен из world_save.json")
    return data


def save_world(world, player):
    # Записываем сохранение в JSON. Каждая строка мира пишется в одну строку файла
    p = player
    try:
        with open(SAVE_FILE, "w", encoding="utf-8") as f:
            f.write("{\n")
            f.write('  "version": 1,\n')
            f.write('  "player_name": ' + json.dumps(PLAYER_NAME, ensure_ascii=False) + ",\n")
            f.write('  "saved_at": "' + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + '",\n')
            f.write('  "world": [\n')
            for i, line in enumerate(world.tiles):
                comma = "," if i < WORLD_SIZE - 1 else ""
                f.write("    " + json.dumps(line) + comma + "\n")
            f.write("  ],\n")
            f.write('  "player": {"col": %d, "row": %d, "inventory": %s, "selected_block": %d},\n' % (
                p.col, p.row, json.dumps(p.inventory), p.selected_block))
            f.write('  "stats": {"mined": %d, "placed": %d, "built_blocks": %d}\n' % (
                p.mined, p.placed, p.placed))
            f.write("}\n")
    except OSError as e:
        logging.error("Не удалось сохранить мир: %s", e)
        return False
    logging.info("Мир сохранён в world_save.json")
    return True


def restore_player(player, data):
    # Возвращаем игроку позицию, инвентарь и счётчики из сохранения
    p = data["player"]
    player.col = p["col"]
    player.row = p["row"]
    player.inventory = p["inventory"]
    player.selected_block = p.get("selected_block", WOOD)
    stats = data.get("stats", {})
    player.mined = stats.get("mined", 0)
    player.placed = stats.get("placed", 0)


def save_record(player):
    # Дописываем результат игры в records.csv
    try:
        new_file = not RECORDS_FILE.exists()
        with open(RECORDS_FILE, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            if new_file:
                writer.writerow(["name", "date", "mined", "built"])
            date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            writer.writerow([PLAYER_NAME, date, player.mined, player.placed])
    except OSError as e:
        logging.error("Не удалось записать records.csv: %s", e)
        return
    logging.info("Результат записан в records.csv")
