def build_init_chain(
    init_hooks: tuple,
):
    """Combine the init hooks of the mixins into one `init_mixins` method.

    Args:
        init_hooks: The `init_mixins` functions, in the order they are to run.

    Returns:
        A function that takes `self` and runs every hook on it.
    """

    # 1. The combined method; it closes over the hooks
    def combined_init_mixins(self):
        for init_hook in init_hooks:
            init_hook(self)

    # 2. The method
    return combined_init_mixins


_DESIGN_NOTES = """
# build_init_chain — One Hook for All

## Purpose
`verify_mixin_definition` forbids `super()` inside `init_mixins`, so the hooks cannot call each
other. The engine runs them instead, once each, and this function builds the method that does it.
"""
