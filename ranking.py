"""難易度ごとのランキング（クリアターン）を CSV で読み書きするモジュール。

CSV は db/{difficulty}.csv（列: 名前, turn）。turn は「クリアしたターン数」で、
少ないほど上位。並び順は turn 降順（元コードの表示ロジックに合わせている）。
"""
import csv
from pathlib import Path

DB_DIR = Path(__file__).resolve().parent / "db"
FIELDNAMES = ["名前", "turn"]


def _path(difficulty: str) -> Path:
    return DB_DIR / f"{difficulty}.csv"


def load_sorted(difficulty: str) -> list[dict]:
    """CSV を読み込み、turn 降順で返す（保存はしない・敗北画面用）。"""
    with open(_path(difficulty), "r", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    return sorted(rows, key=lambda r: int(r["turn"]), reverse=True)


def add_and_save(difficulty: str, name: str, turn) -> tuple[list[dict], int]:
    """新しいスコアを追加して turn 降順で並べ替え、CSV に書き戻す（勝利画面用）。

    戻り値: (並べ替え済みの全行, 追加したスコアの順位)。
    順位は「turn が少ないほど上位」で 1 位が最上位。
    """
    with open(_path(difficulty), "r", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    added = {"名前": name, "turn": turn}
    rows.append(added)
    rows.sort(key=lambda r: int(r["turn"]), reverse=True)

    user_rank = len(rows)
    for i, row in enumerate(rows):
        if row is added:
            user_rank = len(rows) - i
            break

    with open(_path(difficulty), "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)

    return rows, user_rank
