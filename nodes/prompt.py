"""DFK_DynamicPromptEngine node."""


class DFK_DynamicPromptEngine:
    """Expand dynamic prompt templates."""

    @classmethod
    def INPUT_TYPES(cls):
        return {}

    RETURN_TYPES = ()
    FUNCTION = "execute"

    def execute(self):
        raise NotImplementedError
