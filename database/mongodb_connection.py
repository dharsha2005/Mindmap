"""
MongoDB Connection Module
Handles MongoDB database connection and operations for mind map data.
"""

from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
from typing import Dict, Any, List, Optional
import logging
import os

logger = logging.getLogger(__name__)


class MongoDBConnection:
    """Manages MongoDB database connections and operations."""
    
    def __init__(self, uri: str = None, database_name: str = "car_mindmap"):
        """
        Initialize MongoDB connection.
        
        Args:
            uri: MongoDB connection URI
            database_name: Name of the database
        """
        self.uri = uri or os.getenv('MONGODB_URI', 'mongodb://localhost:27017')
        self.database_name = database_name
        self.client = None
        self.db = None
        self._connect()
    
    def _connect(self) -> None:
        """Establish MongoDB connection."""
        try:
            self.client = MongoClient(self.uri, serverSelectionTimeoutMS=5000)
            self.db = self.client[self.database_name]
            
            # Test connection
            self.client.admin.command('ping')
            logger.info(f"Connected to MongoDB database: {self.database_name}")
            
        except ConnectionFailure as e:
            logger.error(f"MongoDB connection failed: {e}")
            raise
        except ServerSelectionTimeoutError as e:
            logger.error(f"MongoDB connection timeout: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected MongoDB connection error: {e}")
            raise
    
    def test_connection(self) -> bool:
        """
        Test MongoDB connectivity.
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            if self.client:
                self.client.admin.command('ping')
                return True
            return False
        except Exception as e:
            logger.error(f"MongoDB connection test failed: {e}")
            return False
    
    def insert_document(self, collection: str, document: Dict[str, Any]) -> str:
        """
        Insert a document into a collection.
        
        Args:
            collection: Name of the collection
            document: Document to insert
            
        Returns:
            Inserted document ID
        """
        try:
            result = self.db[collection].insert_one(document)
            logger.debug(f"Inserted document into {collection}: {result.inserted_id}")
            return str(result.inserted_id)
        except Exception as e:
            logger.error(f"Error inserting document into {collection}: {e}")
            raise
    
    def find_documents(self, collection: str, query: Dict[str, Any] = None, 
                    projection: Dict[str, Any] = None, limit: int = None) -> List[Dict[str, Any]]:
        """
        Find documents in a collection.
        
        Args:
            collection: Name of the collection
            query: Query filter (optional)
            projection: Fields to include/exclude (optional)
            limit: Maximum number of documents to return (optional)
            
        Returns:
            List of documents
        """
        try:
            cursor = self.db[collection].find(query or {}, projection)
            
            if limit:
                cursor = cursor.limit(limit)
            
            documents = list(cursor)
            logger.debug(f"Found {len(documents)} documents in {collection}")
            return documents
            
        except Exception as e:
            logger.error(f"Error finding documents in {collection}: {e}")
            raise
    
    def find_one_document(self, collection: str, query: Dict[str, Any] = None,
                        projection: Dict[str, Any] = None) -> Optional[Dict[str, Any]]:
        """
        Find a single document in a collection.
        
        Args:
            collection: Name of the collection
            query: Query filter (optional)
            projection: Fields to include/exclude (optional)
            
        Returns:
            Document or None if not found
        """
        try:
            document = self.db[collection].find_one(query or {}, projection)
            logger.debug(f"Found document in {collection}: {document is not None}")
            return document
        except Exception as e:
            logger.error(f"Error finding document in {collection}: {e}")
            raise
    
    def update_document(self, collection: str, query: Dict[str, Any], 
                     update: Dict[str, Any]) -> int:
        """
        Update documents in a collection.
        
        Args:
            collection: Name of the collection
            query: Query filter
            update: Update operations
            
        Returns:
            Number of documents updated
        """
        try:
            result = self.db[collection].update_many(query, update)
            logger.debug(f"Updated {result.modified_count} documents in {collection}")
            return result.modified_count
        except Exception as e:
            logger.error(f"Error updating documents in {collection}: {e}")
            raise
    
    def delete_documents(self, collection: str, query: Dict[str, Any]) -> int:
        """
        Delete documents from a collection.
        
        Args:
            collection: Name of the collection
            query: Query filter
            
        Returns:
            Number of documents deleted
        """
        try:
            result = self.db[collection].delete_many(query)
            logger.debug(f"Deleted {result.deleted_count} documents from {collection}")
            return result.deleted_count
        except Exception as e:
            logger.error(f"Error deleting documents from {collection}: {e}")
            raise
    
    def aggregate_documents(self, collection: str, pipeline: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Perform aggregation on a collection.
        
        Args:
            collection: Name of the collection
            pipeline: Aggregation pipeline
            
        Returns:
            List of aggregation results
        """
        try:
            results = list(self.db[collection].aggregate(pipeline))
            logger.debug(f"Aggregation on {collection} returned {len(results)} results")
            return results
        except Exception as e:
            logger.error(f"Error aggregating documents in {collection}: {e}")
            raise
    
    def create_index(self, collection: str, keys: List[str], unique: bool = False) -> str:
        """
        Create an index on a collection.
        
        Args:
            collection: Name of the collection
            keys: List of field names to index
            unique: Whether index should be unique
            
        Returns:
            Index name
        """
        try:
            index_spec = [(key, 1) for key in keys]
            result = self.db[collection].create_index(index_spec, unique=unique)
            logger.info(f"Created index on {collection}: {result}")
            return result
        except Exception as e:
            logger.error(f"Error creating index on {collection}: {e}")
            raise
    
    def get_collection_stats(self, collection: str) -> Dict[str, Any]:
        """
        Get statistics for a collection.
        
        Args:
            collection: Name of the collection
            
        Returns:
            Collection statistics
        """
        try:
            stats = self.db.command("collStats", collection)
            return stats
        except Exception as e:
            logger.error(f"Error getting stats for {collection}: {e}")
            return {}
    
    def close_connection(self) -> None:
        """Close MongoDB connection."""
        if self.client:
            self.client.close()
            logger.info("MongoDB connection closed")
    
    def get_database_info(self) -> Dict[str, Any]:
        """
        Get information about the database.
        
        Returns:
            Database information
        """
        try:
            info = self.db.command("dbStats")
            collections = self.db.list_collection_names()
            return {
                'database_name': self.database_name,
                'collections': collections,
                'stats': info
            }
        except Exception as e:
            logger.error(f"Error getting database info: {e}")
            return {}


# Singleton instance for application-wide use
mongodb_connection = None


def get_mongodb_connection(uri: str = None, database_name: str = "car_mindmap") -> MongoDBConnection:
    """
    Get or create MongoDB connection instance.
    
    Args:
        uri: MongoDB connection URI
        database_name: Name of the database
        
    Returns:
        MongoDBConnection instance
    """
    global mongodb_connection
    if mongodb_connection is None:
        mongodb_connection = MongoDBConnection(uri, database_name)
    return mongodb_connection
