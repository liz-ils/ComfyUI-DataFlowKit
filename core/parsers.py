"""CSV/JSON/YAML auto-detection and parsing."""

import csv
import json
import os
from typing import Any


def detect_format(file_path: str, content: str | None = None) -> str:
    """Detect file format from extension and/or content.

    Returns: "csv", "json", or "yaml"
    """
    ext = os.path.splitext(file_path)[1].lower()
    if ext == ".csv":
        return "csv"
    if ext == ".json":
        return "json"
    if ext in (".yaml", ".yml"):
        return "yaml"

    if content is not None:
        stripped = content.lstrip()
        if stripped.startswith(("{", "[")):
            return "json"
        if ":" in stripped.split("\n")[0]:
            return "yaml"
        if "," in stripped.split("\n")[0]:
            return "csv"

    raise ValueError(f"Cannot detect format for: {file_path}")


def parse_csv(file_path: str) -> list[dict]:
    """Parse a CSV file using csv.DictReader."""
    with open(file_path, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        return [dict(row) for row in reader]


def parse_json(file_path: str) -> list[dict]:
    """Parse a JSON file. Wraps top-level dict in a list."""
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, dict):
        return [data]
    if isinstance(data, list):
        return data
    raise ValueError(f"Unexpected JSON structure in {file_path}")


def parse_yaml(file_path: str) -> list[dict]:
    """Parse a YAML file. Wraps top-level dict in a list."""
    import yaml

    with open(file_path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    if data is None:
        return []
    if isinstance(data, dict):
        return [data]
    if isinstance(data, list):
        return data
    raise ValueError(f"Unexpected YAML structure in {file_path}")


def parse_file(file_path: str, format_type: str | None = None) -> list[dict]:
    """Parse a file and return a list of dictionaries."""
    if format_type is None:
        format_type = detect_format(file_path)

    parsers = {
        "csv": parse_csv,
        "json": parse_json,
        "yaml": parse_yaml,
    }

    parser = parsers.get(format_type)
    if parser is None:
        raise ValueError(f"Unsupported format: {format_type}")

    return parser(file_path)


def cast_value(value: Any) -> Any:
    """Cast string values to appropriate Python types."""
    if not isinstance(value, str):
        return value

    if value.lower() == "true":
        return True
    if value.lower() == "false":
        return False
    if value.lower() in ("none", "null"):
        return None

    try:
        int_val = int(value)
        if str(int_val) == value or value.startswith(("0", "-0")):
            return int_val
    except ValueError:
        pass

    try:
        return float(value)
    except ValueError:
        pass

    return value


def cast_row(row: dict) -> dict:
    """Apply cast_value to all values in a row."""
    return {k: cast_value(v) for k, v in row.items()}


def cast_all(data: list[dict]) -> list[dict]:
    """Apply cast_row to all rows."""
    return [cast_row(row) for row in data]


def split_batches(data: list[dict], batch_size: int) -> list[list[dict]]:
    """Split data into batches of the given size."""
    if batch_size <= 0:
        raise ValueError("batch_size must be positive")
    return [data[i : i + batch_size] for i in range(0, len(data), batch_size)]
