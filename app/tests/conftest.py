"""Shared test setup. Runs before any test module is imported."""
import os

# Dummy values so core.config can load. These tests never connect to a database.
os.environ.setdefault("DATABASE_URL", "postgresql+psycopg://test:test@localhost:5432/test")
os.environ.setdefault("SECRET_KEY", "test-secret")
