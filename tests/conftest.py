import copy

import pytest
from fastapi.testclient import TestClient

import src.app as app_module


@pytest.fixture(scope="session")
def original_activities():
    """Deep copy of the initial activities state (kept for resets)."""
    return copy.deepcopy(app_module.activities)


@pytest.fixture(autouse=True)
def reset_activities(original_activities):
    """Restore `app_module.activities` to the original state before each test."""
    # Clear & update to preserve the same dict object reference
    app_module.activities.clear()
    app_module.activities.update(copy.deepcopy(original_activities))
    yield


@pytest.fixture
def client():
    """TestClient for the FastAPI app."""
    with TestClient(app_module.app) as c:
        yield c
