import json
import os

from appdata import DEFAULT_CONFIG


def load_config(path: str = 'config.json') -> dict:
    """Load and validate configuration from *path*.

    Creates the file with defaults if it does not exist.

    Expected keys:
    - server (str)
    - port (int)
    - user (str)
    - password (str)
    """
    if not os.path.exists(path):
        with open(path, 'w') as f:
            json.dump(DEFAULT_CONFIG, f, indent=2)

    try:
        with open(path, 'r') as f:
            cfg = json.load(f)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Configuration file '{path}' contains invalid JSON.") from exc

    cfg = {**DEFAULT_CONFIG, **cfg}

    if not isinstance(cfg.get("server"), str):
        raise ValueError("'server' must be a string")
    if not isinstance(cfg.get("port"), int):
        raise ValueError("'port' must be an integer")
    if not isinstance(cfg.get("user"), str):
        raise ValueError("'user' must be a string")
    if not isinstance(cfg.get("password"), str):
        raise ValueError("'password' must be a string")

    return cfg
