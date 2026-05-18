"""DFK_MetadataExporter and DFK_MetadataImporter nodes."""


class DFK_MetadataExporter:
    """Export image metadata to file."""

    @classmethod
    def INPUT_TYPES(cls):
        return {}

    RETURN_TYPES = ()
    FUNCTION = "execute"

    def execute(self):
        raise NotImplementedError


class DFK_MetadataImporter:
    """Import metadata from file into batch-compatible format."""

    @classmethod
    def INPUT_TYPES(cls):
        return {}

    RETURN_TYPES = ()
    FUNCTION = "execute"

    def execute(self):
        raise NotImplementedError
