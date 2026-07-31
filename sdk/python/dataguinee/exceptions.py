"""Exceptions du client Data Guinée."""


class DataguineeError(Exception):
    """Erreur générique du client API."""

    def __init__(self, message: str, status_code: int | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code


class NotFoundError(DataguineeError):
    """Ressource introuvable (HTTP 404)."""


class AuthenticationError(DataguineeError):
    """Authentification invalide (HTTP 401/403)."""


class RateLimitError(DataguineeError):
    """Quota API dépassé après retries (HTTP 429)."""

    def __init__(self, message: str, retry_after: int | None = None) -> None:
        super().__init__(message, status_code=429)
        self.retry_after = retry_after
