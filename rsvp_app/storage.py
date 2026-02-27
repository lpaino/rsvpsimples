import csv
import json
from pathlib import Path
from typing import List

from .models import AppConfig, Guest


class DataStore:
    """Persistência simples em arquivo JSON + exportação CSV."""

    def __init__(self, base_dir: Path):
        self.base_dir = base_dir
        self.base_dir.mkdir(parents=True, exist_ok=True)
        self.data_file = self.base_dir / "rsvp_data.json"

    def load(self) -> tuple[List[Guest], AppConfig]:
        if not self.data_file.exists():
            return [], AppConfig()

        with self.data_file.open("r", encoding="utf-8") as fp:
            raw = json.load(fp)

        guests = [Guest.from_dict(item) for item in raw.get("guests", [])]
        config = AppConfig.from_dict(raw.get("config", {}))
        return guests, config

    def save(self, guests: List[Guest], config: AppConfig) -> None:
        payload = {
            "guests": [guest.to_dict() for guest in guests],
            "config": config.to_dict(),
        }
        with self.data_file.open("w", encoding="utf-8") as fp:
            json.dump(payload, fp, ensure_ascii=False, indent=2)

    def export_csv(self, guests: List[Guest], destination: Path) -> Path:
        destination.parent.mkdir(parents=True, exist_ok=True)
        with destination.open("w", encoding="utf-8", newline="") as fp:
            writer = csv.writer(fp)
            writer.writerow(["Nome", "Telefone", "Email", "Confirmado", "Acompanhantes"])
            for guest in guests:
                writer.writerow(
                    [
                        guest.name,
                        guest.phone,
                        guest.email,
                        "Sim" if guest.confirmed else "Não",
                        guest.companions,
                    ]
                )
        return destination
