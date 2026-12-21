import os
from typing import NoReturn

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from testcontainers.community.postgres import PostgresContainer

from vocab.adapters.lexicon import LexiconNotDownloaded, OewnLexicon
from vocab.adapters.postgres.base import Base
from vocab.config import get_settings


@pytest.fixture(scope="session")
def engine():
    with PostgresContainer("postgres:16-alpine", driver="psycopg") as container:
        engine = create_engine(container.get_connection_url())
        Base.metadata.create_all(engine)
        yield engine


@pytest.fixture
def session(engine):
    factory = sessionmaker(bind=engine, expire_on_commit=False)
    session = factory()
    yield session
    session.rollback()
    session.close()
    with engine.begin() as connection:
        for table in reversed(Base.metadata.sorted_tables):
            connection.execute(table.delete())


def _lexicon_missing(reason: str) -> NoReturn:
    # Sin el léxico se saltan 17 tests de integración. Saltarlos en silencio
    # dentro de scripts/verify.sh debilitaría el control, así que ahí falla.
    if os.environ.get("VOCAB_REQUIRE_LEXICON") == "1":
        pytest.fail(reason, pytrace=False)
    pytest.skip(reason)


@pytest.fixture(scope="session")
def lexicon() -> OewnLexicon:
    """El léxico real de D-025. Los tests que lo piden se saltan si
    `WN_DATA_DIR` no está definido o el léxico no está descargado, salvo con
    `VOCAB_REQUIRE_LEXICON=1`, que los hace fallar."""
    data_dir = get_settings().wn_data_dir
    if data_dir is None:
        _lexicon_missing("requiere WN_DATA_DIR con el léxico oewn:2025 descargado")
    try:
        return OewnLexicon(data_dir)
    except LexiconNotDownloaded as error:
        reason = str(error)
    # Fuera del `except`, para que el fallo no arrastre la excepción original.
    _lexicon_missing(reason)
