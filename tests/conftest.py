import os

# Point the app's settings at the test database before anything reads them.
os.environ["DATABASE_URL"] = os.getenv(
    "TEST_DATABASE_URL", "postgresql+psycopg://search:search@localhost:5432/search_test"
)
