"""Dynamic prompt expansion engine."""


def expand_prompt(template: str, seed: int | None = None, mode: str = "PRE_BATCH") -> str:
    """Expand a dynamic prompt template.

    Supports:
    - Selection: {A|B|C}
    - Range: [1-5]
    - Wildcard: <animals>
    - Variable: $var_name$
    """
    raise NotImplementedError
