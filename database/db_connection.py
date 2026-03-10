"""
Database Connection Module
Handles MySQL database connection pooling and management.
"""

import mysql.connector
from mysql.connector import pooling, Error
from typing import Optional, Dict, Any, List
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DatabaseConnection:
    """Manages MySQL database connections with connection pooling."""
    
    def __init__(self, host: str = 'localhost', database: str = 'car_database',
                 user: str = 'root', password: str = '', pool_size: int = 5):
        """
        Initialize database connection pool.
        
        Args:
            host: MySQL server host
            database: Database name
            user: MySQL username
            password: MySQL password
            pool_size: Connection pool size
        """
        self.host = host
        self.database = database
        self.user = user
        self.password = password
        self.pool_size = pool_size
        self.connection_pool = None
        self._initialize_pool()
    
    def _initialize_pool(self) -> None:
        """Initialize the connection pool."""
        try:
            self.connection_pool = mysql.connector.pooling.MySQLConnectionPool(
                pool_name="car_database_pool",
                pool_size=self.pool_size,
                host=self.host,
                database=self.database,
                user=self.user,
                password=self.password
            )
            logger.info(f"Connection pool created successfully with size {self.pool_size}")
        except Error as e:
            logger.error(f"Error creating connection pool: {e}")
            raise
    
    def get_connection(self) -> mysql.connector.MySQLConnection:
        """
        Get a connection from the pool.
        
        Returns:
            MySQL connection object
            
        Raises:
            Error: If unable to get connection
        """
        try:
            connection = self.connection_pool.get_connection()
            logger.debug("Successfully got connection from pool")
            return connection
        except Error as e:
            logger.error(f"Error getting connection from pool: {e}")
            raise
    
    def execute_query(self, query: str, params: Optional[tuple] = None) -> List[Dict[str, Any]]:
        """
        Execute a SELECT query and return results.
        
        Args:
            query: SQL query string
            params: Query parameters (optional)
            
        Returns:
            List of dictionaries representing rows
            
        Raises:
            Error: If query execution fails
        """
        connection = None
        cursor = None
        try:
            connection = self.get_connection()
            cursor = connection.cursor(dictionary=True)
            
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            result = cursor.fetchall()
            logger.debug(f"Query executed successfully, returned {len(result)} rows")
            return result
            
        except Error as e:
            logger.error(f"Error executing query: {e}")
            raise
        finally:
            if cursor:
                cursor.close()
            if connection and connection.is_connected():
                connection.close()
    
    def execute_update(self, query: str, params: Optional[tuple] = None) -> int:
        """
        Execute an INSERT/UPDATE/DELETE query.
        
        Args:
            query: SQL query string
            params: Query parameters (optional)
            
        Returns:
            Number of affected rows
            
        Raises:
            Error: If query execution fails
        """
        connection = None
        cursor = None
        try:
            connection = self.get_connection()
            cursor = connection.cursor()
            
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            connection.commit()
            affected_rows = cursor.rowcount
            logger.debug(f"Update query executed successfully, affected {affected_rows} rows")
            return affected_rows
            
        except Error as e:
            logger.error(f"Error executing update query: {e}")
            if connection:
                connection.rollback()
            raise
        finally:
            if cursor:
                cursor.close()
            if connection and connection.is_connected():
                connection.close()
    
    def test_connection(self) -> bool:
        """
        Test database connectivity.
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            connection = self.get_connection()
            if connection.is_connected():
                cursor = connection.cursor()
                cursor.execute("SELECT 1")
                cursor.fetchone()
                cursor.close()
                connection.close()
                logger.info("Database connection test successful")
                return True
        except Error as e:
            logger.error(f"Database connection test failed: {e}")
            return False
    
    def close_pool(self) -> None:
        """Close all connections in the pool."""
        if self.connection_pool:
            try:
                self.connection_pool._remove_connections()
                logger.info("Connection pool closed")
            except Error as e:
                logger.error(f"Error closing connection pool: {e}")


# Singleton instance for application-wide use
db_connection = None


def get_database_connection(host: str = 'localhost', database: str = 'car_database',
                          user: str = 'root', password: str = '') -> DatabaseConnection:
    """
    Get or create database connection instance.
    
    Args:
        host: MySQL server host
        database: Database name
        user: MySQL username
        password: MySQL password
        
    Returns:
        DatabaseConnection instance
    """
    global db_connection
    if db_connection is None:
        db_connection = DatabaseConnection(host, database, user, password)
    return db_connection
