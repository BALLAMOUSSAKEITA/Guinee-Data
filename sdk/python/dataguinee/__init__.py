"""Client Python officiel pour l'API Data Guinée."""

from dataguinee.client import DataguineeClient
from dataguinee.exceptions import (
    AuthenticationError,
    DataguineeError,
    NotFoundError,
    RateLimitError,
)
from dataguinee.models import Dataset, Organization

__version__ = "0.1.0"

__all__ = [
    "DataguineeClient",
    "DataguineeError",
    "NotFoundError",
    "RateLimitError",
    "AuthenticationError",
    "Dataset",
    "Organization",
]
