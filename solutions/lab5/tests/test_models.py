from __future__ import annotations
import csv
import json
import os
import tempfile
from pathlib import Path
from course_tracker.exceptions import StorageError


class JsonStateStorage:
    def __init__(self, filepath: str = "data/state.json"):
        self.filepath = Path(filepath)

    def load(self) -> dict:
        if not self.filepath.exists():
            return {}
        try:
            content = self.filepath.read_text(encoding="utf-8").strip()
            return json.loads(content) if content else {}
        except (OSError, json.JSONDecodeError) as e:
            raise StorageError(f"Ошибка чтения файла состояния: {e}") from e

    def save_atomic(self, payload: dict) -> None:
        self.filepath.parent.mkdir(parents=True, exist_ok=True)
        tmp_path = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=self.filepath.parent,
                delete=False,
                suffix=".tmp",
            ) as tmp_file:
                tmp_path = Path(tmp_file.name)
                json.dump(payload, tmp_file, ensure_ascii=False, indent=2)
            os.replace(tmp_path, self.filepath)
        except OSError as e:
            if tmp_path and tmp_path.exists():
                tmp_path.unlink(missing_ok=True)
            raise StorageError(f"Ошибка атомарного сохранения: {e}") from e


def export_to_json(filepath: str, rows: list[dict]) -> None:
    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with path.open("w", encoding="utf-8") as f:
            json.dump(rows, f, ensure_ascii=False, indent=2)
    except OSError as e:
        raise StorageError(f"Ошибка экспорта в JSON: {e}") from e


def export_to_csv(filepath: str, rows: list[dict]) -> None:
    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = ["student_id", "full_name", "group", "attempts", "completed_labs", "avg_score"]
    try:
        with path.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
    except OSError as e:
        raise StorageError(f"Ошибка экспорта в CSV: {e}") from e