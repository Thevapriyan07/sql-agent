"""Database handler for SQL execution."""
from typing import List, Dict, Any, Optional
import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError
from config import Config


class DatabaseHandler:
    """Handles SQL query execution and result retrieval."""

    def __init__(self, database_url: str = None):
        """Initialize database handler.

        Args:
            database_url: Database connection URL
        """
        self.database_url = database_url or Config.DATABASE_URL
        self.engine = create_engine(self.database_url)

    def execute_query(
        self, sql_query: str, return_dataframe: bool = True
    ) -> Dict[str, Any]:
        """Execute SQL query and return results.

        Args:
            sql_query: SQL query to execute
            return_dataframe: Whether to return results as DataFrame

        Returns:
            Dictionary containing results and metadata
        """
        try:
            with self.engine.connect() as connection:
                result = connection.execute(text(sql_query))

                # Check if query returns results
                if result.returns_rows:
                    rows = result.fetchall()
                    columns = result.keys()

                    if return_dataframe and rows:
                        df = pd.DataFrame(rows, columns=columns)
                        return {
                            "success": True,
                            "data": df,
                            "row_count": len(df),
                            "columns": list(columns),
                            "error": None,
                        }
                    else:
                        data = [dict(zip(columns, row)) for row in rows]
                        return {
                            "success": True,
                            "data": data,
                            "row_count": len(data),
                            "columns": list(columns),
                            "error": None,
                        }
                else:
                    # For INSERT, UPDATE, DELETE queries
                    connection.commit()
                    return {
                        "success": True,
                        "data": None,
                        "row_count": result.rowcount,
                        "columns": [],
                        "error": None,
                        "message": f"Query executed successfully. {result.rowcount} rows affected.",
                    }

        except SQLAlchemyError as e:
            return {
                "success": False,
                "data": None,
                "row_count": 0,
                "columns": [],
                "error": str(e),
            }

    def execute_query_safe(
        self, sql_query: str, max_rows: int = 100
    ) -> Dict[str, Any]:
        """Execute SQL query with safety limits.

        Args:
            sql_query: SQL query to execute
            max_rows: Maximum number of rows to return

        Returns:
            Dictionary containing results and metadata
        """
        # Add LIMIT clause if not present for SELECT queries
        query_upper = sql_query.upper().strip()

        if query_upper.startswith("SELECT") and "LIMIT" not in query_upper:
            sql_query = f"{sql_query.rstrip(';')} LIMIT {max_rows}"

        return self.execute_query(sql_query)

    def get_table_info(self, table_name: str) -> Dict[str, Any]:
        """Get information about a specific table.

        Args:
            table_name: Name of the table

        Returns:
            Dictionary containing table information
        """
        query = f"SELECT * FROM {table_name} LIMIT 5"
        return self.execute_query(query)

    def test_connection(self) -> bool:
        """Test database connection.

        Returns:
            True if connection is successful, False otherwise
        """
        try:
            with self.engine.connect() as connection:
                connection.execute(text("SELECT 1"))
            return True
        except Exception:
            return False

    def close(self):
        """Close database connection."""
        self.engine.dispose()
