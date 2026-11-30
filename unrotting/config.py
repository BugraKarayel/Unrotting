import json
import os

DEFAULTS = {
    "youtube": True,
    "instagram": True,
    "facebook": True,
    "tiktok": True,
}


def config_path():
    base = os.environ.get("APPDATA") or os.path.expanduser("~")
    return os.path.join(base, "Unrotting", "config.json")


class Config:
    def __init__(self, path=None):
        self.path = path or config_path()
        self.data = dict(DEFAULTS)
        self.load()

    def load(self):
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                stored = json.load(f)
            for k in DEFAULTS:
                if isinstance(stored.get(k), bool):
                    self.data[k] = stored[k]
        except (OSError, ValueError):
            pass

    def save(self):
        try:
            os.makedirs(os.path.dirname(self.path), exist_ok=True)
            tmp = self.path + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(self.data, f, indent=2)
            os.replace(tmp, self.path)
        except OSError:
            pass

    def get(self, key):
        return self.data.get(key, DEFAULTS.get(key, False))

    def toggle(self, key):
        self.data[key] = not self.get(key)
        self.save()
        return self.data[key]
