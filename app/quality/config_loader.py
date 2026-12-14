from pathlib import Path

import yaml


def load_quality_config(
    config_path: str,
) -> dict:

    path = Path(config_path)

    if not path.exists():
        raise FileNotFoundError(
            f"Configuration file not found: {path}"
        )

    with open(
        path,
        "r",
        encoding="utf-8",
    ) as file:

        config = yaml.safe_load(file)

    if not isinstance(config, dict):
        raise ValueError(
            "Invalid configuration format."
        )

    if "rules" not in config:
        raise ValueError(
            "Configuration must contain 'rules'."
        )

    if not isinstance(config["rules"], list):
        raise ValueError(
            "'rules' must be a list."
        )

    return config