"""PNG INFO/EXIF extraction and reconstruction."""


def extract_png_metadata(image_path: str) -> dict:
    """Extract metadata from PNG INFO."""
    raise NotImplementedError


def extract_exif_metadata(image_path: str) -> dict:
    """Extract metadata from EXIF."""
    raise NotImplementedError


def save_metadata(data: dict, output_path: str, format: str = "json") -> str:
    """Save metadata to a sidecar file."""
    raise NotImplementedError
