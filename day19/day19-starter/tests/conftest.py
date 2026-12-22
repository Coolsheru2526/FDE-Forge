"""Shared test data for Day 8. Built with plain pandas, so each test checks only its own function."""
import pandas as pd
import pytest


@pytest.fixture(scope="session")
def raw():
    train = pd.read_csv("data/raw/train_eda.csv", dtype={"StateHoliday": str})
    train["Date"] = pd.to_datetime(train["Date"], format="%Y-%m-%d")
    return train.merge(pd.read_csv("data/raw/store_eda.csv"), on="Store", how="left")


@pytest.fixture(scope="session")
def kept(raw):
    return raw[(raw["Open"] == 1) & (raw["Sales"] > 0)].copy()


# ---------- Day 10: the API ----------
TEST_KEY = "test-key-1"


@pytest.fixture
def api_env(monkeypatch):
    """Two valid keys, and a fresh rate limiter for every test."""
    from app import api_security
    monkeypatch.setenv("STORE_API_KEYS", f"{TEST_KEY},test-key-2")
    monkeypatch.setattr(api_security, "LIMITER", api_security.RateLimiter())


@pytest.fixture
def client(api_env):
    """Calls the API inside this process (no server), sending the valid test key."""
    from fastapi.testclient import TestClient
    from app.api import app
    with TestClient(app, headers={"X-API-Key": TEST_KEY}) as c:
        yield c


@pytest.fixture
def anon(api_env):
    """Calls the API with no key at all."""
    from fastapi.testclient import TestClient
    from app.api import app
    with TestClient(app) as c:
        yield c
