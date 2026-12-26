"""Use the version built into the wheel, even when vendored by another package."""

try:
    from ._version import version as __version__
except ModuleNotFoundError:
    # A source checkout before the first build has no generated version file.
    __version__ = "0.0.0+unknown"

__all__ = ("__version__",)
