
import importlib

__version__ = "0.25.0"

_REGISTRY = {
    "entanglement": "hqpe.modules.entanglement",
}


def install(module_name: str, version: float = 0.25):
    """Load an HQPE module from the internal module registry."""

    if module_name not in _REGISTRY:
        available = ", ".join(_REGISTRY.keys())
        raise ValueError(
            f"[HQPE Error] Module '{module_name}' not found. "
            f"Available modules: {available}"
        )

    module = importlib.import_module(_REGISTRY[module_name])

    if hasattr(module, "VERSION") and module.VERSION != version:
        print(
            f"[HQPE Warning] Requested {module_name} "
            f"v{version}, loaded v{module.VERSION}"
        )
    else:
        print(f"[HQPE] Loaded '{module_name}' (v{version})")

    return module
