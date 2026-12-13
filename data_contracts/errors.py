"""Stable repository errors shared by storage adapters."""


class RepositoryError(Exception):
    """Base class for persistence contract failures."""


class RepositoryConflictError(RepositoryError):
    """The record already exists or its expected version is stale."""


class RepositoryNotFoundError(RepositoryError):
    """The requested record does not exist in the caller's ownership scope."""


class RepositoryValidationError(RepositoryError):
    """The requested persistence operation violates a data contract."""
