"""SQL Server async connection-pool factory."""

from typing import Any


async def create_sql_server_pool(
    dsn: str,
    minsize: int = 1,
    maxsize: int = 10,
) -> Any:
    """Create an aioodbc pool. The ODBC driver is configured in the DSN."""
    try:
        import aioodbc
    except ImportError as exc:
        raise RuntimeError(
            "SQL Server adapter requires the 'aioodbc' package and an installed SQL Server ODBC driver."
        ) from exc

    return await aioodbc.create_pool(
        dsn=dsn,
        minsize=minsize,
        maxsize=maxsize,
        autocommit=False,
    )
