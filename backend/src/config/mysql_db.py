import logging
from typing import List, Dict, Any, Optional

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine


class MySQLDatabase:
    """
    A class to manage database connections and execute custom SQL queries
    using SQLAlchemy Core for read-only operations.
    """

    def __init__(self, database_url: str, **engine_kwargs):
        """
        Initialize the database manager with connection details.

        Args:
            database_url: Database connection string
                         (e.g., "mysql+pymysql://user:pass@host:port/database")
            **engine_kwargs: Additional arguments for create_engine
        """
        # Default engine configuration for read-only operations
        default_config = {
            "pool_size": 10,
            "max_overflow": 20,
            "pool_pre_ping": True,  # Validates connections before use
            "pool_recycle": 3600,  # Recycle connections every hour
            "echo": False,  # Set to True for SQL logging
        }

        # Merge user config with defaults
        engine_config = {**default_config, **engine_kwargs}
        self.engine: Engine = create_engine(database_url, **engine_config)

        self.logger = logging.getLogger(__name__)

    def execute_query(
        self, query: str, params: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Execute a custom SQL query and return results as a list of dictionaries.

        Args:
            query: SQL query string
            params: Optional parameters for the query

        Returns:
            List of dictionaries representing query results

        Example:
            db.execute_query("SELECT * FROM users WHERE age > :min_age", {"min_age": 18})
        """
        try:
            with self.engine.connect() as conn:
                result = conn.execute(text(query), params or {})

                # Convert result to list of dictionaries
                columns = result.keys()
                rows = result.fetchall()

                return [dict(zip(columns, row)) for row in rows]

        except Exception as e:
            self.logger.error(f"Query execution failed: {e}")
            self.logger.error(f"Query: {query}")
            self.logger.error(f"Params: {params}")
            raise

    def execute_query_one(
        self, query: str, params: Optional[Dict[str, Any]] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Execute a query and return only the first result as a dictionary.

        Args:
            query: SQL query string
            params: Optional parameters for the query

        Returns:
            Dictionary representing the first result, or None if no results
        """
        results = self.execute_query(query, params)
        return results[0] if results else None

    def execute_scalar(
        self, query: str, params: Optional[Dict[str, Any]] = None
    ) -> Any:
        """
        Execute a query and return a single scalar value.

        Args:
            query: SQL query string that returns a single value
            params: Optional parameters for the query

        Returns:
            Single scalar value

        Example:
            count = db.execute_scalar("SELECT COUNT(*) FROM users")
        """
        try:
            with self.engine.connect() as conn:
                result = conn.execute(text(query), params or {})
                return result.scalar()

        except Exception as e:
            self.logger.error(f"Scalar query execution failed: {e}")
            self.logger.error(f"Query: {query}")
            self.logger.error(f"Params: {params}")
            raise

    def test_connection(self) -> bool:
        """
        Test the database connection.

        Returns:
            True if connection is successful, False otherwise
        """
        try:
            with self.engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            return True
        except Exception as e:
            self.logger.error(f"Connection test failed: {e}")
            return False

    def close(self):
        """
        Close the database engine and all connections.
        """
        self.engine.dispose()
        self.logger.info("Database connections closed")
