from typing import Generator
from sqlalchemy.orm import Session

# Placeholder that will be configured at app startup
_session_factory = None


def set_session_factory(factory):
    global _session_factory
    _session_factory = factory


def get_session() -> Generator[Session, None, None]:
    if _session_factory is None:
        raise RuntimeError("Session factory not configured")
    session = _session_factory()
    try:
        yield session
    finally:
        session.close()
