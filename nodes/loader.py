"""DFK_BatchParameterLoader node."""


class DFK_BatchParameterLoader:
    """Load batch parameters from CSV/JSON/YAML files."""

    @classmethod
    def INPUT_TYPES(cls):
        return {}

    RETURN_TYPES = ()
    FUNCTION = "execute"

    def execute(self):
        raise NotImplementedError
