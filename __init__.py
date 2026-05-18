from nodes.loader import DFK_BatchParameterLoader
from nodes.metadata import DFK_MetadataExporter, DFK_MetadataImporter

NODE_CLASS_MAPPINGS = {
    "DFK_BatchParameterLoader": DFK_BatchParameterLoader,
    "DFK_MetadataExporter": DFK_MetadataExporter,
    "DFK_MetadataImporter": DFK_MetadataImporter,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "DFK_BatchParameterLoader": "🔹 Batch Param Loader",
    "DFK_MetadataExporter": "📤 Metadata Exporter",
    "DFK_MetadataImporter": "📥 Metadata Importer",
}
