# habits.py
import json
import os
from typing import Dict, Optional

# ARQUIVO_HABITOS = "habitos.json"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ARQUIVO_HABITOS = os.path.join(BASE_DIR, "habitos.json")

class HabitManager:
    def __init__(self, path: str = ARQUIVO_HABITOS):
        self.path = path
        self.habitos = self._load()

    def _load(self) -> Dict[str, Dict]:
        if os.path.exists(self.path):
            try:
                with open(self.path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    return data if isinstance(data, dict) else {}
            except Exception:
                return {}
        return {}

    def save(self):
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(self.habitos, f, indent=4, ensure_ascii=False)

    def list_names(self):
        return list(self.habitos.keys())

    def upsert(self, name: str, foco_min: int, descanso_min: int, ciclos: Optional[int]):
        self.habitos[name] = {
            "foco": foco_min,
            "descanso": descanso_min,
            "ciclos": ciclos
        }
        self.save()

    def delete(self, name: str):
        if name in self.habitos:
            del self.habitos[name]
            self.save()

    def get(self, name: str) -> Optional[Dict]:
        return self.habitos.get(name)