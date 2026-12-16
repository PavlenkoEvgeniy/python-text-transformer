"""Domain model for text-case transformations and update checks."""

from .errors import DomainError, UnknownTransformationError
from .release import (
    PlatformTarget,
    Release,
    ReleaseAsset,
    UpdateInfo,
    select_download_url,
)
from .transformation import (
    Transformation,
    TransformationCatalog,
    TransformationId,
)
from .version import Version

__all__ = [
    "DomainError",
    "PlatformTarget",
    "Release",
    "ReleaseAsset",
    "Transformation",
    "TransformationCatalog",
    "TransformationId",
    "UnknownTransformationError",
    "UpdateInfo",
    "Version",
    "select_download_url",
]
