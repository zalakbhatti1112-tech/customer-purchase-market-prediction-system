"""Compatibility shim loaded at interpreter startup to provide
fallbacks for removed pkgutil helpers (e.g. get_loader/get_data).
This helps older libraries run on newer Python versions.
"""
import pkgutil
import importlib.util

if not hasattr(pkgutil, 'get_loader'):
    def _get_loader(name):
        spec = importlib.util.find_spec(name)
        return spec.loader if spec else None
    pkgutil.get_loader = _get_loader

if not hasattr(pkgutil, 'get_data'):
    try:
        import importlib.resources as _resources

        def _get_data(package, resource):
            try:
                return _resources.files(package).joinpath(resource).read_bytes()
            except Exception:
                return None

        pkgutil.get_data = _get_data
    except Exception:
        # best-effort: leave as-is if importlib.resources unavailable
        pass
