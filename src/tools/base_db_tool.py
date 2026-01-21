"""
Base Database Tool - Abstract base class for all database tools.
Provides common functionality for database connections and query execution.
"""

import sqlite3
import logging
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Tuple
from pathlib import Path

logger = logging.getLogger(__name__)


class BaseDatabaseTool(ABC):
    """
    Abstract base class for database tools.
    Handles database connections, SQL execution, and result formatting.
    """

    def __init__(self, db_path: str, table_name: str):
        """
        Initialize the database tool.

        Args:
            db_path: Path to the SQLite database file
            table_name: Name of the main table in the database
        """
        self.db_path = db_path
        self.table_name = table_name
        self.connection = None
        self.columns = []
        self._initialize_connection()
        self._load_schema()

    def _initialize_connection(self) -> None:
        """Initialize database connection."""
        try:
            if not Path(self.db_path).exists():
                raise FileNotFoundError(f"Database not found: {self.db_path}")

            self.connection = sqlite3.connect(self.db_path)
            self.connection.row_factory = sqlite3.Row
            logger.info(f"Connected to database: {self.db_path}")
        except Exception as e:
            logger.error(f"Failed to connect to database: {e}")
            raise

    def _load_schema(self) -> None:
        """Load column information from the database."""
        try:
            cursor = self.connection.cursor()
            cursor.execute(f"PRAGMA table_info({self.table_name})")
            columns = cursor.fetchall()
            self.columns = [col[1] for col in columns]
            logger.info(f"Loaded schema for {self.table_name}: {len(self.columns)} columns")
        except Exception as e:
            logger.error(f"Failed to load schema: {e}")
            self.columns = []

    def execute_sql(self, sql: str, params: Tuple = None) -> List[Dict[str, Any]]:
        """
        Execute a SQL query and return results as list of dictionaries.

        Args:
            sql: SQL query string
            params: Query parameters (optional)

        Returns:
            List of dictionaries containing query results
        """
        try:
            cursor = self.connection.cursor()
            if params:
                cursor.execute(sql, params)
            else:
                cursor.execute(sql)

            # Get column names
            col_names = [description[0] for description in cursor.description] if cursor.description else []

            # Fetch all results and convert to list of dicts
            results = []
            for row in cursor.fetchall():
                results.append(dict(zip(col_names, row)))

            logger.info(f"Executed SQL query, returned {len(results)} rows")
            return results

        except Exception as e:
            logger.error(f"SQL execution error: {e}")
            return []

    def get_row_count(self) -> int:
        """Get total number of rows in the table."""
        try:
            result = self.execute_sql(f"SELECT COUNT(*) as count FROM {self.table_name}")
            return result[0]['count'] if result else 0
        except Exception as e:
            logger.error(f"Failed to get row count: {e}")
            return 0

    def get_column_info(self) -> Dict[str, str]:
        """Get information about all columns in the table."""
        try:
            cursor = self.connection.cursor()
            cursor.execute(f"PRAGMA table_info({self.table_name})")
            columns_info = cursor.fetchall()

            col_dict = {}
            for col in columns_info:
                col_dict[col[1]] = col[2]  # column_name: type

            return col_dict
        except Exception as e:
            logger.error(f"Failed to get column info: {e}")
            return {}

    def format_result(self, data: List[Dict[str, Any]], question: str = "") -> str:
        """
        Format query results into natural language.

        Args:
            data: Query results
            question: Original question (optional, for context)

        Returns:
            Formatted natural language response
        """
        if not data:
            return "No data found matching your query."

        if len(data) == 1:
            # Single record result
            record = data[0]
            result_text = "Result: "
            items = [f"{k}: {v}" for k, v in record.items()]
            return result_text + ", ".join(items)

        elif len(data) <= 5:
            # Multiple records (small number)
            result_text = f"Found {len(data)} record(s):\n"
            for i, record in enumerate(data, 1):
                items = [f"{k}: {v}" for k, v in record.items()]
                result_text += f"{i}. {', '.join(items)}\n"
            return result_text.strip()

        else:
            # Many records - show summary
            result_text = f"Found {len(data)} record(s). "
            if data:
                # Show first record as example
                first_record = data[0]
                items = [f"{k}: {v}" for k, v in first_record.items()]
                result_text += f"Example: {', '.join(items)}"
            return result_text

    def close(self) -> None:
        """Close database connection."""
        if self.connection:
            self.connection.close()
            logger.info("Database connection closed")

    @abstractmethod
    def query(self, question: str) -> str:
        """
        Process a user question and return a natural language response.
        Must be implemented by subclasses.

        Args:
            question: User's natural language question

        Returns:
            Natural language response
        """
        pass

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
