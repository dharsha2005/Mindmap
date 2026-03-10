"""
SQL Queries Module
Contains reusable SQL queries for the car database.
"""

from typing import Dict, Any, List, Optional
import logging

logger = logging.getLogger(__name__)


class CarQueries:
    """Contains SQL queries for car-related database operations."""
    
    # Base queries
    GET_CAR_BY_NAME = """
        SELECT c.id, c.name, c.model, c.year, c.price, 
               comp.id as company_id, comp.name as company_name, comp.country
        FROM cars c
        JOIN companies comp ON c.company_id = comp.id
        WHERE c.name LIKE %s OR c.model LIKE %s
    """
    
    GET_CAR_BY_ID = """
        SELECT c.id, c.name, c.model, c.year, c.price,
               comp.id as company_id, comp.name as company_name, comp.country
        FROM cars c
        JOIN companies comp ON c.company_id = comp.id
        WHERE c.id = %s
    """
    
    GET_CAR_FEATURES = """
        SELECT f.id, f.name, f.description, cf.value
        FROM car_features cf
        JOIN features f ON cf.feature_id = f.id
        WHERE cf.car_id = %s
    """
    
    GET_CAR_SPECIFICATIONS = """
        SELECT s.id, s.name, s.unit, cs.value
        FROM car_specifications cs
        JOIN specifications s ON cs.specification_id = s.id
        WHERE cs.car_id = %s
    """
    
    GET_COMPANY_CARS = """
        SELECT c.id, c.name, c.model, c.year, c.price
        FROM cars c
        WHERE c.company_id = %s
    """
    
    GET_ALL_COMPANIES = """
        SELECT id, name, country, founded_year
        FROM companies
        ORDER BY name
    """
    
    GET_ALL_CARS = """
        SELECT id, name, model, year, price, company_id
        FROM cars
        ORDER BY name, year
    """
    
    GET_FEATURE_CARS = """
        SELECT c.id, c.name, c.model, c.year, c.price
        FROM cars c
        JOIN car_features cf ON c.id = cf.car_id
        WHERE cf.feature_id = %s
    """
    
    SEARCH_CARS_BY_FEATURE = """
        SELECT DISTINCT c.id, c.name, c.model, c.year, c.price,
               comp.name as company_name
        FROM cars c
        JOIN companies comp ON c.company_id = comp.id
        JOIN car_features cf ON c.id = cf.car_id
        JOIN features f ON cf.feature_id = f.id
        WHERE f.name LIKE %s OR f.description LIKE %s
    """
    
    SEARCH_CARS_BY_SPECIFICATION = """
        SELECT DISTINCT c.id, c.name, c.model, c.year, c.price,
               comp.name as company_name
        FROM cars c
        JOIN companies comp ON c.company_id = comp.id
        JOIN car_specifications cs ON c.id = cs.car_id
        JOIN specifications s ON cs.specification_id = s.id
        WHERE s.name LIKE %s
    """
    
    # Insert queries (for testing)
    INSERT_COMPANY = """
        INSERT INTO companies (name, country, founded_year)
        VALUES (%s, %s, %s)
    """
    
    INSERT_CAR = """
        INSERT INTO cars (name, model, year, price, company_id)
        VALUES (%s, %s, %s, %s, %s)
    """
    
    INSERT_FEATURE = """
        INSERT INTO features (name, description)
        VALUES (%s, %s)
    """
    
    INSERT_SPECIFICATION = """
        INSERT INTO specifications (name, unit)
        VALUES (%s, %s)
    """
    
    INSERT_CAR_FEATURE = """
        INSERT INTO car_features (car_id, feature_id, value)
        VALUES (%s, %s, %s)
    """
    
    INSERT_CAR_SPECIFICATION = """
        INSERT INTO car_specifications (car_id, specification_id, value)
        VALUES (%s, %s, %s)
    """


class QueryExecutor:
    """Executes SQL queries using the database connection."""
    
    def __init__(self, db_connection):
        """
        Initialize query executor.
        
        Args:
            db_connection: DatabaseConnection instance
        """
        self.db = db_connection
        self.queries = CarQueries()
    
    def find_car_by_name(self, car_name: str) -> List[Dict[str, Any]]:
        """
        Find cars by name or model (partial match).
        
        Args:
            car_name: Car name or model to search for
            
        Returns:
            List of car dictionaries with company information
        """
        search_pattern = f"%{car_name}%"
        try:
            results = self.db.execute_query(self.queries.GET_CAR_BY_NAME, 
                                          (search_pattern, search_pattern))
            logger.info(f"Found {len(results)} cars matching '{car_name}'")
            return results
        except Exception as e:
            logger.error(f"Error finding car by name '{car_name}': {e}")
            raise
    
    def get_car_details(self, car_id: int) -> Optional[Dict[str, Any]]:
        """
        Get detailed information about a specific car.
        
        Args:
            car_id: Car ID
            
        Returns:
            Car dictionary with company information or None if not found
        """
        try:
            results = self.db.execute_query(self.queries.GET_CAR_BY_ID, (car_id,))
            return results[0] if results else None
        except Exception as e:
            logger.error(f"Error getting car details for ID {car_id}: {e}")
            raise
    
    def get_car_features(self, car_id: int) -> List[Dict[str, Any]]:
        """
        Get all features for a specific car.
        
        Args:
            car_id: Car ID
            
        Returns:
            List of feature dictionaries
        """
        try:
            results = self.db.execute_query(self.queries.GET_CAR_FEATURES, (car_id,))
            logger.debug(f"Found {len(results)} features for car ID {car_id}")
            return results
        except Exception as e:
            logger.error(f"Error getting car features for ID {car_id}: {e}")
            raise
    
    def get_car_specifications(self, car_id: int) -> List[Dict[str, Any]]:
        """
        Get all specifications for a specific car.
        
        Args:
            car_id: Car ID
            
        Returns:
            List of specification dictionaries
        """
        try:
            results = self.db.execute_query(self.queries.GET_CAR_SPECIFICATIONS, (car_id,))
            logger.debug(f"Found {len(results)} specifications for car ID {car_id}")
            return results
        except Exception as e:
            logger.error(f"Error getting car specifications for ID {car_id}: {e}")
            raise
    
    def get_company_cars(self, company_id: int) -> List[Dict[str, Any]]:
        """
        Get all cars for a specific company.
        
        Args:
            company_id: Company ID
            
        Returns:
            List of car dictionaries
        """
        try:
            results = self.db.execute_query(self.queries.GET_COMPANY_CARS, (company_id,))
            logger.debug(f"Found {len(results)} cars for company ID {company_id}")
            return results
        except Exception as e:
            logger.error(f"Error getting company cars for ID {company_id}: {e}")
            raise
    
    def search_by_feature(self, feature_name: str) -> List[Dict[str, Any]]:
        """
        Search for cars by feature name.
        
        Args:
            feature_name: Feature name to search for
            
        Returns:
            List of car dictionaries with company information
        """
        search_pattern = f"%{feature_name}%"
        try:
            results = self.db.execute_query(self.queries.SEARCH_CARS_BY_FEATURE,
                                          (search_pattern, search_pattern))
            logger.info(f"Found {len(results)} cars with feature '{feature_name}'")
            return results
        except Exception as e:
            logger.error(f"Error searching by feature '{feature_name}': {e}")
            raise
    
    def search_by_specification(self, spec_name: str) -> List[Dict[str, Any]]:
        """
        Search for cars by specification name.
        
        Args:
            spec_name: Specification name to search for
            
        Returns:
            List of car dictionaries with company information
        """
        search_pattern = f"%{spec_name}%"
        try:
            results = self.db.execute_query(self.queries.SEARCH_CARS_BY_SPECIFICATION,
                                          (search_pattern,))
            logger.info(f"Found {len(results)} cars with specification '{spec_name}'")
            return results
        except Exception as e:
            logger.error(f"Error searching by specification '{spec_name}': {e}")
            raise
    
    def get_all_companies(self) -> List[Dict[str, Any]]:
        """
        Get all companies in the database.
        
        Returns:
            List of company dictionaries
        """
        try:
            results = self.db.execute_query(self.queries.GET_ALL_COMPANIES)
            logger.debug(f"Retrieved {len(results)} companies")
            return results
        except Exception as e:
            logger.error("Error getting all companies: {e}")
            raise
    
    def get_complete_car_data(self, car_name: str) -> Dict[str, Any]:
        """
        Get complete data for a car including features and specifications.
        
        Args:
            car_name: Car name to search for
            
        Returns:
            Dictionary containing complete car data
        """
        cars = self.find_car_by_name(car_name)
        if not cars:
            return {}
        
        # Use the first matching car
        car = cars[0]
        car_id = car['id']
        
        # Get related data
        features = self.get_car_features(car_id)
        specifications = self.get_car_specifications(car_id)
        company_cars = self.get_company_cars(car['company_id'])
        
        # Build complete data structure
        complete_data = {
            'car': car,
            'features': features,
            'specifications': specifications,
            'company_cars': company_cars,
            'related_cars': [c for c in company_cars if c['id'] != car_id]
        }
        
        logger.info(f"Retrieved complete data for car '{car_name}'")
        return complete_data
