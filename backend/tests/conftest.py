"""Test configuration.

Sets environment variables BEFORE the application is imported so that settings,
the SQLite engine, and seeding all use an isolated, clean test database.
"""
from __future__ import annotations

import os
import tempfile

_TEST_DB = os.path.join(tempfile.gettempdir(), "carrier_sales_test.db")

os.environ["API_KEY"] = "test-key"
os.environ["SQLITE_PATH"] = _TEST_DB
os.environ["MOCK_FMCSA"] = "true"

# Start each test session from a clean database so seeding is deterministic.
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
