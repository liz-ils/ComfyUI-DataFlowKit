"""CSV/JSON/YAML auto-detection and parsing."""


def detect_format(file_path: str, content: str | None = None) -> str:
    """Detect file format from extension and/or content."""
    raise NotImplementedError


def parse_file(file_path: str, format_type: str | None = None) -> list[dict]:
    """Parse a file and return a list of dictionaries."""
    raise NotImplementedError
