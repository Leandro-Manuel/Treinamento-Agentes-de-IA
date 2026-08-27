
import contextlib
import os
import pathlib

_TEST_DB_PATH = pathlib.Path(__file__).parent / "test_integration.db"
with contextlib.suppress(PermissionError):
    if _TEST_DB_PATH.exists():
        _TEST_DB_PATH.unlink()

os.environ["DATABASE_URL"] = f"sqlite:///{_TEST_DB_PATH}"
os.environ["JWT_SECRET"] = "test-secret"
os.environ["MASKING_SECRET"] = "test-masking-secret"
os.environ["ACCESS_GATEWAY_TAXA_FALHA"] = "0.0"

import pytest
from fastapi.testclient import TestClient

from app.adapters.db.session import engine
from app.api.main import app


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as test_client:
        yield test_client
    engine.dispose()
    with contextlib.suppress(PermissionError):
        if _TEST_DB_PATH.exists():
            _TEST_DB_PATH.unlink()
