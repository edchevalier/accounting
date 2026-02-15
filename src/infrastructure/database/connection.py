"""Database configuration and connection management."""
import os
from contextlib import contextmanager
from typing import Generator

import psycopg2
from psycopg2.extensions import connection
from psycopg2.extras import RealDictCursor


class DatabaseConfig:
    """Database configuration from environment variables."""
    
    def __init__(self):
        self.host = os.getenv("DB_HOST", "localhost")
        self.port = int(os.getenv("DB_PORT", "5432"))
        self.database = os.getenv("DB_NAME", "accounting")
        self.user = os.getenv("DB_USER", "accounting_user")
        self.password = os.getenv("DB_PASSWORD", "accounting_password")
    
    def get_connection_string(self) -> str:
        """Build PostgreSQL connection string."""
        return f"host={self.host} port={self.port} dbname={self.database} user={self.user} password={self.password}"


class Database:
    """Database connection manager."""
    
    def __init__(self, config: DatabaseConfig | None = None):
        self.config = config or DatabaseConfig()
        self._connection: connection | None = None
    
    def connect(self) -> connection:
        """Establish database connection."""
        if self._connection is None or self._connection.closed:
            self._connection = psycopg2.connect(
                self.config.get_connection_string(),
                cursor_factory=RealDictCursor
            )
        return self._connection
    
    def close(self):
        """Close database connection."""
        if self._connection and not self._connection.closed:
            self._connection.close()
    
    @contextmanager
    def get_cursor(self) -> Generator:
        """Context manager for database cursor."""
        conn = self.connect()
        cursor = conn.cursor()
        try:
            yield cursor
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()
    
    def execute_script(self, script: str):
        """Execute SQL script (for migrations)."""
        with self.get_cursor() as cursor:
            cursor.execute(script)


# Global database instance
_db_instance = None


def get_database() -> Database:
    """Get global database instance."""
    global _db_instance
    if _db_instance is None:
        _db_instance = Database()
    return _db_instance
