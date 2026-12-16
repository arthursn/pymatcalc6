import contextlib
import os
import sys
import warnings
from contextlib import contextmanager

__all__ = ["fix_matplotlib_backend", "suppressing_stdout"]

STDOUT_FILENO = -1
STDOUT_DUPLICATE = -1
# sys.stdout may be None, closed, or lack a real file descriptor (e.g. in notebooks)
with contextlib.suppress(AttributeError, OSError, ValueError):
    STDOUT_FILENO = sys.stdout.fileno()
    STDOUT_DUPLICATE = os.dup(STDOUT_FILENO)


@contextmanager
def suppressing_stdout():
    """
    Suppress stdout in context
    """
    if STDOUT_FILENO < 0:
        warnings.warn(
            "stdout suppression not available in this environment", stacklevel=3
        )
        yield
        return

    os.close(STDOUT_FILENO)
    os.dup2(os.open(os.devnull, os.O_WRONLY), STDOUT_FILENO)

    try:
        yield
    finally:
        os.close(STDOUT_FILENO)
        os.dup2(STDOUT_DUPLICATE, STDOUT_FILENO)


def fix_matplotlib_backend(alternative_backend: str = "WebAgg"):
    """
    If backend being used is QtAgg, change backend to `alternative_backend`
    to prevent issues with pymatcalc6

    Args:
        alternative_backend (str): Alternative backend to QtAgg
            Defaults to "WebAgg"
    """
    import sys

    if "pymatcalc6" in sys.modules:
        from fnmatch import fnmatch

        import matplotlib

        if fnmatch(matplotlib.get_backend(), "Qt*Agg"):
            matplotlib.use(alternative_backend, force=True)
