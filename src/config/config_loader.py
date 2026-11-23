import json
from pathlib import Path

class ConfigLoader:
    def __init__(self, config_path=None):
        root = Path(__file__).resolve().parents[2]
        if config_path is None:
            config_path = root / "configs" / "tickers.json"

        self.config_path = Path(config_path)

    def load(self):
        if not self.config_path.exists():
            raise FileNotFoundError(f"Config file not found: {self.config_path}")
        with open(self.config_path, "r", encoding="utf-8") as f:
            config = json.load(f)
        required_keys = [
            "tickers",
            "start_date",
            "end_date"
        ]

        for key in required_keys:
            if key not in config:
                raise KeyError(f"Missing required key in config file: {key}")

        if not isinstance(config['tickers'], list):
            raise TypeError("The 'tickers' key must be a list")

        if not config['tickers']:
            raise ValueError("Tickers list cannot be empty")

        return config