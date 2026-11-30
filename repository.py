"""저장소(Repository): JSON 파일(inventory.json, rentals.json) 입출력 전담."""
import json
from pathlib import Path

class JsonRentalRepository:
    def __init__(self, inv_path: str, rent_path: str):
        self.inv_path, self.rent_path = Path(inv_path), Path(rent_path)
    def _load(self, path: Path, default):
        if not path.exists(): return default
        with path.open("r", encoding="utf-8") as f: return json.load(f)
    def _save(self, path: Path, data):
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as f: json.dump(data, f, ensure_ascii=False, indent=2)
    def load_inventory(self) -> dict: return self._load(self.inv_path, {})
    def save_inventory(self, inventory: dict) -> None: self._save(self.inv_path, inventory)
    def load_rentals(self) -> list: return self._load(self.rent_path, [])
    def save_rentals(self, rentals: list) -> None: self._save(self.rent_path, rentals)
