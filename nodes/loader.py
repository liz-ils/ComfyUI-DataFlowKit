"""DFK_BatchParameterLoader node."""

import json

from core.parsers import cast_all, parse_file, split_batches
from core.schema import validate_batch


class DFK_BatchParameterLoader:
    """Load batch parameters from CSV/JSON/YAML files."""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "file_path": ("STRING", {"default": ""}),
                "auto_detect": ("BOOLEAN", {"default": True}),
                "batch_size": ("INT", {"default": 50, "min": 1, "max": 500}),
            },
            "optional": {
                "column_map": ("STRING", {"multiline": True, "default": ""}),
            },
        }

    RETURN_TYPES = ("LIST", "INT", "LIST")
    RETURN_NAMES = ("batch_data", "total_rows", "errors")
    FUNCTION = "execute"

    def execute(self, file_path: str, auto_detect: bool, batch_size: int, column_map: str = ""):
        format_type = None if auto_detect else "csv"

        data = parse_file(file_path, format_type)
        data = cast_all(data)

        if column_map.strip():
            mapping = json.loads(column_map)
            data = [
                {mapping.get(k, k): v for k, v in row.items()}
                for row in data
            ]

        total_rows = len(data)
        valid_data, errors = validate_batch(data)

        batches = split_batches(valid_data, batch_size)
        batch_data = batches[0] if batches else []

        return (batch_data, total_rows, errors)
