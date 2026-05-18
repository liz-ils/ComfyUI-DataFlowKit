"""DFK_MetadataExporter and DFK_MetadataImporter nodes."""

import os

from core.metadata import extract_png_metadata, load_metadata, save_metadata


class DFK_MetadataExporter:
    """Export image metadata from PNG files to CSV/JSON/YAML."""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "image_directory": ("STRING", {"default": ""}),
                "output_path": ("STRING", {"default": ""}),
                "format": (["json", "csv", "yaml"], {"default": "json"}),
            },
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("output_path",)
    FUNCTION = "execute"

    def execute(self, image_directory: str, output_path: str, format: str):
        if not os.path.isdir(image_directory):
            raise ValueError(f"Directory not found: {image_directory}")

        png_files = sorted(
            f for f in os.listdir(image_directory) if f.lower().endswith(".png")
        )

        all_metadata = []
        for filename in png_files:
            filepath = os.path.join(image_directory, filename)
            try:
                meta = extract_png_metadata(filepath)
                all_metadata.append(meta)
            except Exception:
                all_metadata.append({"filename": filename})

        save_metadata(all_metadata, output_path, format)
        return (output_path,)


class DFK_MetadataImporter:
    """Import metadata from file into batch-compatible format."""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "metadata_path": ("STRING", {"default": ""}),
            },
        }

    RETURN_TYPES = ("LIST", "INT")
    RETURN_NAMES = ("metadata", "total_items")
    FUNCTION = "execute"

    def execute(self, metadata_path: str):
        if not os.path.isfile(metadata_path):
            raise ValueError(f"File not found: {metadata_path}")

        data = load_metadata(metadata_path)
        return (data, len(data))
